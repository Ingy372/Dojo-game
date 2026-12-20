import { describe, expect, it } from 'vitest';
import { testContent } from './load-content';
import { COMBAT, createRunWorld, jumpTutorialRoom, startRun, tutorialSetup, type CharacterSetup } from '../src';

// Dec 20 (Jay): the tutorial plays the same for every belt. A black belt's tutorial has the white belt's
// monsters and the white belt's hero numbers, and only the moves the tutorial teaches.
const content = testContent();

/** A strong, far-along hero: big numbers, a kata power, a self-defense power, a Virtue and a Stance. */
function strongHero(): CharacterSetup {
  const kata = content.abilities.kataSignatures[0];
  return {
    level: 40,
    maxHealth: 2400,
    power: 310,
    guard: 80,
    effects: [{ kind: 'power', amount: 0.2 } as never],
    kataMove: { id: kata.id, cooldownTicks: 100, radius: 2, strength: 2, knockTiles: 1, staggerTicks: 10 },
    defense: { id: content.abilities.defensePowers[0].id } as never,
    virtue: { id: 'courage', name: 'Courage', kind: 'shield', rank: 2, amount: 50, ticks: 100 } as never,
    stances: [{ id: 'horse-stance' } as never],
  };
}

describe('the tutorial is the same for every belt', () => {
  it('gives the hero white belt numbers and only the basic moves', () => {
    const t = tutorialSetup(strongHero(), content.abilities);
    expect(t.maxHealth).toBe(COMBAT.player.maxHealth);
    expect(t.power).toBe(COMBAT.player.power);
    expect(t.guard).toBe(COMBAT.player.guard);
    expect(t.kataMove).toBeNull();
    expect(t.defense).toBeNull();
    expect(t.virtue).toBeNull();
    expect(t.stances).toEqual([]);
    expect(t.effects).toEqual([]);
    expect(t.level).toBe(40);
  });

  it('a black belt tutorial has the same monsters as a white belt tutorial', () => {
    const base = tutorialSetup(strongHero(), content.abilities);
    const stats = (tier: number) => {
      const run = startRun(content, { seed: 7, dryRuns: 0, runsStarted: 0, tutorial: true, tier });
      jumpTutorialRoom(content, run, 1);
      const world = createRunWorld(content, run, base);
      expect(world.enemies.length).toBeGreaterThan(0);
      return JSON.stringify(world.enemies.map((e) => [e.def.id, e.def.maxHealth, e.health, e.def.power]));
    };
    expect(stats(10)).toBe(stats(1));
  });

  it('a real climb still uses the belt', () => {
    const run1 = startRun(content, { seed: 7, dryRuns: 0, tier: 1 });
    const run10 = startRun(content, { seed: 7, dryRuns: 0, tier: 1 });
    run10.tier = 10;
    const hp = (run: typeof run1) => createRunWorld(content, run, strongHero()).enemies[0].def.maxHealth;
    expect(hp(run10)).toBeGreaterThan(hp(run1));
  });
});
