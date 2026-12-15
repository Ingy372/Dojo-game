import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { RunState, RunSummary, XpGain } from '@dojo/sim';

const notes: Array<[string, Record<string, unknown>]> = [];
vi.mock('../src/game/track', () => ({
  track: (event: string, data: Record<string, unknown>) => notes.push([event, data]),
  trackWhere: () => undefined,
  inputCounts: () => ({ touch: 3, mouse: 0, keys: 0 }),
}));

const { trackRooms, trackRunEnd, trackRunStart } = await import('../src/game/trackRun');
const { fightNote, fightRoomStart } = await import('../src/game/trackFight');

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

  // Dec 15: how the room was fought goes on the room and knock-out notes.
  it('a knock-out says what did it and how the room was fought', () => {
    const world = { tick: 0, players: { p1: { health: 100, maxHealth: 100 } }, enemies: [{ id: 'e1', def: { id: 'brute' } }] };
    const r = run({ depth: 0, roomId: 'w-lantern-room' });
    trackRunStart(r, { level: 4, runsStarted: 2, equipped: { hands: 'g1', gi: null, charm: null }, inventory: [{ uid: 'g1', rarity: 'rare' }], loadout: null, coins: 55 } as never);
    expect(notes[0][1]).toMatchObject({ level: 4, runs: 2, gear: 1, rare: 1, bag: 1, strike: 'spin-kick', coins: 55 });
    expect(JSON.stringify(notes[0][1])).not.toMatch(/power|pr\b/i);
    fightRoomStart(0, 0);
    const ev = (kind: string, more: Record<string, unknown> = {}) => fightNote({ kind, playerId: 'p1', ...more }, world, 'p1');
    ev('counterPressed');
    ev('counterPressed');
    ev('perfectCounter', { enemyId: 'e1' });
    ev('dash');
    ev('playerAttack', { move: 'strike' });
    ev('playerAttack', { move: 'basic' });
    fightNote({ kind: 'wave', wave: 2, of: 3 }, world, 'p1');
    world.tick = 280;
    world.players.p1.health = 35;
    ev('hit', { enemyId: 'e1' });
    ev('playerDown');
    trackRunEnd(r, summary({}), 'lost', xp(0), 4);
    const ko = notes.find((n) => n[0] === 'ko')![1];
    expect(ko).toMatchObject({ room: 'w-lantern-room', by: 'brute', wave: 2, secs: 14, perfects: 1, taps: 2, hits: 1, strikes: 1, dashes: 1, low: 0, level: 4 });
    expect(notes.find((n) => n[0] === 'run_end')![1]).toMatchObject({ touch: 3, level: 4 });
  });

  it('a cleared room carries its fight counts', () => {
    const world = { tick: 0, players: { p1: { health: 60, maxHealth: 100 } }, enemies: [{ id: 'e1', def: { id: 'swarmer' } }] };
    const r = run({});
    trackRunStart(r);
    fightRoomStart(0, 0);
    fightNote({ kind: 'block', playerId: 'p1', enemyId: 'e1' }, world, 'p1');
    r.results.push(room('w-first', 200) as never);
    trackRooms(r);
    expect(notes[1][1]).toMatchObject({ room: 'w-first', taps: 0, blocks: 1, hits: 0, low: 60 });
  });
});
