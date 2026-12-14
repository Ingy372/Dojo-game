import { describe, expect, it } from 'vitest';
import { classPieceOrder, decorationDropPool, DECOR_MAX_COPIES } from '../src';
import { testContent } from './load-content';
import CATALOG from '../../../content/shop/catalog.json';

const content = testContent();
const decor = content.dojo.decorations;
const v3 = decor.filter((d) => d.id.startsWith('decor-v3-'));

describe('Home Dojo decorations v3, batch 1 (Dec 13)', () => {
  it('has three Tower find sets of six, one per belt, and six pieces of training gear', () => {
    const inSet = (key: string) => v3.filter((d) => d.set === key);
    for (const [key, tier] of [['path', 1], ['sunrise', 2], ['ember', 3]] as const) {
      expect(inSet(key)).toHaveLength(6);
      for (const d of inSet(key)) expect([d.source, d.foundTier, d.art]).toEqual(['tower', tier, 'decor-v3']);
    }
    expect(inSet('gear')).toHaveLength(6);
    for (const d of inSet('gear')) expect(d.source).toBe('class');
    for (const d of v3) expect(d.description && d.setName).toBeTruthy();
    // Batch 2: 24 shop pieces in three groups of eight.
    for (const key of ['furniture', 'walls', 'garden']) {
      expect(inSet(key)).toHaveLength(8);
      for (const d of inSet(key)) expect([d.source, d.art]).toEqual(['shop', 'decor-v3']);
    }
  });

  it("a floor's chests hold only its own belt's set, and the pieces still missing come first", () => {
    const none = () => 0;
    const at = (tier: number, have: (id: string) => number = none) => decorationDropPool(decor, tier, have);
    expect(at(2).map((d) => d.set)).toEqual(Array(6).fill('sunrise'));
    expect(at(1).every((d) => d.foundTier === 1)).toBe(true);
    // No set piece of another belt is ever found on this belt's floors.
    for (const tier of [1, 2, 3, 4]) expect(at(tier, () => 1).some((d) => d.foundTier !== undefined && d.foundTier !== tier)).toBe(false);
    // With the set complete the older surprise pieces come next; a belt with no set of its own gets those straight away.
    const own = new Set(v3.filter((d) => d.foundTier === 3).map((d) => d.id));
    const rest = at(3, (id) => (own.has(id) ? 1 : 0));
    expect(rest.length).toBeGreaterThan(0);
    expect(rest.every((d) => d.foundTier === undefined)).toBe(true);
    expect(at(4).every((d) => d.foundTier === undefined)).toBe(true);
    // Nothing is found once every piece is at the most copies.
    expect(at(1, () => DECOR_MAX_COPIES)).toEqual([]);
  });

  it('Class Chests give the training gear after the earlier class pieces', () => {
    const order = classPieceOrder(content).map((d) => d.id);
    const first = order.findIndex((id) => id.startsWith('decor-v3-'));
    expect(first).toBe(order.length - 6);
    expect(order.slice(first).every((id) => id.startsWith('decor-v3-'))).toBe(true);
  });
});

describe('Home Dojo decorations v3, batch 3: the dojo weapons (Dec 13)', () => {
  it('has the seven weapons the school teaches, each sold once in the shop', () => {
    const weapons = v3.filter((d) => d.set === 'weapons');
    expect(weapons.map((d) => d.id.replace('decor-v3-', '')).sort()).toEqual(['bo-display', 'escrima-holder', 'jian-stand', 'kama-display', 'nunchaku-display', 'sai-display', 'tonfa-stand']);
    for (const d of weapons) {
      expect([d.source, d.art]).toEqual(['shop', 'decor-v3']);
      expect((CATALOG.items as { decor?: string }[]).filter((i) => i.decor === d.id)).toHaveLength(1);
    }
  });

  it('batch 4 adds six more training pieces, each sold once in the shop', () => {
    const training = v3.filter((d) => d.set === 'training');
    expect(v3.filter((d) => d.set === 'kungfu' && d.source === 'shop')).toHaveLength(5); // batch 5
    expect(v3.filter((d) => d.set === 'classgear' && d.source === 'shop')).toHaveLength(4); // batch 6
    expect(training).toHaveLength(6);
    for (const d of training) {
      expect([d.source, d.art]).toEqual(['shop', 'decor-v3']);
      expect((CATALOG.items as { decor?: string }[]).filter((i) => i.decor === d.id)).toHaveLength(1);
    }
  });
});
