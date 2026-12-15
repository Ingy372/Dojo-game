// Beta tracking (Dec 15, Jay: "add what you need to accurately track the play test"): how each room was
// fought. The fight screen hands every fight event to fightNote(); this file only counts. The counts go on
// the room and knockout notes (trackRun.ts), so we can tell an unfair room from an unused button.
// Counts, seconds and ids only: no Power Rating, no names.

import { TICKS_PER_SECOND } from '@dojo/sim';

export interface FightStats {
  /** COUNTER taps. */
  taps: number;
  /** Perfect Counters landed. */
  perfects: number;
  /** Attacks blocked (COUNTER outside the window: half damage). */
  blocks: number;
  /** Attacks that landed in full. */
  hits: number;
  /** Kicks (Strikes) that landed, kicks refused (no Focus or no target), and dashes. */
  strikes: number;
  refused: number;
  dashes: number;
  /** Kata, self-defense and Virtue buttons used. */
  powers: number;
  /** Tutorial stones that caught the hero. */
  stumbles: number;
  /** Lowest health reached, as a percent of full health. */
  low: number;
  /** The wave the room had reached. */
  wave: number;
  /** The kind of enemy whose attack landed last (blocked or in full). */
  by: string;
  /** The tick the room started on, and the last tick seen. */
  startTick: number;
  lastTick: number;
  /** Frames per second: samples, their sum and the lowest. */
  fpsN: number;
  fpsSum: number;
  fpsLow: number;
}

function fresh(tick: number): FightStats {
  return { taps: 0, perfects: 0, blocks: 0, hits: 0, strikes: 0, refused: 0, dashes: 0, powers: 0, stumbles: 0, low: 100, wave: 1, by: '', startTick: tick, lastTick: tick, fpsN: 0, fpsSum: 0, fpsLow: 0 };
}

/** One set of counts per room of the climb (by room number), so a room's counts are still there when its note is written. */
const rooms = new Map<number, FightStats>();
let current: FightStats | null = null;
let currentRoom = -1;
let lastFpsAt = 0;

/** The world's few facts this file reads (kept loose so the fight screen can pass its world as it is). */
interface WorldLike {
  tick: number;
  players: Record<string, { health: number; maxHealth: number } | undefined>;
  enemies: ReadonlyArray<{ id: string; def: { id: string } }>;
}

/** A room began (also after a reload in the middle of a room: its counts start again). */
export function fightRoomStart(room: number, tick: number): void {
  if (room === 0) rooms.clear();
  current = fresh(tick);
  currentRoom = room;
  rooms.set(room, current);
  lastFpsAt = 0;
}

/** One fight event from the rules. Never throws: tracking must not get in the game's way. */
export function fightNote(ev: { kind: string } & Record<string, unknown>, world: WorldLike, me: string): void {
  const s = current;
  if (!s) return;
  try {
    s.lastTick = world.tick;
    const mine = ev.playerId === undefined || ev.playerId === me;
    switch (ev.kind) {
      case 'counterPressed':
        if (mine) s.taps++;
        break;
      case 'perfectCounter':
        if (mine) s.perfects++;
        break;
      case 'block':
      case 'hit': {
        if (!mine) break;
        if (ev.kind === 'block') s.blocks++;
        else s.hits++;
        s.by = world.enemies.find((e) => e.id === ev.enemyId)?.def.id ?? s.by;
        const p = world.players[me];
        if (p && p.maxHealth > 0) s.low = Math.max(0, Math.min(s.low, Math.round((p.health / p.maxHealth) * 100)));
        break;
      }
      case 'playerAttack':
        if (mine && ev.move === 'strike') s.strikes++;
        break;
      case 'openingFinisher':
        if (mine) s.strikes++;
        break;
      case 'strikeRefused':
        if (mine) s.refused++;
        break;
      case 'dash':
        if (mine) s.dashes++;
        break;
      case 'kataMove':
      case 'defensePower':
      case 'virtue':
        if (mine) s.powers++;
        break;
      case 'stumble':
        if (mine) s.stumbles++;
        break;
      case 'wave':
        if (typeof ev.wave === 'number') s.wave = ev.wave;
        break;
      case 'playerDown':
        if (mine) s.low = 0;
        break;
    }
  } catch {
    // Never in the game's way.
  }
}

/** A frames-per-second reading (the fight screen calls this every frame; one sample a second is kept). */
export function fightFps(fps: number, nowMs: number): void {
  const s = current;
  if (!s || nowMs - lastFpsAt < 1000 || !Number.isFinite(fps) || fps <= 0) return;
  // The first second of a room is still loading and fading in.
  if (lastFpsAt === 0) {
    lastFpsAt = nowMs;
    return;
  }
  lastFpsAt = nowMs;
  s.fpsN++;
  s.fpsSum += fps;
  s.fpsLow = s.fpsLow === 0 ? fps : Math.min(s.fpsLow, fps);
}

/** A room's counts, as fields for its note. Empty when the room was never seen (a reload, or a room with no fight screen). */
export function fightFields(room: number): Record<string, number | string> {
  const s = rooms.get(room);
  if (!s) return {};
  const out: Record<string, number | string> = { taps: s.taps, blocks: s.blocks, hits: s.hits, strikes: s.strikes, dashes: s.dashes, low: s.low };
  if (s.refused > 0) out.refused = s.refused;
  if (s.powers > 0) out.powers = s.powers;
  if (s.stumbles > 0) out.stumbles = s.stumbles;
  if (s.fpsN > 0) {
    out.fps = Math.round(s.fpsSum / s.fpsN);
    out.fpsLow = Math.round(s.fpsLow);
  }
  return out;
}

/** The room being fought now, for a knockout note or for "where did they stop". Null outside a fight. */
export function fightNow(): { room: number; secs: number; wave: number; by: string; perfects: number; stats: Record<string, number | string> } | null {
  const s = current;
  if (!s) return null;
  return { room: currentRoom, secs: Math.round((s.lastTick - s.startTick) / TICKS_PER_SECOND), wave: s.wave, by: s.by, perfects: s.perfects, stats: fightFields(currentRoom) };
}

/** The fight screen closed (the climb ended or the player went home). */
export function fightEnd(): void {
  current = null;
  currentRoom = -1;
}
