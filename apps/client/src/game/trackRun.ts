// Beta tracking (Dec 14): the play notes about Tower climbs (run started, room cleared, knocked out,
// run finished, level up). Called from tower.ts and runSave.ts, so the fight screen itself is untouched.
// No Power Rating and no names: only room numbers, room ids, seconds and counts.

import { TICKS_PER_SECOND, type Profile, type RunState, type RunSummary, type XpGain } from '@dojo/sim';
import { inputCounts, track, trackWhere } from './track';
import { fightEnd, fightFields, fightNow } from './trackFight';

/** Rooms of the current climb already noted. -1: not known (a climb picked up again after a reload). */
let noted = -1;

const secs = (ticks: number): number => Math.round(ticks / TICKS_PER_SECOND);

// Where the player is when the game is closed or put away: the room of a climb under way.
let liveRun: { roomId: string; tutorial: boolean } | null = null;
trackWhere((): Record<string, string | number | boolean> => {
  const f = fightNow();
  if (!f || !liveRun) return {};
  return { i: f.room, room: liveRun.roomId, roomSecs: f.secs, wave: f.wave, tutorial: liveRun.tutorial };
});

/** The fight screen opened on a room (called by the fight screen). */
export function trackRoomOpen(run: RunState): void {
  liveRun = { roomId: run.roomId, tutorial: run.tutorial };
}

/**
 * A new climb began. Dec 15: also how the player walks in (level, gear worn, the Fighting Style picks and
 * coins), so changes between climbs show without a note for every tap. Never Power Rating.
 */
export function trackRunStart(run: RunState, profile?: Profile): void {
  noted = 0;
  inputCounts(); // the counts on run_end are for this climb only
  const p = profile;
  const worn = p ? Object.values(p.equipped).filter((uid) => uid !== null) : [];
  const rare = p ? p.inventory.filter((it) => worn.includes(it.uid) && it.rarity !== 'common' && it.rarity !== 'uncommon').length : 0;
  track('run_start', {
    tier: run.tier,
    diff: run.difficulty,
    rooms: run.totalRooms,
    tutorial: run.tutorial,
    test: run.test,
    blessed: run.blessed,
    ...(p
      ? {
          level: p.level,
          runs: p.runsStarted,
          gear: worn.length,
          rare,
          bag: p.inventory.length,
          strike: p.loadout?.strike ?? 'spin-kick',
          stance: p.loadout?.stance ?? 'none',
          virtue: p.loadout?.virtue ?? 'none',
          kata: p.loadout?.kata ?? 'none',
          defense: p.loadout?.defense ?? 'auto',
          coins: p.coins,
        }
      : {}),
  });
}

/** Notes every room cleared since the last call (called at the start of each room and when the climb ends). */
export function trackRooms(run: RunState): void {
  // A climb picked up after a reload: its earlier rooms were noted before the reload.
  if (noted < 0 || noted > run.results.length) noted = run.results.length;
  for (; noted < run.results.length; noted++) {
    const r = run.results[noted];
    track('room', { i: noted, room: r.roomId, kind: r.kind, secs: secs(r.ticks), dmg: Math.round(r.damageTaken), perfects: r.perfects, grade: r.grade ?? '', tier: run.tier, diff: run.difficulty, ...fightFields(noted) });
  }
}

/** The climb ended: won (the floor was cleared), lost (knocked out) or rested. */
export function trackRunEnd(run: RunState, summary: RunSummary, result: 'cleared' | 'lost' | 'rested', xp: XpGain, level: number): void {
  trackRooms(run);
  noted = -1;
  if (result === 'lost') {
    // Dec 15: why it happened: the last enemy to land a hit, the wave, the seconds into the room and how it was fought.
    const f = fightNow();
    const here = f && f.room === run.results.length ? { secs: f.secs, wave: f.wave, by: f.by, perfects: f.perfects, ...f.stats } : {};
    track('ko', { i: run.depth, room: run.roomId, tier: run.tier, diff: run.difficulty, special: run.named !== null, elites: run.elites.length, tutorial: run.tutorial, level, ...here });
  }
  fightEnd();
  liveRun = null;
  track('run_end', { result: result === 'cleared' ? 'won' : result, secs: secs(summary.ticks), rooms: summary.roomsCleared, total: summary.totalRooms, perfects: summary.perfects, combo: summary.bestCombo, tier: run.tier, diff: run.difficulty, tutorial: run.tutorial, test: run.test, items: summary.items?.length ?? 0, xp: xp.gained ?? 0, level, ...inputCounts() });
  if (xp.levelsGained > 0) track('level_up', { level, gained: xp.levelsGained });
}
