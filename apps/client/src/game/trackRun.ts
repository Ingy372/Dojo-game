// Beta tracking (Dec 14): the play notes about Tower climbs (run started, room cleared, knocked out,
// run finished, level up). Called from tower.ts and runSave.ts, so the fight screen itself is untouched.
// No Power Rating and no names: only room numbers, room ids, seconds and counts.

import { TICKS_PER_SECOND, type RunState, type RunSummary, type XpGain } from '@dojo/sim';
import { track } from './track';

/** Rooms of the current climb already noted. -1: not known (a climb picked up again after a reload). */
let noted = -1;

const secs = (ticks: number): number => Math.round(ticks / TICKS_PER_SECOND);

/** A new climb began. */
export function trackRunStart(run: RunState): void {
  noted = 0;
  track('run_start', { tier: run.tier, diff: run.difficulty, rooms: run.totalRooms, tutorial: run.tutorial, test: run.test, blessed: run.blessed });
}

/** Notes every room cleared since the last call (called at the start of each room and when the climb ends). */
export function trackRooms(run: RunState): void {
  // A climb picked up after a reload: its earlier rooms were noted before the reload.
  if (noted < 0 || noted > run.results.length) noted = run.results.length;
  for (; noted < run.results.length; noted++) {
    const r = run.results[noted];
    track('room', { i: noted, room: r.roomId, kind: r.kind, secs: secs(r.ticks), dmg: Math.round(r.damageTaken), perfects: r.perfects, grade: r.grade ?? '', tier: run.tier, diff: run.difficulty });
  }
}

/** The climb ended: won (the floor was cleared), lost (knocked out) or rested. */
export function trackRunEnd(run: RunState, summary: RunSummary, result: 'cleared' | 'lost' | 'rested', xp: XpGain, level: number): void {
  trackRooms(run);
  noted = -1;
  if (result === 'lost') track('ko', { i: run.depth, room: run.roomId, tier: run.tier, diff: run.difficulty, special: run.named !== null, elites: run.elites.length, tutorial: run.tutorial });
  track('run_end', { result: result === 'cleared' ? 'won' : result, secs: secs(summary.ticks), rooms: summary.roomsCleared, total: summary.totalRooms, perfects: summary.perfects, combo: summary.bestCombo, tier: run.tier, diff: run.difficulty, tutorial: run.tutorial, test: run.test });
  if (xp.levelsGained > 0) track('level_up', { level, gained: xp.levelsGained });
}
