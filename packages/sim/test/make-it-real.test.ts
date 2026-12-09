// Action Zone practice G6: Make it real (training partners feed the attacks; kata attackers come from the beats).
import { describe, expect, it } from 'vitest';
import { drillPartnerCues, kataPartnerCues, newProfile, parseDrillMoves, parseDrills, parseKata, parseKataMoves, realUnlocked, recordPracticeClean, type KataDef, type PartnerCue } from '../src';
import kataMovesJson from '../../../content/dojo/kata-moves.json';
import drillMovesJson from '../../../content/dojo/drill-moves.json';
import defenseJson from '../../../content/drills/self-defense.json';

const files = import.meta.glob('../../../content/katas/*.json', { eager: true, import: 'default' });
const katas = new Map(Object.values(files).map((raw) => parseKata(raw)).map((k) => [k.id, k] as const));
const kataMoves = parseKataMoves(kataMovesJson);
const drillMoves = parseDrillMoves(drillMovesJson);
const defense = parseDrills(defenseJson, drillMoves);

describe('kata attackers', () => {
  it('every kata move says whether it blocks or strikes, and what a block answers', () => {
    for (const m of kataMoves) {
      expect(['block', 'strike', 'other'], m.id).toContain(m.role);
      if (m.role === 'block') expect(m.answers, m.id).toMatch(/^partner_/);
    }
    const by = (id: string) => kataMoves.find((m) => m.id === id)!;
    expect(by('low-block').answers).toBe('partner_low_kick');
    expect(by('high-block').answers).toBe('partner_overhead');
    expect(by('inside-block').answers).toBe('partner_hook_punch');
    expect(by('reverse-inside-block').answers).toBe('partner_hook_punch');
    expect(by('punch').role).toBe('strike');
  });

  it('Basic Form 1: an attacker appears to the left with a low kick, the punch lands, and it leaves before the turn right', () => {
    const cues = kataPartnerCues(katas.get('basic-form-1')!, kataMoves);
    expect(cues.filter((c) => c.at <= 1)).toEqual([
      { at: 0, kind: 'appear', dir: 'L', attack: 'partner_low_kick' },
      { at: 1, kind: 'hit' },
      { at: 1, kind: 'leave' },
    ]);
    expect(cues.find((c) => c.at === 2)).toEqual({ at: 2, kind: 'appear', dir: 'R', attack: 'partner_low_kick' });
  });

  it('Basic Form 2: low block, front kick, reverse punch and punch land on one attacker', () => {
    const cues = kataPartnerCues(katas.get('basic-form-2')!, kataMoves).filter((c) => c.at <= 3);
    expect(cues).toEqual([
      { at: 0, kind: 'appear', dir: 'L', attack: 'partner_low_kick' },
      { at: 1, kind: 'hit' },
      { at: 2, kind: 'hit' },
      { at: 3, kind: 'hit' },
      { at: 3, kind: 'leave' },
    ]);
  });

  it('in every kata each attacker leaves, no hit lands without one, and never more than two are out', () => {
    for (const k of katas.values()) {
      const cues = kataPartnerCues(k, kataMoves);
      let out = 0;
      let max = 0;
      for (const c of cues) {
        if (c.kind === 'appear') out++;
        if (c.kind === 'hit') expect(out, `${k.id} hit at ${c.at}`).toBeGreaterThan(0);
        if (c.kind === 'leave') {
          expect(out, `${k.id} leave at ${c.at}`).toBeGreaterThan(0);
          out--;
        }
        max = Math.max(max, out);
      }
      expect(out, k.id).toBe(0);
      expect(max, k.id).toBeLessThanOrEqual(2);
      const beats = k.steps.reduce((n, s) => n + s.beats.length, 0);
      expect(cues[cues.length - 1], k.id).toEqual({ at: beats - 1, kind: 'leave' });
      for (let i = 1; i < cues.length; i++) expect(cues[i].at, k.id).toBeGreaterThanOrEqual(cues[i - 1].at);
    }
  });

  it('a beat can keep its attacker or pick the attack', () => {
    const k: KataDef = parseKata({
      id: 'test',
      name: 'Test',
      requirement: 'x',
      stance: null,
      steps: [
        { n: 1, facing: ['L'], beats: [{ dir: 'L', move: 'low-block', real: { attack: 'partner_reach' } }, { dir: 'L', move: 'punch', real: { keep: true } }] },
        { n: 2, facing: ['L'], beats: [{ dir: 'L', move: 'low-block' }] },
      ],
    });
    const cues: PartnerCue[] = kataPartnerCues(k, kataMoves);
    expect(cues).toEqual([
      { at: 0, kind: 'appear', dir: 'L', attack: 'partner_reach' },
      { at: 1, kind: 'hit' },
      { at: 2, kind: 'leave' },
    ]);
  });
});

describe('the self-defense partner', () => {
  it('appears with the attack, answers every step, and bows after the last', () => {
    const d3 = defense.find((d) => d.number === 3)!;
    const cues = drillPartnerCues(d3);
    expect(cues[0]).toEqual({ at: 0, kind: 'appear', dir: 'F', attack: 'partner_hook_punch' });
    expect(cues.filter((c) => c.kind === 'hit')).toHaveLength(3);
    expect(cues[cues.length - 1]).toEqual({ at: 2, kind: 'leave' });
  });

  it('#12 ends with the fall before the bow', () => {
    const d12 = defense.find((d) => d.number === 12)!;
    const cues = drillPartnerCues(d12);
    const reacts = cues.filter((c): c is Extract<PartnerCue, { kind: 'hit' }> => c.kind === 'hit' && !!c.react).map((c) => c.react);
    expect(reacts[reacts.length - 1]).toBe('fall');
    expect(cues[cues.length - 1].kind).toBe('leave');
  });
});

describe('Make it real unlocks', () => {
  it('is locked on a new save, unlocked after one clean run, and for a kata already paid its first clean coins', () => {
    const p = newProfile();
    expect(realUnlocked(p, 'defense:3')).toBe(false);
    expect(realUnlocked(p, 'kata:keon')).toBe(false);
    recordPracticeClean(p, 'defense:3');
    expect(realUnlocked(p, 'defense:3')).toBe(true);
    const old = newProfile();
    old.coinOnce.push('kata:keon');
    expect(realUnlocked(old, 'kata:keon')).toBe(true);
  });
});
