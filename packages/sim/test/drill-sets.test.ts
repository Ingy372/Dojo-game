// Full sets (Jay, Dec 20): a belt's self-defense techniques played in a row as one practice; a miss keeps going.
import { describe, expect, it } from 'vitest';
import {
  EARN,
  askDrillHint,
  defenseSets,
  drillCoins,
  newProfile,
  newSetRun,
  parseDrillMoves,
  parseDrills,
  practiceDrills,
  recordSetRun,
  setCleanCount,
  setCleanKey,
  setDone,
  setWrong,
  tapSet,
  type DrillSetDef,
  type SetRun,
} from '../src';
import movesJson from '../../../content/dojo/drill-moves.json';
import kicksJson from '../../../content/drills/kick-combos.json';
import defenseJson from '../../../content/drills/self-defense.json';
import white from '../../../fixtures/1-white-belt-new.json';
import orange from '../../../fixtures/6-orange-typical.json';

const moves = parseDrillMoves(movesJson);
const drills = [...parseDrills(kicksJson, moves), ...parseDrills(defenseJson, moves)];
const beltIds = orange.school.belts.map((b) => b.id);
const DAY = '2026-12-20';
const setsFor = (belt: string): DrillSetDef[] => defenseSets(practiceDrills(drills, 'defense', beltIds, belt, moves), drills, moves);
const whiteSet = (): DrillSetDef => setsFor(white.rank.currentBelt)[0];

/** Plays the current technique right to its end; returns the last tap's answer. */
function playTechnique(s: SetRun): string {
  let r = 'ok';
  for (const b of [...s.run.beats]) r = tapSet(s, b.move);
  return r;
}

describe('which sets a student has', () => {
  it('a white belt has one set: #1-5 in order', () => {
    const sets = setsFor(white.rank.currentBelt);
    expect(sets.map((s) => s.belt)).toEqual(['white']);
    expect(sets[0].drills.map((d) => d.number)).toEqual([1, 2, 3, 4, 5]);
  });

  it('an orange belt has a set for each belt reached, oldest first', () => {
    const sets = setsFor(orange.rank.currentBelt);
    expect(sets.map((s) => s.belt)).toEqual(['white', 'yellow', 'orange']);
    expect(sets[2].drills.map((d) => d.number)).toEqual([11, 12, 13, 14, 15]);
  });

  it('kick combos never make a set', () => {
    expect(defenseSets(practiceDrills(drills, 'kick', beltIds, orange.rank.currentBelt, moves, true), drills, moves, true)).toEqual([]);
  });

  it('a belt with a technique that is not ready has no set (unless testing)', () => {
    const reached = practiceDrills(drills, 'defense', beltIds, white.rank.currentBelt, moves);
    // #3 loses its filmed art and uses a stand-in move: not ready.
    const standIn = moves.map((m) => ({ ...m, standIn: true }));
    const broken = drills.map((d) => (d.id === 'defense-3' ? { ...d, beats: d.beats.map((b) => ({ move: b.move })) } : d));
    const stillReached = reached.filter((d) => d.id !== 'defense-3');
    expect(defenseSets(stillReached, broken, standIn)).toEqual([]);
    expect(defenseSets(broken.filter((d) => d.kind === 'defense' && d.belt === 'white'), broken, standIn, true)).toHaveLength(1);
  });

  it('a single technique is not a set', () => {
    const one = drills.filter((d) => d.id === 'defense-1');
    expect(defenseSets(one, one, moves)).toEqual([]);
  });
});

describe('playing a set', () => {
  it('goes through the techniques in order and ends after the last', () => {
    const s = newSetRun(whiteSet());
    expect(playTechnique(s)).toBe('next');
    expect(s.index).toBe(1);
    expect(s.run.index).toBe(0);
    expect(playTechnique(s)).toBe('next');
    expect(playTechnique(s)).toBe('next');
    expect(playTechnique(s)).toBe('next');
    expect(setDone(s)).toBe(false);
    expect(playTechnique(s)).toBe('done');
    expect(setDone(s)).toBe(true);
    expect(setCleanCount(s)).toBe(5);
    expect(setWrong(s)).toBe(0);
    expect(tapSet(s, 'parry')).toBe('done');
  });

  it('a wrong tap counts and the set keeps going from the same step', () => {
    const s = newSetRun(whiteSet());
    playTechnique(s);
    const before = s.run.index;
    const wrongMove = moves.find((m) => m.id !== s.run.beats[0].move)!.id;
    expect(tapSet(s, wrongMove)).toBe('wrong');
    expect(s.index).toBe(1);
    expect(s.run.index).toBe(before);
    expect(setWrong(s)).toBe(1);
    while (!setDone(s)) playTechnique(s);
    expect(setCleanCount(s)).toBe(4);
    expect(setWrong(s)).toBe(1);
    expect(s.results[1]).toEqual({ wrong: 1, hinted: false });
  });

  it('a hint makes only that technique not clean', () => {
    const s = newSetRun(whiteSet());
    askDrillHint(s.run);
    while (!setDone(s)) playTechnique(s);
    expect(s.results[0].hinted).toBe(true);
    expect(setCleanCount(s)).toBe(4);
  });
});

describe('what a set counts and pays', () => {
  it('an all-clean set counts a clean run for each technique and one for the set', () => {
    const p = newProfile();
    const set = whiteSet();
    const s = newSetRun(set);
    while (!setDone(s)) playTechnique(s);
    const res = recordSetRun(p, set, s, DAY);
    expect(res).toMatchObject({ cleanCount: 5, total: 5, allClean: true });
    for (const n of [1, 2, 3, 4, 5]) expect(p.practiceClean[`defense:${n}`]).toBe(1);
    expect(p.practiceClean[setCleanKey(set)]).toBe(1);
    expect(setCleanKey(set)).toBe('defenseSet:white');
  });

  it('pays exactly what the five techniques pay alone', () => {
    const set = whiteSet();
    const inSet = newProfile();
    const s = newSetRun(set);
    while (!setDone(s)) playTechnique(s);
    const res = recordSetRun(inSet, set, s, DAY);
    const alone = newProfile();
    let coins = 0;
    for (const d of set.drills) coins += drillCoins(alone, d, 0, false, DAY).coins;
    expect(res.coins).toBe(coins);
    expect(res.coins).toBe(5 * EARN.drillFirstClean);
    expect(inSet.coins).toBe(alone.coins);
  });

  it('shares the daily limit with single practice: no extra coins from sets', () => {
    const p = newProfile();
    const set = whiteSet();
    const run = (): number => {
      const s = newSetRun(set);
      while (!setDone(s)) playTechnique(s);
      return recordSetRun(p, set, s, DAY).coins;
    };
    run(); // the one-time first clean amounts
    const paid = [run(), run(), run(), run()];
    expect(paid.filter((c) => c > 0).length).toBeLessThanOrEqual(EARN.drillPaidPerDay);
    expect(paid[paid.length - 1]).toBe(0);
    // A technique done alone the same day is used up too.
    expect(drillCoins(p, set.drills[0], 0, false, DAY).coins).toBe(0);
  });

  it('a set with a miss counts the clean techniques but not the set', () => {
    const p = newProfile();
    const set = whiteSet();
    const s = newSetRun(set);
    tapSet(s, moves.find((m) => m.id !== s.run.beats[0].move)!.id);
    while (!setDone(s)) playTechnique(s);
    const res = recordSetRun(p, set, s, DAY);
    expect(res).toMatchObject({ cleanCount: 4, allClean: false });
    expect(p.practiceClean['defense:1']).toBeUndefined();
    expect(p.practiceClean['defense:2']).toBe(1);
    expect(p.practiceClean[setCleanKey(set)]).toBeUndefined();
  });
});
