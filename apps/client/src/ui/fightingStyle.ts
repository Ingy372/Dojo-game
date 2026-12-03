// P-MENU2-e / PB-05: the Fighting Style model (no Phaser, so Vitest can check it).
// Five slot kinds: Stance, Virtue, Strike, Kata and (Three Powers) Self-defense.
// Tap a card, then tap a pick. Wording comes from content/abilities/fighting-style.json.
// Rank names come from the live seal families (J27), not the older draft labels.

import { defaultStrikeDef, defenseLevel, earnedDefensePowers, earnedKataSignatures, earnedStrikes, emptyLoadout, equipStrike, normalizeLoadout, resolveKataSignatureId, unlockedStances, virtueTitle, type AbilityContent, type Loadout, type PickLine, type TrainingState } from '@dojo/sim';
import words from '../../../../content/abilities/fighting-style.json';
import helpFile from '../../../../content/abilities/fighting-style-help.json';
import { MIN_TAP, S1, S2, TYPE, pageDots } from './tokens';

export const STYLE_WORDS = words;

/** OV-B1: the kid line for one Sensei's Pick result, with real move names. */
export function pickLineText(l: PickLine, abilities: AbilityContent): string {
  const name = (id: string) => (l.slot === 'strike' ? abilities.strikeDefs.find((s) => s.id === id)?.name : abilities.families.find((f) => f.id === id)?.name) ?? id;
  const t = words.senseiPick;
  const line = l.kind === 'added' ? t.added : l.kind === 'swapped' ? t.swapped : t.ready;
  return line.replace('{move}', name(l.move)).replace('{old}', l.out ? name(l.out) : '');
}

export type StyleSlot = 'stance' | 'virtue' | 'strike' | 'kata' | 'defense';

export interface StylePick {
  id: string;
  slot: StyleSlot;
  name: string;
  /** One plain line, no numbers (D6). The one exception is the live label "Self-Defense #4". */
  line: string;
  earned: boolean;
  /** Not-yet Stances: the Trophy Case requirement, so its sheet can open. */
  requirementId?: string;
  /** Lock: show "Coming later" and do not equip. */
  comingLater?: boolean;
  /** Three Powers: a self-defense power's level (1 to 5), shown as pips. */
  level?: number;
}

export interface AlwaysItem {
  id: string;
  name: string;
}

export interface StyleCard {
  slot: StyleSlot;
  /** Always 0 (one card per slot kind). */
  index: number;
  label: string;
  pick: StylePick | null;
  /** A slot with nothing earned yet: the line to show (the self-defense card before the first sign-off). */
  locked: string | null;
  /** A soft dot until this card's tray is opened. */
  newDot: boolean;
}

export interface StyleHelp {
  id: string;
  line: string;
  /** A same-visit tip already said this, so it waits and is not marked seen. */
  yielded: boolean;
}

export interface StyleModel {
  /** What is in each slot now (the default when the student never picked). Virtue is null before any stripe. */
  current: { stance: StylePick | null; virtue: StylePick | null };
  /** Earned picks first, then not-yet ones. */
  trays: Record<StyleSlot, StylePick[]>;
  /** Gear and Last run still read this. The Fighting Style screen uses `cards` instead. */
  always: AlwaysItem[];
  cards: StyleCard[];
  /** The one-time slot note, or null. */
  note: string | null;
  help: StyleHelp | null;
}

/** What the screen knows besides the training and the loadout. All optional. */
export interface StyleView {
  /** null = the screen has not been opened, so nothing is dotted yet. */
  seen?: readonly string[] | null;
  showNote?: boolean;
  helpSeen?: readonly string[];
  /** Tip ids already shown this visit. A help line that yields to one of these waits. */
  helpBlocked?: readonly string[];
  helpUsed?: boolean;
  /** Which help triggers are true right now ('open', 'defense', 'kata', 'kata-soon', 'kata-pick'). */
  triggers?: readonly string[];
}

export interface StyleSession {
  loadout: Loadout | null;
  open: { slot: StyleSlot; index: number } | null;
  /** Kept for the screen's state shape; always null now (no pockets to swap). */
  swap: string | null;
  /** The pick the student last tapped, so the line can show before it equips. */
  focus: string | null;
}

export type StyleTap =
  | { kind: 'card'; slot: StyleSlot; index: number }
  | { kind: 'pick'; id: string }
  | { kind: 'cancel' };

export interface StyleTapResult {
  session: StyleSession;
  /** True when `session.loadout` is a new object and should be saved. */
  save: boolean;
  /** A not-yet pick whose sheet should open. Lock does not open one. */
  sheet: StylePick | null;
  triggers: string[];
  /** Earned pick ids in the tray that was just opened (the New dot clears). */
  seenIds: string[];
}

const line = (id: string): string => (words.lines as Record<string, string>)[id] ?? words.lineFallback;
/** R-STANCE-g: a not-yet Stance can have its own locked line (#312); otherwise its normal line. */
const notYetLine = (id: string): string => (words.notYetLines as Record<string, string>)[id] ?? line(id);

const HELP_TRIGGER: Record<string, string> = {
  'help-slots': 'open',
  'help-defense': 'defense',
  'help-kata-class': 'kata',
  'help-kata-soon': 'kata-soon',
  'help-kata-pick': 'kata-pick',
};

function dot(seen: readonly string[] | null | undefined, picks: readonly StylePick[]): boolean {
  if (seen == null) return false;
  return picks.some((p) => p.earned && !seen.includes(p.id));
}

/** The first unseen help line whose trigger is happening now. A yielded line is not shown and not marked seen. */
export function styleHelp(seen: readonly string[], blocked: readonly string[], triggers: readonly string[]): StyleHelp | null {
  const rows = [...helpFile.help].sort((a, b) => a.session - b.session);
  for (const row of rows) {
    const trig = HELP_TRIGGER[row.id];
    if (!trig || !triggers.includes(trig) || seen.includes(row.id)) continue;
    const yieldsTo = 'yieldsTo' in row ? row.yieldsTo : undefined;
    if (yieldsTo && blocked.includes(yieldsTo)) return { id: row.id, line: '', yielded: true };
    return { id: row.id, line: row.line, yielded: false };
  }
  return null;
}

export function buildStyle(training: TrainingState, abilities: AbilityContent, loadout: Loadout | null, grandfathered: readonly string[] = [], view: StyleView = {}): StyleModel {
  const stances = unlockedStances(training, abilities, grandfathered);
  const earnedStances: StylePick[] = stances.map((f) => ({ id: f.id, slot: 'stance', name: f.name, line: line(f.id), earned: true }));
  const have = new Set(stances.map((f) => f.id));
  const lockedStances: StylePick[] = [];
  // R-STANCE-d2: every Stance shows; ones without a teacher's sign-off yet are not-yet cards.
  for (const st of training.stances) {
    if (st.unlocked || have.has(st.def.id)) continue;
    have.add(st.def.id);
    lockedStances.push({ id: st.def.id, slot: 'stance', name: st.def.name, line: notYetLine(st.def.id), earned: false });
  }

  // The first entry per Virtue is the one a fight uses (loadoutAbilities uses find()).
  const earnedVirtues: StylePick[] = [];
  const vHave = new Set<string>();
  for (const v of training.virtues) {
    if (vHave.has(v.def.id)) continue;
    vHave.add(v.def.id);
    earnedVirtues.push({ id: v.def.id, slot: 'virtue', name: virtueTitle(v), line: line(v.def.id), earned: true });
  }
  const lockedVirtues: StylePick[] = abilities.virtues.filter((d) => !vHave.has(d.id)).map((d) => ({ id: d.id, slot: 'virtue', name: d.name, line: line(d.id), earned: false }));

  // The same defaults a fight uses: the chosen Stance if earned, else the first; the chosen Virtue if earned, else today's pick.
  const stance = earnedStances.find((p) => p.id === loadout?.stance) ?? earnedStances[0] ?? null;
  const defaultVirtue = training.virtue ? earnedVirtues.find((p) => p.id === training.virtue!.def.id) : undefined;
  const virtue = earnedVirtues.find((p) => p.id === loadout?.virtue) ?? defaultVirtue ?? earnedVirtues[0] ?? null;

  // PB-03: nothing is always on now. Gear and Last run still show the Strike in the slot (Spin Kick when empty).
  const normalized = normalizeLoadout(loadout, training, abilities, grandfathered);
  const strikeId = normalized?.strike ?? null;
  const strikeDef = abilities.strikeDefs.find((s) => s.id === strikeId) ?? defaultStrikeDef(abilities.strikeDefs);
  const always = strikeDef ? [{ id: strikeDef.id, name: strikeDef.name }] : [];
  const earnedStrikeIds = earnedStrikes(training, abilities.strikeDefs);
  const strikeTray: StylePick[] = abilities.strikeDefs.map((s) => {
    const earned = s.default || earnedStrikeIds.includes(s.id);
    const on = (strikeDef?.id ?? null) === s.id;
    return {
      id: s.id, slot: 'strike', name: s.name, earned,
      line: !earned ? words.notYet : on && s.default ? words.emptyStrike : s.text,
    };
  });
  const strikePick = strikeTray.find((p) => p.id === strikeDef?.id) ?? null;

  // Tool Belt: the signature moves of the signed-off katas, for the KATA button.
  const earnedKata = earnedKataSignatures(training, abilities.kataSignatures);
  const kataTray: StylePick[] = earnedKata.map((id) => abilities.kataSignatures.find((m) => m.id === id)!)
    .map((m) => ({ id: m.id, slot: 'kata' as const, name: m.name, line: m.text, earned: true }));
  const kataPick = kataTray.find((p) => p.id === normalized?.kata) ?? null;

  // Three Powers: one self-defense card; its tray lists the earned powers (oldest belt first) with their level.
  const earnedDefense = earnedDefensePowers(training, abilities.defensePowers);
  const defenseTray: StylePick[] = earnedDefense.map((id) => abilities.defensePowers.find((d) => d.id === id)!)
    .map((d) => ({ id: d.id, slot: 'defense' as const, name: d.name, line: d.text, earned: true, level: defenseLevel(training, d) }));
  // The same pick a fight uses: the chosen power, or with nothing chosen the newest (Sensei's Pick fills it on the screen).
  const defensePick = defenseTray.find((p) => p.id === normalized?.defense) ?? null;
  const seen = view.seen;
  const cards: StyleCard[] = [
    { slot: 'stance', index: 0, label: words.slots.stance, pick: stance, locked: null, newDot: dot(seen, earnedStances) },
    { slot: 'virtue', index: 0, label: words.slots.virtue, pick: virtue, locked: null, newDot: dot(seen, earnedVirtues) },
    { slot: 'strike', index: 0, label: words.slots.strike, pick: strikePick, locked: null, newDot: dot(seen, strikeTray) },
    // A kata id seen before PB-04 counts as its power seen.
    { slot: 'kata', index: 0, label: words.slots.kata, pick: kataPick, locked: null, newDot: dot(seen && seen.map((id) => resolveKataSignatureId(abilities.kataSignatures, id) ?? id), kataTray) },
    { slot: 'defense', index: 0, label: words.slots.defense, pick: defensePick, locked: defenseTray.length === 0 ? words.defenseLearn : null, newDot: dot(seen, defenseTray) },
  ];

  const help = !view.helpUsed && view.triggers?.length
    ? styleHelp(view.helpSeen ?? [], view.helpBlocked ?? [], view.triggers)
    : null;

  return {
    current: { stance, virtue },
    trays: { stance: [...earnedStances, ...lockedStances], virtue: [...earnedVirtues, ...lockedVirtues], strike: strikeTray, kata: kataTray, defense: defenseTray },
    always, cards, note: view.showNote ? words.slotNote : null, help,
  };
}

/** The loadout after tapping `pick` with `slot` chosen. Not-yet picks and the wrong slot change nothing. Stance and Virtue only; Strike, Kata and Self-defense go through `applyStyleTap`. */
export function equipPick(loadout: Loadout | null, slot: StyleSlot, pick: StylePick): Loadout | null {
  if (slot !== 'stance' && slot !== 'virtue') return loadout;
  if (!pick.earned || pick.slot !== slot) return loadout;
  // B-POLISH-2: re-tapping the equipped pick changes nothing (same object: no re-save, no pop).
  if ((slot === 'stance' ? loadout?.stance : loadout?.virtue) === pick.id) return loadout;
  // PB-01: the Strike, kata and self-defense slots are carried through untouched.
  const base: Loadout = { ...emptyLoadout(), ...loadout };
  return slot === 'stance' ? { ...base, stance: pick.id } : { ...base, virtue: pick.id };
}

export interface StyleLayout {
  leftW: number;
  slotW: number;
  slotH: number;
  tileW: number;
  tileH: number;
  perTray: number;
  previewX: number;
  previewW: number;
  previewH: number;
  alwaysY: number;
  icon: number;
  perAlways: number;
}

/** The left (slots + tray) share of the Fighting Style panel; the preview card gets the rest. */
export const STYLE_LEFT_SHARE = 0.58;
/** R-STANCE-d1: the narrowest left share tried when the preview card's words need more width (667). */
export const STYLE_LEFT_SHARE_MIN = 0.46;

/** Sizes for a Fighting Style panel w x h (below the switch). Every tap target is at least 44.
 * B-POLISH-2: `minTileW` is the narrowest tray tile that still holds its widest word with 8 px clear
 * each side (stroke counted); when 3 tiles would be narrower, the tray shows 2 wider tiles. */
/**
 * R-STANCE-d1 QA: the panel content box ends 4 px inside the wood frame's inner edge (and the card's
 * 2 px stroke reaches 1 px further), so the card's right edge sits 5 px further in for an 8 px gap.
 */
export const STYLE_RIM_PAD = 5;

export function styleLayout(w: number, h: number, minTileW = 0, leftShare = STYLE_LEFT_SHARE): StyleLayout {
  const leftW = Math.round(w * leftShare);
  const slotW = Math.floor((leftW - S2) / 2);
  const alwaysH = TYPE.label + S1 + MIN_TAP;
  const room = h - alwaysH - 2 * S2;
  const tileH = Math.max(MIN_TAP + 8, Math.min(72, Math.round(room * 0.4)));
  const slotH = Math.max(MIN_TAP, room - tileH);
  const { perPage: perTray, tileW } = trayPaging(leftW, minTileW, 0);
  const previewX = leftW + S2;
  const icon = MIN_TAP;
  return {
    leftW, slotW, slotH, tileW, tileH, perTray,
    previewX, previewW: w - previewX - STYLE_RIM_PAD, previewH: slotH + S2 + tileH,
    alwaysY: slotH + S2 + tileH + S2,
    icon, perAlways: Math.max(1, Math.floor((w + S1) / (icon + S1))),
  };
}

/** B-POLISH-2: how a tray of `count` picks pages in a row `rowW` wide. Tiles are never narrower
 * than `minTileW` (widest word + 8 px each side + stroke). When the picks don't all fit, the row
 * gets the Trophy Case's ◀ ▶ arrows (MIN_TAP wide) and pages, so every pick can be reached. */
export interface TrayPaging { perPage: number; tileW: number; arrows: boolean; pages: number; tilesX: number }
export function trayPaging(rowW: number, minTileW: number, count: number, maxPerPage = 3): TrayPaging {
  const fit = (room: number): { n: number; tw: number } => {
    for (let n = maxPerPage; n > 1; n--) { const tw = Math.floor((room - (n - 1) * S2) / n); if (tw >= minTileW) return { n, tw }; }
    return { n: 1, tw: Math.max(MIN_TAP, room) };
  };
  const plain = fit(rowW);
  if (count <= plain.n) return { perPage: plain.n, tileW: plain.tw, arrows: false, pages: 1, tilesX: 0 };
  const paged = fit(rowW - 2 * (MIN_TAP + S2));
  return { perPage: paged.n, tileW: paged.tw, arrows: true, pages: Math.ceil(count / paged.n), tilesX: MIN_TAP + S2 };
}

/** The picks on tray page `page` (clamped). */
export function trayPage<T>(picks: T[], paging: TrayPaging, page: number): T[] {
  const p = Math.max(0, Math.min(paging.pages - 1, page));
  return picks.slice(p * paging.perPage, (p + 1) * paging.perPage);
}

/**
 * P-MENU2-f: the tray's page dots (like the Trophy Case: dots only, never numbers), so kids can
 * see there are more picks. One dot per page, the current one lit. Empty when there's one page
 * or the dots wouldn't fit in `room`.
 */
export function trayDots(pages: number, page: number, room: number): { x: number; on: boolean }[] {
  const d = pageDots(pages, room);
  if (!d) return [];
  return Array.from({ length: pages }, (_, i) => ({ x: d.x0 + i * d.step, on: i === page }));
}

export interface StyleBox { x: number; y: number; w: number; h: number }
export interface StyleScreenCard extends StyleBox { slot: StyleSlot; index: number; locked: boolean }
export interface StyleScreenLayout {
  cards: StyleScreenCard[];
  tray: StyleBox;
  preview: StyleBox;
  note: StyleBox | null;
  /** The tray row's width. Page dots are spaced across it. */
  leftW: number;
  /** Picture size on a card. Bigger than the old glyph, and never so tall that the label is pushed off. */
  icon: number;
}

/**
 * PB-05: slot cards wrap to two rows. The kid line is its own row, and the tray uses the
 * full width under it so three picks fit on a page. A later page is one arrow, so a pick is
 * at most three taps (card, arrow, pick). 8 px stays clear at the bottom.
 */
export function styleScreenLayout(w: number, h: number, specs: readonly { slot: StyleSlot; index: number; locked: boolean }[], showNote: boolean): StyleScreenLayout {
  const n = Math.max(1, specs.length);
  const wide = (k: number) => k <= 1 || Math.floor((w - (k - 1) * S2) / k) >= MIN_TAP;
  let r1 = Math.min(4, n);
  if (!(n <= 4 || (wide(4) && wide(n - 4)))) {
    r1 = Math.ceil(n / 2);
    while (r1 > 1 && !wide(r1)) r1--;
  }
  const r2 = n - r1;
  const previewH = MIN_TAP;
  // The note shares the preview row. A row of its own is pushed past the wood on a phone.
  const noteH = 0;
  const bottomPad = 12;
  const rows = r2 > 0 ? 2 : 1;
  const rowGaps = (r2 > 0 ? S2 : 0) + S2 + S2;
  let trayH = 64;
  let cardH = Math.floor((h - bottomPad - previewH - trayH - noteH - rowGaps) / rows);
  if (cardH < MIN_TAP) {
    trayH = MIN_TAP;
    cardH = Math.floor((h - bottomPad - previewH - trayH - noteH - rowGaps) / rows);
  }
  cardH = Math.max(MIN_TAP, Math.min(72, cardH));
  const row = (count: number, y: number): StyleBox[] => {
    if (count <= 0) return [];
    const inset = 4;
    const cw = Math.floor((w - 2 * inset - (count - 1) * S2) / count);
    const used = count * cw + (count - 1) * S2;
    const x0 = inset + Math.floor((w - 2 * inset - used) / 2);
    return Array.from({ length: count }, (_, i) => ({ x: x0 + i * (cw + S2), y, w: cw, h: cardH }));
  };
  const boxes = [...row(r1, 0), ...row(r2, cardH + S2)];
  const previewY = (r2 > 0 ? cardH + S2 : 0) + cardH + S2;
  const trayY = previewY + previewH + S2;
  return {
    cards: specs.map((s, i) => ({ ...s, ...(boxes[i] ?? { x: 0, y: 0, w: MIN_TAP, h: MIN_TAP }) })),
    preview: { x: 4, y: previewY, w: w - 8, h: previewH },
    tray: { x: 4, y: trayY, w: w - 8, h: trayH },
    leftW: w - 8,
    note: showNote ? { x: 4, y: previewY, w: w - 8, h: previewH } : null,
    icon: Math.min(40, Math.max(28, cardH - TYPE.label - 14)),
  };
}

const same = (session: StyleSession): StyleTapResult => ({ session, save: false, sheet: null, triggers: [], seenIds: [] });

function kataTriggers(model: StyleModel): string[] {
  const t = ['kata', 'kata-soon'];
  if (model.trays.kata.filter((p) => p.earned).length >= 2) t.push('kata-pick');
  return t;
}

/** One tap on the Fighting Style screen. A card opens its tray. A pick equips into the open slot. */
export function applyStyleTap(session: StyleSession, tap: StyleTap, training: TrainingState, abilities: AbilityContent, grandfathered: readonly string[] = []): StyleTapResult {
  const model = buildStyle(training, abilities, session.loadout, grandfathered);
  if (tap.kind === 'cancel') return { session: { ...session, swap: null, focus: null }, save: false, sheet: null, triggers: [], seenIds: [] };
  if (tap.kind === 'card') {
    const card = model.cards.find((c) => c.slot === tap.slot && c.index === tap.index);
    if (!card) return same(session);
    const triggers = card.locked ? [] : tap.slot === 'defense' ? ['defense'] : tap.slot === 'kata' ? kataTriggers(model) : [];
    const seenIds = card.locked ? [] : model.trays[tap.slot].filter((p) => p.earned).map((p) => p.id);
    return { session: { ...session, swap: null, focus: null, open: { slot: tap.slot, index: tap.index } }, save: false, sheet: null, triggers, seenIds };
  }
  if (!session.open) return same(session);
  const pick = model.trays[session.open.slot].find((p) => p.id === tap.id);
  if (!pick || pick.slot !== session.open.slot) return same(session);
  if (pick.comingLater || !pick.earned) {
    return { session: { ...session, focus: pick.id }, save: false, sheet: pick.comingLater ? null : pick, triggers: [], seenIds: [] };
  }
  const focus = { ...session, focus: pick.id, swap: null };
  if (pick.slot === 'stance' || pick.slot === 'virtue') {
    const next = equipPick(session.loadout, pick.slot, pick);
    return { session: { ...focus, loadout: next }, save: next !== session.loadout, sheet: null, triggers: [], seenIds: [] };
  }
  if (pick.slot === 'strike') {
    const r = equipStrike({ ...emptyLoadout(), ...session.loadout }, pick.id, abilities.strikeDefs, earnedStrikes(training, abilities.strikeDefs));
    if (r.result !== 'equipped') return { session: focus, save: false, sheet: null, triggers: [], seenIds: [] };
    return { session: { ...focus, loadout: r.loadout }, save: true, sheet: null, triggers: [], seenIds: [] };
  }
  const base: Loadout = { ...emptyLoadout(), ...session.loadout };
  const key = pick.slot === 'kata' ? 'kata' : 'defense';
  if (base[key] === pick.id) return { session: focus, save: false, sheet: null, triggers: [], seenIds: [] };
  return { session: { ...focus, loadout: { ...base, [key]: pick.id } }, save: true, sheet: null, triggers: [], seenIds: [] };
}
