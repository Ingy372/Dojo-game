import { describe, expect, it } from 'vitest';
import { EXTRA_SQL } from '../src/store';

// Dec 15: the report's extra tables. Each question is run against a real (in-memory) database holding
// a few sample notes, so a mistyped question fails here and not on Jay's report page.
interface Db {
  exec(sql: string): void;
  prepare(sql: string): { run(...values: unknown[]): unknown; all(): unknown[] };
}
// Node's own built-in database (no extra package). Loaded by name so the type check needs no Node types.
const sqliteName = 'node:sqlite';
const { DatabaseSync } = (await import(/* @vite-ignore */ sqliteName)) as { DatabaseSync: new (file: string) => Db };

function sampleDb(): Db {
  const db = new DatabaseSync(':memory:');
  db.exec('CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, tester TEXT, session INTEGER, event TEXT, data TEXT, client_ms INTEGER, build TEXT, device TEXT, at INTEGER)');
  const add = db.prepare('INSERT INTO events (tester, session, event, data, client_ms, build, device, at) VALUES (?, ?, ?, ?, 0, ?, ?, 0)');
  const note = (tester: string, device: string, event: string, data: Record<string, unknown>) => add.run(tester, 1, event, JSON.stringify(data), 'b1', device);
  note('aaaa1111aaaa1111', 'phone', 'loaded', { ms: 4200, scene: 'Title' });
  note('aaaa1111aaaa1111', 'phone', 'run_start', { tier: 1, diff: 'standard', tutorial: false, level: 2, runs: 3, gear: 2, rare: 0, bag: 4, strike: 'spin-kick', stance: 'none', kata: 'none', defense: 'auto', virtue: 'none', coins: 120 });
  note('aaaa1111aaaa1111', 'phone', 'room', { i: 0, room: 'w-lantern-room', kind: 'battle', secs: 20, dmg: 30, perfects: 4, taps: 9, blocks: 1, hits: 3, strikes: 2, dashes: 1, low: 55, fps: 58, fpsLow: 41 });
  note('aaaa1111aaaa1111', 'phone', 'insight', { pick: 'x', a: 'x', b: 'y', c: 'z', i: 0 });
  note('aaaa1111aaaa1111', 'phone', 'ko', { i: 1, room: 'w-shield-wall', diff: 'standard', by: 'brute', wave: 2, secs: 14, perfects: 1, taps: 6, hits: 5, strikes: 0, dashes: 0, level: 2 });
  note('aaaa1111aaaa1111', 'phone', 'run_end', { result: 'lost', tier: 1, diff: 'standard', tutorial: false, rooms: 1, secs: 40, touch: 80, mouse: 0, keys: 0 });
  note('aaaa1111aaaa1111', 'phone', 'ss_pick', { id: 'lesson-1', q: 'q1', pick: 1, stars: 0, first: true });
  note('aaaa1111aaaa1111', 'phone', 'view', { name: 'board-style', scene: 'Home' });
  note('aaaa1111aaaa1111', 'phone', 'cutscene', { name: 'intro', skipped: true, secs: 6 });
  note('bbbb2222bbbb2222', 'computer', 'cutscene', { name: 'intro', skipped: false, secs: 28 });
  note('aaaa1111aaaa1111', 'phone', 'setting', { name: 'difficulty', from: 'standard', to: 'guided', scene: 'Dojo' });
  note('aaaa1111aaaa1111', 'phone', 'set_done', { belt: 'white', wrong: 2, clean: 4, of: 5, watch: false });
  note('aaaa1111aaaa1111', 'phone', 'feedback_open', { from: 'knocked-out' });
  note('aaaa1111aaaa1111', 'phone', 'session_end', { secs: 90, scene: 'Game', room: 'w-shield-wall' });
  note('bbbb2222bbbb2222', 'computer', 'room', { i: 0, room: 'w-lantern-room', kind: 'battle', secs: 12, dmg: 10, perfects: 6, taps: 7, blocks: 0, hits: 1, strikes: 3, dashes: 0, low: 80, fps: 60, fpsLow: 59 });
  note('bbbb2222bbbb2222', 'computer', 'run_end', { result: 'won', tier: 1, diff: 'standard', tutorial: false, rooms: 8, secs: 130, touch: 0, mouse: 12, keys: 240 });
  return db;
}

describe('the report\'s extra tables', () => {
  const db = sampleDb();
  const rows = (title: string): unknown[][] => {
    const q = EXTRA_SQL.find((x) => x.title === title)!;
    return (db.prepare(q.sql).all() as Array<Record<string, unknown>>).map((r) => Object.values(r));
  };

  it('every question runs and has one heading per column', () => {
    for (const q of EXTRA_SQL) {
      const out = db.prepare(q.sql).all() as Array<Record<string, unknown>>;
      expect(out.length, q.title).toBeGreaterThan(0);
      expect(Object.keys(out[0]).length, q.title).toBe(q.head.length);
    }
  });

  it('counts a room once per kind of device, with knock-outs first', () => {
    const r = rows('Every room: how hard it is');
    expect(r[0].slice(0, 5)).toEqual(['w-shield-wall', null, 'phone', 0, 1]);
    expect(r.filter((x) => x[0] === 'w-lantern-room').map((x) => [x[2], x[3], x[5], x[14]])).toEqual(expect.arrayContaining([['phone', 1, 30, 58], ['computer', 1, 10, 60]]));
  });

  it('shows the Dec 20 notes: cut scenes, settings, full sets and where feedback was opened', () => {
    expect(rows('Cut scenes: watched or skipped')).toEqual([['intro', 1, 1, 2, 6]]);
    expect(rows('Settings changed')).toEqual([['difficulty', 'standard', 'guided', 1, 1]]);
    expect(rows('Full self-defense sets')).toEqual([['white', 1, 1, 2, 4, 5, 0]]);
    expect(rows('Where the feedback box was opened')).toEqual([['knocked-out', 1, 1]]);
  });

  it('says what knocked the player out', () => {
    expect(rows('Knock-outs: what did it')[0].slice(0, 5)).toEqual(['w-shield-wall', 'brute', 2, 1, 1]);
  });

  it('counts Insights offered and picked', () => {
    expect(rows('Insights: offered and picked')).toEqual(expect.arrayContaining([['x', 1, 1], ['y', 1, 0]]));
  });

  it('shows where a session stopped', () => {
    expect(rows('Where play stopped')).toEqual([['Game', 'w-shield-wall', 1, 1]]);
  });
});
