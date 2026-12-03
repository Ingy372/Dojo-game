// Action Zone practice G2: playing a drill (tap the steps in order; buzz, glow after two misses, Hint).
import { describe, expect, it } from 'vitest';
import { askDrillHint, drillDone, drillHint, newDrillRun, parseDrillMoves, parseDrills, tapDrillMove, type DrillDef } from '../src/drills';
import movesJson from '../../../content/dojo/drill-moves.json';
import defenseJson from '../../../content/drills/self-defense.json';

const moves = parseDrillMoves(movesJson);
const defense = parseDrills(defenseJson, moves);
const d = (n: number): DrillDef => defense.find((x) => x.number === n)!;

describe('drill runs', () => {
  it('right taps in order finish the drill with no misses', () => {
    const r = newDrillRun(d(3));
    expect(tapDrillMove(r, 'inside-block')).toBe('ok');
    expect(tapDrillMove(r, 'spin')).toBe('ok');
    expect(drillDone(r)).toBe(false);
    expect(tapDrillMove(r, 'back-fist')).toBe('ok');
    expect(drillDone(r)).toBe(true);
    expect(r.wrong).toBe(0);
  });

  it('a wrong tap counts and does not advance', () => {
    const r = newDrillRun(d(3));
    expect(tapDrillMove(r, 'spin-elbow')).toBe('wrong');
    expect(r.wrong).toBe(1);
    expect(r.index).toBe(0);
  });

  it('the right button glows after two misses on a step, and the count resets on the next step', () => {
    const r = newDrillRun(d(3));
    tapDrillMove(r, 'spin');
    expect(drillHint(r)).toBeNull();
    tapDrillMove(r, 'back-fist');
    expect(drillHint(r)).toEqual({ move: 'inside-block' });
    tapDrillMove(r, 'inside-block');
    expect(r.missesHere).toBe(0);
    expect(drillHint(r)).toBeNull();
  });

  it('the Hint button lights the next step and marks the run hinted', () => {
    const r = newDrillRun(d(3));
    expect(r.hinted).toBe(false);
    expect(askDrillHint(r)).toEqual({ move: 'inside-block' });
    expect(r.hinted).toBe(true);
    tapDrillMove(r, 'inside-block');
    expect(drillHint(r)).toBeNull();
  });

  it('a tap after the end returns done', () => {
    const r = newDrillRun(d(8));
    tapDrillMove(r, 'block-strike-low');
    expect(tapDrillMove(r, 'block-strike-low')).toBe('done');
    expect(askDrillHint(r)).toBeNull();
    expect(drillHint(r)).toBeNull();
  });

  it('the one-step technique #8: a wrong first tap counts, the glow comes after two, and it finishes', () => {
    const r = newDrillRun(d(8));
    tapDrillMove(r, 'outside-block');
    expect(r.wrong).toBe(1);
    expect(drillHint(r)).toBeNull();
    tapDrillMove(r, 'block-strike-high');
    expect(drillHint(r)).toEqual({ move: 'block-strike-low' });
    expect(tapDrillMove(r, 'block-strike-low')).toBe('ok');
    expect(drillDone(r)).toBe(true);
    expect(r.wrong).toBe(2);
  });
});
