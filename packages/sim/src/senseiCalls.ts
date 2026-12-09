// Sensei Calls (Jay, Dec 3): a memory game. Sensei calls a random self-defense number the student has reached
// ("Number seven!"); no name and no steps are shown. The student taps the steps from a bigger set of buttons (the
// called technique's moves plus a few from other techniques). Five calls make a round; the best round is kept.
// Deterministic: the calls come from the seeded random number generator.

import { SENSEI_CALLS } from './config';
import { drillButtons, drillDone, newDrillRun, practiceDrills, tapDrillMove, type DrillDef, type DrillMoveDef, type DrillRun } from './drills';
import { senseiCallsCoins } from './economy';
import { createRng, nextInt, shuffled } from './rng';
import { recordPracticeClean, type Profile } from './profile';

export interface CallRound {
  calls: DrillDef[];
  /** The call being answered. Equals calls.length once the round is done. */
  index: number;
  /** The current call's run. */
  run: DrillRun;
  /** Techniques finished with no wrong taps and no hint. */
  cleanCount: number;
  /** Which calls were clean (for the clean-run counts). */
  clean: boolean[];
  /** The round's seed (the extra buttons of each call come from it too). */
  seed: number;
}

/** The techniques Sensei may call: ready self-defense the student has reached (unready ones only with the testing flag). */
export function callableDrills(drills: readonly DrillDef[], beltIds: readonly string[], currentBelt: string, moves: readonly DrillMoveDef[], includeUnready = false): DrillDef[] {
  return practiceDrills(drills, 'defense', beltIds, currentBelt, moves, includeUnready);
}

/** SENSEI_CALLS.perRound random calls from `drills` (self-defense only), never the same one twice in a row. Null with fewer than 2. */
export function newCallRound(drills: readonly DrillDef[], seed: number): CallRound | null {
  const pool = drills.filter((d) => d.kind === 'defense');
  if (pool.length < 2) return null;
  const rng = createRng(seed);
  const calls: DrillDef[] = [];
  while (calls.length < SENSEI_CALLS.perRound) {
    const prev = calls[calls.length - 1];
    const choices = prev ? pool.filter((d) => d.id !== prev.id) : pool;
    calls.push(choices[nextInt(rng, choices.length)]);
  }
  return { calls, index: 0, run: newDrillRun(calls[0]), cleanCount: 0, clean: [], seed };
}

/** The called technique's buttons plus SENSEI_CALLS.extraDecoys moves from other reached techniques' steps, in file order. */
export function callButtons(round: CallRound, drills: readonly DrillDef[], moves: readonly DrillMoveDef[]): DrillMoveDef[] {
  const called = round.calls[Math.min(round.index, round.calls.length - 1)];
  const own = new Set(drillButtons(called, moves).map((m) => m.id));
  const others = moves.filter((m) => !own.has(m.id) && drills.some((d) => d.kind === 'defense' && d.beats.some((b) => b.move === m.id)));
  const extra = new Set(shuffled(createRng(round.seed * 31 + round.index + 1), others).slice(0, SENSEI_CALLS.extraDecoys).map((m) => m.id));
  return moves.filter((m) => own.has(m.id) || extra.has(m.id));
}

/** A tap. 'next' when a technique finishes and the next is called; 'done' when the fifth finishes (and after). */
export function tapCall(round: CallRound, move: string): 'ok' | 'wrong' | 'next' | 'done' {
  if (round.index >= round.calls.length) return 'done';
  const r = tapDrillMove(round.run, move);
  if (r === 'wrong') return 'wrong';
  if (!drillDone(round.run)) return 'ok';
  const clean = round.run.wrong === 0 && !round.run.hinted;
  round.clean.push(clean);
  if (clean) round.cleanCount++;
  round.index++;
  if (round.index >= round.calls.length) return 'done';
  round.run = newDrillRun(round.calls[round.index]);
  return 'next';
}

/** A finished round: coins, the best round, and a clean-run count for each clean technique. */
export function recordCallRound(profile: Profile, round: CallRound, day: string): { coins: number; best: boolean; perfect: boolean } {
  round.calls.forEach((d, i) => {
    if (round.clean[i]) recordPracticeClean(profile, `${d.kind}:${d.number}`);
  });
  const best = round.cleanCount > profile.senseiCallsBest;
  if (best) profile.senseiCallsBest = round.cleanCount;
  const coins = senseiCallsCoins(profile, round.cleanCount, day);
  return { coins, best, perfect: round.cleanCount === round.calls.length };
}
