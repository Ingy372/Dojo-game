// Reward moments (framework section 3, core-design section 9): when DojoForge records
// new progress, the next time the game opens it celebrates it. The game remembers what
// it has already celebrated as a small snapshot. Moments come biggest first:
// promotion, then stripes, then sign-offs, then Sensei's Seal, then the Blessing.

import type { DefensePowerDef, KataSignatureDef, SealFamilyDef } from './abilities';
import { evolutionsSince, signedOffTechniques, techniquesIn, type Evolution } from './sealFamilies';
import type { BeltInfo, RequirementStatus, TrainingState, VirtueInfo } from './training';
import { byTier, TRAINING_STATS } from './config';
import { virtueTitle } from './training';

/** R-BAL-12d: what a piece of real training gave (whole numbers, gains only). */
export interface TrainingGain {
  power: number;
  health: number;
  guard: number;
}

const tierOfBelt = (t: Pick<TrainingState, 'belts' | 'tier'>, belt: string) => {
  const i = t.belts.findIndex((b) => b.id === belt || b.name === belt);
  return i < 0 ? t.tier : i + 1;
};

/** What these sign-offs added (each at the belt it belongs to). */
export function signOffGain(t: Pick<TrainingState, 'belts' | 'tier'>, reqs: ReadonlyArray<{ belt: string; type?: string }>): TrainingGain {
  const g = { power: 0, health: 0, guard: 0 };
  for (const r of reqs) {
    // R-STANCE-d2: a stance sign-off unlocks the stance only; it adds no stats.
    if (r.type === 'stance') continue;
    const v = byTier(TRAINING_STATS, tierOfBelt(t, r.belt)).signOff;
    g.power += v.power;
    g.health += v.maxHealth;
  }
  return g;
}

/** What one stripe earned at `belt` (id or name) added. */
export function stripeGain(t: Pick<TrainingState, 'belts' | 'tier'>, belt: string): TrainingGain {
  return { power: 0, health: 0, guard: byTier(TRAINING_STATS, tierOfBelt(t, belt)).stripe.guard };
}

/** Fills a gain line from content/settings/training-gains.json. */
export function gainText(template: string, g: TrainingGain): string {
  return template.replace('{power}', `${g.power}`).replace('{health}', `${g.health}`).replace('{guard}', `${g.guard}`);
}

export interface ProgressSnapshot {
  studentId: string;
  belt: string;
  tier: number;
  /** Requirement ids counted as signed off. */
  signed: string[];
  /** Stripes, as "word|belt|date". */
  stripes: string[];
  approved: boolean;
}

export type RewardMoment =
  /**
   * First return home (M7-P4): the opening card of the unlock cascade. The sign-offs and
   * stripes already earned follow as their own moments. A player with no sign-offs yet gets
   * the preview instead: the Beginner's Stance and what the first sign-off unlocks.
   */
  | { kind: 'welcome'; name: string; belt: BeltInfo; count: number; preview: WelcomePreview | null; evolutions: Evolution[] }
  /** The biggest moment: a real promotion. */
  | { kind: 'promotion'; from: BeltInfo; to: BeltInfo; levelCap: number; preview: RequirementStatus[] }
  | { kind: 'stripe'; word: string; virtue: string; rank: number; belt: string }
  | { kind: 'signOff'; requirement: RequirementStatus; ability: string }
  /** Several sign-offs at once (more than 3) are shown together. */
  | { kind: 'signOffs'; list: Array<{ requirement: RequirementStatus; ability: string }> }
  /** L8-B3: a Seal family reached a new stage (after the sign-off cards; once, since the snapshot moves on). */
  | { kind: 'evolved'; evolution: Evolution }
  /** Three Powers: a sign-off earned a new power (after the sign-off cards, and smaller than them). Level 1 for a kata. */
  | { kind: 'newPower'; slot: 'defense' | 'kata'; id: string; name: string; text: string; level: number }
  /** Three Powers: more sign-offs in a family made its power stronger (one card, at the final level). */
  | { kind: 'powerGrew'; id: string; name: string; level: number }
  | { kind: 'testApproved'; testDate: string | null }
  /** OV-B5: a new class added Blessing runs. full: it was already at the most it holds. */
  | { kind: 'blessing'; full: boolean };

export interface WelcomePreview {
  /** The Stance everyone starts with (stances[0]). */
  stance: string;
  /** The next technique to get signed off, and what it unlocks. */
  next: RequirementStatus | null;
  ability: string;
}

export const MAX_SINGLE_SIGNOFFS = 3;

export function snapshot(t: TrainingState): ProgressSnapshot {
  return {
    studentId: t.studentId,
    belt: t.belt.id,
    tier: t.tier,
    // R-STANCE-d2: stance sign-offs are remembered too, so a new one plays its reward moment.
    signed: [...t.requirements, ...t.stances.map((s) => s.requirement)].filter((r) => r.signedOff).map((r) => r.id),
    stripes: stripeKeys(t),
    approved: t.gate.sealLit,
  };
}

function stripeKeys(t: TrainingState): string[] {
  return t.virtues.flatMap((v) => v.earned.map((s) => `${s.word}|${s.belt}|${s.earnedOn}`));
}

/** Three Powers: the power data `abilityLabel` and `rewardMoments` name powers from. */
export interface PowerDefs {
  defensePowers: readonly DefensePowerDef[];
  kataSignatures: readonly KataSignatureDef[];
}

/** The ability a sign-off unlocks, in words: "Stance: Cat Stance", "Kata power: Kiai!", "Iron Grip (2 of 5)". */
export function abilityLabel(t: TrainingState, id: string, powers?: PowerDefs): string {
  const st = t.stances.find((s) => s.requirement.id === id);
  if (st) return `Stance: ${st.def.name}`;
  const a = t.abilities.find((x) => x.requirement.id === id);
  if (!a) return '';
  // R-STANCE-d2: katas unlock nothing for the beta.
  // Grok playtest Nov 23 (O4): "later update" read as unfinished; kata practice and its coins are in now.
  // Three Powers (Dec 3): a kata earns its kata power; a self-defense technique earns (or grows) its family's power.
  if (a.requirement.type === 'kata') {
    const k = powers?.kataSignatures.find((m) => m.requirement === id);
    return k ? `Kata power: ${k.name}` : 'Kata power';
  }
  if (a.kind === 'seal') {
    const n = t.abilities.filter((x) => x.kind === 'seal').indexOf(a) + 1;
    const d = powers?.defensePowers.find((p) => p.techniques.includes(n));
    if (!d) return 'Self-defense power';
    const signed = signedOffTechniques(t);
    return `${d.name} (${d.techniques.filter((x) => signed.has(x)).length} of 5)`;
  }
  const kind = a.kind === 'stance' ? 'Stance' : 'Strike upgrade';
  const name = a.stance?.name ?? a.perk?.name;
  return name ? `${kind}: ${name}` : `${kind} (power arrives in a later update)`;
}

/**
 * What's new since the last snapshot, biggest celebration first. `prev` null = first time.
 * `blessingAdded` is what `creditBlessing` returned: runs a new class added, or null for none.
 * `families`: the Seal families, so an evolution can follow its sign-off (L8-B3).
 */
export function rewardMoments(prev: ProgressSnapshot | null, t: TrainingState, stance = "Beginner's Stance", blessingAdded: number | null = null, families: readonly SealFamilyDef[] = [], defensePowers: readonly DefensePowerDef[] = [], kataSignatures: readonly KataSignatureDef[] = []): RewardMoment[] {
  const powers: PowerDefs = { defensePowers, kataSignatures };
  // Three Powers: with self-defense powers, Seals stay hidden (no Seal stage cards).
  const shownFamilies = defensePowers.length > 0 ? [] : families;
  if (!prev || prev.studentId !== t.studentId) {
    return unlockCascade(t, stance, shownFamilies, powers);
  }
  // Going down in rank can only happen while testing with fake profiles: nothing to celebrate.
  if (t.tier < prev.tier) return [];

  const out: RewardMoment[] = [];
  if (t.tier > prev.tier) {
    const from = t.belts.findIndex((b) => b.id === prev.belt);
    out.push({
      kind: 'promotion',
      from: { id: prev.belt, name: t.belts[from]?.name ?? prev.belt, color: t.belts[from]?.color ?? '#ffffff', color2: t.belts[from]?.color2 ?? null, tier: prev.tier, degree: t.belts[from]?.degree ?? 0 },
      to: t.belt,
      levelCap: t.levelCap,
      preview: t.gate.locks,
    });
  }

  const oldStripes = new Set(prev.stripes);
  for (const v of t.virtues) {
    v.earned.forEach((s, i) => {
      if (oldStripes.has(`${s.word}|${s.belt}|${s.earnedOn}`)) return;
      out.push({ kind: 'stripe', word: s.word, virtue: titleAtRank(v, i + 1), rank: i + 1, belt: t.belts.find((b) => b.id === s.belt)?.name ?? s.belt });
    });
  }

  const oldSigned = new Set(prev.signed);
  const fresh = [...t.requirements, ...t.stances.map((s) => s.requirement)].filter((r) => r.signedOff && !oldSigned.has(r.id)).map((r) => ({ requirement: r, ability: abilityLabel(t, r.id, powers) }));
  if (fresh.length > MAX_SINGLE_SIGNOFFS) out.push({ kind: 'signOffs', list: fresh });
  else for (const f of fresh) out.push({ kind: 'signOff', ...f });
  // Three Powers: one card per family whose level went up (New power from 0, grew stronger after),
  // then a New kata power card per newly signed kata with a power. All smaller than the sign-off cards.
  const had = techniquesIn(t, oldSigned);
  const now = signedOffTechniques(t);
  for (const d of defensePowers) {
    const from = d.techniques.filter((n) => had.has(n)).length;
    const to = d.techniques.filter((n) => now.has(n)).length;
    if (to <= from) continue;
    out.push(from === 0 ? { kind: 'newPower', slot: 'defense', id: d.id, name: d.name, text: d.text, level: to } : { kind: 'powerGrew', id: d.id, name: d.name, level: to });
  }
  const newKatas = new Set(t.requirements.filter((r) => r.signedOff && !oldSigned.has(r.id)).map((r) => r.id));
  for (const k of kataSignatures) if (newKatas.has(k.requirement)) out.push({ kind: 'newPower', slot: 'kata', id: k.id, name: k.name, text: k.text, level: 1 });
  for (const evolution of evolutionsSince(shownFamilies, had, now)) out.push({ kind: 'evolved', evolution });

  if (t.gate.sealLit && !prev.approved) out.push({ kind: 'testApproved', testDate: t.gate.testDate });
  if (blessingAdded !== null) out.push({ kind: 'blessing', full: blessingAdded === 0 });
  return out;
}

function titleAtRank(v: VirtueInfo, rank: number): string {
  return virtueTitle({ ...v, rank });
}

/**
 * The unlock cascade on the first return home (M7-P4, core-design 0:10): "You've already
 * earned these in the dojo." The opening card, then each sign-off in the order it was earned
 * (more than 3 are shown together), then each stripe. Nothing earned yet: the preview.
 */
export function unlockCascade(t: TrainingState, stance: string, families: readonly SealFamilyDef[] = [], powers?: PowerDefs): RewardMoment[] {
  const signed = [...t.requirements, ...t.stances.map((s) => s.requirement)]
    .filter((r) => r.signedOff)
    .map((r, i) => ({ r, i }))
    .sort((a, b) => (a.r.signedOffOn ?? '9999').localeCompare(b.r.signedOffOn ?? '9999') || a.i - b.i)
    .map(({ r }) => ({ requirement: r, ability: abilityLabel(t, r.id, powers) }));
  const stripes: RewardMoment[] = t.virtues.flatMap((v) =>
    v.earned.map((s, i) => ({ kind: 'stripe' as const, word: s.word, virtue: titleAtRank(v, i + 1), rank: i + 1, belt: t.belts.find((b) => b.id === s.belt)?.name ?? s.belt })),
  );
  const count = signed.length + stripes.length;
  const next = t.path.next;
  const preview: WelcomePreview | null = count === 0 ? { stance, next, ability: next ? abilityLabel(t, next.id, powers) : '' } : null;
  // L8-B3: families already past rank 3 are listed on this welcome card, with no card each.
  const evolutions = evolutionsSince(families, new Set(), signedOffTechniques(t));
  const out: RewardMoment[] = [{ kind: 'welcome', name: t.firstName, belt: t.belt, count, preview, evolutions }];
  if (signed.length > MAX_SINGLE_SIGNOFFS) out.push({ kind: 'signOffs', list: signed });
  else for (const f of signed) out.push({ kind: 'signOff', ...f });
  out.push(...stripes);
  return out;
}

/**
 * Congratulations-card lines for sign-offs. Real sign-offs say "signed off"; techniques only
 * counted because the student already passed that rank (legacy) say "practiced".
 */
export function signOffLines(list: readonly Pick<RequirementStatus, 'name' | 'legacy'>[]): string[] {
  const real = list.filter((r) => !r.legacy);
  const counted = list.filter((r) => r.legacy);
  const line = (group: typeof list, word: string) =>
    group.length === 0 ? [] : group.length === 1 ? [`✓ ${group[0].name} ${word}`] : [`✓ ${group.length} techniques ${word}`];
  return [...line(real, 'signed off'), ...line(counted, 'practiced')];
}

/**
 * Full-screen card words for one technique. A real sign-off says who signed it off; a
 * technique counted from an earlier rank (legacy) says "practiced".
 */
export function signOffCardText(r: Pick<RequirementStatus, 'name' | 'legacy' | 'signedOffBy'>): { badge: string; line: string } {
  if (r.legacy) return { badge: 'PRACTICED!', line: `You practiced ${r.name}!` };
  return { badge: 'SIGNED OFF!', line: `${r.signedOffBy ?? 'Sensei'} signed off ${r.name}!` };
}

/** Title for the many-techniques card: "signed off" for real sign-offs, "practiced" for counted ones. */
export function signOffsTitle(list: readonly Pick<RequirementStatus, 'legacy'>[]): string {
  const counted = list.filter((r) => r.legacy).length;
  const real = list.length - counted;
  if (counted === 0) return `${real} techniques signed off!`;
  if (real === 0) return `${counted} techniques practiced!`;
  return `${real} signed off, ${counted} practiced!`;
}

/**
 * True when this sign-off lit a Gate lock: the technique is one of the current rank's locks
 * and was really signed off. Counted (legacy) and catch-up items never light a lock.
 */
export function litGateLock(t: Pick<TrainingState, 'gate'>, r: Pick<RequirementStatus, 'id' | 'legacy'>): boolean {
  return !r.legacy && t.gate.locks.some((l) => l.id === r.id);
}

/**
 * P-MENU-d (Manager call): one row on the many-techniques card. When the card mixes real
 * sign-offs and counted ones, a real sign-off keeps the green ✓ and a counted one gets a
 * plain ○ and "(practiced)", so you can tell which rows Sensei really signed off.
 */
export function signOffsRow(r: Pick<RequirementStatus, 'name' | 'legacy'>, ability: string, mixed: boolean): { text: string; real: boolean } {
  const real = !r.legacy;
  // R-STANCE-d2: a Stance sign-off's label already names it ("Stance: Front Stance"), so it reads once.
  const label = ability.endsWith(`: ${r.name}`) ? ability : `${r.name}: ${ability}`;
  if (!mixed || real) return { text: `✓ ${label}`, real };
  return { text: `○ ${label} (practiced)`, real };
}

/** True when a many-techniques card has both real sign-offs and counted ones. */
export function signOffsMixed(list: readonly Pick<RequirementStatus, 'legacy'>[]): boolean {
  return list.some((r) => r.legacy) && list.some((r) => !r.legacy);
}
