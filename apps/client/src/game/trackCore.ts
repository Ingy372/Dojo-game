// Beta tracking (Dec 14): the plain rules behind the game's own play notes: the tester number,
// the waiting list of notes, its cap, and how notes are batched for sending.
// Pure (no browser, no Phaser), so the tests can check every path. The browser part is track.ts.

export const TRACK = {
  /** Notes kept while they can't be sent; past this the oldest are dropped. */
  queueCap: 500,
  /** Notes sent at once. */
  batchEvents: 100,
  /** Rough size limit of one send (the server reads at most 64 KB). */
  batchChars: 40_000,
  /** Longest text on a note. */
  textChars: 120,
  /** Longest error message. */
  errorChars: 200,
  /** Fields kept on one note. */
  dataKeys: 12,
  /** Seconds between sends. */
  sendEverySec: 20,
  /** The longest wait between tries when sending keeps failing. */
  maxWaitSec: 300,
  /** Feedback notes kept while offline. */
  feedbackCap: 20,
  feedbackChars: 1000,
} as const;

export type TrackData = Record<string, string | number | boolean>;

export interface TrackEvent {
  /** Session number on this device. */
  s: number;
  /** Milliseconds since the session started. */
  t: number;
  /** Event name. */
  e: string;
  d?: TrackData;
}

export interface SavedFeedback {
  scene: string;
  tags: string[];
  text: string;
}

const ALPHABET = 'abcdefghijklmnopqrstuvwxyz0123456789';

/**
 * A random tester number (16 letters and digits). `fill` fills the bytes with random values
 * (crypto.getRandomValues in the game). It is made once per device and is never the player's name.
 */
export function makeTesterId(fill: (bytes: Uint8Array<ArrayBuffer>) => void): string {
  const bytes = new Uint8Array(16);
  fill(bytes);
  let id = '';
  for (const b of bytes) id += ALPHABET[b % ALPHABET.length];
  return id;
}

export function isTesterId(v: unknown): v is string {
  return typeof v === 'string' && /^[a-z0-9]{16}$/.test(v);
}

/** The next session number, from what was saved (1 the first time, or when the saved value is broken). */
export function nextSession(saved: string | null): number {
  const n = Number(saved);
  return Number.isInteger(n) && n >= 0 && n < 1_000_000 ? n + 1 : 1;
}

/** A note's fields, made safe: short text, whole-ish numbers and yes/no only, a few fields at most. */
export function cleanData(data: unknown, textChars: number = TRACK.textChars): TrackData | undefined {
  if (typeof data !== 'object' || data === null) return undefined;
  const out: TrackData = {};
  let kept = 0;
  for (const [key, value] of Object.entries(data)) {
    if (kept >= TRACK.dataKeys) break;
    if (typeof value === 'string') out[key] = value.slice(0, textChars);
    else if (typeof value === 'number' && Number.isFinite(value)) out[key] = Math.round(value * 100) / 100;
    else if (typeof value === 'boolean') out[key] = value;
    else continue;
    kept++;
  }
  return kept > 0 ? out : undefined;
}

/** Adds a note to the waiting list. Past the cap, the oldest notes are dropped. */
export function pushEvent(queue: TrackEvent[], ev: TrackEvent, cap: number = TRACK.queueCap): void {
  queue.push(ev);
  if (queue.length > cap) queue.splice(0, queue.length - cap);
}

/** The oldest notes that fit in one send (the list itself is not changed). `skip`: notes already on their way. */
export function takeBatch(queue: readonly TrackEvent[], skip: ReadonlySet<TrackEvent> = new Set(), maxEvents: number = TRACK.batchEvents, maxChars: number = TRACK.batchChars): TrackEvent[] {
  const batch: TrackEvent[] = [];
  let chars = 0;
  for (const ev of queue) {
    if (skip.has(ev)) continue;
    const size = JSON.stringify(ev).length + 1;
    if (batch.length >= maxEvents || (batch.length > 0 && chars + size > maxChars)) break;
    batch.push(ev);
    chars += size;
  }
  return batch;
}

/** Takes the notes that were sent off the waiting list. */
export function dropSent(queue: TrackEvent[], sent: readonly TrackEvent[]): void {
  const gone = new Set(sent);
  for (let i = queue.length - 1; i >= 0; i--) if (gone.has(queue[i])) queue.splice(i, 1);
}

/** What is posted to the server for one batch. */
export function batchBody(id: string, build: string, device: string, events: readonly TrackEvent[]): string {
  return JSON.stringify({ v: 1, id, b: build, dev: device, events });
}

/** Reads the saved waiting list. Anything broken is left out (a broken save is an empty list). */
export function readQueue(raw: string | null, cap: number = TRACK.queueCap): TrackEvent[] {
  try {
    const list: unknown = JSON.parse(raw ?? '[]');
    if (!Array.isArray(list)) return [];
    const out: TrackEvent[] = [];
    for (const item of list) {
      if (typeof item !== 'object' || item === null) continue;
      const { s, t, e, d } = item as Record<string, unknown>;
      if (typeof s !== 'number' || typeof t !== 'number' || typeof e !== 'string') continue;
      const data = cleanData(d, TRACK.errorChars);
      out.push(data ? { s, t, e, d: data } : { s, t, e });
    }
    return out.slice(-cap);
  } catch {
    return [];
  }
}

/** Reads the feedback notes saved while offline. */
export function readFeedback(raw: string | null): SavedFeedback[] {
  try {
    const list: unknown = JSON.parse(raw ?? '[]');
    if (!Array.isArray(list)) return [];
    return list
      .filter((f): f is SavedFeedback => typeof f === 'object' && f !== null && typeof f.text === 'string' && typeof f.scene === 'string' && Array.isArray(f.tags))
      .map((f) => ({ scene: f.scene, tags: f.tags.filter((t): t is string => typeof t === 'string'), text: f.text.slice(0, TRACK.feedbackChars) }))
      .slice(-TRACK.feedbackCap);
  } catch {
    return [];
  }
}

/**
 * An error as one short line: the message and where it happened ("file.js:12"). The web address
 * and folders are cut off the file name, and the whole line is at most 200 characters.
 */
export function errorText(message: unknown, source?: unknown, line?: unknown): string {
  const msg = typeof message === 'string' && message ? message : 'Unknown error';
  const file = typeof source === 'string' && source ? source.split(/[?#]/)[0].split('/').pop() : '';
  const where = file ? ` (${file}${typeof line === 'number' && line > 0 ? `:${line}` : ''})` : '';
  return (msg.slice(0, TRACK.errorChars - where.length) + where).slice(0, TRACK.errorChars);
}

/** A rough kind of device, from the screen and whether it has a touch screen. Nothing more exact is sent. */
export function deviceKind(width: number, height: number, touch: boolean): 'phone' | 'tablet' | 'computer' {
  if (!touch) return 'computer';
  return Math.min(width, height) < 500 ? 'phone' : 'tablet';
}

/** A rough kind of phone or computer system, from the browser's own description of itself. */
export function osKind(userAgent: string, touchPoints: number): 'ios' | 'android' | 'windows' | 'mac' | 'other' {
  if (/android/i.test(userAgent)) return 'android';
  if (/iphone|ipad|ipod/i.test(userAgent)) return 'ios';
  // An iPad says it is a Mac; a Mac has no touch screen.
  if (/macintosh/i.test(userAgent)) return touchPoints > 1 ? 'ios' : 'mac';
  if (/windows/i.test(userAgent)) return 'windows';
  return 'other';
}

/** How long to wait before the next send: the usual gap, doubling after each failure up to the cap. */
export function waitSeconds(failures: number): number {
  return Math.min(TRACK.maxWaitSec, TRACK.sendEverySec * 2 ** Math.max(0, Math.min(failures, 10)));
}

/** What to do with a batch after the server answered. A refused batch is dropped so it can't block the rest. */
export function afterSend(status: number): 'sent' | 'drop' | 'retry' {
  if (status >= 200 && status < 300) return 'sent';
  return status === 400 || status === 413 ? 'drop' : 'retry';
}
