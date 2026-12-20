// Dec 17 (Jay approved the motion of Pinon 1-3 and Nahanchi): the game's kata files, cut into taps from Toni
// Kennerson's sheets. Each tap's `motion` lists the motion steps it plays; together they must be exactly the motion
// steps file, in order, or the clip cutter (make_kata_clips.py --game) refuses.
import { describe, expect, it } from 'vitest';
import { kataUsesDiagonals, parseKata } from '../src/katas';
import { kataBeats, kataDone, kataMoveIds, newKataRun, parseKataMoves, practiceKatas, tapKataDir, tapKataMove } from '../src/kataPractice';
import movesJson from '../../../content/dojo/kata-moves.json';
import fixture from '../../../fixtures/1-white-belt-new.json';
import p1Steps from '../../../incoming-art/claude-smooth-motion/source/steps/pinon-1.json';
import p2Steps from '../../../incoming-art/claude-smooth-motion/source/steps/pinon-2.json';
import p3Steps from '../../../incoming-art/claude-smooth-motion/source/steps/pinon-3.json';
import nhSteps from '../../../incoming-art/claude-smooth-motion/source/steps/nihanchi.json';

const files = import.meta.glob('../../../content/katas/*.json', { eager: true, import: 'default' });
const raw = new Map(Object.values(files).map((r) => [(r as { id: string }).id, r as RawKata] as const));
const katas = new Map(Object.values(files).map((r) => parseKata(r)).map((k) => [k.requirement, k] as const));
const moves = parseKataMoves(movesJson);
const beltIds = fixture.school.belts.map((b) => b.id);

interface RawKata {
  ready?: string[];
  steps: { n: number; beats: { move: string; motion?: string[] }[] }[];
}
interface MotionSteps {
  steps: { beats: { n: number; move: string }[] }[];
}

const NEW: [id: string, req: string, steps: number, taps: number, motion: MotionSteps][] = [
  ['pinon-1', 'blue-kata', 24, 27, p1Steps as MotionSteps],
  ['pinon-2', 'red-kata', 10, 21, p2Steps as MotionSteps],
  ['pinon-3', 'red-black-kata', 15, 21, p3Steps as MotionSteps],
  ['nahanchi', 'brown-kata', 14, 21, nhSteps as MotionSteps],
];

describe('Pinon 1-3 and Nahanchi (Dec 17)', () => {
  it('each sits at its belt and keeps the sheet\'s counts', () => {
    for (const [id, req, steps, taps] of NEW) {
      const k = katas.get(req)!;
      expect(k.id).toBe(id);
      expect(k.steps.map((s) => s.n)).toEqual(Array.from({ length: steps }, (_, i) => i + 1));
      expect(kataBeats(k), id).toHaveLength(taps);
    }
  });

  it('a blue belt practises up to Pinon 1; a brown belt up to Nahanchi', () => {
    const names = (belt: string) => practiceKatas(katas, beltIds, belt, moves).map((k) => k.name);
    expect(names('blue')).toEqual(['Basic Form 1', 'Basic Form 2', 'Keon', 'David and Goliath', 'Pinon 1']);
    expect(names('brown').slice(4)).toEqual(['Pinon 1', 'Pinon 2', 'Pinon 3', 'Nahanchi']);
  });

  it('the taps play every motion step once, in order, each tap in its own count', () => {
    for (const [id, , , , motion] of NEW) {
      const all = motion.steps.flatMap((s) => s.beats);
      // Dec 20: a kata's `ready` lists the motion steps of its ready position (Nahanchi's salutation), played before the first tap.
      const played = [...(raw.get(id)!.ready ?? []), ...raw.get(id)!.steps.flatMap((s) => s.beats.flatMap((b) => b.motion ?? [b.move]))];
      expect(played, id).toEqual(all.map((b) => b.move));
      // Each tap plays a motion step of the count it is listed under.
      let at = raw.get(id)!.ready?.length ?? 0;
      for (const s of raw.get(id)!.steps)
        for (const b of s.beats) {
          const m = b.motion ?? [b.move];
          expect(all.slice(at, at + m.length).some((x) => x.n === s.n), `${id} count ${s.n} ${b.move}`).toBe(true);
          at += m.length;
        }
    }
  });

  it('kiai where the sheet says (Pinon 1 count 11, Pinon 3 count 6)', () => {
    const kiai = (req: string) => kataBeats(katas.get(req)!).flatMap((b) => (b.kiai ? [b.step] : []));
    expect(kiai('blue-kata')).toEqual([11]);
    expect(kiai('red-black-kata')).toEqual([6]);
  });

  it('the new buttons have no posed art yet (the katas play their mapped motion)', () => {
    const old = new Set(['low-block', 'inside-block', 'reverse-inside-block', 'high-block', 'punch', 'reverse-punch', 'backfist', 'spear-hand', 'rear-leg-front-kick', 'break-hold']);
    const used = new Set(NEW.flatMap(([, req]) => kataMoveIds(katas.get(req)!)));
    for (const m of moves) if (used.has(m.id) && !old.has(m.id)) expect(m.standIn, m.id).toBe(true);
  });

  it("Pinon 1 taps in Jay's words, with the 45-degree arrows (Dec 17)", () => {
    const name = new Map(moves.map((m) => [m.id, m.name]));
    const taps = kataBeats(katas.get('blue-kata')!).map((b) => `${b.dir} ${name.get(b.move)}${b.kiai ? ' (kiai)' : ''}`);
    const KHB = 'Knife Hand Block';
    const HOB = 'High Block / Outside Block';
    expect(taps).toEqual([
      `L ${HOB}`, 'L Trap', 'L Punch Across',
      `R ${HOB}`, 'R Trap', 'R Punch Across',
      'BR Step Up', 'B Front Kick / Outside Block',
      `F ${KHB}`, `F ${KHB}`, `F ${KHB}`, 'F Palm Down / Spear Hand (kiai)',
      `R ${KHB}`, `BR ${KHB}`, `L ${KHB}`, `BL ${KHB}`,
      'B Outside Block', 'B Rear Leg Front Kick', 'B Reverse Punch',
      'B Outside Block', 'B Rear Leg Front Kick', 'B Reverse Punch',
      'BL Push Block',
      'FL Low Block', 'FL High Block', 'FR Low Block', 'FR High Block',
    ]);
    // Trap and Step Up bring no training partner attack.
    for (const id of ['trap', 'step-up']) expect(moves.find((m) => m.id === id)!.role, id).toBe('other');
    // Only Pinon 1 and Pinon 2 have 45-degree lines; every other kata keeps the four-arrow cross.
    for (const k of katas.values()) expect(kataUsesDiagonals(k), k.id).toBe(k.id === 'pinon-1' || k.id === 'pinon-2');
  });

  it("Pinon 2, Pinon 3 and Nahanchi in Jay's words, the same way (Dec 19)", () => {
    const name = new Map(moves.map((m) => [m.id, m.name]));
    const taps = (req: string) =>
      kataBeats(katas.get(req)!).map((b) => `${b.dir} ${name.get(b.move)}${b.kiai ? ' (kiai)' : ''}`);
    expect(taps('red-kata')).toEqual([
      'L Hammer Fist', 'L Punch', 'R Low Block', 'R Hammer Fist', 'R Punch',
      'F Low Block', 'F High Block', 'F High Block', 'F High Block',
      'BR Low Block', 'BR Punch', 'BL Low Block', 'BL Punch',
      'B Low Block', 'B Punch', 'B Punch', 'B Punch',
      'FL Low Spear Hand', 'FL High Spear Hand', 'FR Low Spear Hand', 'FR High Spear Hand',
    ]);
    const OLB = 'Outside Block / Low Block';
    expect(taps('red-black-kata')).toEqual([
      'L Outside Block', `L ${OLB}`, `L ${OLB}`,
      'R Outside Block', `R ${OLB}`, `R ${OLB}`,
      'F Outside Block', 'F Palm Down / Spear Hand (kiai)',
      'B Hand to Back', 'F Low Block', 'F Punch',
      'B Fists on Hips',
      'B Wing Block', 'B Hammer Fist', 'B Wing Block', 'B Hammer Fist', 'B Wing Block', 'B Hammer Fist',
      'B Punch', 'F Elbow / Punch Across', 'F Elbow / Punch Across',
    ]);
    // Dec 20 (Jay): Nahanchi's 21 taps in his words; the salutation is the ready position, not a tap.
    expect(taps('brown-kata')).toEqual([
      'R Check the Kick', 'R Ridge Hand', 'R Elbow / Trap', 'L Low Block', 'L Punch Across',
      'L Outside Block', `F ${OLB}`, 'F Backfist / Trap', 'L Double Strike', 'R Inside Block', 'L Double Strike',
      'L Ridge Hand', 'L Elbow / Trap', 'R Low Block', 'R Punch Across',
      'R Outside Block', `F ${OLB}`, 'F Backfist / Trap', 'R Double Strike', 'L Inside Block', 'R Double Strike',
    ]);
    for (const id of ['hand-to-back', 'fists-on-hips']) expect(moves.find((m) => m.id === id)!.role, id).toBe('other');
    expect(moves.some((m) => m.id === 'cross-punch')).toBe(false);
  });

  it('plays each to the end', () => {
    for (const [, req] of NEW) {
      const k = katas.get(req)!;
      const r = newKataRun(k);
      for (const b of kataBeats(k)) {
        expect(tapKataDir(r, b.dir)).toBe('ok');
        expect(tapKataMove(r, b.move)).toBe('ok');
      }
      expect(kataDone(r)).toBe(true);
    }
  });
});
