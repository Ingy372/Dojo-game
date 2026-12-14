// Action Zone practice G1: self-defense and kick-combo drill data.
import { describe, expect, it } from 'vitest';
import { drillButtons, drillFilmed, drillReady, parseDrillMoves, parseDrills, type DrillDef } from '../src/drills';
import movesJson from '../../../content/dojo/drill-moves.json';
import kicksJson from '../../../content/drills/kick-combos.json';
import defenseJson from '../../../content/drills/self-defense.json';

const moves = parseDrillMoves(movesJson);
const kicks = parseDrills(kicksJson, moves);
const defense = parseDrills(defenseJson, moves);
const all = [...kicks, ...defense];
const byId = (id: string): DrillDef => all.find((d) => d.id === id)!;

describe('drill data', () => {
  it('loads 3 kick combos and 30 self-defense techniques', () => {
    expect(kicks.map((d) => d.id)).toEqual(['kick-1', 'kick-2', 'kick-3']);
    expect(kicks.every((d) => d.kind === 'kick' && d.attack === null)).toBe(true);
    expect(defense.map((d) => d.number)).toEqual(Array.from({ length: 30 }, (_, i) => i + 1));
    // attack is null where no partner motion exists for that attack yet (knife, choke, hands on hips).
    expect(defense.every((d) => d.kind === 'defense' && (d.attack === null || typeof d.attack === 'string'))).toBe(true);
    expect(defense.slice(0, 15).every((d) => typeof d.attack === 'string')).toBe(true);
  });

  it('every beat and decoy names a known move, and no decoy is a step of its own drill', () => {
    const ids = new Set(moves.map((m) => m.id));
    for (const d of all) {
      for (const b of d.beats) expect(ids.has(b.move), `${d.id} ${b.move}`).toBe(true);
      for (const x of d.decoys) {
        expect(ids.has(x), `${d.id} decoy ${x}`).toBe(true);
        expect(d.beats.some((b) => b.move === x), `${d.id} decoy ${x} is a step`).toBe(false);
      }
    }
  });

  it('rejects an unknown move, a repeated id and an empty beat list', () => {
    const good = { id: 'defense-99', kind: 'defense', number: 99, name: 'X', belt: 'white', attack: 'partner_jab', beats: [{ move: 'parry' }], decoys: [] };
    expect(() => parseDrills({ drills: [good] }, moves)).not.toThrow();
    expect(() => parseDrills({ drills: [{ ...good, beats: [{ move: 'flying-dragon' }] }] }, moves)).toThrow(/flying-dragon/);
    expect(() => parseDrills({ drills: [{ ...good, decoys: ['flying-dragon'] }] }, moves)).toThrow(/flying-dragon/);
    expect(() => parseDrills({ drills: [good, good] }, moves)).toThrow(/twice/);
    expect(() => parseDrills({ drills: [{ ...good, beats: [] }] }, moves)).toThrow(/beat/);
  });

  it("#3's buttons are its moves plus decoys, in the file's order", () => {
    const order = moves.map((m) => m.id);
    const btns = drillButtons(byId('defense-3'), moves).map((m) => m.id);
    expect(btns).toHaveLength(5);
    expect([...btns].sort((a, b) => order.indexOf(a) - order.indexOf(b))).toEqual(btns);
    expect(new Set(btns)).toEqual(new Set(['inside-block', 'spin', 'back-fist', 'spin-elbow', 'outside-block']));
  });

  it('kick combos build on each other', () => {
    const seq = (id: string) => byId(id).beats.map((b) => b.move);
    expect(seq('kick-2').slice(0, 5)).toEqual(seq('kick-1'));
    expect(seq('kick-3').slice(0, seq('kick-2').length)).toEqual(seq('kick-2'));
  });

  it('a drill with any stand-in move is not ready', () => {
    for (const d of all) {
      const anyStandIn = d.beats.some((b) => !b.art && moves.find((m) => m.id === b.move)!.standIn);
      expect(drillReady(d, moves)).toBe(!anyStandIn);
    }
    // Dec 14: every self-defense technique plays Jay's own motion (each step cut from his video); the kick combos still wait.
    expect(all.filter((d) => drillReady(d, moves)).map((d) => d.id)).toEqual(defense.map((d) => d.id));
    expect(defense.every(drillFilmed)).toBe(true);
    expect(kicks.some(drillFilmed)).toBe(false);
    const allReal = moves.map((m) => ({ ...m, standIn: false }));
    expect(drillReady(byId('kick-1'), allReal)).toBe(true);
  });

  it('belts match docs/curriculum.md', () => {
    const belt = (id: string) => byId(id).belt;
    expect([1, 2, 3, 4, 5].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('white'));
    expect([6, 7, 8, 9, 10].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('yellow'));
    expect([11, 12, 13, 14, 15].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('orange'));
    expect([16, 17, 18, 19, 20].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('green'));
    expect([21, 22, 23, 24, 25].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('blue'));
    expect([26, 27, 28, 29, 30].map((n) => belt(`defense-${n}`))).toEqual(Array(5).fill('red'));
    expect(kicks.map((d) => d.belt)).toEqual(['white', 'yellow', 'orange']);
  });

  it('every kick combo starts with a right front kick, then a left one (Jay, Dec 3)', () => {
    for (const k of kicks) {
      expect(k.beats.slice(0, 2), k.id).toEqual([{ move: 'front-kick' }, { move: 'front-kick', mirror: true }]);
    }
  });

  it('#2 is #1 to the other side', () => {
    expect(byId('defense-2').beats.map((b) => b.move)).toEqual(byId('defense-1').beats.map((b) => b.move));
    expect(byId('defense-2').beats.every((b) => b.mirror)).toBe(true);
    expect(byId('defense-1').beats.some((b) => b.mirror)).toBe(false);
  });

  it('every move names its real animation key', () => {
    for (const m of moves) expect(m.art, m.id).toMatch(/^(drill|kata)_/);
  });
});
