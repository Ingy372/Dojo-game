// Beta tracking (Dec 14): checks everything the game sends before it is stored.
// Pure (no network, no database), so the tests can check every path.

export const LIMITS = {
  /** The biggest request the server reads (64 KB). */
  bodyBytes: 64 * 1024,
  /** Events kept from one batch; the rest are dropped. */
  eventsPerBatch: 200,
  /** Fields kept on one event. */
  dataKeys: 24,
  keyChars: 24,
  /** Longest text value on an event (an error message is the longest the game sends). */
  textChars: 200,
  /** Longest feedback note. */
  feedbackChars: 1000,
  tags: 8,
  tagChars: 24,
  sceneChars: 32,
  buildChars: 40,
} as const;

export type Device = 'phone' | 'tablet' | 'computer' | 'other';

export interface CleanEvent {
  /** Session number on that device (1 = the first time the game was opened). */
  s: number;
  /** Event name. */
  e: string;
  /** Milliseconds since that session started. */
  t: number;
  /** The event's fields, as JSON text. */
  d: string;
}

export interface CleanBatch {
  tester: string;
  build: string;
  device: Device;
  events: CleanEvent[];
}

export interface CleanFeedback {
  tester: string;
  build: string;
  device: Device;
  scene: string;
  tags: string[];
  text: string;
}

const TESTER = /^[a-z0-9]{8,32}$/;
const EVENT = /^[a-z0-9_]{1,32}$/;
const KEY = /^[A-Za-z0-9_]{1,24}$/;

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

/** Text with control characters removed (new lines kept only when asked), cut to `max`. */
export function cleanText(v: unknown, max: number, keepNewLines = false): string {
  if (typeof v !== 'string') return '';
  const out = keepNewLines ? v.replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, '') : v.replace(/[\u0000-\u001f\u007f]/g, ' ');
  return out.trim().slice(0, max);
}

function wholeNumber(v: unknown, max: number): number | null {
  return typeof v === 'number' && Number.isFinite(v) && v >= 0 && v <= max ? Math.floor(v) : null;
}

function device(v: unknown): Device {
  return v === 'phone' || v === 'tablet' || v === 'computer' ? v : 'other';
}

/** An event's fields: only short text, numbers and yes/no values are kept. */
export function cleanData(v: unknown): Record<string, string | number | boolean> {
  const out: Record<string, string | number | boolean> = {};
  if (!isObject(v)) return out;
  let kept = 0;
  for (const key of Object.keys(v)) {
    if (kept >= LIMITS.dataKeys) break;
    if (!KEY.test(key)) continue;
    const value = v[key];
    if (typeof value === 'string') out[key] = cleanText(value, LIMITS.textChars);
    else if (typeof value === 'number' && Number.isFinite(value)) out[key] = value;
    else if (typeof value === 'boolean') out[key] = value;
    else continue;
    kept++;
  }
  return out;
}

/** Reads the request text as JSON. Null when it is too big or not JSON. */
export function readJson(text: string): unknown {
  if (text.length > LIMITS.bodyBytes) return null;
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

/** A batch of play notes, cleaned. Null when it isn't one (then nothing is stored). */
export function parseBatch(raw: unknown): CleanBatch | null {
  if (!isObject(raw) || typeof raw.id !== 'string' || !TESTER.test(raw.id) || !Array.isArray(raw.events)) return null;
  const events: CleanEvent[] = [];
  for (const item of raw.events) {
    if (events.length >= LIMITS.eventsPerBatch) break;
    if (!isObject(item) || typeof item.e !== 'string' || !EVENT.test(item.e)) continue;
    const s = wholeNumber(item.s, 1_000_000);
    const t = wholeNumber(item.t, 1e11);
    if (s === null || t === null) continue;
    events.push({ s, e: item.e, t, d: JSON.stringify(cleanData(item.d)) });
  }
  if (events.length === 0) return null;
  return { tester: raw.id, build: cleanText(raw.b, LIMITS.buildChars), device: device(raw.dev), events };
}

/** One feedback note, cleaned. Null when it isn't one or it says nothing. */
export function parseFeedback(raw: unknown): CleanFeedback | null {
  if (!isObject(raw) || typeof raw.id !== 'string' || !TESTER.test(raw.id)) return null;
  const text = cleanText(raw.text, LIMITS.feedbackChars, true);
  const tags = (Array.isArray(raw.tags) ? raw.tags : [])
    .map((t) => cleanText(t, LIMITS.tagChars))
    .filter((t) => t.length > 0)
    .slice(0, LIMITS.tags);
  if (text.length === 0 && tags.length === 0) return null;
  return { tester: raw.id, build: cleanText(raw.b, LIMITS.buildChars), device: device(raw.dev), scene: cleanText(raw.scene, LIMITS.sceneChars), tags, text };
}

/** True when the request came from the game's own pages (or sent no Origin at all). */
export function sameOrigin(requestUrl: string, origin: string | null): boolean {
  if (origin === null) return true;
  try {
    return new URL(origin).host === new URL(requestUrl).host;
  } catch {
    return false;
  }
}

/** Compares the typed report code with the secret one without stopping at the first wrong letter. */
export function codeMatches(given: string | null, secret: string | undefined): boolean {
  if (!secret || !given) return false;
  let diff = given.length ^ secret.length;
  for (let i = 0; i < secret.length; i++) diff |= secret.charCodeAt(i) ^ (given.charCodeAt(i % given.length) || 0);
  return diff === 0;
}
