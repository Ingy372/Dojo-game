// Three Powers, Task 5: the self-defense slot in the loadout, Sensei's Pick, old saves, and the fight setup.
import { describe, expect, it } from 'vitest';
import { buildTraining, characterSetup, createWorld, earnedPicks, emptyLoadout, loadFeed, loadProfile, loadRoom, newProfile, normalizeLoadout, seedDefenseSlot, senseiPick, type Profile, type TrainingState } from '../src';
import { testContent } from './load-content';
import green from '../../../fixtures/4-green-belt.json';
import bruteData from '../../../content/enemies/brute.json';
import { loadEnemy } from '../src';

const content = testContent();

/** A green belt's training with exactly these self-defense techniques signed off. */
const signed = (...techniques: number[]): TrainingState => {
  const feed = loadFeed(green);
  const t = buildTraining(feed, content.abilities, { ms: Date.parse(feed.asOf), weekday: 3 });
  let n = 0;
  return { ...t, abilities: t.abilities.map((a) => (a.kind === 'seal' ? { ...a, unlocked: techniques.includes(++n) } : a)) };
};
const profileWith = (over: Partial<Profile> = {}, loadout = {}): Profile => ({ ...newProfile(), ...over, loadout: { ...emptyLoadout(), ...loadout } });

describe('the self-defense slot', () => {
  it('lists earned powers in earnedPicks', () => {
    expect(earnedPicks(signed(1, 6, 7), content.abilities).defensePowers).toEqual(['lightning-slip', 'iron-grip']);
  });

  it('an equipped power that is not earned becomes null', () => {
    const t = signed(1, 2);
    expect(normalizeLoadout({ ...emptyLoadout(), defense: 'thunder-throw' }, t, content.abilities)?.defense).toBeNull();
    expect(normalizeLoadout({ ...emptyLoadout(), defense: 'lightning-slip' }, t, content.abilities)?.defense).toBe('lightning-slip');
  });

  it("Sensei's Pick on and an empty slot: a yellow belt with techniques 1 to 7 gets Iron Grip at level 2", () => {
    const setup = characterSetup(profileWith({ senseiPick: true }), signed(1, 2, 3, 4, 5, 6, 7), content.abilities);
    expect(setup.defense).toMatchObject({ id: 'iron-grip', kind: 'grip', level: 2 });
  });

  it('a chosen power is used at its own level', () => {
    const setup = characterSetup(profileWith({}, { defense: 'lightning-slip' }), signed(1, 2, 3, 6), content.abilities);
    expect(setup.defense).toMatchObject({ id: 'lightning-slip', level: 3, hits: 4 });
  });

  it("Sensei's Pick off and an empty slot: no power", () => {
    expect(characterSetup(profileWith({ senseiPick: false }), signed(1, 2, 3, 4, 5, 6, 7), content.abilities).defense).toBeNull();
  });

  it('no self-defense sign-offs: no power', () => {
    expect(characterSetup(profileWith(), signed(), content.abilities).defense).toBeNull();
  });

  it('the fight gets the power on the player', () => {
    const setup = characterSetup(profileWith(), signed(11), content.abilities);
    const room = loadRoom({ id: 'r', name: 'R', tiles: ['#####', '#.P.#', '#####'], enemies: [] });
    const w = createWorld(room, ['p1'], { enemyTypes: { brute: loadEnemy(bruteData) }, player: setup });
    expect(w.players.p1.defense).toMatchObject({ id: 'thunder-throw', level: 1 });
  });

  it("Sensei's Pick fills an empty slot on the Fighting Style screen with the newest power", () => {
    const p = profileWith({ senseiPick: true, picksKnown: [] });
    senseiPick(p, earnedPicks(signed(1, 6), content.abilities), 3, undefined, true);
    expect(p.loadout!.defense).toBe('iron-grip');
  });
});

describe('old saves', () => {
  it("a save with tools [1, 3] and kata 'iron-wall' loads with Breaker Punch and builds a fight with no tools", () => {
    const raw = JSON.parse(JSON.stringify({ ...newProfile(), loadout: { stance: null, virtue: null, strike: null, kata: 'iron-wall', seals: [], tools: [1, 3] } }));
    const p = loadProfile(raw);
    const t = signed(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15);
    expect(normalizeLoadout(p.loadout, t, content.abilities)?.kata).toBe('breaker-punch');
    const setup = characterSetup(p, t, content.abilities);
    expect(setup.kataMove?.id).toBe('breaker-punch');
    expect(setup.tools ?? []).toEqual([]);
    expect(p.loadout!.defense).toBeNull();
  });

  it("a save from before the slot gets the newest earned power once, even with Sensei's Pick off", () => {
    const raw = JSON.parse(JSON.stringify({ ...newProfile(), senseiPick: false, runsPlayed: 3, loadout: { stance: null, virtue: null, strike: null, kata: null, seals: [], tools: [2] } }));
    delete raw.defenseSeeded;
    const p = loadProfile(raw);
    expect(p.defenseSeeded).toBe(false);
    expect(seedDefenseSlot(p, earnedPicks(signed(1, 2, 6), content.abilities).defensePowers)).toBe(true);
    expect(p.loadout!.defense).toBe('iron-grip');
    expect(p.defenseSeeded).toBe(true);
    p.loadout = { ...p.loadout!, defense: null };
    expect(seedDefenseSlot(p, ['lightning-slip', 'iron-grip'])).toBe(false);
    expect(p.loadout.defense).toBeNull();
  });

  it('a new profile is already seeded', () => {
    expect(newProfile().defenseSeeded).toBe(true);
  });
});
