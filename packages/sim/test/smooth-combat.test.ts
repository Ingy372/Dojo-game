import { describe, expect, it } from 'vitest';
import { testContent } from './load-content';
import { COMBAT, createRng, createRunWorld, currentRoom, startRun, type WorldState } from '../src';
import { SKILLS, playRoom } from './balance/bot';

// Dec 15 (Jay: "smooth combat out"): enemies' attacks are spread out in time and around the player.
// Checked at the moment each attack starts, over computer-played white-belt climbs on Guided and Standard.
const content = testContent();
const S = COMBAT.smooth;

describe('smooth combat', () => {
  for (const difficulty of ['guided', 'standard'] as const) {
    it(`${difficulty}: a second attack waits its turn, comes from another side, and never lands with the first`, () => {
      let starts = 0;
      let seconds = 0;
      for (let seed = 2000; seed < 2012; seed++) {
        const run = startRun(content, { seed, dryRuns: 0, difficulty });
        const rng = createRng(seed);
        let guard = 0;
        while (run.status === 'playing' && guard++ < 20) {
          const room = currentRoom(content, run);
          const world = createRunWorld(content, run, { maxHealth: 100, power: 10, guard: 0 }, [], difficulty);
          const was = new Map<string, string>();
          let lastLanded = -999;
          playRoom(content, run, world, room, 'smart', SKILLS.novice, rng, (w: WorldState) => {
            const p = Object.values(w.players)[0]!;
            for (const e of w.enemies) {
              const before = was.get(e.id);
              if (before === 'windup' && e.mode !== 'windup' && e.mode !== 'defeated' && e.mode !== 'stagger' && e.mode !== 'thrown') lastLanded = w.tick;
              // A fresh attack (not the second half of a two-part one), by anyone but a boss.
              if (e.mode === 'windup' && before === 'chase' && !e.def.boss) {
                starts++;
                expect(w.tick - lastLanded, `breather in ${room.id}`).toBeGreaterThanOrEqual(0);
                for (const o of w.enemies) {
                  if (o === e || o.mode !== 'windup' || was.get(o.id) !== 'windup') continue;
                  seconds++;
                  expect(o.modeTicks, `first circle half full in ${room.id}`).toBeLessThanOrEqual(o.windupTotal * (1 - S.firstCircleFilled) + 1);
                  expect(Math.abs(e.modeTicks - o.modeTicks), `landing gap in ${room.id}`).toBeGreaterThanOrEqual(S.landingGapTicks - 1);
                  const a = currentAttackOf(e);
                  const b = currentAttackOf(o);
                  if (a.counterable === false || b.counterable === false || a.area || b.area || e.def.stationary || o.def.stationary) continue;
                  const ax = e.pos.x - p.pos.x, ay = e.pos.y - p.pos.y, bx = o.pos.x - p.pos.x, by = o.pos.y - p.pos.y;
                  const cos = (ax * bx + ay * by) / ((Math.hypot(ax, ay) || 1) * (Math.hypot(bx, by) || 1));
                  // A little slack: the hero and the enemies have moved a step since the rule was checked.
                  expect(cos, `another side in ${room.id}`).toBeLessThan(Math.cos(((S.sidesApartDegrees - 25) * Math.PI) / 180));
                }
              }
              was.set(e.id, e.mode);
            }
          });
        }
      }
      expect(starts).toBeGreaterThan(200);
      expect(seconds).toBeGreaterThan(5);
    });
  }

  it('enemies keep personal space between their bodies', () => {
    const run = startRun(content, { seed: 7, dryRuns: 0, firstRoomId: 'w-training-yard' });
    const room = currentRoom(content, run);
    const world = createRunWorld(content, run, { maxHealth: 100000, power: 0.01, guard: 0 }, [], 'standard');
    let close = 0;
    let pairs = 0;
    playRoom(content, run, world, room, 'stand', SKILLS.novice, createRng(7), (w: WorldState) => {
      if (w.tick < 60 || w.tick > 400) return;
      const live = w.enemies.filter((e) => e.mode !== 'defeated' && e.mode !== 'waiting');
      for (let i = 0; i < live.length; i++) for (let j = i + 1; j < live.length; j++) {
        pairs++;
        if (Math.hypot(live[i].pos.x - live[j].pos.x, live[i].pos.y - live[j].pos.y) < live[i].def.radius + live[j].def.radius + S.personalSpace * 0.5) close++;
      }
    });
    expect(pairs).toBeGreaterThan(100);
    expect(close / pairs).toBeLessThan(0.05);
  });
});

function currentAttackOf(e: WorldState['enemies'][number]) {
  const list = e.def.attacks ?? [e.def.attack];
  return list[e.attackIndex ?? 0] ?? list[0];
}
