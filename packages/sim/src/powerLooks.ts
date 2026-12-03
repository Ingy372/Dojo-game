// Three Powers (docs/superpowers/specs/2026-12-03-three-powers-design.md, "Practice makes a power
// shine"): clean practice runs in Action Zone give a power a finer look. Looks only, never strength,
// and never lost (the count only goes up).

import type { KataSignatureDef } from './abilities';
import { POWER_LOOKS } from './config';
import type { Profile } from './profile';

export type PowerLook = 'plain' | 'polished' | 'mastered';

/** The look for this many clean practice runs. */
export function powerLook(cleanRuns: number): PowerLook {
  if (cleanRuns >= POWER_LOOKS.mastered) return 'mastered';
  if (cleanRuns >= POWER_LOOKS.polished) return 'polished';
  return 'plain';
}

/** A kata power's look, from the clean practice runs of its kata. */
export function kataPowerLook(profile: Profile, move: KataSignatureDef): PowerLook {
  return powerLook(profile.practiceClean['kata:' + move.kata] ?? 0);
}
