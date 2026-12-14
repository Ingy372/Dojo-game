import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { RunState, RunSummary, XpGain } from '@dojo/sim';

const notes: Array<[string, Record<string, unknown>]> = [];
vi.mock('../src/game/track', () => ({ track: (event: string, data: Record<string, unknown>) => notes.push([event, data]) }));

const { trackRooms, trackRunEnd, trackRunStart } = await import('../src/game/trackRun');

const room = (roomId: string, ticks: number) => ({ roomId, name: 'A secret name', kind: 'battle', grade: 'A', ticks, perfects: 2, damageTaken: 12.4, inTime: null });
const run = (over: Partial<RunState>): RunState =>
  ({ tier: 1, difficulty: 'standard', totalRooms: 5, tutorial: false, test: false, blessed: false, results: [], depth: 0, roomId: 'r1', named: null, elites: [], ...over }) as unknown as RunState;
const summary = (over: Partial<RunSummary>): RunSummary => ({ ticks: 2400, roomsCleared: 2, totalRooms: 5, perfects: 4, bestCombo: 11, ...over }) as unknown as RunSummary;
const xp = (levelsGained: number): XpGain => ({ levelsGained }) as unknown as XpGain;

describe('beta tracking: Tower climbs', () => {
  beforeEach(() => (notes.length = 0));

  it('notes the start, each cleared room once, and the end', () => {
    const r = run({});
    trackRunStart(r);
    trackRooms(r);
    expect(notes.map((n) => n[0])).toEqual(['run_start']);
    r.results.push(room('w-first', 620) as never);
    trackRooms(r);
    trackRooms(r);
    r.results.push(room('w-second', 400) as never);
    trackRooms(r);
    expect(notes.map((n) => n[0])).toEqual(['run_start', 'room', 'room']);
    expect(notes[1][1]).toMatchObject({ i: 0, room: 'w-first', secs: 31, dmg: 12, perfects: 2, tier: 1, diff: 'standard' });
    expect(notes[2][1]).toMatchObject({ i: 1, room: 'w-second', secs: 20 });
  });

  it('a knock-out says which room, and the end says lost', () => {
    const r = run({ depth: 2, roomId: 'w-brute-and-swarm' });
    trackRunStart(r);
    r.results.push(room('a', 100) as never, room('b', 100) as never);
    trackRunEnd(r, summary({}), 'lost', xp(0), 3);
    expect(notes.map((n) => n[0])).toEqual(['run_start', 'room', 'room', 'ko', 'run_end']);
    expect(notes[3][1]).toMatchObject({ i: 2, room: 'w-brute-and-swarm' });
    expect(notes[4][1]).toMatchObject({ result: 'lost', secs: 120, rooms: 2, total: 5 });
  });

  it('a win is "won", the last room is still noted, and a level up is noted with the new level', () => {
    const r = run({});
    trackRunStart(r);
    r.results.push(room('boss', 900) as never);
    trackRunEnd(r, summary({ roomsCleared: 1 }), 'cleared', xp(2), 7);
    expect(notes.map((n) => n[0])).toEqual(['run_start', 'room', 'run_end', 'level_up']);
    expect(notes[2][1]).toMatchObject({ result: 'won' });
    expect(notes[3][1]).toEqual({ level: 7, gained: 2 });
  });

  it('a climb picked up after a reload does not note its old rooms again', () => {
    // No run_start in this page: the climb was saved before the reload with two rooms done.
    trackRunEnd(run({}), summary({}), 'rested', xp(0), 1);
    notes.length = 0;
    const r = run({ results: [room('a', 100), room('b', 100)] as never });
    trackRooms(r);
    expect(notes).toEqual([]);
    r.results.push(room('c', 200) as never);
    trackRooms(r);
    expect(notes.map((n) => [n[0], n[1].i])).toEqual([['room', 2]]);
  });

  it('never sends a name or a Power Rating', () => {
    const r = run({});
    trackRunStart(r);
    r.results.push(room('boss', 900) as never);
    trackRunEnd(r, summary({}), 'cleared', xp(1), 2);
    const sent = JSON.stringify(notes);
    expect(sent).not.toContain('A secret name');
    expect(sent.toLowerCase()).not.toMatch(/power|rating|"pr"|name/);
  });
});
