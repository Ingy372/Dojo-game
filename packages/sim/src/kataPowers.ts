// The Kata slot: each kata's power for the KATA button (content/abilities/kata-signatures.json),
// earned with that kata's teacher sign-off. The Kata slot (`loadout.kata`) holds the power's id.

import type { KataSignatureDef } from './abilities';
import type { TrainingState } from './training';

/** The signature move ids a student has earned, in curriculum order: each move whose kata is signed off. */
export function earnedKataSignatures(training: TrainingState, defs: readonly KataSignatureDef[]): string[] {
  const katas = training.abilities.filter((a) => a.requirement.type === 'kata' && a.unlocked).map((a) => a.requirement.id);
  return defs.filter((m) => katas.includes(m.requirement)).sort((a, b) => katas.indexOf(a.requirement) - katas.indexOf(b.requirement)).map((m) => m.id);
}

/** An old Kata slot id (a kata id, or a kata power id "<kata>-power") as that kata's move id. Anything else is unchanged. */
export function resolveKataSignatureId(defs: readonly KataSignatureDef[], id: string | null): string | null {
  if (id === null) return null;
  // Three Powers: a renamed or replaced move (four-corners → kick-rush, iron-wall → breaker-punch).
  const renamed = defs.find((m) => m.legacyIds?.includes(id));
  if (renamed) return renamed.id;
  const kata = id.endsWith('-power') ? id.slice(0, -'-power'.length) : id;
  return defs.find((m) => m.kata === kata)?.id ?? id;
}
