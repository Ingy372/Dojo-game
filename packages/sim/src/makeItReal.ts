// Make it real (Jay, Dec 3): a switch on each kata and self-defense technique that changes only what is shown. The
// steps, buttons, coins and clean counts are the same as in the air. Friendly training partners in plain gis feed
// the attacks slowly; nothing lands on the hero, nobody is hurt, and kata attackers leave with a comic spin.
// The partner's cues are worked out here from the beats; the client draws them (ui/practicePartner.ts).

import type { DrillDef, DrillReact } from './drills';
import { kataBeats, type KataMoveDef } from './kataPractice';
import type { Facing, KataDef } from './katas';
import type { Profile } from './profile';

/** Unlocked once the item has a clean air run: practiceClean[key] >= 1, or (katas) the old first-clean coin record. */
export function realUnlocked(profile: Profile, key: string): boolean {
  return (profile.practiceClean[key] ?? 0) >= 1 || (key.startsWith('kata:') && profile.coinOnce.includes(key));
}

/**
 * What a partner does, beat by beat (`at` = the beat index). For a drill `dir` is 'F': in front of the hero.
 * 'leave' comes after that beat: a kata attacker flies off or vanishes, a drill partner gets up and bows.
 */
export type PartnerCue =
  | { at: number; kind: 'appear'; dir: Facing; attack: string }
  | { at: number; kind: 'hit'; react?: DrillReact }
  | { at: number; kind: 'leave' };

/**
 * The attackers for a kata, worked out from its beats. A block beat with no attacker in its direction brings one
 * (with the attack the block answers, or the beat's `real.attack`); a strike lands on the attacker in its direction
 * (bringing one first if there is none); an attacker leaves after a beat when the next beat faces another way or is
 * a block, unless the beat says `real.keep`; the last beat always ends with every attacker leaving.
 */
export function kataPartnerCues(k: KataDef, moves: readonly KataMoveDef[]): PartnerCue[] {
  const byId = new Map(moves.map((m) => [m.id, m]));
  const beats = kataBeats(k);
  const out: PartnerCue[] = [];
  const present = new Set<Facing>();
  beats.forEach((b, i) => {
    const m = byId.get(b.move);
    const role = m?.role ?? 'other';
    const attack = b.real?.attack ?? m?.answers ?? 'partner_reach';
    if (role === 'block' && !present.has(b.dir)) {
      out.push({ at: i, kind: 'appear', dir: b.dir, attack });
      present.add(b.dir);
    } else if (role === 'strike') {
      if (!present.has(b.dir)) {
        out.push({ at: i, kind: 'appear', dir: b.dir, attack: b.real?.attack ?? 'partner_reach' });
        present.add(b.dir);
      }
      out.push({ at: i, kind: 'hit' });
    }
    const next = beats[i + 1];
    const nextRole = next ? (byId.get(next.move)?.role ?? 'other') : null;
    const last = i === beats.length - 1;
    for (const dir of [...present]) {
      const turnsAway = !!next && next.dir !== dir;
      const blockNext = !!next && nextRole === 'block' && next.dir === dir;
      if (last || ((turnsAway || blockNext) && !(b.real?.keep && dir === b.dir))) {
        out.push({ at: i, kind: 'leave' });
        present.delete(dir);
      }
    }
  });
  return out;
}

/** A drill's partner: appears in front with the drill's attack before beat 0, answers every beat (its react), and bows after the last. */
export function drillPartnerCues(d: DrillDef): PartnerCue[] {
  if (!d.attack) return [];
  const out: PartnerCue[] = [{ at: 0, kind: 'appear', dir: 'F', attack: d.attack }];
  d.beats.forEach((b, i) => out.push({ at: i, kind: 'hit', ...(b.react ? { react: b.react } : {}) }));
  out.push({ at: d.beats.length - 1, kind: 'leave' });
  return out;
}
