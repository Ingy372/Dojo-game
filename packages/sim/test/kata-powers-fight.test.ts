// Three Powers, Task 4: the kata powers Kick Rush (replaces Four Corners) and Breaker Punch (Iron Wall renamed).
import { describe, expect, it } from 'vitest';
import { MOVEMENT, buildTraining, characterSetup, createWorld, emptyLoadout, loadEnemy, loadFeed, loadKataSignatures, loadRoom, newProfile, resolveKataSignatureId, stepWorld, type CombatEvent, type KataSignatureSetup, type PlayerInput, type WorldState } from '../src';
import { testContent } from './load-content';
import bruteData from '../../../content/enemies/brute.json';
import dummyData from '../../../content/enemies/practice-dummy.json';
import green from '../../../fixtures/4-green-belt.json';

const content = testContent();
const defs = content.abilities.kataSignatures;
const brute = loadEnemy(bruteData);
const dummy = loadEnemy(dummyData);
const R = MOVEMENT.playerRadius;
const IDLE: PlayerInput = { kind: 'none' };
const KATA: PlayerInput = { kind: 'none', action: 'kata' };
const room = loadRoom({
  id: 'arena',
  name: 'Arena',
  tiles: ['##############', '#............#', '#............#', '#..P.........#', '#............#', '#............#', '##############'],
  enemies: [{ enemy: 'brute', column: 9, row: 3 }],
});

/** The kata move's fight setup as the game builds it for a green belt who picked it. */
const setupOf = (id: string): KataSignatureSetup => {
  const feed = loadFeed(green);
  const t = buildTraining(feed, content.abilities, { ms: Date.parse(feed.asOf), weekday: 3 });
  const profile = { ...newProfile(), loadout: { ...emptyLoadout(), kata: id } };
  const move = characterSetup(profile, t, content.abilities).kataMove;
  expect(move?.id).toBe(id);
  return move!;
};

/** Enemies at these offsets (tiles, from the hero's center), facing east. */
function arena(move: KataSignatureSetup, at: { x: number; y: number }[], type = dummy): WorldState {
  const world = createWorld(room, ['p1'], { enemyTypes: { brute: type }, player: { maxHealth: 100, power: 10, guard: 0, kataMove: move } });
  const p = world.players.p1;
  p.facing = { x: 1, y: 0 };
  const base = world.enemies[0];
  world.enemies = at.map((o, i) => ({ ...base, id: `e${i + 1}`, health: 5000, pos: { x: p.pos.x + o.x, y: p.pos.y + o.y } }));
  return world;
}
const hitsOn = (events: CombatEvent[], id: string) => events.filter((ev) => ev.kind === 'playerAttack' && ev.move === 'strike' && (ev as unknown as { enemyId: string }).enemyId === id).length;

describe('Kick Rush', () => {
  it('charges the hero 3 tiles forward in an open room', () => {
    const w = arena(setupOf('kick-rush'), [{ x: 0, y: 2.5 }]);
    const x0 = w.players.p1.pos.x;
    stepWorld(w, room, { p1: KATA });
    expect(w.players.p1.pos.x - x0).toBeCloseTo(3, 1);
  });

  it('stops short at a wall and stays inside the room', () => {
    const w = arena(setupOf('kick-rush'), [{ x: 0, y: 2.5 }]);
    const p = w.players.p1;
    p.pos = { x: 11.5, y: p.pos.y };
    stepWorld(w, room, { p1: KATA });
    expect(p.pos.x).toBeLessThanOrEqual(13 - R + 1e-6);
    expect(p.pos.x).toBeGreaterThan(11.5);
  });

  it('hits an enemy on the path 3 times and one 2 tiles to the side not at all', () => {
    const w = arena(setupOf('kick-rush'), [{ x: 2, y: 0 }, { x: 2, y: 2 }]);
    stepWorld(w, room, { p1: KATA });
    expect(hitsOn(w.events, 'e1')).toBe(3);
    expect(hitsOn(w.events, 'e2')).toBe(0);
  });

  it('with nothing in the path, it still plays and starts its recharge', () => {
    const w = arena(setupOf('kick-rush'), [{ x: 0, y: 2.5 }]);
    stepWorld(w, room, { p1: KATA });
    expect(w.events.some((ev) => ev.kind === 'kataMove')).toBe(true);
    expect(w.players.p1.kataCooldown).toBe(440);
  });
});

describe('Breaker Punch', () => {
  it('hits everyone within 1.6 tiles and no one further', () => {
    const near = 1.5 + R + dummy.radius;
    const far = 1.8 + R + dummy.radius;
    const w = arena(setupOf('breaker-punch'), [{ x: near, y: 0 }, { x: -far, y: 0 }]);
    stepWorld(w, room, { p1: KATA });
    expect(hitsOn(w.events, 'e1')).toBe(1);
    expect(hitsOn(w.events, 'e2')).toBe(0);
  });

  it('guards for 10 ticks: a swing in that time does no damage, one after it does', () => {
    // The real punch knocks the brute back and stuns it, which would cancel its swing; this copy keeps
    // only the guard, so the brute's swing still comes.
    const guardOnly: KataSignatureSetup = { ...setupOf('breaker-punch'), radius: 0 };
    const swing = (safe: number): number => {
      const w = createWorld(room, ['p1'], { enemyTypes: { brute }, player: { maxHealth: 100, power: 1, guard: 0, kataMove: guardOnly } });
      const e = w.enemies[0];
      e.health = 50000;
      e.pos = { x: w.players.p1.pos.x + 0.3 + R + brute.radius, y: w.players.p1.pos.y };
      for (let i = 0; i < 600 && e.mode !== 'windup'; i++) stepWorld(w, room, { p1: IDLE });
      const impact = w.tick + e.modeTicks;
      let dmg = 0;
      while (w.tick <= impact) {
        stepWorld(w, room, { p1: w.tick === impact - safe ? KATA : IDLE });
        for (const ev of w.events) if (ev.kind === 'hit' || ev.kind === 'block') dmg += (ev as { damage: number }).damage;
      }
      return dmg;
    };
    expect(swing(1)).toBe(0);
    expect(swing(10)).toBe(0);
    expect(swing(11)).toBeGreaterThan(0);
  });
});

describe('Kiai!', () => {
  it('is unchanged', () => {
    expect(setupOf('kiai')).toMatchObject({ id: 'kiai', cooldownTicks: 500, radius: 2, strength: 1, knockTiles: 0.5, staggerTicks: 24 });
    const k = setupOf('kiai');
    expect(k.shape ?? 'burst').toBe('burst');
    expect(k.hits ?? 1).toBe(1);
    expect(k.safeTicks ?? 0).toBe(0);
  });
});

describe('old kata picks', () => {
  it('four-corners means Kick Rush and iron-wall means Breaker Punch', () => {
    expect(resolveKataSignatureId(defs, 'four-corners')).toBe('kick-rush');
    expect(resolveKataSignatureId(defs, 'iron-wall')).toBe('breaker-punch');
  });

  it('refuses an unknown shape', () => {
    const d = { moves: [{ id: 'x', kata: 'k', requirement: 'r', name: 'X', text: 'X', cooldownTicks: 100, radius: 1, strength: 1, knockTiles: 0, staggerTicks: 0, anim: 'jab', shape: 'spiral' }] };
    expect(() => loadKataSignatures(d)).toThrow();
  });
});
