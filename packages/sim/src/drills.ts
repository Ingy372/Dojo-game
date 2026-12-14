// Action Zone practice (Jay, Dec 3): self-defense techniques and kick combos as tap-the-steps memory drills,
// the same game as kata practice without the arrows. "Remembering the steps in the right order." The steps are
// data (content/drills), the step buttons are data (content/dojo/drill-moves.json). Just practice: no power,
// no Experience, no items, nothing about real rank.

import { KATA_HINT_AFTER, readMoveRole, type KataMoveDef } from './kataPractice';

export type DrillKind = 'kick' | 'defense';

/**
 * A step button. Same shape as KataMoveDef (so one button drawer serves both), plus `art`: the real animation key the
 * art session makes. While `standIn` is true the hero plays `anim`, the closest existing motion.
 */
export interface DrillMoveDef extends KataMoveDef {
  art: string;
}

export type DrillReact = 'flinch' | 'stagger' | 'fall';

export interface DrillBeat {
  move: string;
  /** Done to the other side (#2 is #1 the other way). */
  mirror?: boolean;
  /** How the training partner answers this step in Make it real (none: the attack is turned aside, or they stay down). */
  react?: DrillReact;
  /**
   * Dec 13: this step's own animation, cut from the whole technique as Jay performs it on video (the smooth motion).
   * When set, the hero plays it in place of the move's shared animation, and the step counts as having its real art.
   */
  art?: string;
}

export interface DrillDef {
  /** "kick-1", "defense-3" */
  id: string;
  kind: DrillKind;
  number: number;
  /** "Kick Combo 1", "Self-Defense #3" */
  name: string;
  /** The belt it is learned at. */
  belt: string;
  /** The partner animation that feeds it in Make it real; null for kicks. */
  attack: string | null;
  beats: DrillBeat[];
  /** Moves from similar techniques shown as extra buttons, so a short technique still tests memory. */
  decoys: string[];
}

const REACTS: readonly DrillReact[] = ['flinch', 'stagger', 'fall'];

/** Checks content/dojo/drill-moves.json. */
export function parseDrillMoves(raw: unknown): DrillMoveDef[] {
  const list = (raw as { moves?: unknown })?.moves;
  if (!Array.isArray(list) || list.length === 0) throw new Error('drill moves: needs a moves list');
  const seen = new Set<string>();
  return list.map((m: Partial<DrillMoveDef>, i) => {
    if (typeof m?.id !== 'string' || typeof m.name !== 'string' || typeof m.icon !== 'string' || typeof m.anim !== 'string' || typeof m.art !== 'string')
      throw new Error(`drill moves: move ${i + 1} needs id, name, icon, anim and art`);
    if (seen.has(m.id)) throw new Error(`drill moves: ${m.id} is listed twice`);
    seen.add(m.id);
    return { id: m.id, name: m.name, icon: m.icon, anim: m.anim, art: m.art, standIn: m.standIn === true, ...readMoveRole(m, 'drill moves') };
  });
}

/** Checks one content/drills file against the known moves. Throws naming the drill on anything malformed. */
export function parseDrills(raw: unknown, moves: readonly DrillMoveDef[]): DrillDef[] {
  const list = (raw as { drills?: unknown })?.drills;
  if (!Array.isArray(list) || list.length === 0) throw new Error('drills: needs a drills list');
  const known = new Set(moves.map((m) => m.id));
  const seen = new Set<string>();
  return list.map((d: Partial<DrillDef>, i) => {
    const where = `drill ${typeof d?.id === 'string' ? d.id : i + 1}`;
    if (typeof d?.id !== 'string' || typeof d.name !== 'string' || typeof d.belt !== 'string' || typeof d.number !== 'number') throw new Error(`${where}: needs id, number, name and belt`);
    if (d.kind !== 'kick' && d.kind !== 'defense') throw new Error(`${where}: kind must be kick or defense`);
    if (d.attack !== null && typeof d.attack !== 'string') throw new Error(`${where}: attack must be a partner animation or null`);
    if (seen.has(d.id)) throw new Error(`${where}: listed twice`);
    seen.add(d.id);
    if (!Array.isArray(d.beats) || d.beats.length === 0) throw new Error(`${where}: needs at least one beat`);
    const beats = d.beats.map((b: Partial<DrillBeat>, j) => {
      if (typeof b?.move !== 'string' || !known.has(b.move)) throw new Error(`${where}: beat ${j + 1} names an unknown move "${String(b?.move)}"`);
      if (b.react !== undefined && !REACTS.includes(b.react)) throw new Error(`${where}: beat ${j + 1} has a bad react`);
      if (b.art !== undefined && (typeof b.art !== 'string' || !b.art)) throw new Error(`${where}: beat ${j + 1} has a bad art key`);
      return { move: b.move, ...(b.mirror === true ? { mirror: true } : {}), ...(b.react ? { react: b.react } : {}), ...(b.art ? { art: b.art } : {}) };
    });
    const decoys = Array.isArray(d.decoys) ? d.decoys : [];
    for (const x of decoys) {
      if (typeof x !== 'string' || !known.has(x)) throw new Error(`${where}: decoy "${String(x)}" is an unknown move`);
      if (beats.some((b) => b.move === x)) throw new Error(`${where}: decoy "${x}" is also one of its steps`);
    }
    return { id: d.id, kind: d.kind, number: d.number, name: d.name, belt: d.belt, attack: d.attack ?? null, beats, decoys: [...decoys] };
  });
}

/** True when every step has its real animation: its own (`art`), or its move's (no stand-in). Unready drills are hidden from players. */
export function drillReady(d: DrillDef, moves: readonly DrillMoveDef[]): boolean {
  const byId = new Map(moves.map((m) => [m.id, m]));
  return d.beats.every((b) => !!b.art || byId.get(b.move)?.standIn === false);
}

/** The drill's buttons: its own moves plus decoys, in drill-moves.json order (never the answer order), no repeats. */
export function drillButtons(d: DrillDef, moves: readonly DrillMoveDef[]): DrillMoveDef[] {
  const want = new Set([...d.beats.map((b) => b.move), ...d.decoys]);
  return moves.filter((m) => want.has(m.id));
}

// ---------------------------------------------------------------- playing a drill

/** True when the drill's steps are cut from one filmed performance (every step has its own `art`). */
export const drillFilmed = (d: DrillDef): boolean => d.beats.every((b) => !!b.art);

/** A drill being played. Works exactly like a kata run (kataPractice.ts), without the arrows. */
export interface DrillRun {
  beats: DrillBeat[];
  /** The step being played. Equals beats.length once the drill is done. */
  index: number;
  /** Wrong taps in the whole drill. */
  wrong: number;
  /** Wrong taps on this step (the right button glows from KATA_HINT_AFTER). */
  missesHere: number;
  /** The Hint button was used on this step. */
  hintHere: boolean;
  /** The Hint button was used anywhere in this run: it pays like a run with mistakes and is not a clean run. */
  hinted: boolean;
}

export function newDrillRun(d: DrillDef): DrillRun {
  return { beats: d.beats.map((b) => ({ ...b })), index: 0, wrong: 0, missesHere: 0, hintHere: false, hinted: false };
}

export const drillDone = (r: DrillRun): boolean => r.index >= r.beats.length;

/** The student taps a step button. The right one plays the step and moves on; a wrong one counts. */
export function tapDrillMove(r: DrillRun, move: string): 'ok' | 'wrong' | 'done' {
  if (drillDone(r)) return 'done';
  if (r.beats[r.index].move !== move) {
    r.wrong++;
    r.missesHere++;
    return 'wrong';
  }
  r.index++;
  r.missesHere = 0;
  r.hintHere = false;
  return 'ok';
}

/** The button that glows: after KATA_HINT_AFTER misses on a step, or after the Hint button. */
export function drillHint(r: DrillRun): { move: string } | null {
  if (drillDone(r) || (r.missesHere < KATA_HINT_AFTER && !r.hintHere)) return null;
  return { move: r.beats[r.index].move };
}

/** "Show me the next step": lights it and marks the run hinted. Null once the drill is done. */
export function askDrillHint(r: DrillRun): { move: string } | null {
  if (drillDone(r)) return null;
  r.hintHere = true;
  r.hinted = true;
  return drillHint(r);
}

// ---------------------------------------------------------------- what a student may practise

/**
 * The drills of one kind this student may practise: every belt up to and including the current one (a white belt has
 * kick combo 1 and self-defense #1-5), in number order. Drills with a stand-in move are left out unless
 * `includeUnready` (the testing flag).
 */
export function practiceDrills(drills: readonly DrillDef[], kind: DrillKind, beltIds: readonly string[], currentBelt: string, moves: readonly DrillMoveDef[], includeUnready = false): DrillDef[] {
  const upTo = beltIds.indexOf(currentBelt);
  if (upTo < 0) return [];
  const reached = new Set(beltIds.slice(0, upTo + 1));
  return drills.filter((d) => d.kind === kind && reached.has(d.belt) && (includeUnready || drillReady(d, moves))).sort((a, b) => a.number - b.number);
}

/** The clean-run count key for a drill: "defense:3", "kick:1". */
export const drillCleanKey = (d: DrillDef): string => `${d.kind}:${d.number}`;
