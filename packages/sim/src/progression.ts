// Levels and experience (core-design sections 10 and 13), and the character that real
// training plus play produces: stats, Stances, Strike upgrades, Technique Seals and a Virtue.

import type { AbilityContent, KataSignatureDef } from './abilities';
import { BLESSING, COMBAT, PROGRESSION, TICKS_PER_SECOND, VIRTUE_RANK_BONUS } from './config';
import type { Effect } from './effects';
import type { FeedBelt } from './feed';
import { playerStats, type Loadout, type Profile } from './profile';
import { earnedPicks, normalizeSlots, sealSlots, type LoadoutEarned } from './loadout';
import { defenseLevel, defenseSetup, earnedDefensePowers } from './defensePowers';
import { earnedKataSignatures, resolveKataSignatureId } from './kataPowers';
import { equippedStrikeSetup, resolveStrikeId } from './strikes';
import type { RunSummary } from './run';
import { trainingStats, unlockedStances, virtueTitle, type TrainingState, type VirtueInfo } from './training';
import type { KataSignatureSetup, PlayerSetup, VirtueSetup } from './world';

/** Total experience for one belt tier's levels, from the school's typical time in rank. */
export function tierXp(belt: FeedBelt): number {
  const p = PROGRESSION;
  const weeks = belt.typicalMonthsInRank * p.weeksPerMonth * p.capAtShareOfRank;
  return Math.max(100, Math.round(weeks * p.typicalRunsPerWeek * p.typicalRunXp));
}

/**
 * Experience to go from `level` to the next level. Each tier's experience is shared
 * across its levels, later levels needing a little more. Belts beyond the school's
 * list use the last belt's numbers.
 */
export function xpToNext(level: number, belts: readonly FeedBelt[]): number {
  const per = PROGRESSION.levelsPerTier;
  const tier = Math.floor(level / per) + 1;
  const belt = belts[Math.min(tier, belts.length) - 1];
  // White belt climbs from 1 to 10 (9 steps); every later tier has 10 steps.
  const steps = tier === 1 ? per - 1 : per;
  const step = tier === 1 ? level : level - (tier - 1) * per + 1;
  // R-BAL-5 (D3): weights step + k, so the tier's experience is shared more evenly.
  const k = PROGRESSION.xpStepSoften;
  const total = (steps * (steps + 1)) / 2 + k * steps;
  return Math.max(10, Math.round((tierXp(belt) * (step + k)) / total));
}

/** The level the character plays at: never above the real rank's cap. */
export function effectiveLevel(profile: Profile, training: TrainingState): number {
  return Math.min(profile.level, training.levelCap);
}

export interface XpGain {
  base: number;
  /** Multiplier applied: 1, or more with the Blessing and catch-up. */
  multiplier: number;
  gained: number;
  blessed: boolean;
  catchUp: boolean;
  levelsGained: number;
  /** True if the level cap stopped the climb. */
  atCap: boolean;
}

/** Experience earned by a run: each room cleared, plus a bonus for the whole floor, or a little for a lost run (R3-1). */
export function runXp(summary: RunSummary): number {
  let xp = 0;
  for (const r of summary.results) xp += PROGRESSION.xpPerRoom[r.kind] ?? 0;
  if (summary.result === 'cleared') xp += PROGRESSION.xpFloorClear;
  if (summary.result === 'lost' && !summary.test) xp += PROGRESSION.xpLoss;
  return xp;
}

/**
 * Adds a run's experience to the profile. A blessed run adds 50%; players below
 * their rank's expected level earn double. Levels stop at the rank's cap (extra
 * experience at the cap will turn into materials and Mastery after launch).
 */
export function gainXp(profile: Profile, training: TrainingState, base: number, blessed = false): XpGain {
  const catchUp = profile.level < training.expectedLevel;
  const multiplier = (catchUp ? PROGRESSION.catchUpMultiplier : 1) * (blessed ? 1 + BLESSING.xpBonus : 1);
  const gained = Math.round(base * multiplier);
  let levelsGained = 0;
  if (profile.level < training.levelCap) {
    profile.xp += gained;
    while (profile.level < training.levelCap) {
      const need = xpToNext(profile.level, training.belts);
      if (profile.xp < need) break;
      profile.xp -= need;
      profile.level++;
      levelsGained++;
    }
  }
  // Above the cap (a grown-up lowered the belt, OV-B7) the stored level and XP stay for when it rises again.
  if (profile.level === training.levelCap) profile.xp = 0;
  return { base, multiplier, gained, blessed, catchUp, levelsGained, atCap: profile.level >= training.levelCap };
}

/** The Virtue taken into fights, with its rank applied (each rank above I is 25% stronger). */
export function virtueSetup(training: TrainingState): VirtueSetup | null {
  return training.virtue ? virtueSetupFor(training.virtue) : null;
}

/** Any earned Virtue at its rank. */
export function virtueSetupFor(v: VirtueInfo): VirtueSetup {
  const scale = 1 + VIRTUE_RANK_BONUS * (v.rank - 1);
  return {
    id: v.def.id,
    name: virtueTitle(v),
    kind: v.def.kind,
    rank: v.rank,
    amount: v.def.kind === 'shield' ? Math.round(v.def.amount * scale) : v.def.amount * scale,
    ticks: Math.round(v.def.seconds * scale * TICKS_PER_SECOND),
  };
}

/** What a Virtue does, in words, with its rank applied. */
export function describeVirtue(v: VirtueSetup, text: string): string {
  return text
    .replace('{n}', `${Math.round(v.amount)}`)
    .replace('{pct}', `${Math.round(v.amount * 100)}%`)
    .replace('{s}', `${Math.round((v.ticks / TICKS_PER_SECOND) * 10) / 10}`);
}

export interface CharacterSetup extends PlayerSetup {
  level: number;
  /** Charm effects plus the equipped Seal families and kata power (Insights are added per run). */
  effects: Effect[];
}

/** A kata move as a fight uses it: its numbers without the words. Three Powers' optional fields come along only when set. */
function kataMoveSetup(move: KataSignatureDef): KataSignatureSetup {
  const { id, cooldownTicks, radius, strength, knockTiles, staggerTicks, shape, rushTiles, rushWidth, hits, safeTicks } = move;
  const out: KataSignatureSetup = { id, cooldownTicks, radius, strength, knockTiles, staggerTicks };
  if (shape !== undefined) out.shape = shape;
  if (rushTiles !== undefined) out.rushTiles = rushTiles;
  if (rushWidth !== undefined) out.rushWidth = rushWidth;
  if (hits !== undefined) out.hits = hits;
  if (safeTicks !== undefined) out.safeTicks = safeTicks;
  return out;
}

/** The character for a fight: level and gear stats, earned abilities, and the Virtue. */
export function characterSetup(profile: Profile, training: TrainingState, abilities: AbilityContent): CharacterSetup {
  const gear = playerStats(profile);
  const level = effectiveLevel(profile, training);
  // Seals no longer apply (hidden from players); the three power buttons replace them.
  const loadout = normalizeLoadout(profile.loadout, training, abilities, profile.grandfatheredStances);
  // The Kata slot holds a kata power for the KATA button (no passive effects any more).
  // Nothing chosen: with Sensei's Pick on, the newest earned move.
  const earnedMoves = earnedKataSignatures(training, abilities.kataSignatures);
  const moveId = loadout?.kata ?? (profile.senseiPick ? earnedMoves[earnedMoves.length - 1] ?? null : null);
  const move = abilities.kataSignatures.find((m) => m.id === moveId);
  const earnedDefense = earnedDefensePowers(training, abilities.defensePowers);
  const defenseId = loadout?.defense ?? (profile.senseiPick ? earnedDefense[earnedDefense.length - 1] ?? null : null);
  const defenseDef = abilities.defensePowers.find((d) => d.id === defenseId);
  // R-BAL-12: real training adds whole-number stats on top of gear and level.
  const trained = trainingStats(training);
  return {
    level,
    maxHealth: gear.maxHealth + (level - 1) * PROGRESSION.healthPerLevel + trained.maxHealth,
    power: Math.round((gear.power + (level - 1) * PROGRESSION.powerPerLevel + trained.power) * 10) / 10,
    guard: gear.guard + trained.guard,
    // B-TUNE-GUIDED: a testing fixture's pinned stats replace the worked-out ones.
    ...training.pinnedStats,
    effects: [...gear.effects],
    kataMove: move ? kataMoveSetup(move) : null,
    // Three Powers: the chosen self-defense power, or with Sensei's Pick on the newest earned one, at its level.
    defense: defenseDef ? defenseSetup(defenseDef, defenseLevel(training, defenseDef)) : null,
    // PB-03: the Strike is the one in the Strike slot (Spin Kick when empty). The old always-on Strike upgrades are retired.
    strike: equippedStrikeSetup(abilities.strikeDefs, loadout?.strike ?? null),
    ...loadoutAbilities(profile.loadout, training, abilities, profile.grandfatheredStances),
  };
}

/**
 * Dec 20 (Jay): the tutorial plays the same for every belt. The hero has a brand-new white belt's numbers and
 * only what the tutorial teaches: the Beginner's Stance and Spin Kick. No kata power, self-defense power, Virtue,
 * gear or Charm effects (a student starting at black belt has not been shown those yet). The level is kept for
 * the screen; it adds nothing here. The real setup is back in the first real climb.
 */
export function tutorialSetup(real: CharacterSetup, abilities: AbilityContent): CharacterSetup {
  return {
    level: real.level,
    maxHealth: COMBAT.player.maxHealth,
    power: COMBAT.player.power,
    guard: COMBAT.player.guard,
    effects: [],
    stances: [],
    virtue: null,
    kataMove: null,
    defense: null,
    strike: equippedStrikeSetup(abilities.strikeDefs, null),
  };
}

/**
 * R-STANCE-d1: a loadout with any Stance the student hasn't unlocked dropped (R-STANCE-g: back to
 * the Beginner's Stance, null). The Virtue pick is left as is. Returns null when nothing is left.
 */
export function normalizeLoadout(loadout: Loadout | null, training: TrainingState, abilities: AbilityContent, grandfathered: readonly string[] = [], earned: LoadoutEarned = earnedPicks(training, abilities)): Loadout | null {
  if (!loadout) return null;
  const ok = loadout.stance !== null && unlockedStances(training, abilities, grandfathered).some((s) => s.id === loadout.stance);
  // A stance that isn't unlocked goes to the Beginner's Stance (null); the loadout and its virtue are kept.
  // R-PROGRESSION-BETA: a Strike, kata power or Seal that isn't earned goes to its slot's default; extra Seals are dropped from the end.
  // PB-03: an old Strike id means the Strike with the same kick combo number (`resolveStrikeId`).
  // PB-04: a kata id (saved before kata powers existed) means that kata's power.
  const resolved = { ...loadout, strike: resolveStrikeId(abilities.strikeDefs, loadout.strike), kata: resolveKataSignatureId(abilities.kataSignatures, loadout.kata) };
  return { stance: ok ? loadout.stance : null, virtue: loadout.virtue, ...normalizeSlots(resolved, earned, sealSlots(training.tier)) };
}

/**
 * P-MENU2-d: the Stances and Virtue for a fight, with the student's loadout applied. No loadout
 * (or a pick not earned) gives exactly today's setup. A chosen Stance starts the fight; the
 * others follow in their usual order, so switching Stances still works.
 */
export function loadoutAbilities(saved: Loadout | null, training: TrainingState, abilities: AbilityContent, grandfathered: readonly string[] = []): Pick<PlayerSetup, 'stances' | 'virtue'> {
  const loadout = normalizeLoadout(saved, training, abilities, grandfathered);
  let stances = unlockedStances(training, abilities, grandfathered);
  const at = loadout?.stance ? stances.findIndex((f) => f.id === loadout.stance) : -1;
  if (at > 0) stances = [...stances.slice(at), ...stances.slice(0, at)];
  const picked = loadout?.virtue ? training.virtues.find((v) => v.def.id === loadout.virtue) : undefined;
  return { stances, virtue: picked ? virtueSetupFor(picked) : virtueSetup(training) };
}
