// PB-05: Fighting Style slot cards. Tap a card, then a pick. A full Seal row asks which one to swap.
import { describe, expect, it } from 'vitest';
import { buildTraining, characterSetup, loadFeed, newProfile, toolPockets, type Loadout, type TrainingState } from '../src';
import { testContent } from './load-content';
import white from '../../../fixtures/2-white-belt-3-signoffs.json';
import yellow from '../../../fixtures/3-yellow-belt.json';
import orange from '../../../fixtures/6-orange-typical.json';
import green from '../../../fixtures/4-green-belt.json';
import { applyStyleTap, buildStyle, styleHelp, styleScreenLayout, type StyleSession, type StyleSlot, type StyleTap } from '../../../apps/client/src/ui/fightingStyle';
import { MIN_TAP } from '../../../apps/client/src/ui/tokens';

const content = testContent();
function training(data: unknown): TrainingState {
  const feed = loadFeed(data);
  return buildTraining(feed, content.abilities, { ms: Date.parse(feed.asOf), weekday: 3 });
}

const fresh = (): StyleSession => ({ loadout: null, open: null, swap: null, focus: null });

/** The same style-area size HomeScene gives the screen (left column and tabs; L10-B took the part switch away). */
function styleArea(width: number, height: number): { w: number; h: number } {
  const pad = height < 369 ? 8 : 16;
  const leftW = Math.min(300, width * 0.38);
  const rw = width - (pad * 2 + leftW) - pad;
  const panelH = height - (pad + 46) - pad;
  const contentH = Math.max(panelH - 20, 277);
  return { w: rw - 20, h: contentH };
}

function equip(t: TrainingState, start: Loadout | null, slot: StyleSlot, index: number, id: string): { session: StyleSession; taps: number } {
  let session: StyleSession = { ...fresh(), loadout: start };
  let taps = 0;
  const go = (tap: StyleTap) => {
    const r = applyStyleTap(session, tap, t, content.abilities);
    session = r.session;
    taps++;
    return r;
  };
  go({ kind: 'card', slot, index });
  go({ kind: 'pick', id });
  if (session.swap) {
    const card = buildStyle(t, content.abilities, session.loadout).cards.find((c) => c.slot === 'seal' && c.pick && c.pick.id !== id);
    if (card) go({ kind: 'card', slot: 'seal', index: card.index });
  }
  return { session, taps };
}

describe('PB-05 Fighting Style screen', () => {
  const belts = { white: training(white), yellow: training(yellow), orange: training(orange) } as const;

  it('shows the five slot kinds, a Tool Belt pocket per kata (3 to start), and one quiet locked pocket', () => {
    for (const t of Object.values(belts)) {
      const m = buildStyle(t, content.abilities, null);
      expect(m.cards.map((c) => c.slot).filter((s, i, all) => all.indexOf(s) === i)).toEqual(['stance', 'virtue', 'strike', 'kata', 'seal']);
      const pockets = m.cards.filter((c) => c.slot === 'seal');
      expect(pockets.filter((c) => c.locked === null).length).toBe(toolPockets(t));
      expect(pockets.filter((c) => c.locked !== null).map((c) => c.locked)).toEqual(['Learn a kata!']);
      expect(m.cards.find((c) => c.slot === 'seal')?.label).toBe('Tool');
      // Every stage 1 tool shows: earned ones first, the rest waiting at the dojo.
      expect(m.trays.seal.map((p) => p.id).sort((x, y) => Number(x) - Number(y))).toEqual(content.abilities.tools.map((x) => String(x.technique)));
      expect(m.cards.some((c) => c.slot === 'kata')).toBe(true);
    }
  });

  it('a tool card names the real technique, when it fires and what it does, with no numbers in the words', () => {
    const p = buildStyle(belts.orange, content.abilities, null).trays.seal.find((x) => x.id === '7')!;
    expect(p.name).toBe('#7 Palm Heel');
    expect(p.line).toContain('Fires: when you Great Counter.');
    expect(p.line).toContain('In class: Outside block, wrap and trap, palm heel.');
    expect(p.line).not.toMatch(/[0-9]/);
  });

  it('equips every earned pick in each slot in at most 3 taps', () => {
    for (const t of Object.values(belts)) {
      const m0 = buildStyle(t, content.abilities, null);
      for (const card of m0.cards) {
        if (card.locked) continue;
        const picks = m0.trays[card.slot].filter((p) => p.earned && !p.comingLater);
        let loadout: Loadout | null = null;
        for (const pick of picks) {
          const { session, taps } = equip(t, loadout, card.slot, card.index, pick.id);
          expect(taps).toBeLessThanOrEqual(3);
          loadout = session.loadout;
          const shown = buildStyle(t, content.abilities, loadout);
          if (card.slot === 'strike') {
            if (pick.id === 'spin-kick') expect(shown.cards.find((c) => c.slot === 'strike')?.pick?.id).toBe('spin-kick');
            else expect(loadout?.strike).toBe(pick.id);
          } else if (card.slot === 'seal') {
            expect(shown.cards.filter((c) => c.slot === 'seal' && c.pick).map((c) => c.pick!.id)).toContain(pick.id);
          } else if (card.slot === 'kata') {
            expect(loadout?.kata).toBe(pick.id);
            expect(shown.cards.find((c) => c.slot === 'kata')?.pick?.line).toBe(content.abilities.kataSignatures.find((m) => m.id === pick.id)!.text);
          } else {
            expect(shown.current[card.slot as 'stance' | 'virtue']?.id).toBe(pick.id);
          }
        }
      }
    }
  });

  it('asks which tool to swap when the pockets are full, and Cancel leaves it alone', () => {
    const t = belts.yellow;
    const tools = buildStyle(t, content.abilities, null).trays.seal.filter((p) => p.earned).map((p) => p.id);
    const pockets = toolPockets(t);
    expect(tools.length).toBeGreaterThan(pockets);
    let loadout: Loadout | null = null;
    for (let i = 0; i < pockets; i++) loadout = equip(t, loadout, 'seal', i, tools[i]).session.loadout;
    let session: StyleSession = { ...fresh(), loadout };
    const open = applyStyleTap(session, { kind: 'card', slot: 'seal', index: 0 }, t, content.abilities);
    session = open.session;
    const extra = tools[pockets];
    const full = applyStyleTap(session, { kind: 'pick', id: extra }, t, content.abilities);
    expect(full.session.swap).toBe(extra);
    expect(full.session.loadout).toBe(session.loadout);
    const cancelled = applyStyleTap(full.session, { kind: 'cancel' }, t, content.abilities);
    expect(cancelled.session.swap).toBeNull();
    expect(cancelled.session.loadout?.tools).toEqual(tools.slice(0, pockets).map(Number));
    const swapped = applyStyleTap(full.session, { kind: 'card', slot: 'seal', index: 0 }, t, content.abilities);
    expect(swapped.session.loadout?.tools).toContain(Number(extra));
    expect(swapped.session.loadout?.tools).not.toContain(Number(tools[0]));
  });

  it('a tool can still be put in a pocket in at most 3 taps, but no longer goes into the fight (Three Powers)', () => {
    const t = belts.orange;
    const got = equip(t, null, 'seal', 0, '4');
    expect(got.taps).toBeLessThanOrEqual(3);
    const p = { ...newProfile(), senseiPick: false, loadout: got.session.loadout };
    expect(characterSetup(p, t, content.abilities).tools ?? []).toEqual([]);
  });

  it('take out empties the pocket', () => {
    const t = belts.orange;
    const got = equip(t, null, 'seal', 0, '4');
    const open = applyStyleTap({ ...fresh(), loadout: got.session.loadout }, { kind: 'card', slot: 'seal', index: 0 }, t, content.abilities);
    const out = applyStyleTap(open.session, { kind: 'take-out' }, t, content.abilities);
    expect(out.session.loadout?.tools).toEqual([]);
  });

  it('Tool Belt: a chosen kata move goes on the KATA button and adds no always-on effects', () => {
    const t = belts.white;
    const kata = buildStyle(t, content.abilities, null).trays.kata.find((p) => p.earned);
    expect(kata?.id).toBe('kiai');
    const p = newProfile();
    p.senseiPick = false;
    const before = characterSetup(p, t, content.abilities);
    expect(before.kataMove).toBeNull();
    p.loadout = equip(t, null, 'kata', 0, kata!.id).session.loadout;
    const after = characterSetup(p, t, content.abilities);
    expect(after.kataMove?.id).toBe('kiai');
    expect(after.effects).toEqual(before.effects);
    expect(after.strike).toEqual(before.strike);
    expect(buildStyle(t, content.abilities, p.loadout).cards.find((c) => c.slot === 'kata')?.pick?.name).toBe('Kiai!');
  });

  it('puts a New dot on an unseen earned pick and clears it once that card is opened', () => {
    const t = belts.yellow;
    const unseen = buildStyle(t, content.abilities, null, [], { seen: [] });
    expect(unseen.cards.find((c) => c.slot === 'strike')?.newDot).toBe(true);
    const ids = unseen.trays.strike.filter((p) => p.earned).map((p) => p.id);
    const seen = buildStyle(t, content.abilities, null, [], { seen: ids });
    expect(seen.cards.find((c) => c.slot === 'strike')?.newDot).toBe(false);
    expect(buildStyle(t, content.abilities, null).cards.every((c) => !c.newDot)).toBe(true);
  });

  it('shows one help line, then never that line again, and waits when its tip already showed', () => {
    const first = styleHelp([], [], ['open']);
    expect(first).toEqual({ id: 'help-slots', line: 'Tap a slot, then pick a tool.', yielded: false });
    expect(styleHelp(['help-slots'], [], ['open'])).toBeNull();
    const waited = styleHelp([], ['seal-unlock-equip-tip'], ['open']);
    expect(waited?.yielded).toBe(true);
    expect(waited?.id).toBe('help-slots');
    const seal = styleHelp(['help-slots'], [], ['seal']);
    expect(seal?.id).toBe('help-seals');
    const swap = styleHelp(['help-slots', 'help-seals'], [], ['swap']);
    expect(swap?.line).toBe('Pockets full? Pick a tool to swap.');
  });

  it('keeps every card and the tray at least 44 pt on the two phone sizes', () => {
    for (const [width, height] of [[667, 375], [844, 390]] as const) {
      const area = styleArea(width, height);
      for (const t of Object.values(belts)) {
        const m = buildStyle(t, content.abilities, null);
        for (const note of [false, true]) {
          const L = styleScreenLayout(area.w, area.h, m.cards.map((c) => ({ slot: c.slot, index: c.index, locked: c.locked !== null })), note);
          for (const box of [...L.cards, L.tray, L.preview]) {
            expect(box.w).toBeGreaterThanOrEqual(MIN_TAP);
            expect(box.h).toBeGreaterThanOrEqual(MIN_TAP);
          }
          expect(L.icon).toBeGreaterThanOrEqual(28);
        }
      }
    }
  });

  it('keeps the slot note inside the style area on both phones', () => {
    for (const [width, height] of [[667, 375], [844, 390]] as const) {
      const area = styleArea(width, height);
      const t = training(white);
      const m = buildStyle(t, content.abilities, null);
      const L = styleScreenLayout(area.w, area.h, m.cards.map((c) => ({ slot: c.slot, index: c.index, locked: c.locked !== null })), true);
      expect(L.note).toBeTruthy();
      expect(L.note!.y).toBeGreaterThanOrEqual(0);
      expect(L.note!.y + L.note!.h).toBeLessThanOrEqual(area.h - 8);
      expect(L.note!.y).toBe(L.preview.y);
      expect(L.tray.h).toBeGreaterThanOrEqual(MIN_TAP);
      for (const card of L.cards) expect(card.h).toBeGreaterThanOrEqual(MIN_TAP);
    }
  });

  it('shows no digits on the screen except the live Self-Defense #4 label', () => {
    for (const t of [...Object.values(belts), training(green)]) {
      const m = buildStyle(t, content.abilities, null, [], { showNote: true, triggers: ['open', 'seal', 'swap', 'kata', 'kata-soon', 'kata-pick'] });
      const names = [
        ...content.abilities.families.flatMap((f) => [f.name, ...f.ranks.map((r) => r.name)]),
        ...content.abilities.strikeDefs.map((s) => s.name),
        ...content.abilities.stances.map((s) => s.name),
        ...Object.values(m.trays).flat().map((p) => p.name),
      ];
      const bits = [
        m.note, m.help?.line,
        ...m.cards.flatMap((c) => [c.label, c.locked, c.pick?.name, c.pick?.line]),
        ...Object.values(m.trays).flat().flatMap((p) => [p.name, p.line]),
      ];
      for (const bit of bits) {
        if (!bit) continue;
        // Curriculum names are shown as written (Basic Form 1, Self-Defense #4). The words around them have no digits.
        let left = bit;
        // Longest first, so a tool name ("#3 Spin Back Fist") goes before a shorter name inside it ("Back Fist").
        for (const name of [...names].sort((x, y) => (y?.length ?? 0) - (x?.length ?? 0))) if (name) left = left.split(name).join('');
        // L8-SPEC section 4: a Seal's stage is shown as "Stage 2" (the one number the spec adds).
        left = left.replace(/Stage [1-4]/, '');
        // Tool Belt: a self-defense number is shown as written ("#7", the real technique's number).
        left = left.replace(/#\d+/g, '');
        expect(left).not.toMatch(/\d/);
      }
    }
  });

  it('keeps a seeded green belt in Beginner until a Stance is equipped', () => {
    const t = training(green);
    const m = buildStyle(t, content.abilities, null);
    expect(m.current.stance?.id).toBe('beginners-stance');
    const earned = m.trays.stance.filter((p) => p.earned).map((p) => p.id);
    expect(earned).toContain('ready-stance');
    expect(earned).toContain('horse-stance');
    const setup = characterSetup(newProfile(), t, content.abilities);
    expect(setup.stances![0].id).toBe('beginners-stance');
    const picked = equip(t, null, 'stance', 0, 'ready-stance');
    expect(characterSetup({ ...newProfile(), loadout: picked.session.loadout }, t, content.abilities).stances![0].id).toBe('ready-stance');
  });

  it('Got it on the Fighting Style screen is not white text on the gold fill', () => {
    const home = Object.values(import.meta.glob('../../../apps/client/src/scenes/HomeScene.ts', { query: '?raw', import: 'default', eager: true }))[0] as string;
    // switchOn (#a8703f) with the default white label measured 4.15:1, so it used the frame brown;
    // since the Nov 18 overhaul it is the board's violet (#6b55c9, white label 5.4:1).
    const got = home.slice(home.indexOf('STYLE_WORDS.gotIt'), home.indexOf('STYLE_WORDS.gotIt') + 280);
    expect(got).toMatch(/color: GLASS\.violet/);
    expect(got).not.toMatch(/WOOD\.switchOn/);
  });
});
