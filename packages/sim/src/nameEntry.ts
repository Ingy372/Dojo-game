// Beta setup (Jay, Dec 14): the player types their own first name and last initial once, until
// the DojoForge feed sends them. It stays on this phone, inside the save. Names follow the
// project rule: first name plus last initial, nothing else.

import type { StudentFeed } from './feed';

export interface NameEntry {
  firstName: string;
  /** One capital letter, or '' when the player left it out. */
  lastInitial: string;
}

/** The longest first name the screens are laid out for. */
export const NAME_MAX = 12;

/**
 * Tidies what was typed into a first name: letters (any alphabet), and a single space, hyphen or
 * apostrophe between letters. Cut to NAME_MAX, first letter capital. '' when nothing usable is left.
 */
export function cleanFirstName(raw: string): string {
  const kept = Array.from(String(raw ?? '').normalize('NFC'))
    .filter((c) => /[\p{L}\p{M} '’-]/u.test(c))
    .join('')
    .replace(/’/g, "'")
    .replace(/[ '-]{2,}/g, (m) => m[0])
    .replace(/^[ '-]+/, '');
  const cut = Array.from(kept).slice(0, NAME_MAX).join('').replace(/[ '-]+$/, '');
  if (!cut) return '';
  const chars = Array.from(cut);
  return chars[0].toLocaleUpperCase() + chars.slice(1).join('');
}

/** The first letter typed, as a capital; '' when there is none. */
export function cleanInitial(raw: string): string {
  const first = Array.from(String(raw ?? '').normalize('NFC')).find((c) => /\p{L}/u.test(c));
  return first ? first.toLocaleUpperCase() : '';
}

/** A saved entry, or null when it is missing or broken. */
export function readNameEntry(v: unknown): NameEntry | null {
  if (!v || typeof v !== 'object') return null;
  const o = v as Record<string, unknown>;
  if (typeof o.firstName !== 'string') return null;
  const firstName = cleanFirstName(o.firstName);
  if (!firstName) return null;
  return { firstName, lastInitial: typeof o.lastInitial === 'string' ? cleanInitial(o.lastInitial) : '' };
}

/** The entry to save from what was typed, or null when no usable first name was typed. */
export function makeNameEntry(firstName: string, lastInitial: string): NameEntry | null {
  return readNameEntry({ firstName, lastInitial });
}

/** The feed with the typed name in place of the feed's own; unchanged when there is no entry. */
export function applyNameEntry(feed: StudentFeed, entry: NameEntry | null): StudentFeed {
  const e = entry && readNameEntry(entry);
  if (!e) return feed;
  return { ...feed, student: { ...feed.student, firstName: e.firstName, lastInitial: e.lastInitial } };
}
