// Three Powers, Task 3: the self-defense power button in a fight (Lightning Slip, Iron Grip, Thunder Throw).
import { describe, expect, it } from 'vitest';
import { MOVEMENT, createWorld, defenseSetup, loadEnemy, loadRoom, stepWorld, type CombatEvent, type DefenseSetup, type PlayerInput, type WorldState } from '../src';
import { testContent } from './load-content';
import bruteData from '../../../content/enemies/brute.json';
import dummyData from '../../../content/enemies/practice-dummy.json';
import keeperData from '../../../content/enemies/floor-keeper.json';
import swarmerData from '../../../content/enemies/swarmer.json';

const content = testContent();
const [slipDef, gripDef, throwDef] = content.abilities.defensePowers;
const brute = loadEnemy(bruteData);
const dummy = loadEnemy(dummyData);
const keeper = loadEnemy(keeperData);
const R = MOVEMENT.playerRadius;
const IDLE: PlayerInput = { kind: 'none' };
const DEFENSE: PlayerInput = { kind: 'none', action: 'defense' };

const room = loadRoom({
  id: 'arena',
  name: 'Arena',
  tiles: ['##############', '#............#', '#............#', '#..P.........#', '#............#', '#............#', '##############'],
  enemies: [{ enemy: 'brute', column: 5, row: 3 }],
});

/** Enemies of this type at these gaps east of the player, one behind the other along the x axis unless `side` is given. */
function arena(defense: DefenseSetup | null, gaps: number[], type = brute, opts: { side?: number[]; health?: number } = {}): WorldState {
  const world = createWorld(room, ['p1'], { enemyTypes: { brute: type, swarmer: loadEnemy(swarmerData) }, player: { maxHealth: 100, power: 10, guard: 0, defense } });
  const p = world.players.p1;
  const base = world.enemies[0];
  world.enemies = gaps.map((gap, i) => ({
    ...base,
    id: `e${i + 1}`,
    health: opts.health ?? 1000,
    pos: { x: p.pos.x + gap + R + type.radius, y: p.pos.y + (opts.side?.[i] ?? 0) },
  }));
  return world;
}

const hitsOn = (events: CombatEvent[], id: string) => events.filter((ev) => ev.kind === 'playerAttack' && ev.move === 'strike' && (ev as unknown as { enemyId: string }).enemyId === id).length;
const press = (w: WorldState) => {
  stepWorld(w, room, { p1: DEFENSE });
  return w.events;
};

describe('Lightning Slip', () => {
  it('lands 2 punches at level 1 and 6 at level 5', () => {
    expect(hitsOn(press(arena(defenseSetup(slipDef, 1), [0.5])), 'e1')).toBe(2);
    expect(hitsOn(press(arena(defenseSetup(slipDef, 5), [0.5])), 'e1')).toBe(6);
  });

  it('slips the hero sideways and makes it safe for 8 ticks', () => {
    const w = arena(defenseSetup(slipDef, 1), [0.5]);
    const before = { ...w.players.p1.pos };
    press(w);
    const p = w.players.p1;
    expect(Math.hypot(p.pos.x - before.x, p.pos.y - before.y)).toBeCloseTo(1.5, 1);
    expect(p.safeTicks).toBe(8);
  });

  it('next to a wall, the hero stays inside the room', () => {
    const w = arena(defenseSetup(slipDef, 5), [0.5]);
    const p = w.players.p1;
    // Row 1 is the top row of floor: the slip (to the left of an enemy to the east, so north) runs into the wall.
    p.pos = { x: p.pos.x, y: 1.5 };
    w.enemies[0].pos.y = 1.5;
    press(w);
    expect(p.pos.y).toBeGreaterThanOrEqual(1 + R - 1e-6);
    expect(p.pos.y).toBeLessThanOrEqual(1.5);
  });
});

describe('safe ticks', () => {
  /** Idles until the brute winds up; returns the tick count after the step where its swing lands. */
  const windup = (w: WorldState): number => {
    for (let i = 0; i < 600 && w.enemies[0].mode !== 'windup'; i++) stepWorld(w, room, { p1: IDLE });
    return w.tick + w.enemies[0].modeTicks;
  };
  const swingDamage = (safe: number): number => {
    // A slip that stays in place and lands no punches, so the brute's swing still covers the hero.
    const still: DefenseSetup = { ...defenseSetup(slipDef, 1), slipTiles: 0, hits: 0 };
    const w = arena(still, [0.3], brute, { health: 5000 });
    const impact = windup(w);
    let dmg = 0;
    while (w.tick <= impact) {
      // Press the slip so the swing lands on the `safe`th tick counting the press tick as the first.
      stepWorld(w, room, { p1: w.tick === impact - safe ? DEFENSE : IDLE });
      for (const ev of w.events) if (ev.kind === 'hit' || ev.kind === 'block') dmg += (ev as { damage: number }).damage;
    }
    return dmg;
  };

  it('a swing during the 8 safe ticks does no damage; on the 9th tick it does', () => {
    expect(swingDamage(1)).toBe(0);
    expect(swingDamage(8)).toBe(0);
    expect(swingDamage(9)).toBeGreaterThan(0);
  });
});

describe('Iron Grip', () => {
  it('holds a normal enemy for 12 ticks at level 1 and 24 at level 5, and it does not attack while held', () => {
    for (const [level, ticks] of [[1, 12], [5, 24]] as const) {
      const w = arena(defenseSetup(gripDef, level), [0.3], brute, { health: 5000 });
      press(w);
      const e = w.enemies[0];
      expect(e.mode).toBe('stagger');
      expect(e.held).toBe(true);
      // Held from the press tick until it lets go.
      let held = 1;
      while (e.mode === 'stagger' && held < 100) {
        stepWorld(w, room, { p1: IDLE });
        if (e.mode === 'stagger') {
          held++;
          expect(w.events.some((ev) => ev.kind === 'hit' || ev.kind === 'telegraph')).toBe(false);
        }
      }
      // The press tick's own enemy step already counted one tick off the hold.
      expect(held).toBe(ticks - 1);
    }
  });

  it('a boss or an elite takes the hit but is not held', () => {
    const boss = arena(defenseSetup(gripDef, 5), [0.3], keeper, { health: 5000 });
    const bossMode = boss.enemies[0].mode;
    expect(hitsOn(press(boss), 'e1')).toBe(1);
    expect(boss.enemies[0].mode).toBe(bossMode);
    expect(boss.enemies[0].held).toBeFalsy();

    const elite = arena(defenseSetup(gripDef, 5), [0.3], brute, { health: 5000 });
    elite.enemies[0].elite = 'swift';
    const eliteMode = elite.enemies[0].mode;
    const hp = elite.enemies[0].health;
    press(elite);
    expect(elite.enemies[0].health).toBeLessThan(hp);
    expect(elite.enemies[0].mode).toBe(eliteMode);
  });
});

describe('Thunder Throw', () => {
  it('throws a throwable enemy down for 30 ticks', () => {
    const w = arena(defenseSetup(throwDef, 1), [0.3], brute, { health: 5000 });
    const ev = press(w);
    expect(w.enemies[0].mode).toBe('thrown');
    // Down from the press tick until it gets up.
    let down = 1;
    while (w.enemies[0].mode === 'thrown' && down < 100) {
      stepWorld(w, room, { p1: IDLE });
      if (w.enemies[0].mode === 'thrown') down++;
    }
    expect(down).toBe(29);
    expect(ev.some((x) => x.kind === 'thrown')).toBe(true);
  });

  it('the landing hits a second enemy 1.5 tiles away at level 5 but not at level 1', () => {
    for (const [level, shaken] of [[1, false], [5, true]] as const) {
      // A dummy target (it is not thrown, so it stays put) and a second dummy 1.5 tiles south of it.
      const w = arena(defenseSetup(throwDef, level), [0.3, 0.3], dummy, { side: [0, 1.5 + 2 * dummy.radius], health: 5000 });
      const ev = press(w);
      expect(hitsOn(ev, 'e1')).toBe(1);
      expect(hitsOn(ev, 'e2') > 0).toBe(shaken);
    }
  });

  it('throws any enemy that is not a boss or an elite, not only brutes and swarmers', () => {
    expect(dummy.throwable).not.toBe(true);
    const w = arena(defenseSetup(throwDef, 1), [0.3], dummy, { health: 5000 });
    press(w);
    expect(w.enemies[0].mode).toBe('thrown');
  });

  it('an elite is only hit, never thrown', () => {
    const w = arena(defenseSetup(throwDef, 5), [0.3], brute, { health: 5000 });
    w.enemies[0].elite = 'swift';
    const mode = w.enemies[0].mode;
    expect(hitsOn(press(w), 'e1')).toBe(1);
    expect(w.enemies[0].mode).toBe(mode);
  });

  it('a boss is only hit, never thrown', () => {
    const w = arena(defenseSetup(throwDef, 5), [0.3], keeper, { health: 5000 });
    const mode = w.enemies[0].mode;
    expect(hitsOn(press(w), 'e1')).toBe(1);
    expect(w.enemies[0].mode).toBe(mode);
  });
});

describe('every self-defense power', () => {
  it('with no enemy within 1.5 tiles, it still plays and starts its recharge', () => {
    const w = arena(defenseSetup(gripDef, 1), [4]);
    const ev = press(w);
    const used = ev.find((x) => x.kind === 'defensePower') as { id: string; level: number; enemyId: string | null } | undefined;
    expect(used).toMatchObject({ id: 'iron-grip', level: 1, enemyId: null });
    expect(w.players.p1.defenseCooldown).toBe(320);
    expect(hitsOn(ev, 'e1')).toBe(0);
  });

  it('pressing again during the recharge does nothing', () => {
    const w = arena(defenseSetup(slipDef, 1), [0.5]);
    press(w);
    for (let i = 0; i < 30; i++) stepWorld(w, room, { p1: IDLE });
    expect(press(w).some((x) => x.kind === 'defensePower')).toBe(false);
  });

  it('a player with no power has no button: pressing does nothing', () => {
    const w = arena(null, [0.5]);
    expect(press(w).some((x) => x.kind === 'defensePower')).toBe(false);
  });

  it('the same inputs and seed give the same world twice', () => {
    const run = () => {
      const w = arena(defenseSetup(throwDef, 3), [0.3, 0.6], brute, { side: [0, 1], health: 5000 });
      for (let i = 0; i < 120; i++) stepWorld(w, room, { p1: i % 40 === 0 ? DEFENSE : IDLE });
      return JSON.stringify(w);
    };
    expect(run()).toBe(run());
  });
});
