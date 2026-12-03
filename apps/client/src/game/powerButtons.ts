// Three Powers: what the fight's power buttons show, from the player in the fight and the save.
import { kataPowerLook, powerLook, type PlayerState, type Profile } from '@dojo/sim';
import type { ButtonSetup } from '../input/ActionButtons';
import { CONTENT } from './content';

/** The names, the self-defense level and the practice looks for the power buttons. */
export function buttonSetup(p: PlayerState, profile: Profile): ButtonSetup {
  const { kataSignatures, defensePowers, strikeDefs } = CONTENT.abilities;
  const kataDef = p.kataMove ? kataSignatures.find((k) => k.id === p.kataMove!.id) : undefined;
  const defenseDef = p.defense ? defensePowers.find((d) => d.id === p.defense!.id) : undefined;
  return {
    virtue: !!p.virtue,
    strikeName: strikeDefs.find((s) => s.id === p.strike.id)?.name ?? 'Spin Kick',
    kata: kataDef ? { name: kataDef.name, look: kataPowerLook(profile, kataDef) } : undefined,
    // Self-defense looks switch on when Action Zone has self-defense practice (project 2); until then the count stays 0.
    defense: defenseDef && p.defense ? { name: defenseDef.name, level: p.defense.level, look: powerLook(profile.practiceClean['defense:' + defenseDef.id] ?? 0) } : undefined,
  };
}
