// Action Zone practice G5: Sensei Calls (Sensei calls a technique number; the student taps its steps).
import { describe, expect, it } from 'vitest';
import {
  SENSEI_CALLS,
  callButtons,
  callableDrills,
  drillButtons,
  loadProfile,
  newCallRound,
  newProfile,
  parseDrillMoves,
  parseDrills,
  recordCallRound,
  tapCall,
  type CallRound,
} from '../src';
import movesJson from '../../../content/dojo/drill-moves.json';
import kicksJson from '../../../content/drills/kick-combos.json';
import defenseJson from '../../../content/drills/self-defense.json';
import orange from '../../../fixtures/6-orange-typical.json';

const moves = parseDrillMoves(movesJson);
const real = moves.map((m) => ({ ...m, standIn: false }));
const drills = [...parseDrills(kicksJson, moves), ...parseDrills(defenseJson, moves)];
const beltIds = orange.school.belts.map((b) => b.id);
const white = callableDrills(drills, beltIds, 'white', real);
const DAY = '2026-12-03';

/** Plays the current call: clean, or with one wrong tap first. */
function play(r: CallRound, wrongFirst = false): ReturnType<typeof tapCall> {
  if (wrongFirst) tapCall(r, 'flying-dragon');
  let res: ReturnType<typeof tapCall> = 'ok';
  for (const b of [...r.run.beats]) res = tapCall(r, b.move);
  return res;
}

describe('Sensei Calls', () => {
  it('only ready self-defense techniques the student has reached are called', () => {
    expect(white.map((d) => d.id)).toEqual(['defense-1', 'defense-2', 'defense-3', 'defense-4', 'defense-5']);
    // Dec 14: every self-defense technique plays Jay's filmed motion, so all an orange belt has reached are ready.
    expect(callableDrills(drills, beltIds, 'orange', moves)).toHaveLength(15);
    expect(callableDrills(drills, beltIds, 'orange', moves, true)).toHaveLength(15);
    for (let seed = 1; seed < 30; seed++) for (const d of newCallRound(white, seed)!.calls) expect(white).toContain(d);
  });

  it('the same seed gives the same calls, a different seed can differ', () => {
    const ids = (seed: number) => newCallRound(white, seed)!.calls.map((d) => d.id);
    expect(ids(7)).toEqual(ids(7));
    expect(new Set(Array.from({ length: 10 }, (_, i) => ids(i + 1).join())).size).toBeGreaterThan(1);
    expect(ids(7)).toHaveLength(SENSEI_CALLS.perRound);
  });

  it('no technique is called twice in a row', () => {
    for (let seed = 1; seed < 200; seed++) {
      const c = newCallRound(white.slice(0, 2), seed)!.calls;
      for (let i = 1; i < c.length; i++) expect(c[i].id).not.toBe(c[i - 1].id);
    }
  });

  it('fewer than two techniques: no round', () => {
    expect(newCallRound(white.slice(0, 1), 1)).toBeNull();
    expect(newCallRound([], 1)).toBeNull();
  });

  it("the buttons are the called technique's plus three more from other reached techniques, in file order", () => {
    const r = newCallRound(white, 3)!;
    const btns = callButtons(r, white, moves);
    const own = drillButtons(r.calls[0], moves).map((m) => m.id);
    const ids = btns.map((m) => m.id);
    for (const id of own) expect(ids).toContain(id);
    expect(ids).toHaveLength(own.length + SENSEI_CALLS.extraDecoys);
    const order = moves.map((m) => m.id);
    expect([...ids].sort((a, b) => order.indexOf(a) - order.indexOf(b))).toEqual(ids);
    const reached = new Set(white.flatMap((d) => d.beats.map((b) => b.move)));
    for (const id of ids.filter((x) => !own.includes(x))) expect(reached.has(id)).toBe(true);
    expect(callButtons(r, white, moves).map((m) => m.id)).toEqual(ids);
  });

  it('a technique with no wrong taps counts as clean; next, then done after five', () => {
    const r = newCallRound(white, 5)!;
    expect(play(r)).toBe('next');
    expect(r.cleanCount).toBe(1);
    expect(play(r, true)).toBe('next');
    expect(r.cleanCount).toBe(1);
    play(r);
    play(r);
    expect(play(r)).toBe('done');
    expect(r.cleanCount).toBe(4);
    expect(tapCall(r, 'parry')).toBe('done');
  });

  it('a perfect round pays 5 x 5 + 15; three clean pay 15; the best is kept', () => {
    const p = newProfile();
    const perfect = newCallRound(white, 9)!;
    for (let i = 0; i < 5; i++) play(perfect);
    expect(recordCallRound(p, perfect, DAY)).toMatchObject({ coins: 5 * 5 + 15, best: true });
    const three = newCallRound(white, 10)!;
    play(three);
    play(three);
    play(three);
    play(three, true);
    play(three, true);
    expect(recordCallRound(p, three, DAY)).toMatchObject({ coins: 15, best: false });
    expect(p.senseiCallsBest).toBe(5);
    expect(loadProfile(JSON.parse(JSON.stringify(p))).senseiCallsBest).toBe(5);
  });

  it('each clean technique also counts as a clean run of that technique', () => {
    const p = newProfile();
    const r = newCallRound(white, 11)!;
    const first = r.calls[0];
    play(r);
    for (let i = 1; i < 5; i++) play(r, true);
    recordCallRound(p, r, DAY);
    expect(p.practiceClean[`defense:${first.number}`]).toBe(1);
    expect(Object.values(p.practiceClean).reduce((a, b) => a + b, 0)).toBe(1);
  });

  it('only the first few rounds a day pay, so calls never beat a Tower run', () => {
    const p = newProfile();
    let total = 0;
    for (let n = 0; n < 10; n++) {
      const r = newCallRound(white, 100 + n)!;
      for (let i = 0; i < 5; i++) play(r);
      total += recordCallRound(p, r, DAY).coins;
    }
    expect(total).toBe(SENSEI_CALLS.paidRoundsPerDay * 40);
  });

  it('a round with nothing clean does not use up a paid round', () => {
    const p = newProfile();
    for (let n = 0; n < 3; n++) {
      const r = newCallRound(white, 200 + n)!;
      for (let i = 0; i < 5; i++) play(r, true);
      expect(recordCallRound(p, r, DAY).coins).toBe(0);
    }
    const r = newCallRound(white, 300)!;
    for (let i = 0; i < 5; i++) play(r);
    expect(recordCallRound(p, r, DAY).coins).toBe(40);
  });

  it('an old save reads a best of 0', () => {
    const old = JSON.parse(JSON.stringify(newProfile())) as Record<string, unknown>;
    delete old.senseiCallsBest;
    expect(loadProfile(old).senseiCallsBest).toBe(0);
  });
});
