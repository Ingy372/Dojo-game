// Three Powers, Task 2: which self-defense powers a student has earned, at what level, and the
// numbers a fight uses at that level.
import { describe, expect, it } from 'vitest';
import { buildTraining, defenseLevel, defenseSetup, earnedDefensePowers, loadFeed, type TrainingState } from '../src';
import { testContent } from './load-content';
import green from '../../../fixtures/4-green-belt.json';

const content = testContent();
const defs = content.abilities.defensePowers;
const [slip, grip, thr] = defs;

/** A green belt (all white to orange techniques in its training) with exactly these self-defense techniques signed off. */
const signed = (...techniques: number[]): TrainingState => {
  const feed = loadFeed(green);
  const t = buildTraining(feed, content.abilities, { ms: Date.parse(feed.asOf), weekday: 3 });
  let n = 0;
  return { ...t, abilities: t.abilities.map((a) => (a.kind === 'seal' ? { ...a, unlocked: techniques.includes(++n) } : a)) };
};

describe('defenseLevel and earnedDefensePowers', () => {
  it('no sign-offs: level 0 and no earned powers', () => {
    const t = signed();
    expect(defs.map((d) => defenseLevel(t, d))).toEqual([0, 0, 0]);
    expect(earnedDefensePowers(t, defs)).toEqual([]);
  });

  it('techniques 1, 2 and 4 make Lightning Slip level 3', () => {
    expect(defenseLevel(signed(1, 2, 4), slip)).toBe(3);
  });

  it('all of 1 to 5 make level 5', () => {
    expect(defenseLevel(signed(1, 2, 3, 4, 5), slip)).toBe(5);
  });

  it('lists earned powers oldest belt first', () => {
    expect(earnedDefensePowers(signed(11, 6, 1), defs)).toEqual(['lightning-slip', 'iron-grip', 'thunder-throw']);
    expect(earnedDefensePowers(signed(7), defs)).toEqual(['iron-grip']);
  });
});

describe('defenseSetup', () => {
  it('steps evenly from level 1 to level 5', () => {
    expect(defenseSetup(slip, 1).hits).toBe(2);
    expect(defenseSetup(slip, 3).hits).toBe(4);
    expect(defenseSetup(slip, 5).hits).toBe(6);
    const g = defenseSetup(grip, 3);
    expect(g.strength).toBeCloseTo(2.5);
    expect(g.holdTicks).toBe(18);
    expect(defenseSetup(thr, 3).radius).toBeCloseTo(1.5);
  });

  it('carries the id, kind, level and recharge', () => {
    expect(defenseSetup(grip, 2)).toMatchObject({ id: 'iron-grip', kind: 'grip', level: 2, cooldownTicks: 320 });
  });

  it('treats level 9 as 5 and level 0 as 1', () => {
    expect(defenseSetup(slip, 9)).toEqual(defenseSetup(slip, 5));
    expect(defenseSetup(slip, 0)).toEqual(defenseSetup(slip, 1));
  });

  it('rounds hits and ticks to whole numbers', () => {
    const s = defenseSetup(grip, 2);
    expect(Number.isInteger(s.holdTicks)).toBe(true);
    expect(Number.isInteger(s.hits)).toBe(true);
  });
});
