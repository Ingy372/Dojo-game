import { describe, expect, it } from 'vitest';
import { LIMITS, cleanData, cleanText, codeMatches, parseBatch, parseFeedback, readJson, sameOrigin } from '../src/validate';

const ID = 'abcdef0123456789';

describe('beta tracking: what the server accepts', () => {
  it('keeps a good batch and turns each event into a row', () => {
    const batch = parseBatch({ v: 1, id: ID, b: '2026-12-14T10:00:00.000Z', dev: 'phone', events: [{ s: 2, t: 1500, e: 'scene', d: { name: 'Home' } }] });
    expect(batch).toEqual({ tester: ID, build: '2026-12-14T10:00:00.000Z', device: 'phone', events: [{ s: 2, e: 'scene', t: 1500, d: '{"name":"Home"}' }] });
  });

  it('turns away anything that is not a batch', () => {
    expect(parseBatch(null)).toBeNull();
    expect(parseBatch('hello')).toBeNull();
    expect(parseBatch({ id: 'Bad Id!', events: [{ s: 1, t: 0, e: 'x' }] })).toBeNull();
    expect(parseBatch({ id: ID, events: 'no' })).toBeNull();
    // Nothing usable inside: nothing stored.
    expect(parseBatch({ id: ID, events: [{ s: 1, t: 0, e: 'Not A Name' }, { s: -1, t: 0, e: 'x' }, 7] })).toBeNull();
  });

  it('skips broken events, keeps the good ones, and stops at the cap', () => {
    const many = Array.from({ length: LIMITS.eventsPerBatch + 50 }, (_, i) => ({ s: 1, t: i, e: 'room' }));
    expect(parseBatch({ id: ID, events: many })!.events).toHaveLength(LIMITS.eventsPerBatch);
    const mixed = parseBatch({ id: ID, dev: 'toaster', events: [{ s: 1, t: 5.9, e: 'ko' }, { e: 'x' }, { s: 1, t: Infinity, e: 'x' }] })!;
    expect(mixed.device).toBe('other');
    expect(mixed.events).toEqual([{ s: 1, e: 'ko', t: 5, d: '{}' }]);
  });

  it('keeps only short text, numbers and yes/no on an event', () => {
    const d = cleanData({ msg: 'x'.repeat(500), n: 3, ok: true, deep: { a: 1 }, list: [1], nothing: null, 'bad key': 1, inf: Infinity });
    expect(d).toEqual({ msg: 'x'.repeat(LIMITS.textChars), n: 3, ok: true });
    const wide = cleanData(Object.fromEntries(Array.from({ length: 40 }, (_, i) => [`k${i}`, i])));
    expect(Object.keys(wide)).toHaveLength(LIMITS.dataKeys);
    expect(cleanData('nope')).toEqual({});
  });

  it('cleans feedback: 1000 characters at most, new lines kept, empty notes refused', () => {
    const note = parseFeedback({ id: ID, dev: 'tablet', scene: 'Home', tags: ['Bug', 'Fun!', 7, ''], text: `  line one\nline two\u0000  ${'y'.repeat(2000)}` })!;
    expect(note.text.startsWith('line one\nline two')).toBe(true);
    expect(note.text).toHaveLength(LIMITS.feedbackChars);
    expect(note.tags).toEqual(['Bug', 'Fun!']);
    expect(note.device).toBe('tablet');
    expect(parseFeedback({ id: ID, text: '   ', tags: [] })).toBeNull();
    expect(parseFeedback({ id: 'x', text: 'hi' })).toBeNull();
    // A tag alone is enough.
    expect(parseFeedback({ id: ID, tags: ['Too hard'] })!.text).toBe('');
  });

  it('reads only JSON that fits', () => {
    expect(readJson('{"a":1}')).toEqual({ a: 1 });
    expect(readJson('{oops')).toBeNull();
    expect(readJson(`"${'z'.repeat(LIMITS.bodyBytes)}"`)).toBeNull();
    expect(cleanText('a\tb\nc', 10)).toBe('a b c');
  });

  it('only listens to the game itself', () => {
    expect(sameOrigin('https://game.example/api/t', 'https://game.example')).toBe(true);
    expect(sameOrigin('https://game.example/api/t', null)).toBe(true);
    expect(sameOrigin('https://game.example/api/t', 'https://other.example')).toBe(false);
    expect(sameOrigin('https://game.example/api/t', 'not a url')).toBe(false);
  });

  it('the report code must match exactly, and an unset code never matches', () => {
    expect(codeMatches('maple-42', 'maple-42')).toBe(true);
    expect(codeMatches('maple-43', 'maple-42')).toBe(false);
    expect(codeMatches('maple-4', 'maple-42')).toBe(false);
    expect(codeMatches('maple-42x', 'maple-42')).toBe(false);
    expect(codeMatches(null, 'maple-42')).toBe(false);
    expect(codeMatches('', '')).toBe(false);
    expect(codeMatches('anything', undefined)).toBe(false);
  });
});
