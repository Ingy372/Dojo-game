// Three Powers, Task 6: what a sign-off shows: a New power card, a grew-stronger card, a New kata power card.
import { describe, expect, it } from 'vitest';
import { abilityLabel, buildTraining, loadFeed, rewardMoments, snapshot, type ProgressSnapshot, type RewardMoment, type TrainingState } from '../src';
import { testContent } from './load-content';
import green from '../../../fixtures/4-green-belt.json';

const content = testContent();
const { defensePowers, kataSignatures, families } = content.abilities;

const feed = loadFeed(green);
const t: TrainingState = buildTraining(feed, content.abilities, { ms: Date.parse(feed.asOf), weekday: 3 });
const sealReq = (n: number) => t.abilities.filter((a) => a.kind === 'seal')[n - 1].requirement.id;
const kataReq = (id: string) => kataSignatures.find((k) => k.id === id)!.requirement;
/** The snapshot from before these requirement ids were signed off. */
const before = (...ids: string[]): ProgressSnapshot => {
  const s = snapshot(t);
  return { ...s, signed: s.signed.filter((id) => !ids.includes(id)) };
};
const moments = (prev: ProgressSnapshot | null): RewardMoment[] => rewardMoments(prev, t, undefined, null, families, defensePowers, kataSignatures);
const powerCards = (m: RewardMoment[]) => m.filter((x) => x.kind === 'newPower' || x.kind === 'powerGrew');

describe('self-defense power cards', () => {
  it('the first sign-off in a family gives one New power card at level 1', () => {
    // The green belt has all of 1 to 15; take away all of #6 to #10, then sign #6 back: 0 → 1.
    const s = before(sealReq(6), sealReq(7), sealReq(8), sealReq(9), sealReq(10));
    const now = { ...t, abilities: t.abilities.map((a, _i, all) => (a.kind === 'seal' && [7, 8, 9, 10].includes(all.filter((x) => x.kind === 'seal').indexOf(a) + 1) ? { ...a, unlocked: false } : a)) };
    const m = rewardMoments(s, now, undefined, null, families, defensePowers, kataSignatures);
    expect(powerCards(m)).toEqual([{ kind: 'newPower', slot: 'defense', id: 'iron-grip', name: 'Iron Grip', text: defensePowers[1].text, level: 1 }]);
  });

  it('five signed at once give exactly one New power card at level 5 and no grew card', () => {
    const m = moments(before(sealReq(11), sealReq(12), sealReq(13), sealReq(14), sealReq(15)));
    expect(powerCards(m)).toEqual([{ kind: 'newPower', slot: 'defense', id: 'thunder-throw', name: 'Thunder Throw', text: defensePowers[2].text, level: 5 }]);
  });

  it('a later sign-off in the family gives one grew card at the final level', () => {
    const m = moments(before(sealReq(3), sealReq(4)));
    expect(powerCards(m)).toEqual([{ kind: 'powerGrew', id: 'lightning-slip', name: 'Lightning Slip', level: 5 }]);
  });

  it('two families at once give one card each', () => {
    const m = moments(before(sealReq(2), sealReq(11), sealReq(12), sealReq(13), sealReq(14), sealReq(15)));
    expect(powerCards(m).map((c) => [c.kind, c.id])).toEqual([['powerGrew', 'lightning-slip'], ['newPower', 'thunder-throw']]);
  });

  it('comes after the sign-off cards and before Sensei\'s Seal', () => {
    const s = { ...before(sealReq(5)), approved: false };
    const lit = { ...t, gate: { ...t.gate, sealLit: true } };
    const m = rewardMoments(s, lit, undefined, null, families, defensePowers, kataSignatures);
    const kinds = m.map((x) => x.kind);
    expect(kinds.indexOf('powerGrew')).toBeGreaterThan(kinds.findIndex((k) => k === 'signOff' || k === 'signOffs'));
    expect(kinds.indexOf('powerGrew')).toBeLessThan(kinds.indexOf('testApproved'));
  });

  it('shows no Seal stage cards', () => {
    const m = moments(before(sealReq(1), sealReq(2), sealReq(3)));
    expect(m.some((x) => x.kind === 'evolved')).toBe(false);
  });
});

describe('kata power cards', () => {
  it('a new kata sign-off gives a New kata power card at level 1', () => {
    const m = moments(before(kataReq('kick-rush')));
    expect(powerCards(m)).toEqual([{ kind: 'newPower', slot: 'kata', id: 'kick-rush', name: 'Kick Rush', text: kataSignatures[1].text, level: 1 }]);
  });
});

describe('first time home', () => {
  it('a player with no snapshot gets no power cards beyond the welcome cascade', () => {
    const m = moments(null);
    expect(m[0].kind).toBe('welcome');
    expect(powerCards(m)).toEqual([]);
  });

  it('nothing new: nothing to show', () => {
    expect(moments(snapshot(t))).toEqual([]);
  });
});

describe('abilityLabel', () => {
  it('names the kata power and the self-defense power with its level', () => {
    expect(abilityLabel(t, kataReq('kiai'), { defensePowers, kataSignatures })).toBe('Kata power: Kiai!');
    expect(abilityLabel(t, sealReq(7), { defensePowers, kataSignatures })).toBe('Iron Grip (5 of 5)');
  });
});
