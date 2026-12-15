import { describe, expect, it } from 'vitest';
import { testContent } from './load-content';
import { COMBAT, FIRST_CLIMBS, createRunWorld, currentRoom, startRun, stepWorld, waveCount } from '../src';

// Dec 15 (Jay): the first room of a player's first climbs is gentler: fewer waves, one attacker at a time.
const content = testContent();
const BASE = { maxHealth: 100, power: 10, guard: 0 };

describe('the gentle first room', () => {
  it('a first climb\'s first room has at most two waves and one attacker at a time', () => {
    for (let seed = 1; seed <= 30; seed++) {
      const run = startRun(content, { seed, dryRuns: 0, runsStarted: 1 });
      expect(run.gentleStart).toBe(true);
      const room = currentRoom(content, run);
      const world = createRunWorld(content, run, BASE);
      expect(world.waveCount).toBe(Math.min(waveCount(room), FIRST_CLIMBS.firstRoomWaves));
      expect(world.pendingSpawns.every((s) => s.wave <= FIRST_CLIMBS.firstRoomWaves)).toBe(true);
      let most = 0;
      for (let t = 0; t < 400; t++) {
        stepWorld(world, room, { p1: { move: { x: 0, y: 0 } } } as never);
        most = Math.max(most, world.enemies.filter((e) => e.mode === 'windup').length);
      }
      expect(most).toBeLessThanOrEqual(FIRST_CLIMBS.firstRoomAttackers);
    }
  });

  it('later climbs, the tutorial and test links are unchanged', () => {
    const later = startRun(content, { seed: 5, dryRuns: 0, runsStarted: FIRST_CLIMBS.climbs + 1 });
    expect(later.gentleStart).toBeUndefined();
    const world = createRunWorld(content, later, BASE);
    expect(world.waveCount).toBe(waveCount(currentRoom(content, later)));
    expect(world.maxAttackers ?? COMBAT.maxAttackersAtOnce).toBe(COMBAT.maxAttackersAtOnce);
    expect(startRun(content, { seed: 5, dryRuns: 0, runsStarted: 0, tutorial: true }).gentleStart).toBeUndefined();
    expect(startRun(content, { seed: 5, dryRuns: 0 }).gentleStart).toBeUndefined();
  });
});
