// Full sets (Jay, Dec 20): "the self defense techniques currently play 1 at a time. they should play with all 5 at a
// time. so the full set for white belt, the full set for yellow, etc." A set is every self-defense technique of one
// belt, played in number order as one practice. A wrong tap counts and the set keeps going (Jay, Dec 20). A single
// technique can still be practised alone (drills.ts). Which techniques make a set comes from the data (the belt each
// drill is learned at), never from a fixed "5".

import { drillCleanKey, drillDone, drillReady, newDrillRun, tapDrillMove, type DrillDef, type DrillMoveDef, type DrillRun } from './drills';
import { drillCoins } from './economy';
import { recordPracticeClean, type Profile } from './profile';

export interface DrillSetDef {
  /** The belt whose techniques these are. */
  belt: string;
  /** The belt's techniques, in number order. */
  drills: DrillDef[];
}

/**
 * The full sets among the self-defense techniques a student may practise (`reached`, from practiceDrills): one per belt,
 * in the order the belts first appear. A belt has a set only when it has at least two techniques and every one of its
 * techniques in the curriculum (`all`) is ready to play, so a set is never missing a technique (unready ones count with
 * the testing flag).
 */
export function defenseSets(reached: readonly DrillDef[], all: readonly DrillDef[], moves: readonly DrillMoveDef[], includeUnready = false): DrillSetDef[] {
  const sets: DrillSetDef[] = [];
  for (const belt of new Set(reached.filter((d) => d.kind === 'defense').map((d) => d.belt))) {
    const whole = all.filter((d) => d.kind === 'defense' && d.belt === belt);
    const mine = reached.filter((d) => d.kind === 'defense' && d.belt === belt).sort((a, b) => a.number - b.number);
    if (mine.length < 2 || mine.length !== whole.length) continue;
    if (!includeUnready && !whole.every((d) => drillReady(d, moves))) continue;
    sets.push({ belt, drills: mine });
  }
  return sets;
}

/** The clean-run count key for a belt's full set: "defenseSet:white". */
export const setCleanKey = (set: DrillSetDef): string => `defenseSet:${set.belt}`;

/** A set being played: one technique after another, each its own drill run. */
export interface SetRun {
  drills: DrillDef[];
  /** The technique being played. Equals drills.length once the set is done. */
  index: number;
  /** The current technique's run. */
  run: DrillRun;
  /** One entry per finished technique: its wrong taps, and whether Hint was used on it. */
  results: Array<{ wrong: number; hinted: boolean }>;
}

export function newSetRun(set: DrillSetDef): SetRun {
  return { drills: [...set.drills], index: 0, run: newDrillRun(set.drills[0]), results: [] };
}

export const setDone = (s: SetRun): boolean => s.index >= s.drills.length;

/** Wrong taps in the whole set so far. */
export const setWrong = (s: SetRun): number => s.results.reduce((n, r) => n + r.wrong, 0) + (setDone(s) ? 0 : s.run.wrong);

/** Finished techniques with no wrong tap and no hint. */
export const setCleanCount = (s: SetRun): number => s.results.filter((r) => r.wrong === 0 && !r.hinted).length;

/**
 * A tap. A wrong one counts and the set keeps going. 'next' when a technique finishes and the next one starts;
 * 'done' when the last one finishes (and after).
 */
export function tapSet(s: SetRun, move: string): 'ok' | 'wrong' | 'next' | 'done' {
  if (setDone(s)) return 'done';
  const r = tapDrillMove(s.run, move);
  if (r === 'wrong') return 'wrong';
  if (!drillDone(s.run)) return 'ok';
  s.results.push({ wrong: s.run.wrong, hinted: s.run.hinted });
  s.index++;
  if (setDone(s)) return 'done';
  s.run = newDrillRun(s.drills[s.index]);
  return 'next';
}

export interface SetResult {
  coins: number;
  /** Techniques done clean, of `total`. */
  cleanCount: number;
  total: number;
  /** Every technique clean: the set's own clean run. */
  allClean: boolean;
}

/**
 * A finished set. Each technique pays and counts exactly as it would alone (its own first-clean coins, daily limit and
 * clean-run count), so a set never pays extra. A set with every technique clean also counts one clean run for the set.
 */
export function recordSetRun(profile: Profile, set: DrillSetDef, s: SetRun, day: string): SetResult {
  let coins = 0;
  s.results.forEach((r, i) => {
    const d = s.drills[i];
    coins += drillCoins(profile, d, r.wrong, r.hinted, day).coins;
    if (r.wrong === 0 && !r.hinted) recordPracticeClean(profile, drillCleanKey(d));
  });
  const cleanCount = setCleanCount(s);
  const total = s.drills.length;
  const allClean = setDone(s) && cleanCount === total;
  if (allClean) recordPracticeClean(profile, setCleanKey(set));
  return { coins, cleanCount, total, allClean };
}
