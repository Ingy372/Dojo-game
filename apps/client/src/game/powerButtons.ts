// Three Powers: what the fight's power buttons show, from the player in the fight and the save.
import { kataPowerLook, powerLook, type PlayerState, type PowerLook, type Profile, type TrainingState } from '@dojo/sim';
import type { ButtonSetup } from '../input/ActionButtons';
import { CONTENT } from './content';
import { powerTint } from '../fx/powerFx';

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

/** Three Powers: a power's belt colour (from the belt data, not a constant), its practice look and its name. */
export function powerStyle(training: TrainingState, profile: Profile, id: string): { color: number; look: PowerLook; name: string } | null {
  const { kataSignatures, defensePowers } = CONTENT.abilities;
  const seals = training.abilities.filter((a) => a.kind === 'seal');
  const kata = kataSignatures.find((k) => k.id === id);
  const defense = defensePowers.find((d) => d.id === id);
  const beltId = kata
    ? training.abilities.find((a) => a.requirement.id === kata.requirement)?.requirement.belt
    : defense
      ? seals[defense.techniques[0] - 1]?.requirement.belt
      : undefined;
  if (!kata && !defense) return null;
  const belt = training.belts.find((b) => b.id === beltId || b.name === beltId);
  const color = powerTint(belt?.color ?? '#ffffff');
  const look = kata ? kataPowerLook(profile, kata) : powerLook(profile.practiceClean['defense:' + id] ?? 0);
  return { color, look, name: (kata ?? defense)!.name };
}
