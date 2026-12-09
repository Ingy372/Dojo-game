// Three Powers (docs/superpowers/specs/2026-12-03-three-powers-design.md): one self-defense power
// per family of five techniques. It unlocks with the first sign-off in its family and grows one
// level per sign-off (1 to 5). Pure functions over content and training; the fight is in world.ts.

import type { DefenseNumbers, DefensePowerDef, DefensePowerKind } from './abilities';
import { signedOffTechniques } from './sealFamilies';
import type { TrainingState } from './training';

/** A power as a fight uses it. */
export interface DefenseSetup extends DefenseNumbers {
  id: string;
  kind: DefensePowerKind;
  level: number;
  cooldownTicks: number;
}

/** Signed-off techniques in the power's family: 0 (not earned) to 5. */
export function defenseLevel(training: TrainingState, def: DefensePowerDef): number {
  const signed = signedOffTechniques(training);
  return def.techniques.filter((n) => signed.has(n)).length;
}

/** Ids of powers at level 1 or more, in file order (oldest belt first). */
export function earnedDefensePowers(training: TrainingState, defs: readonly DefensePowerDef[]): string[] {
  return defs.filter((d) => defenseLevel(training, d) > 0).map((d) => d.id);
}

/** Level 1 and level 5 numbers with even steps between; hits and ticks rounded. Level is clamped to 1..5. */
export function defenseSetup(def: DefensePowerDef, level: number): DefenseSetup {
  const lv = Math.max(1, Math.min(5, Math.round(level)));
  const f = (lv - 1) / 4;
  const at = (k: keyof DefenseNumbers): number => def.level1[k] + (def.level5[k] - def.level1[k]) * f;
  return {
    id: def.id,
    kind: def.kind,
    level: lv,
    cooldownTicks: def.cooldownTicks,
    hits: Math.round(at('hits')),
    strength: at('strength'),
    holdTicks: Math.round(at('holdTicks')),
    radius: at('radius'),
    slipTiles: at('slipTiles'),
    safeTicks: Math.round(at('safeTicks')),
  };
}
