// Action Zone practice G3: which drills a student may practise, their coins, and clean-run counts.
import { describe, expect, it } from 'vitest';
import { drillCoins, loadProfile, newProfile, parseDrillMoves, parseDrills, practiceDrills, readCoinDay, recordPracticeClean, type DrillDef } from '../src';
import movesJson from '../../../content/dojo/drill-moves.json';
import kicksJson from '../../../content/drills/kick-combos.json';
import defenseJson from '../../../content/drills/self-defense.json';
import white from '../../../fixtures/1-white-belt-new.json';
import yellow from '../../../fixtures/3-yellow-belt.json';
import orange from '../../../fixtures/6-orange-typical.json';

const moves = parseDrillMoves(movesJson);
const drills = [...parseDrills(kicksJson, moves), ...parseDrills(defenseJson, moves)];
const beltIds = orange.school.belts.map((b) => b.id);
const byId = (id: string): DrillDef => drills.find((d) => d.id === id)!;
const DAY = '2026-12-03';
// The lowest coin figure for one Tower run in packages/sim/test/balance/coin-rates.test.ts (the 60-coin floor, a run
// that is lost early), and a winning run (60 + 7 fight rooms x 3 + boss 10 + win 10).
const TOWER_RUN_FLOOR = 60;
const TOWER_RUN_WIN = 101;

describe('what a student may practise', () => {
  const ids = (kind: 'kick' | 'defense', belt: string) => practiceDrills(drills, kind, beltIds, belt, moves, true).map((d) => d.id);

  it('a white belt sees kick combo 1 and self-defense #1-5', () => {
    expect(ids('kick', white.rank.currentBelt)).toEqual(['kick-1']);
    expect(ids('defense', white.rank.currentBelt)).toEqual(['defense-1', 'defense-2', 'defense-3', 'defense-4', 'defense-5']);
  });

  it('a yellow belt sees combos 1-2 and #1-10; an orange belt sees all three combos and #1-15', () => {
    expect(ids('kick', yellow.rank.currentBelt)).toEqual(['kick-1', 'kick-2']);
    expect(ids('defense', yellow.rank.currentBelt)).toHaveLength(10);
    expect(ids('kick', orange.rank.currentBelt)).toEqual(['kick-1', 'kick-2', 'kick-3']);
    expect(ids('defense', orange.rank.currentBelt)).toEqual(Array.from({ length: 15 }, (_, i) => `defense-${i + 1}`));
  });

  it('drills with stand-in moves are hidden unless the testing flag asks for them', () => {
    // Dec 14: self-defense plays Jay's filmed motion, so it shows; the kick combos still wait on their art.
    expect(practiceDrills(drills, 'kick', beltIds, 'orange', moves)).toEqual([]);
    expect(practiceDrills(drills, 'defense', beltIds, 'orange', moves)).toHaveLength(15);
    const real = moves.map((m) => ({ ...m, standIn: false }));
    expect(practiceDrills(drills, 'kick', beltIds, 'white', real)).toHaveLength(1);
  });

  it('an unknown belt sees nothing', () => {
    expect(practiceDrills(drills, 'kick', beltIds, 'purple', moves, true)).toEqual([]);
  });
});

describe('drill coins', () => {
  it('self-defense: first clean 60, then 8, with mistakes 1, with a hint 1', () => {
    const p = newProfile();
    expect(drillCoins(p, byId('defense-3'), 0, false, DAY)).toEqual({ coins: 60, firstClean: true });
    expect(drillCoins(p, byId('defense-3'), 0, false, DAY)).toEqual({ coins: 8, firstClean: false });
    expect(drillCoins(p, byId('defense-3'), 2, false, DAY).coins).toBe(1);
    const q = newProfile();
    expect(drillCoins(q, byId('defense-3'), 0, true, DAY)).toEqual({ coins: 1, firstClean: false });
    expect(p.coins).toBe(69);
  });

  it('kick combos: first clean 120, then 10, with mistakes 1', () => {
    const p = newProfile();
    expect(drillCoins(p, byId('kick-1'), 0, false, DAY).coins).toBe(120);
    expect(drillCoins(p, byId('kick-1'), 0, false, DAY).coins).toBe(10);
    expect(drillCoins(p, byId('kick-1'), 1, false, DAY).coins).toBe(1);
  });

  it('the first clean bonus is paid once per drill, keyed by the drill id', () => {
    const p = newProfile();
    drillCoins(p, byId('defense-3'), 0, false, DAY);
    expect(p.coinOnce).toContain('drill:defense-3');
    expect(drillCoins(p, byId('defense-4'), 0, false, DAY).firstClean).toBe(true);
  });

  it('repeating a short drill all day never out-earns one Tower run', () => {
    const p = newProfile();
    let total = 0;
    for (let i = 0; i < 50; i++) total += drillCoins(p, byId('defense-8'), 0, false, DAY).coins;
    expect(total).toBeLessThan(TOWER_RUN_WIN);
    // The next day, with the one-time bonus already paid: less than even a lost Tower run.
    let next = 0;
    for (let i = 0; i < 50; i++) next += drillCoins(p, byId('defense-8'), 0, false, '2026-12-04').coins;
    expect(next).toBeLessThan(TOWER_RUN_FLOOR);
    let kicks = 0;
    const k = newProfile();
    k.coinOnce.push('drill:kick-1');
    for (let i = 0; i < 50; i++) kicks += drillCoins(k, byId('kick-1'), 0, false, DAY).coins;
    expect(kicks).toBeLessThan(TOWER_RUN_FLOOR);
  });

  it('runs with mistakes never use up the clean runs a day pays for', () => {
    const p = newProfile();
    p.coinOnce.push('drill:defense-3');
    for (let i = 0; i < 5; i++) drillCoins(p, byId('defense-3'), 2, false, DAY);
    expect(drillCoins(p, byId('defense-3'), 0, false, DAY).coins).toBe(8);
  });

  it('the day counts survive a save and load, and an old day record reads with no drill counts', () => {
    const p = newProfile();
    drillCoins(p, byId('defense-3'), 0, false, DAY);
    expect(loadProfile(JSON.parse(JSON.stringify(p))).coinDay.drills['defense-3']).toBe(1);
    expect(readCoinDay({ day: DAY, runs: 2, kata: {}, scenarios: {} }).drills).toEqual({});
  });
});

describe('clean-run counts', () => {
  it('a clean run adds one; counts are kept per item', () => {
    const p = newProfile();
    expect(p.practiceClean).toEqual({});
    recordPracticeClean(p, 'defense:3');
    recordPracticeClean(p, 'defense:3');
    recordPracticeClean(p, 'kata:basic-form-1');
    expect(p.practiceClean).toEqual({ 'defense:3': 2, 'kata:basic-form-1': 1 });
  });

  it('an old save with no practice fields loads with empty counts, and counts survive a save', () => {
    const old = JSON.parse(JSON.stringify(newProfile())) as Record<string, unknown>;
    delete old.practiceClean;
    expect(loadProfile(old).practiceClean).toEqual({});
    const p = newProfile();
    recordPracticeClean(p, 'kick:1');
    expect(loadProfile(JSON.parse(JSON.stringify(p))).practiceClean).toEqual({ 'kick:1': 1 });
    expect(loadProfile({ ...old, practiceClean: { 'kick:1': -3, 'defense:2': 'x', 'defense:4': 2.7 } }).practiceClean).toEqual({ 'defense:4': 2 });
  });
});
