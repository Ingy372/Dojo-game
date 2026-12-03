// Three Powers, Task 1: the self-defense power data file and its loader.
import { describe, expect, it } from 'vitest';
import { AbilityError, loadAbilities, loadDefensePowers } from '../src';
import abilities from '../../../content/abilities/abilities.json';
import defensePowers from '../../../content/abilities/self-defense-powers.json';

const copy = () => JSON.parse(JSON.stringify(defensePowers)) as { powers: Record<string, unknown>[] };

describe('self-defense-powers.json', () => {
  it('loads the three powers', () => {
    expect(loadDefensePowers(defensePowers).map((p) => p.id)).toEqual(['lightning-slip', 'iron-grip', 'thunder-throw']);
  });

  it('gives each power exactly five techniques, none shared', () => {
    const seen = new Set<number>();
    for (const p of loadDefensePowers(defensePowers)) {
      expect(p.techniques).toHaveLength(5);
      for (const t of p.techniques) {
        expect(seen.has(t)).toBe(false);
        seen.add(t);
      }
    }
    expect([...seen].sort((a, b) => a - b)).toEqual(Array.from({ length: 15 }, (_, i) => i + 1));
  });

  it('keeps the starting numbers', () => {
    const [slip, grip, thr] = loadDefensePowers(defensePowers);
    expect(slip.level1).toMatchObject({ hits: 2, strength: 0.5, slipTiles: 1.5, safeTicks: 8 });
    expect(slip.level5.hits).toBe(6);
    expect(grip.level5).toMatchObject({ strength: 3.5, holdTicks: 24 });
    expect(thr.level1).toMatchObject({ strength: 2, holdTicks: 30, radius: 1 });
    expect(thr.level5).toMatchObject({ strength: 4, radius: 2 });
  });

  it('refuses a repeated id', () => {
    const d = copy();
    d.powers[1].id = 'lightning-slip';
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
  });

  it('refuses a techniques list that is not five whole numbers', () => {
    const d = copy();
    d.powers[0].techniques = [1, 2, 3, 4];
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
    d.powers[0].techniques = [1, 2, 3, 4, 4.5];
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
  });

  it('refuses a technique in two powers', () => {
    const d = copy();
    d.powers[1].techniques = [5, 7, 8, 9, 10];
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
  });

  it('refuses an unknown kind', () => {
    const d = copy();
    d.powers[0].kind = 'teleport';
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
  });

  it('refuses a recharge under one second', () => {
    const d = copy();
    d.powers[0].cooldownTicks = 19;
    expect(() => loadDefensePowers(d)).toThrow(AbilityError);
  });

  it('gives no powers when loadAbilities gets no file', () => {
    expect(loadAbilities(abilities).defensePowers).toEqual([]);
  });

  it('threads the file through loadAbilities', () => {
    expect(loadAbilities(abilities, undefined, undefined, undefined, undefined, undefined, defensePowers).defensePowers).toHaveLength(3);
  });
});
