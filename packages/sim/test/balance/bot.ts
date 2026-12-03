// A computer player for balance testing (not part of the game). It plays like a
// decent student: it notices a telegraph a moment late, presses Counter with some
// timing error, runs from brutes, picks off swarmers, punishes winded brutes, and
// dashes out of attacks it can't counter. Two styles can be compared:
//   'smart' - plays as above
//   'stand' - walks up to the nearest enemy and counters everything
//   'masher' - a 6-year-old who never Counters: walks at the nearest enemy and Strikes
//              when it can. With Sensei's guide on, it taps Counter only while the game
//              holds still and the button pulses.
//   'kid'    - B-MASHER-c: plays like the masher, but on an independent 12% of ticks presses
//              Counter or Strike (50/50) at a random living enemy, like a young player who
//              presses every button.
// It uses its own seeded random numbers, so results repeat exactly.

import type { CounterHintRules, EliteKind, StanceDef } from '../../src';
import {
  COMBAT,
  MOVEMENT,
  TICKS_PER_SECOND,
  GUIDE_DONE,
  activeDoorSlots,
  lidUp,
  attackCovers,
  chooseInsight,
  counterWindowTicks,
  createRng,
  createRunWorld,
  currentAttack,
  currentRoom,
  distance,
  isWallTile,
  nextFloat,
  pick,
  startRun,
  stepWorld,
  updateRun,
  type Content,
  type Difficulty,
  type EnemyState,
  type PlayerInput,
  type PlayerState,
  type Rng,
  type Room,
  type RunState,
  type Vec2,
  type WorldState,
} from '../../src';

export type Style = 'smart' | 'stand' | 'masher' | 'kid';

/** B-MASHER-c: share of ticks on which the kid bot presses a random button. */
export const KID_RANDOM_PRESS = 0.12;

export interface Skill {
  /** Ticks after a telegraph starts before the bot reacts. */
  reactTicks: number;
  /** Spread of Counter timing error, in ticks (about 68% of presses land within this). */
  timingSd: number;
}

/** R-CHALLENGE P5: the pattern answers, switchable so tests can measure them. */
export const PATTERN_ANSWERS = { stepOutOfLanding: true, holdStrikeForSecondHit: true };

export const SKILLS: Record<string, Skill> = {
  // Roughly: a sharp teen, a typical 10-12 year old, a younger or newer player.
  sharp: { reactTicks: 4, timingSd: 1.5 },
  typical: { reactTicks: 6, timingSd: 2.5 },
  novice: { reactTicks: 8, timingSd: 4 },
};

export interface RoomStats {
  roomId: string;
  /** Elite in the room, if any (S1 #3). */
  elite?: EliteKind | null;
  kind: string;
  ticks: number;
  damage: number;
  perfects: number;
  blocks: number;
  hits: number;
  /** Strikes the player landed. */
  strikes: number;
  /** R-STANCE-READY-NUM: damage the player's attacks dealt, and enemies they defeated. */
  dealt: number;
  kos: number;
  died: boolean;
  /** Average number of enemies within 2.5 tiles of the player while fighting. */
  crowd: number;
  /** Highest number of enemies within 2.5 tiles at once. */
  peakCrowd: number;
  winded: number;
  grade: string | null;
  /** B-T3-TUNE-2c: rules ticks spent in boss phase pauses (not in `ticks`, which stops during them). */
  holdTicks?: number;
  /** L-PREMIUM-b: Counter tips shown (only when playRun gets hint rules). */
  hints?: number;
  /** R-INSIGHT-BAL-a P5: Health lost to landing-circle swings (Hits and Blocks), from the swing's own event damage. */
  landingDamage?: number;
  /** R-INSIGHT-BAL-a P5: Health lost to the room's first landing-circle swing (0 if it missed or was Countered; unset if the room had none). */
  landingFirst?: number;
}

export interface RunStats {
  won: boolean;
  ticks: number;
  rooms: RoomStats[];
  items: number;
}

function gauss(rng: Rng): number {
  return Math.sqrt(-2 * Math.log(nextFloat(rng) + 1e-9)) * Math.cos(2 * Math.PI * nextFloat(rng));
}

interface Plan {
  enemyId: string;
  impact: number;
  noticeAt: number;
  press: number;
  action: 'counter' | 'dash' | 'dodge';
}

/** Plays one room until it's left (door, defeat, or time limit). */
/** Chooses an Insight from the offered ids. The default is a random one (tests may pass a deliberate picker). */
export type InsightPicker = (run: RunState, choices: string[]) => string;

export function playRoom(content: Content, run: RunState, world: WorldState, room: Room, style: Style, skill: Skill, rng: Rng, onTick?: (world: WorldState) => void, pickInsight?: InsightPicker): RoomStats {
  const p = world.players.p1;
  const plans = new Map<string, Plan>();
  const stats: RoomStats = { roomId: room.id, kind: room.kind, ticks: 0, damage: 0, perfects: 0, blocks: 0, hits: 0, strikes: 0, dealt: 0, kos: 0, died: false, crowd: 0, peakCrowd: 0, winded: 0, grade: null };
  let crowdSum = 0;
  let crowdN = 0;
  // Enemies whose current attack is a landing circle, read at the end of each tick (the attack index moves on inside a swing's own tick).
  let landers = new Set<string>();
  let firstLandingTick = -1;
  const limit = 20 * 60 * 6;
  for (let t = 0; t < limit && run.status === 'playing'; t++) {
    if (run.insightChoices) chooseInsight(run, pickInsight ? pickInsight(run, run.insightChoices) : pick(rng, run.insightChoices));
    const input = decide(world, room, run, style, skill, rng, plans);
    stepWorld(world, room, { p1: input });
    onTick?.(world);
    for (const ev of world.events) {
      if (ev.kind === 'enemySwing' && landers.has(ev.enemyId) && firstLandingTick < 0) {
        firstLandingTick = world.tick;
        stats.landingFirst = 0;
      }
      if ((ev.kind === 'hit' || ev.kind === 'block') && landers.has(ev.enemyId)) {
        stats.landingDamage = (stats.landingDamage ?? 0) + ev.damage;
        if (world.tick === firstLandingTick) stats.landingFirst = (stats.landingFirst ?? 0) + ev.damage;
      }
      if (ev.kind === 'perfectCounter') stats.perfects++;
      if (ev.kind === 'block') stats.blocks++;
      if (ev.kind === 'hit') stats.hits++;
      if (ev.kind === 'playerAttack' && ev.move === 'strike') stats.strikes++;
      if (ev.kind === 'playerAttack') { stats.dealt += ev.damage; if (ev.defeated) stats.kos++; }
      if (ev.kind === 'winded') stats.winded++;
      if (ev.kind === 'counterHint') stats.hints = (stats.hints ?? 0) + 1;
      if (ev.kind === 'phaseHold') stats.holdTicks = (stats.holdTicks ?? 0) + ev.ticks;
    }
    const alive = world.enemies.filter((e) => e.mode !== 'defeated');
    if (alive.length > 0) {
      const near = alive.filter((e) => distance(e.pos, p.pos) <= 2.5).length;
      crowdSum += near;
      crowdN++;
      stats.peakCrowd = Math.max(stats.peakCrowd, near);
    }
    const evs = updateRun(content, run, world);
    for (const ev of evs) if (ev.kind === 'graded') stats.grade = ev.result.grade;
    if (evs.some((e) => e.kind === 'nextRoom' || e.kind === 'runOver')) break;
    landers = new Set(world.enemies.filter((e) => e.def.attacks.length > 0 && currentAttack(e).landing === true).map((e) => e.id));
  }
  stats.ticks = world.progress.ticks;
  stats.damage = world.progress.damageTaken;
  stats.died = p.out || run.status === 'lost';
  stats.crowd = crowdN ? crowdSum / crowdN : 0;
  return stats;
}

function decide(world: WorldState, room: Room, run: RunState, style: Style, skill: Skill, rng: Rng, plans: Map<string, Plan>): PlayerInput {
  const p = world.players.p1;
  const now = world.tick;
  const alive = world.enemies.filter((e) => e.mode !== 'defeated');
  // Loom Keeper (and the Hearth Cook's lid): while called helpers are up, a lidded boss can't be hurt, so go for the helpers.
  const lidded = lidUp(world);
  const goals = lidded ? alive.filter((e) => !e.def.lidWhileHelpers) : alive;
  const prog = world.progress;

  // Room done: open the chest, use the shrine, pick a door.
  if (alive.length === 0) {
    if (room.shrine && !prog.shrineUsed && p.health < p.maxHealth * 0.9) return { kind: 'moveTo', ...room.shrine };
    if (room.chest && prog.cleared && !prog.chestOpened) return { kind: 'moveTo', ...room.chest };
    if (prog.doorsOpen) {
      const slots = activeDoorSlots(room, run.doors.length);
      const want = chooseDoor(run, p, rng);
      return { kind: 'moveTo', ...room.doors[slots[want]] };
    }
    if (room.shrine && !prog.shrineUsed) return { kind: 'moveTo', ...room.shrine };
    return { kind: 'none' };
  }

  // Sensei holds the game still with Counter pulsing: every style taps it.
  if (world.guide?.waiting) return { kind: 'none', action: 'counter' };
  if (style === 'kid' && nextFloat(rng) < KID_RANDOM_PRESS) {
    const t = pick(rng, alive);
    return { ...approach(p, t), action: nextFloat(rng) < 0.5 ? 'counter' : 'strike' };
  }
  // The KATA button, once ready, when enemies are close (a kid or masher presses it for one; a smart player waits for two).
  // Three Powers: Kick Rush charges forward, so an enemy within its charge counts as close.
  const kataReach = p.kataMove ? (p.kataMove.shape === 'rush' ? p.kataMove.rushTiles ?? 0 : p.kataMove.radius) : 0;
  const kataNear = p.kataMove ? alive.filter((e) => distance(p.pos, e.pos) - e.def.radius - 0.42 <= kataReach).length : 0;
  // Three Powers: the self-defense button, once ready, when an enemy is within 1.5 tiles (kid and masher always;
  // a smart player only when that enemy is winding up).
  const defenseNear = p.defense && p.defenseCooldown === 0 ? alive.filter((e) => distance(p.pos, e.pos) - e.def.radius - 0.42 <= 1.5) : [];
  if ((style === 'masher' || style === 'kid') && defenseNear.length > 0) return { ...approach(p, nearest(p.pos, goals.length ? goals : alive)!), action: 'defense' };
  if ((style === 'masher' || style === 'kid') && p.kataMove && p.kataCooldown === 0 && kataNear >= 1) return { ...approach(p, nearest(p.pos, goals.length ? goals : alive)!), action: 'kata' };
  if (style === 'masher' || style === 'kid') {
    const t = nearest(p.pos, goals.length ? goals : alive)!;
    const near = distance(p.pos, t.pos) - t.def.radius - 0.42 <= COMBAT.strike.reach;
    const move = approach(p, t);
    return near && p.focus >= COMBAT.strike.focusCost ? { ...move, action: 'strike' } : move;
  }

  // 1. Notice attacks aimed at us and plan a response.
  for (const e of alive) {
    if (e.mode !== 'windup' || !e.attackCenter) continue;
    const impact = now + e.modeTicks - 1;
    const key = `${e.id}@${impact}`;
    if (plans.has(key)) continue;
    const startedAt = impact - e.windupTotal + 1;
    const w = counterWindowTicks(world, p);
    const ideal = impact - Math.floor(w / 2);
    plans.set(key, { enemyId: e.id, impact, noticeAt: startedAt + skill.reactTicks, press: Math.round(ideal + gauss(rng) * skill.timingSd), action: 'counter' });
  }
  for (const [k, pl] of plans) if (pl.impact < now) plans.delete(k);

  const covering = (e: EnemyState) => e.mode === 'windup' && attackCovers(e, p.pos, 0.3);
  /** Loom Keeper: which way is out of a thread (straight off it, toward the room's middle) or a cloth (toward the bright side). */
  const outOf = (e: EnemyState): Vec2 => {
    const a = e.attackArea!;
    if (a.kind === 'cloth') return { x: -a.side, y: 0 };
    if (a.axis === 'x') return { x: 0, y: p.pos.y < room.height / 2 ? 1 : -1 };
    return { x: p.pos.x < room.width / 2 ? 1 : -1, y: 0 };
  };
  const active = [...plans.values()]
    .filter((pl) => pl.noticeAt <= now)
    .filter((pl) => {
      const e = alive.find((x) => x.id === pl.enemyId);
      return e && covering(e);
    })
    .sort((a, b) => a.impact - b.impact);

  // Two hits landing close together: one Counter can't cover both, so get out.
  let action: PlayerInput['action'];
  let escape: Vec2 | null = null;
  if (active.length > 0) {
    const first = active[0];
    const second = active[1];
    const overlap = second && second.impact - first.impact < 8;
    const firstEnemy = alive.find((x) => x.id === first.enemyId)!;
    const dashOnly = currentAttack(firstEnemy).counterable === false;
    // R-CHALLENGE P5: a landing circle (Challenge patterns only): a typical player steps out of it
    // when they can clear its edge in time (with their reaction time spare); otherwise, and for a
    // sharp player, it is Countered as before. Novice play is unchanged.
    const landing = currentAttack(firstEnemy).landing === true && skill === SKILLS.typical && PATTERN_ANSWERS.stepOutOfLanding;
    const toEdge = landing ? currentAttack(firstEnemy).areaRadius + 0.3 - distance(p.pos, firstEnemy.attackCenter!) : 0;
    const stepOut = landing && toEdge / (MOVEMENT.speedTilesPerSecond / TICKS_PER_SECOND) + skill.reactTicks < first.impact - now;
    if (stepOut && now >= first.noticeAt) {
      escape = awayFrom(p.pos, [firstEnemy.attackCenter!], room);
    } else if (dashOnly && firstEnemy.attackArea && now >= first.noticeAt) {
      // Loom Keeper: step (or dash) off the thread, or out from under the cloth.
      escape = outOf(firstEnemy);
      if (p.dashCooldown === 0) action = 'dash';
    } else if (dashOnly && now >= first.noticeAt && p.dashCooldown === 0) {
      // B-T3: can't be Countered or blocked (rolling pin), so dash out.
      escape = awayFrom(p.pos, [firstEnemy.attackCenter!], room);
      action = 'dash';
    } else if (dashOnly) {
      escape = awayFrom(p.pos, [firstEnemy.attackCenter!], room);
    } else if (overlap && now >= second.noticeAt && p.dashCooldown === 0) {
      // Dash away from the danger areas.
      escape = awayFrom(p.pos, active.map((pl) => alive.find((x) => x.id === pl.enemyId)!.attackCenter!), room);
      action = 'dash';
    } else if (now >= first.press && p.guardTicks === 0 && p.counterLockout === 0 && p.dashTicks === 0) {
      action = 'counter';
    } else if (now >= first.press && p.counterLockout > 0) {
      // Can't Counter right now: try to step out.
      escape = awayFrom(p.pos, [alive.find((x) => x.id === first.enemyId)!.attackCenter!], room);
    }
  }

  // Three Powers: the self-defense power answers a wind-up close by, when nothing more urgent is planned.
  if (!action && p.guardTicks === 0 && defenseNear.some((e) => e.mode === 'windup')) action = 'defense';
  // KATA when two or more enemies are close and nothing more urgent is planned.
  if (!action && p.kataMove && p.kataCooldown === 0 && p.guardTicks === 0 && kataNear >= 2) action = 'kata';

  // 2. Strike when it helps.
  // R-CHALLENGE P5: between the two hits of a double hit, keep Counter ready instead of Striking.
  const secondComing = PATTERN_ANSWERS.holdStrikeForSecondHit && skill !== SKILLS.novice && alive.some((e) => e.followUpStage === 1);
  if (!action && !secondComing && p.focus >= COMBAT.strike.focusCost && p.guardTicks === 0) {
    const t = nearest(p.pos, goals.length ? goals : alive);
    if (t && distance(p.pos, t.pos) - t.def.radius - 0.42 <= COMBAT.strike.reach && (style === 'stand' || t.shieldUp || t.mode === 'winded' || t.mode === 'stagger' || p.focus >= 60)) {
      action = 'strike';
    }
  }

  // 3. Move.
  let move: PlayerInput = { kind: 'none' };
  if (escape) {
    move = { kind: 'stick', x: escape.x, y: escape.y };
  } else if (p.guardTicks === 0) {
    move = style === 'stand' ? approach(p, nearest(p.pos, goals.length ? goals : alive)!) : smartMove(p, goals.length ? goals : alive, room);
  }
  return action ? { ...move, action } : move;
}

function chooseDoor(run: RunState, p: PlayerState, rng: Rng): number {
  const d = run.doors;
  const low = p.health < p.maxHealth * 0.5;
  const order = low ? ['rest', 'treasure', 'battle', 'challenge', 'boss', 'home'] : ['battle', 'challenge', 'treasure', 'rest', 'boss', 'home'];
  // A little randomness, like a real player.
  if (!low && nextFloat(rng) < 0.35) return Math.floor(nextFloat(rng) * d.length);
  for (const k of order) {
    const i = d.indexOf(k as never);
    if (i >= 0) return i;
  }
  return 0;
}

function nearest(pos: Vec2, list: EnemyState[]): EnemyState | undefined {
  let best: EnemyState | undefined;
  let bd = Infinity;
  for (const e of list) {
    const d = distance(pos, e.pos);
    if (d < bd) {
      bd = d;
      best = e;
    }
  }
  return best;
}

function approach(p: PlayerState, t: EnemyState): PlayerInput {
  const gap = distance(p.pos, t.pos) - t.def.radius - 0.42;
  if (gap <= 0.35) return { kind: 'none' };
  return { kind: 'moveTo', x: t.pos.x, y: t.pos.y };
}

const isHeavy = (e: EnemyState) => !!e.def.winded || e.def.boss;

function smartMove(p: PlayerState, alive: EnemyState[], room: Room): PlayerInput {
  const heavy = alive.filter((e) => isHeavy(e) && e.mode !== 'winded');
  const light = alive.filter((e) => !isHeavy(e));
  const winded = alive.filter((e) => e.mode === 'winded' || (e.mode === 'stagger' && isHeavy(e)));
  // Punish a winded or staggered heavy enemy if it's close.
  const w = nearest(p.pos, winded);
  if (w && distance(p.pos, w.pos) < 5) return approach(p, w);
  // Keep away from heavy enemies while light ones are left.
  const h = nearest(p.pos, heavy);
  if (h && light.length > 0 && distance(p.pos, h.pos) < 3.2 && !h.def.boss) {
    const dir = awayFrom(p.pos, [h.pos], room);
    return { kind: 'stick', x: dir.x, y: dir.y };
  }
  const target = nearest(p.pos, light.length > 0 ? light : alive)!;
  return approach(p, target);
}

/** A direction away from some points, steering clear of walls. */
function awayFrom(pos: Vec2, from: Vec2[], room: Room): Vec2 {
  let x = 0;
  let y = 0;
  for (const f of from) {
    const dx = pos.x - f.x;
    const dy = pos.y - f.y;
    const d = Math.hypot(dx, dy) || 1;
    x += dx / d;
    y += dy / d;
  }
  // Wall repulsion: look around and push away from nearby walls.
  for (let a = 0; a < 16; a++) {
    const ang = (a / 16) * Math.PI * 2;
    for (const r of [0.9, 1.6]) {
      const cx = pos.x + Math.cos(ang) * r;
      const cy = pos.y + Math.sin(ang) * r;
      if (isWallTile(room, Math.floor(cx), Math.floor(cy))) {
        x -= Math.cos(ang) * (r < 1 ? 0.9 : 0.4);
        y -= Math.sin(ang) * (r < 1 ? 0.9 : 0.4);
      }
    }
  }
  const d = Math.hypot(x, y);
  if (d < 0.2) return { x: 0, y: 1 };
  return { x: x / d, y: y / d };
}

/** Plays a whole run. */
export function playRun(content: Content, seed: number, style: Style, skill: Skill, difficulty: Difficulty = 'standard', base: { maxHealth: number; power: number; guard: number; stances?: StanceDef[] } = { maxHealth: 100, power: 10, guard: 0 }, guideStep?: number, elites: { tier?: number; forcedElite?: EliteKind } = {}, hintRules?: CounterHintRules): RunStats {
  const run = startRun(content, { seed, dryRuns: 0, difficulty, ...elites });
  const rng = createRng(seed * 7919 + 13);
  const rooms: RoomStats[] = [];
  let ticks = 0;
  while (run.status === 'playing' && rooms.length < 20) {
    const room = currentRoom(content, run);
    const world = createRunWorld(content, run, base, [], difficulty, guideStep, hintRules);
    const elite = run.elites[0]?.kind ?? null;
    const played = playRoom(content, run, world, room, style, skill, rng);
    played.elite = elite;
    rooms.push(played);
    if (guideStep !== undefined) guideStep = world.guide?.step ?? GUIDE_DONE;
    ticks += world.tick;
  }
  return { won: run.status === 'cleared', ticks, rooms, items: run.loot.length };
}
