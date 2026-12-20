// Beta tracking (Dec 14, Jay's "option C"): the game's own anonymous play notes and the feedback box.
// Notes go only to the game's own server (apps/server, the same web address as the game), never to
// another company. What is sent, and what never is, is listed in docs/beta-tracking.md.
//
// Rules this file keeps:
//  - It never throws and never makes the game wait: every step is wrapped, and sending happens in
//    the background every 20 seconds and when the game goes to the background.
//  - Nothing happens until main.ts calls startTracking, so tests and tools that load game files
//    are untouched.
//  - Offline, or with no server (running on a computer while developing), notes wait in the
//    phone's storage (500 at most, oldest dropped) and go later.
//  - Never the player's name, never Power Rating, never typed words (except the feedback box).

import { TRACK, afterSend, batchBody, cleanData, deviceKind, dropSent, errorText, isTesterId, makeTesterId, nextSession, osKind, pushEvent, readFeedback, readQueue, takeBatch, waitSeconds, type SavedFeedback, type TrackData, type TrackEvent } from './trackCore';

// All start with the game's own key prefix, so the grown-up "wipe data" button clears them too.
const ID_KEY = 'dojo-ascent-track-id';
const SESSION_KEY = 'dojo-ascent-track-session';
const QUEUE_KEY = 'dojo-ascent-track-queue';
const FEEDBACK_KEY = 'dojo-ascent-track-feedback';
const TUTORIAL_KEY = 'dojo-ascent-track-tutorial-start';

const EVENTS_URL = '/api/t';
const FEEDBACK_URL = '/api/feedback';
/** Coming back after this long in the background counts as a new session. */
const NEW_SESSION_AFTER_MS = 30 * 60 * 1000;
/** At most this many different errors are noted per session (a broken screen can repeat one for ever). */
const ERRORS_PER_SESSION = 10;

export interface TrackOptions {
  /** Send notes to the server. Off while developing and inside the phone apps (no server there). */
  send: boolean;
  /** Also print every note in the browser's console (?trackdebug=1, never in a beta build). */
  debug: boolean;
  /** When this build was made (the game's version). */
  build: string;
  /** Extra facts for the session_start note: the belt number and difficulty, read from the save. */
  info: () => TrackData;
}

let opts: TrackOptions | null = null;
let testerId = '';
let session = 0;
let sessionStart = 0;
/** Milliseconds the game was on screen this session. */
let activeMs = 0;
let visibleSince: number | null = null;
let hiddenAt = 0;
let queue: TrackEvent[] = [];
let flying = new Set<TrackEvent>();
let failures = 0;
let timer: ReturnType<typeof setTimeout> | null = null;
let dirty = false;
let lastScene = '';
let lastView = '';
let loadedNoted = false;
let errorsSeen = new Set<string>();
let device = 'computer';

function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function write(key: string, value: string): void {
  try {
    localStorage.setItem(key, value);
  } catch {
    // Storage is off or full: the notes only last while the page is open.
  }
}

/** The device's random tester number, made the first time it is needed. Never the player's name. */
function tester(): string {
  if (testerId) return testerId;
  const saved = read(ID_KEY);
  if (isTesterId(saved)) testerId = saved;
  else {
    testerId = makeTesterId((bytes) => crypto.getRandomValues(bytes));
    write(ID_KEY, testerId);
  }
  return testerId;
}

function persist(): void {
  if (!dirty) return;
  dirty = false;
  write(QUEUE_KEY, JSON.stringify(queue));
}

/**
 * Notes that something happened. Safe to call from anywhere, any time: it does nothing until
 * tracking has started, and it can never throw. Keep `data` small: short ids, counts, yes/no.
 */
export function track(event: string, data?: TrackData): void {
  try {
    if (!opts) return;
    const d = cleanData(data, event === 'error' ? TRACK.errorChars : TRACK.textChars);
    const ev: TrackEvent = { s: session, t: Math.max(0, Date.now() - sessionStart), e: event };
    if (d) ev.d = d;
    if (opts.debug) console.log('[track]', event, d ?? '');
    pushEvent(queue, ev);
    dirty = true;
  } catch {
    // Tracking must never get in the game's way.
  }
}

/**
 * For the tutorial: notes that the player reached a step, with the seconds since the tutorial
 * started. The first step called starts the clock (it is kept across reloads); a step named
 * 'start' starts it again (a replay). Call it once per step, e.g. trackTutorial('move').
 */
export function trackTutorial(step: string): void {
  try {
    if (!opts) return;
    const now = Date.now();
    let began = Number(read(TUTORIAL_KEY));
    if (step === 'start' || !Number.isFinite(began) || began <= 0 || began > now) {
      began = now;
      write(TUTORIAL_KEY, String(began));
    }
    track('tut', { step, secs: Math.round((now - began) / 1000) });
  } catch {
    // Never in the game's way.
  }
}

/** Notes a change of screen (the same screen twice in a row is noted once). */
export function trackScene(name: string): void {
  if (!opts || name === lastScene) return;
  // Dec 15: how long the game took to open, once per page load (the first screen to appear).
  if (!loadedNoted) {
    loadedNoted = true;
    try {
      track('loaded', { ms: Math.round(performance.now()), scene: name });
    } catch {
      // No clock: no note.
    }
  }
  lastScene = name;
  track('scene', { name });
}

/**
 * Dec 15: a part of a screen was opened (a Training Board tab, My Path, the Book, Decorate, Settings),
 * so we can see which parts of the game are never found.
 */
export function trackView(name: string): void {
  if (!opts || name === lastView) return;
  lastView = name;
  track('view', { name, scene: lastScene });
}

/**
 * Dec 15 (Jay: some testers play on a computer): how the game is being played: taps on a touch screen,
 * mouse clicks and key presses. Only counts; never which keys.
 */
const input = { touch: 0, mouse: 0, keys: 0 };
function watchInput(): void {
  window.addEventListener('pointerdown', (e) => (e.pointerType === 'mouse' ? input.mouse++ : input.touch++), { capture: true, passive: true });
  window.addEventListener('keydown', (e) => (e.repeat ? 0 : input.keys++), { capture: true, passive: true });
}
/** The counts since the last call (then they start again), as note fields. */
export function inputCounts(): TrackData {
  const out = { touch: input.touch, mouse: input.mouse, keys: input.keys };
  input.touch = input.mouse = input.keys = 0;
  return out;
}

/**
 * Dec 20: the short tester number as the report shows it ("T-k3v9x0"), for the Settings screen, so a parent can
 * tell Jay which tester is theirs. Empty when storage is off. Never the player's name.
 */
export function testerLabel(): string {
  try {
    return `T-${tester().slice(0, 6)}`;
  } catch {
    return '';
  }
}

/** Dec 20: a setting was changed (difficulty, less motion, music, sound). `to` and `from` are short words or numbers. */
export function trackSetting(name: string, to: string | number | boolean, from?: string | number | boolean): void {
  track('setting', from === undefined ? { name, to, scene: lastScene } : { name, to, from, scene: lastScene });
}

/** Extra facts for the session_end note: where the player was (set by trackRun.ts). */
let whereNow: () => TrackData = () => ({});
export function trackWhere(fn: () => TrackData): void {
  whereNow = fn;
}

/** The screen the player is on now (sent with feedback). */
export function currentScene(): string {
  return lastScene;
}

function beginSession(): void {
  const o = opts!;
  session = nextSession(read(SESSION_KEY));
  write(SESSION_KEY, String(session));
  sessionStart = Date.now();
  activeMs = 0;
  visibleSince = document.hidden ? null : sessionStart;
  errorsSeen = new Set();
  const touch = navigator.maxTouchPoints > 0;
  const w = window.innerWidth;
  const h = window.innerHeight;
  device = deviceKind(w, h, touch);
  const now = new Date();
  let homeScreen = false;
  try {
    homeScreen = window.matchMedia('(display-mode: standalone)').matches || (navigator as { standalone?: boolean }).standalone === true;
  } catch {
    // An old browser: counted as "browser".
  }
  let info: TrackData = {};
  try {
    info = o.info();
  } catch {
    // The save could not be read: the note goes without the belt and difficulty.
  }
  track('session_start', {
    w,
    h,
    touch,
    device,
    os: osKind(navigator.userAgent, navigator.maxTouchPoints),
    mode: homeScreen ? 'home-screen' : 'browser',
    build: o.build,
    day: `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`,
    ...info,
  });
}

function playedSeconds(now: number): number {
  return Math.round((activeMs + (visibleSince === null ? 0 : now - visibleSince)) / 1000);
}

/** One try at sending. `leaving`: the page is going to the background or closing, so use the browser's "send on the way out". */
function flush(leaving: boolean): void {
  try {
    persist();
    if (!opts?.send || navigator.onLine === false) return;
    const batch = takeBatch(queue, flying);
    if (batch.length === 0) return;
    const body = batchBody(tester(), opts.build, device, batch);
    if (leaving) {
      // The browser promises to deliver this even if the page closes. If it can't take it, the notes wait.
      if (typeof navigator.sendBeacon === 'function' && navigator.sendBeacon(EVENTS_URL, new Blob([body], { type: 'application/json' }))) {
        dropSent(queue, batch);
        dirty = true;
        persist();
      }
      return;
    }
    if (flying.size > 0) return;
    flying = new Set(batch);
    fetch(EVENTS_URL, { method: 'POST', body, headers: { 'Content-Type': 'application/json' }, keepalive: true, credentials: 'omit' })
      .then((res) => afterSend(res.status))
      .catch(() => 'retry' as const)
      .then((result) => {
        flying = new Set();
        if (result === 'retry') failures++;
        else {
          failures = 0;
          dropSent(queue, batch);
          dirty = true;
          persist();
        }
      })
      .catch(() => {});
  } catch {
    // Never in the game's way.
  }
}

function schedule(): void {
  if (timer !== null) clearTimeout(timer);
  timer = setTimeout(() => {
    timer = null;
    if (!document.hidden) {
      flush(false);
      retryFeedback();
    }
    schedule();
  }, waitSeconds(failures) * 1000);
}

function onHidden(): void {
  if (visibleSince === null) return;
  const now = Date.now();
  // Sent every time the game goes to the background (a phone may never tell a page it is closing);
  // the report uses the last one of each session.
  // Dec 15: also where the player was, so a climb that was simply closed shows the room it stopped in.
  let where: TrackData = {};
  try {
    where = whereNow();
  } catch {
    // The note goes without it.
  }
  track('session_end', { secs: playedSeconds(now), scene: lastScene, ...where });
  activeMs += now - visibleSince;
  visibleSince = null;
  hiddenAt = now;
  flush(true);
}

function onVisible(): void {
  if (visibleSince !== null) return;
  const now = Date.now();
  if (hiddenAt > 0 && now - hiddenAt > NEW_SESSION_AFTER_MS) {
    const scene = lastScene;
    beginSession();
    lastScene = '';
    if (scene) trackScene(scene);
  } else visibleSince = now;
}

function onError(message: unknown, source?: unknown, line?: unknown): void {
  try {
    const msg = errorText(message, source, line);
    if (errorsSeen.has(msg) || errorsSeen.size >= ERRORS_PER_SESSION) return;
    errorsSeen.add(msg);
    track('error', { msg, scene: lastScene });
  } catch {
    // Never in the game's way.
  }
}

/** Starts tracking. Called once from main.ts, before the game is made. */
export function startTracking(options: TrackOptions): void {
  try {
    if (opts) return;
    opts = options;
    queue = readQueue(read(QUEUE_KEY));
    tester();
    beginSession();
    watchInput();
    window.addEventListener('error', (e) => onError(e.message, e.filename, e.lineno));
    window.addEventListener('unhandledrejection', (e) => {
      const r: unknown = e.reason;
      onError(r instanceof Error ? r.message : typeof r === 'string' ? r : 'Unhandled promise rejection');
    });
    document.addEventListener('visibilitychange', () => (document.hidden ? onHidden() : onVisible()));
    window.addEventListener('pagehide', onHidden);
    window.addEventListener('pageshow', onVisible);
    window.addEventListener('online', () => {
      failures = 0;
      schedule();
    });
    // The first send comes soon, so a short visit is still counted.
    setTimeout(() => flush(false), 3000);
    setInterval(persist, 2000);
    schedule();
  } catch {
    opts = null;
  }
}

// ---------------------------------------------------------------------------- feedback

function savedFeedback(): SavedFeedback[] {
  return readFeedback(read(FEEDBACK_KEY));
}

async function postFeedback(f: SavedFeedback): Promise<'sent' | 'drop' | 'retry'> {
  try {
    if (navigator.onLine === false) return 'retry';
    const body = JSON.stringify({ v: 1, id: tester(), b: opts?.build ?? '', dev: device, scene: f.scene, tags: f.tags, text: f.text });
    const res = await fetch(FEEDBACK_URL, { method: 'POST', body, headers: { 'Content-Type': 'application/json' }, keepalive: true, credentials: 'omit' });
    return afterSend(res.status);
  } catch {
    return 'retry';
  }
}

/**
 * Sends one feedback note to the game's makers. 'sent': it arrived. 'saved': it could not go now
 * (offline), so it is kept on the phone and goes later by itself. Never throws.
 */
export async function sendFeedback(text: string, tags: string[]): Promise<'sent' | 'saved'> {
  const note: SavedFeedback = { scene: lastScene, tags: tags.slice(0, 8), text: text.slice(0, TRACK.feedbackChars) };
  const result = await postFeedback(note);
  if (result === 'sent') return 'sent';
  try {
    write(FEEDBACK_KEY, JSON.stringify([...savedFeedback(), note].slice(-TRACK.feedbackCap)));
  } catch {
    // Could not be kept: nothing more to do.
  }
  return 'saved';
}

let retrying = false;

/** Sends feedback saved while offline, oldest first, one note per try. */
function retryFeedback(): void {
  if (retrying || !opts?.send) return;
  const waiting = savedFeedback();
  if (waiting.length === 0) return;
  retrying = true;
  void postFeedback(waiting[0])
    .then((result) => {
      // Read again: a new note may have been saved while this one was on its way.
      if (result !== 'retry') write(FEEDBACK_KEY, JSON.stringify(savedFeedback().slice(1)));
    })
    .finally(() => (retrying = false));
}
