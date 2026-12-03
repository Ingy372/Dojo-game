// OV-B1 (review 6.3): Sensei's Pick puts each new Kick in its place after a sign-off.
// Seal families are no longer picked. Three Powers: the Tool Belt is gone; an empty Kata or
// self-defense slot is filled quietly on the Fighting Style screen (see power-loadout.test.ts).
import { describe, expect, it } from 'vitest';
import { emptyLoadout, loadProfile, newProfile, senseiPick, type LoadoutEarned } from '../src';
import { testContent } from './load-content';
import { pickLineText } from '../../../apps/client/src/ui/fightingStyle';

const earned = (strikes: string[]): LoadoutEarned => ({ strikes, families: [], kataPowers: [], defensePowers: [] });
const known = (strikes: string[]) => {
  const p = newProfile();
  senseiPick(p, earned(strikes), 1);
  return p;
};

describe("OV-B1 Sensei's Pick", () => {
  it('is on for a new profile and for an old save without the field, and the first check moves nothing', () => {
    expect(newProfile().senseiPick).toBe(true);
    const old = JSON.parse(JSON.stringify(newProfile()));
    delete old.senseiPick;
    delete old.picksKnown;
    const p = loadProfile(old);
    expect(p.senseiPick).toBe(true);
    expect(p.picksKnown).toBeNull();
    expect(senseiPick(p, earned(['front-kick']), 1)).toEqual([]);
    expect(p.loadout).toBeNull();
    expect(p.picksKnown).toEqual(['front-kick']);
  });

  it('a new sign-off puts the move in its place without a menu', () => {
    const p = known([]);
    expect(senseiPick(p, earned(['front-kick']), 1)).toEqual([{ kind: 'added', slot: 'strike', move: 'front-kick' }]);
    expect(p.loadout).toMatchObject({ strike: 'front-kick' });
  });

  it('the newest Kick replaces the old one and the line names it', () => {
    const p = known(['front-kick']);
    p.loadout = { ...emptyLoadout(), stance: 'cat-stance', strike: 'front-kick' };
    expect(senseiPick(p, earned(['front-kick', 'side-kick']), 1)).toEqual([{ kind: 'swapped', slot: 'strike', move: 'side-kick', out: 'front-kick' }]);
    expect(p.loadout).toEqual({ ...emptyLoadout(), stance: 'cat-stance', strike: 'side-kick' });
  });

  it("with Sensei's Pick off the player keeps their choice", () => {
    const p = known(['front-kick']);
    p.senseiPick = false;
    p.loadout = { ...emptyLoadout(), strike: 'front-kick' };
    const before = JSON.stringify(p.loadout);
    expect(senseiPick(p, earned(['front-kick', 'side-kick']), 1)).toEqual([{ kind: 'ready', slot: 'strike', move: 'side-kick' }]);
    expect(JSON.stringify(p.loadout)).toBe(before);
  });

  it('runs once per move: a second check changes nothing', () => {
    const p = known([]);
    senseiPick(p, earned(['front-kick']), 1);
    const after = JSON.stringify(p.loadout);
    expect(senseiPick(p, earned(['front-kick']), 1)).toEqual([]);
    expect(JSON.stringify(p.loadout)).toBe(after);
  });

  it('new Seal families are no longer picked', () => {
    const p = known([]);
    expect(senseiPick(p, { strikes: [], families: ['escape'], kataPowers: [], defensePowers: [] }, 1)).toEqual([]);
  });

  it('survives a save and load', () => {
    const p = known(['front-kick']);
    p.senseiPick = false;
    const back = loadProfile(JSON.parse(JSON.stringify(p)));
    expect(back.senseiPick).toBe(false);
    expect(back.picksKnown).toEqual(['front-kick']);
  });

  it('the kid lines use real names and OV-L1 words', () => {
    const { abilities } = testContent();
    const [k1, k2] = abilities.strikeDefs.filter((d) => !d.default);
    expect(pickLineText({ kind: 'added', slot: 'strike', move: k1.id }, abilities)).toBe(`Sensei added ${k1.name} to your moves!`);
    expect(pickLineText({ kind: 'swapped', slot: 'strike', move: k2.id, out: k1.id }, abilities)).toBe(`${k2.name} is in. ${k1.name} is resting.`);
    expect(pickLineText({ kind: 'ready', slot: 'strike', move: k1.id }, abilities)).toBe(`${k1.name} is ready. Add it anytime!`);
  });
});
