// PB-05: Fighting Style slot cards. Tap a card, then a pick. Three Powers: one Self-Defense card replaces the Tool Belt pockets.
import { describe, expect, it } from 'vitest';
import { buildTraining, characterSetup, loadFeed, newProfile, type Loadout, type TrainingState } from '../src';
import whiteNew from '../../../fixtures/1-white-belt-new.json';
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
  return { session, taps };
}

describe('PB-05 Fighting Style screen', () => {
  const belts = { white: training(white), yellow: training(yellow), orange: training(orange) } as const;

  it('shows the five slot kinds, one card each, the Self-Defense card last', () => {
    for (const t of Object.values(belts)) {
      const m = buildStyle(t, content.abilities, null);
      expect(m.cards.map((c) => c.slot)).toEqual(['stance', 'virtue', 'strike', 'kata', 'defense']);
      expect(m.cards.find((c) => c.slot === 'defense')?.label).toBe('Self-Defense');
    }
  });

  it('the Self-Defense tray lists the earned powers, oldest belt first, with their level', () => {
    const tray = buildStyle(belts.orange, content.abilities, null).trays.defense;
    expect(tray.map((p) => p.id)).toEqual(['lightning-slip', 'iron-grip', 'thunder-throw'].slice(0, tray.length));
    expect(tray.length).toBeGreaterThan(0);
    for (const p of tray) {
      expect(p.earned).toBe(true);
      expect(p.level).toBeGreaterThanOrEqual(1);
      expect(p.level).toBeLessThanOrEqual(5);
      expect(p.line).toBe(content.abilities.defensePowers.find((d) => d.id === p.id)!.text);
    }
  });

  it('a student with no self-defense sign-off sees the card locked with a line to learn one in class', () => {
    const m = buildStyle(training(whiteNew), content.abilities, null);
    const card = m.cards.find((c) => c.slot === 'defense')!;
    expect(card.locked).toBe('Learn a self-defense move in class!');
    expect(m.trays.defense).toEqual([]);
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
          } else if (card.slot === 'defense') {
            expect(loadout?.defense).toBe(pick.id);
            expect(shown.cards.find((c) => c.slot === 'defense')?.pick?.id).toBe(pick.id);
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

  it('a chosen self-defense power goes into the fight at its level, in 2 taps', () => {
    const t = belts.orange;
    const tray = buildStyle(t, content.abilities, null).trays.defense;
    const first = tray[0];
    const got = equip(t, null, 'defense', 0, first.id);
    expect(got.taps).toBe(2);
    const p = { ...newProfile(), senseiPick: false, loadout: got.session.loadout };
    expect(characterSetup(p, t, content.abilities).defense).toMatchObject({ id: first.id, level: first.level });
  });

  it('a chosen kata power goes on the KATA button and adds no always-on effects', () => {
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
    expect(first).toEqual({ id: 'help-slots', line: 'Tap a slot, then pick a move.', yielded: false });
    expect(styleHelp(['help-slots'], [], ['open'])).toBeNull();
    const waited = styleHelp([], ['seal-unlock-equip-tip'], ['open']);
    expect(waited?.yielded).toBe(true);
    expect(waited?.id).toBe('help-slots');
    const defense = styleHelp(['help-slots'], [], ['defense']);
    expect(defense).toEqual({ id: 'help-defense', line: 'Self-defense in class gives you a power.', yielded: false });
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
      const m = buildStyle(t, content.abilities, null, [], { showNote: true, triggers: ['open', 'defense', 'kata', 'kata-soon', 'kata-pick'] });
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
        // Longest first, so a longer name goes before a shorter name inside it.
        for (const name of [...names].sort((x, y) => (y?.length ?? 0) - (x?.length ?? 0))) if (name) left = left.split(name).join('');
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
