import { describe, expect, it } from 'vitest';
import { TRACK, afterSend, batchBody, cleanData, deviceKind, dropSent, errorText, isTesterId, makeTesterId, nextSession, osKind, pushEvent, readFeedback, readQueue, takeBatch, waitSeconds, type TrackEvent } from '../src/game/trackCore';

const ev = (t: number, e = 'scene'): TrackEvent => ({ s: 1, t, e });

describe('beta tracking: the tester number', () => {
  it('is 16 letters and digits made from the random bytes it is given', () => {
    const id = makeTesterId((b) => b.forEach((_, i) => (b[i] = i * 7)));
    expect(id).toHaveLength(16);
    expect(isTesterId(id)).toBe(true);
    // The same bytes give the same number; other bytes give another.
    expect(makeTesterId((b) => b.forEach((_, i) => (b[i] = i * 7)))).toBe(id);
    expect(makeTesterId((b) => b.fill(200))).not.toBe(id);
  });

  it('knows a real tester number from anything else', () => {
    expect(isTesterId('abcdefgh12345678')).toBe(true);
    expect(isTesterId('Jordan S')).toBe(false);
    expect(isTesterId('')).toBe(false);
    expect(isTesterId(null)).toBe(false);
  });

  it('counts sessions up from what was saved', () => {
    expect(nextSession(null)).toBe(1);
    expect(nextSession('4')).toBe(5);
    expect(nextSession('broken')).toBe(1);
    expect(nextSession('-3')).toBe(1);
  });
});

describe('beta tracking: the waiting list', () => {
  it('drops the oldest notes past the cap', () => {
    const q: TrackEvent[] = [];
    for (let i = 0; i < TRACK.queueCap + 25; i++) pushEvent(q, ev(i));
    expect(q).toHaveLength(TRACK.queueCap);
    expect(q[0].t).toBe(25);
    expect(q[q.length - 1].t).toBe(TRACK.queueCap + 24);
  });

  it('sends the oldest notes first, at most a batch at a time, and never past the size limit', () => {
    const q = Array.from({ length: 250 }, (_, i) => ev(i));
    const batch = takeBatch(q);
    expect(batch).toHaveLength(TRACK.batchEvents);
    expect(batch[0].t).toBe(0);
    expect(q).toHaveLength(250);
    const big = Array.from({ length: 50 }, (_, i) => ({ s: 1, t: i, e: 'error', d: { msg: 'x'.repeat(200) } }));
    const small = takeBatch(big, new Set(), 100, 1000);
    expect(small.length).toBeGreaterThan(0);
    expect(small.length).toBeLessThan(6);
    // One note bigger than the limit still goes (alone), so it can't block the list for ever.
    expect(takeBatch(big, new Set(), 100, 10)).toHaveLength(1);
  });

  it('leaves out notes already on their way, and takes sent notes off the list', () => {
    const q = Array.from({ length: 5 }, (_, i) => ev(i));
    const flying = new Set(q.slice(0, 2));
    expect(takeBatch(q, flying).map((e) => e.t)).toEqual([2, 3, 4]);
    dropSent(q, [q[0], q[1]]);
    expect(q.map((e) => e.t)).toEqual([2, 3, 4]);
    dropSent(q, [ev(99)]);
    expect(q).toHaveLength(3);
  });

  it('reads a saved list back and leaves out anything broken', () => {
    const saved = JSON.stringify([ev(1), { s: 1, t: 2, e: 'room', d: { i: 0, secs: 31.456, deep: { x: 1 } } }, 'junk', { e: 'no-numbers' }, null]);
    expect(readQueue(saved)).toEqual([{ s: 1, t: 1, e: 'scene' }, { s: 1, t: 2, e: 'room', d: { i: 0, secs: 31.46 } }]);
    expect(readQueue('{not json')).toEqual([]);
    expect(readQueue(null)).toEqual([]);
    expect(readQueue('{"a":1}')).toEqual([]);
    expect(readQueue(JSON.stringify(Array.from({ length: 700 }, (_, i) => ev(i))))).toHaveLength(TRACK.queueCap);
  });

  it('the posted batch carries the tester number, the game version and the device kind', () => {
    expect(JSON.parse(batchBody('abcdefgh12345678', 'build-1', 'phone', [ev(5)]))).toEqual({ v: 1, id: 'abcdefgh12345678', b: 'build-1', dev: 'phone', events: [{ s: 1, t: 5, e: 'scene' }] });
  });
});

describe('beta tracking: what goes on a note', () => {
  it('keeps short text, numbers and yes/no only', () => {
    expect(cleanData({ name: 'Home', n: 2, ok: false, list: [1], deep: {}, nothing: undefined, bad: NaN })).toEqual({ name: 'Home', n: 2, ok: false });
    expect(cleanData({ text: 'a'.repeat(500) })!.text).toHaveLength(TRACK.textChars);
    expect(cleanData({})).toBeUndefined();
    expect(cleanData(undefined)).toBeUndefined();
    expect(Object.keys(cleanData(Object.fromEntries(Array.from({ length: 30 }, (_, i) => [`k${i}`, i])))!)).toHaveLength(TRACK.dataKeys);
  });

  it('an error is one short line with the file and line, never a web address', () => {
    expect(errorText('x is not a function', 'https://game.example/assets/index-abc.js?v=2', 41)).toBe('x is not a function (index-abc.js:41)');
    expect(errorText('boom')).toBe('boom');
    expect(errorText(undefined)).toBe('Unknown error');
    const long = errorText('y'.repeat(900), 'https://game.example/assets/index-abc.js', 7);
    expect(long).toHaveLength(TRACK.errorChars);
    expect(long.endsWith('(index-abc.js:7)')).toBe(true);
  });

  it('names the device only roughly', () => {
    expect(deviceKind(844, 390, true)).toBe('phone');
    expect(deviceKind(1024, 768, true)).toBe('tablet');
    expect(deviceKind(1920, 1080, false)).toBe('computer');
    expect(osKind('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)', 5)).toBe('ios');
    expect(osKind('Mozilla/5.0 (Linux; Android 14; Pixel 8)', 5)).toBe('android');
    expect(osKind('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 5)).toBe('ios');
    expect(osKind('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 0)).toBe('mac');
    expect(osKind('Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 0)).toBe('windows');
    expect(osKind('', 0)).toBe('other');
  });
});

describe('beta tracking: sending', () => {
  it('waits longer after each failure, up to five minutes', () => {
    expect(waitSeconds(0)).toBe(20);
    expect(waitSeconds(1)).toBe(40);
    expect(waitSeconds(2)).toBe(80);
    expect(waitSeconds(50)).toBe(TRACK.maxWaitSec);
  });

  it('keeps notes when the server is missing or down, and drops a batch the server refuses', () => {
    expect(afterSend(200)).toBe('sent');
    expect(afterSend(404)).toBe('retry');
    expect(afterSend(503)).toBe('retry');
    expect(afterSend(500)).toBe('retry');
    expect(afterSend(400)).toBe('drop');
    expect(afterSend(413)).toBe('drop');
  });

  it('reads feedback saved while offline', () => {
    const saved = JSON.stringify([{ scene: 'Home', tags: ['Bug', 3], text: 'hello' }, { text: 5 }, 'junk']);
    expect(readFeedback(saved)).toEqual([{ scene: 'Home', tags: ['Bug'], text: 'hello' }]);
    expect(readFeedback('nope')).toEqual([]);
    expect(readFeedback(JSON.stringify(Array.from({ length: 40 }, () => ({ scene: '', tags: [], text: 'x' }))))).toHaveLength(TRACK.feedbackCap);
  });
});
