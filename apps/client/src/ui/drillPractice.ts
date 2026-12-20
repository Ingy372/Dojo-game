// Action Zone practice (Jay, Dec 3): the practice menu (Kata, Self-Defense, Kick Combos, Sensei Calls), the list of
// self-defense techniques or kick combos, and the drill pad: the kata pad without the arrows. The student taps the
// steps in order and the hero performs each one; a wrong tap buzzes and counts, two misses on a step light the
// right button, Watch shows it and says each step, Hint lights the next step. The rules are in
// packages/sim/src/drills.ts; every word is in content/dojo/practice-words.json.

import { drawPanel } from './kit';
import Phaser from 'phaser';
import {
  askDrillHint,
  drillButtons,
  drillDone,
  drillHint,
  newDrillRun,
  setCleanCount,
  setDone,
  setWrong,
  tapDrillMove,
  tapSet,
  type DrillBeat,
  type DrillDef,
  type DrillMoveDef,
  type DrillRun,
  type DrillSetDef,
  type SetRun,
} from '@dojo/sim';
import { sfx } from '../audio/Sfx';
import { speak } from '../audio/voice';
import WORDS from '../../../../content/dojo/practice-words.json';
import { reducedMotion } from '../game/motion';
import { hex, type BeltColors } from './belt';
import { closeX } from './boardReader';
import { menuCard, practiceRow, type RowReal } from './kataPractice';
import { GAP, GOLD, MARGIN, MOVE_H, MOVE_W, PracticePad, text } from './practicePad';
import { view } from './theme';
import { track } from '../game/track';

/** "{n} steps" with the number filled in. */
export const fill = (s: string, v: Record<string, string | number>): string => s.replace(/\{(\w+)\}/g, (_, k: string) => String(v[k] ?? ''));

// ---------------------------------------------------------------- the practice menu

export type PracticeKind = 'kata' | 'defense' | 'kick' | 'calls';

/** The four kinds of practice. Only kinds with something to practise are shown. */
export class PracticeMenu {
  private readonly layer: Phaser.GameObjects.Container;
  private readonly close: Phaser.GameObjects.Container;
  private done = false;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly kinds: readonly PracticeKind[],
    private readonly onPick: (k: PracticeKind) => void,
    private readonly onClose: () => void,
  ) {
    this.layer = scene.add.container(0, 0).setDepth(110);
    this.close = closeX(scene, () => this.finish(null));
    this.draw();
    if (!reducedMotion()) scene.tweens.add({ targets: this.layer, alpha: { from: 0, to: 1 }, duration: 180 });
  }

  private draw(): void {
    const s = this.scene;
    const { width, height } = view(s);
    this.layer.add(s.add.rectangle(0, 0, width, height, 0x0a0810, 0.82).setOrigin(0).setInteractive());
    const n = this.kinds.length;
    const cw = Math.min(width - 2 * MARGIN, 560);
    const HEAD = 86;
    const tileH = Math.min(96, (height - 2 * MARGIN - HEAD - 24 - GAP) / 2);
    const rows = n > 2 ? 2 : 1;
    const ch = HEAD + rows * (tileH + GAP) - GAP + 24;
    const x0 = (width - cw) / 2;
    const y0 = (height - ch) / 2;
    menuCard(s, this.layer, width, x0, y0, cw, ch, HEAD, WORDS.menuTitle, WORDS.menuLine);
    const cols = n === 1 ? 1 : 2;
    const tw = (cw - 36 - (cols - 1) * GAP) / cols;
    const FACES: Record<PracticeKind, { top: number; bottom: number; rim: number }> = {
      kata: { top: 0xa86bf0, bottom: 0x6a2fc0, rim: 0xe2c4ff },
      defense: { top: 0x5aa2ff, bottom: 0x2456c8, rim: 0xb7dcff },
      kick: { top: 0xffc24a, bottom: 0xd9800f, rim: 0xfff1b0 },
      calls: { top: 0x5fd88a, bottom: 0x239a52, rim: 0xc8ffd8 },
    };
    const NAMES: Record<PracticeKind, [string, string]> = { kata: [WORDS.kata, WORDS.kataLine], defense: [WORDS.defense, WORDS.defenseLine], kick: [WORDS.kick, WORDS.kickLine], calls: [WORDS.calls, WORDS.callsLine] };
    this.kinds.forEach((k, i) => {
      const x = x0 + 18 + (i % cols) * (tw + GAP);
      const y = y0 + HEAD + Math.floor(i / cols) * (tileH + GAP);
      const c = s.add.container(x + tw / 2, y + tileH / 2);
      const g = s.add.graphics();
      // MENU POLISH (Dec 16): each choice is a kit tile in its own colour (the colours keep their meaning).
      drawPanel(g, -tw / 2, -tileH / 2, tw, tileH, { radius: 14, face: FACES[k] });
      c.add(g);
      const name = text(s, 0, -10, NAMES[k][0], 20).setOrigin(0.5);
      const line = text(s, 0, 16, NAMES[k][1], 11, '#f1ead8').setOrigin(0.5);
      for (const t of [name, line]) if (t.width > tw - 16) t.setScale((tw - 16) / t.width);
      c.add([name, line]);
      const zone = s.add.zone(x + tw / 2, y + tileH / 2, tw, tileH).setInteractive({ useHandCursor: true });
      zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => {
        if (!reducedMotion()) s.tweens.add({ targets: c, scale: 0.96, duration: 70 });
      });
      zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_OUT, () => c.setScale(1));
      zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
        sfx.unlock();
        sfx.tap();
        this.finish(k);
      });
      this.layer.add([c, zone]);
    });
  }

  private finish(k: PracticeKind | null): void {
    if (this.done) return;
    this.done = true;
    this.close.destroy();
    this.layer.destroy();
    if (k) this.onPick(k);
    else this.onClose();
  }
}

// ---------------------------------------------------------------- the drill list

/** The self-defense techniques or kick combos this student has reached. */
export class DrillMenu {
  private readonly layer: Phaser.GameObjects.Container;
  private readonly close: Phaser.GameObjects.Container;
  private done = false;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly drills: readonly DrillDef[],
    private readonly belts: ReadonlyMap<string, (BeltColors & { name?: string }) | undefined>,
    /** Clean runs per drill id. */
    private readonly clean: (d: DrillDef) => number,
    private readonly onPick: (d: DrillDef, watch: boolean) => void,
    private readonly onClose: () => void,
    /** Dec 3: the Make it real switch (self-defense only). */
    private readonly real?: (d: DrillDef) => RowReal | undefined,
    /** Dec 20 (Jay): the full sets (a belt's techniques in a row), shown as the top row of their belt. */
    private readonly sets?: { list: readonly DrillSetDef[]; clean: (s: DrillSetDef) => number; onPick: (s: DrillSetDef, watch: boolean) => void },
  ) {
    this.layer = scene.add.container(0, 0).setDepth(110);
    this.close = closeX(scene, () => this.finish(null));
    this.draw();
    if (!reducedMotion()) scene.tweens.add({ targets: this.layer, alpha: { from: 0, to: 1 }, duration: 180 });
  }

  /** The belt whose drills are shown (tabs when the student has reached more than one belt's). */
  private belt: string | null = null;

  private draw(): void {
    const s = this.scene;
    this.layer.removeAll(true);
    const { width, height } = view(s);
    this.layer.add(s.add.rectangle(0, 0, width, height, 0x0a0810, 0.82).setOrigin(0).setInteractive());
    // More than six (a yellow belt's ten techniques and up) get one tab per belt, the newest material first.
    const beltIds = [...new Set(this.drills.map((d) => d.belt))];
    const tabs = this.drills.length > 6 && beltIds.length > 1;
    if (this.belt === null || !beltIds.includes(this.belt)) this.belt = beltIds[beltIds.length - 1] ?? null;
    const shown = tabs ? this.drills.filter((d) => d.belt === this.belt) : [...this.drills];
    const n = shown.length;
    const cw = Math.min(width - 2 * MARGIN, 640);
    const cols = n > 3 && cw > 440 ? 2 : 1;
    // The full set of the belt on show: one wide row above its techniques.
    const set = shown.length > 0 && shown.every((d) => d.belt === shown[0].belt) ? this.sets?.list.find((x) => x.belt === shown[0].belt) : undefined;
    const top = set ? 1 : 0;
    const rows = Math.ceil(n / cols) + top;
    const HEAD = 86;
    const TABS = tabs ? 40 : 0;
    const FOOT = 18;
    const maxCh = height - 2 * MARGIN + 30;
    const rh = Math.max(40, Math.min(58, (maxCh - HEAD - TABS - FOOT + GAP) / rows - GAP));
    const ch = Math.min(maxCh, HEAD + TABS + rows * (rh + GAP) - GAP + FOOT);
    const x0 = (width - cw) / 2;
    const y0 = Math.max(4, (height - ch) / 2);
    const kick = this.drills[0]?.kind === 'kick';
    menuCard(s, this.layer, width, x0, y0, cw, ch, HEAD, kick ? WORDS.kickTitle : WORDS.defenseTitle, WORDS.drillLine);
    if (tabs) this.drawTabs(beltIds, x0 + 18, y0 + HEAD - 2, cw - 36);
    const bw = (cw - 36 - (cols - 1) * GAP) / cols;
    if (set && this.sets) {
      const c = this.sets.clean(set);
      const range = fill(WORDS.setInfo, { from: set.drills[0].number, to: set.drills[set.drills.length - 1].number });
      practiceRow(s, this.layer, {
        x: x0 + 18,
        y: y0 + HEAD + TABS,
        w: cw - 36,
        h: rh,
        belt: this.belts.get(set.belt),
        name: WORDS.setName,
        info: c > 0 ? `${range}  ·  ${fill(WORDS.cleanShort, { n: c })}` : range,
        star: c > 0,
        onPick: () => this.finishSet(set),
        onWatch: () => this.finishSet(set, true),
      });
    }
    shown.forEach((d, i) => {
      const steps = d.beats.length === 1 ? WORDS.oneStep : fill(WORDS.steps, { n: d.beats.length });
      const c = this.clean(d);
      const r = this.real?.(d);
      // Short, so it stays readable beside the switch; the star shows a clean run.
      const info = r ? steps : [steps, c > 0 ? fill(WORDS.cleanShort, { n: c }) : WORDS.notTried].join('  ·  ');
      practiceRow(s, this.layer, {
        x: x0 + 18 + (i % cols) * (bw + GAP),
        y: y0 + HEAD + TABS + (top + Math.floor(i / cols)) * (rh + GAP),
        w: bw,
        h: rh,
        belt: this.belts.get(d.belt),
        // The title already says which kind: "#3", "Combo 1".
        name: fill(d.kind === 'kick' ? WORDS.kickShort : WORDS.defenseShort, { n: d.number }),
        info,
        // The tick: once it has a clean run.
        star: c > 0,
        real: r && { ...r, toggle: () => {
          r.toggle();
          this.draw();
        } },
        onPick: () => this.finish(d),
        onWatch: () => this.finish(d, true),
      });
    });
  }

  /** One tab per belt, in the belt's colour; the chosen one is bigger with a gold frame. */
  private drawTabs(beltIds: string[], x: number, y: number, w: number): void {
    const s = this.scene;
    const tw = Math.min(150, (w - (beltIds.length - 1) * GAP) / beltIds.length);
    const th = 32;
    beltIds.forEach((id, i) => {
      const b = this.belts.get(id);
      const on = id === this.belt;
      const tx = x + i * (tw + GAP);
      const g = s.add.graphics();
      g.fillStyle(0x000000, 0.35).fillRoundedRect(tx, y + 3, tw, th, th / 2);
      g.fillStyle(on ? 0x6a3fb0 : 0x2c2440, 1).fillRoundedRect(tx, y, tw, th, th / 2);
      g.lineStyle(on ? 3 : 1.5, on ? GOLD : 0xffffff, on ? 0.95 : 0.4).strokeRoundedRect(tx, y, tw, th, th / 2);
      if (b) {
        g.fillStyle(hex(b.color), 1).fillRoundedRect(tx + 10, y + th / 2 - 5, 22, 10, 3);
        g.lineStyle(1.5, 0x14121c, 1).strokeRoundedRect(tx + 10, y + th / 2 - 5, 22, 10, 3);
      }
      this.layer.add(g);
      const label = text(s, tx + 40, y + th / 2, b?.name ?? id, 14, on ? '#ffd166' : '#d8cdee').setOrigin(0, 0.5);
      if (label.width > tw - 48) label.setScale((tw - 48) / label.width);
      this.layer.add(label);
      const zone = s.add.zone(tx + tw / 2, y + th / 2, tw, th + 6).setInteractive({ useHandCursor: true });
      zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
        if (on) return;
        sfx.unlock();
        sfx.tap();
        this.belt = id;
        this.draw();
      });
      this.layer.add(zone);
    });
  }

  private finish(d: DrillDef | null, watch = false): void {
    if (this.done) return;
    this.done = true;
    this.close.destroy();
    this.layer.destroy();
    if (d) this.onPick(d, watch);
    else this.onClose();
  }

  private finishSet(set: DrillSetDef, watch = false): void {
    if (this.done) return;
    this.done = true;
    this.close.destroy();
    this.layer.destroy();
    this.sets?.onPick(set, watch);
  }
}

// ---------------------------------------------------------------- the drill pad

export interface DrillPadHooks {
  /** A step was played right: the hero does it. `index` counts steps from 0. */
  beat(beat: DrillBeat, move: DrillMoveDef, index: number): void;
  /** The last step was played. The scene bows out, then calls `showResult`. */
  done(wrong: number): void;
  /** The X: stop practising. */
  quit(): void;
  /** Watch first finished: the scene bows out, then calls `showWatchEnd`. */
  watched?(): void;
}

/** Drill practice on the shared pad: no arrows, the step buttons split on both sides of the hero. */
export class DrillPad extends PracticePad {
  protected run: DrillRun;
  protected demoIndex = 0;

  constructor(
    scene: Phaser.Scene,
    protected drill: DrillDef,
    buttons: readonly DrillMoveDef[],
    protected readonly hooks: DrillPadHooks,
    watch = false,
    title = drill.name,
  ) {
    super(scene, title, [...buttons], false, () => hooks.quit(), watch);
    this.run = newDrillRun(drill);
    this.init();
  }

  protected move(id: string): DrillMoveDef {
    return this.moves.find((m) => m.id === id) as DrillMoveDef;
  }

  /** Watch first: each step lights, its name is said and the hero does it. */
  protected demoBeat(): void {
    const r = this.run;
    if (drillDone(r)) {
      this.demoKey = null;
      this.refresh();
      this.demoTimer = this.scene.time.delayedCall(700, () => this.hooks.watched?.());
      return;
    }
    const index = r.index;
    const beat = r.beats[index];
    const move = this.move(beat.move);
    this.demoKey = beat.move;
    this.demoIndex = index;
    tapDrillMove(r, beat.move);
    this.press(beat.move);
    sfx.kataRight(index, false);
    speak(move.name);
    this.hooks.beat(beat, move, index);
    this.refresh();
    this.demoTimer = this.scene.time.delayedCall(1700, () => this.demoBeat());
  }

  protected askHint(): string | null {
    const h = askDrillHint(this.run);
    return h ? this.move(h.move).name : null;
  }

  protected hintNote(): string {
    return WORDS.drillHintNote;
  }

  get hinted(): boolean {
    return this.run.hinted;
  }

  protected get wrongCount(): number {
    return this.run.wrong;
  }

  protected finished(wrong: number): void {
    track('drill_done', { id: this.drill.id, wrong, watch: this.watch });
    this.hooks.done(wrong);
  }

  /**
   * No arrows: the step buttons sit in columns on both sides (the first half on the left, in their fixed order), so the
   * hero stands in the middle of the screen.
   */
  protected buildControls(width: number, height: number): void {
    this.layoutSides(width, height);
  }

  protected layoutSides(width: number, height: number): void {
    const n = this.moves.length;
    const big = n <= 4;
    const w = big ? MOVE_W + 16 : MOVE_W;
    const top = MARGIN + 78;
    const rowsMax = Math.max(1, Math.floor((height - top - MARGIN + GAP) / (MOVE_H - 8 + GAP)));
    const perSide = Math.ceil(n / 2);
    const colsPerSide = Math.max(1, Math.ceil(perSide / rowsMax));
    const rows = Math.ceil(perSide / colsPerSide);
    const h = Math.min(big ? MOVE_H + 10 : MOVE_H, (height - top - MARGIN + GAP) / rows - GAP);
    this.freeCenterX = width / 2;
    this.moves.forEach((m, i) => {
      const right = i >= perSide;
      const j = right ? i - perSide : i;
      const col = Math.floor(j / rows);
      const row = j % rows;
      const x = right ? width - MARGIN - w / 2 - (colsPerSide - 1 - col) * (w + GAP) : MARGIN + w / 2 + col * (w + GAP);
      const y = height - MARGIN - h / 2 - (rows - 1 - row) * (h + GAP);
      this.addMove(m, i, x, y, w, h);
    });
  }

  protected tapMove(id: string): void {
    if (!this.active) return;
    sfx.unlock();
    const index = this.run.index;
    const beat = this.run.beats[index];
    const r = tapDrillMove(this.run, id);
    if (r === 'wrong') this.miss(id);
    else if (r === 'ok') {
      this.press(id);
      sfx.kataRight(index, false);
      this.hooks.beat(beat, this.move(id), index);
      if (drillDone(this.run)) this.finish();
    }
    this.refresh();
  }

  /** The finish card: misses and the coins. "Again" plays the same drill. */
  showResult(o: { wrong: number; hinted: boolean; coins: number; firstClean: boolean; cleanRuns: number; again: () => void; done: () => void }): void {
    const first = o.hinted ? (o.wrong === 0 ? WORDS.hinted : `${WORDS.hinted}  ${fill(WORDS.misses, { n: o.wrong })}`) : o.wrong === 0 ? WORDS.clean : fill(WORDS.misses, { n: o.wrong });
    const lines = [{ text: first, size: 17 }];
    if (o.cleanRuns > 0) lines.push({ text: fill(WORDS.cleanRuns, { n: o.cleanRuns }), size: 13 });
    this.resultCard({
      title: this.drill.kind === 'kick' ? WORDS.kickDone : WORDS.defenseDone,
      lines,
      coinsLine: o.coins > 0 ? fill(o.firstClean ? WORDS.firstClean : o.coins === 1 ? WORDS.oneCoin : WORDS.coins, { coins: o.coins }) : WORDS.noCoinsToday,
      again: o.again,
      done: o.done,
    });
  }

  protected refresh(): void {
    const r = this.run;
    const n = r.beats.length;
    this.stepText.setText(this.watch ? fill(WORDS.watchStepOf, { i: this.demoIndex + 1, total: n }) : fill(WORDS.stepOf, { i: Math.min(r.index + 1, n), total: n }));
    this.missText.setText(fill(WORDS.misses, { n: r.wrong }));
    const hint = drillHint(r);
    this.applyGlow(this.demoKey ?? (hint ? hint.move : null));
  }
}


// ---------------------------------------------------------------- a full set (Jay, Dec 20)

export interface SetPadHooks {
  /** A step was played right: the hero does it. */
  beat(beat: DrillBeat, move: DrillMoveDef, index: number): void;
  /** The next technique is up (the hero goes back to the ready stance). */
  next?(d: DrillDef): void;
  /** The last technique was finished. The scene bows out, then calls `showSetResult`. */
  done(run: SetRun): void;
  quit(): void;
  /** Watch first finished: the scene bows out, then calls `showWatchEnd`. */
  watched?(): void;
}

/**
 * A belt's full set on the drill pad: its techniques in number order, one after another. The number of the technique
 * being played is shown and said; its own buttons come up with it. A wrong tap counts and the set keeps going.
 */
export class SetPad extends DrillPad {
  private readonly numberText: Phaser.GameObjects.Text;

  constructor(
    scene: Phaser.Scene,
    private readonly setRun: SetRun,
    private readonly allMoves: readonly DrillMoveDef[],
    private readonly setHooks: SetPadHooks,
    watch = false,
  ) {
    super(scene, setRun.drills[0], drillButtons(setRun.drills[0], allMoves), { beat: setHooks.beat, done: () => setHooks.done(setRun), quit: setHooks.quit, watched: setHooks.watched }, watch, WORDS.setName);
    this.run = setRun.run;
    const { width } = view(scene);
    this.numberText = text(scene, width / 2, 66, '', 26, '#ffd166').setOrigin(0.5);
    this.hud.add(this.numberText);
    this.missText.setY(4).setFontSize(16);
    this.refresh();
  }

  start(): void {
    super.start();
    this.announce();
  }

  /** "#2", shown; "Number 2!", said. */
  private announce(): void {
    const d = this.setRun.drills[Math.min(this.setRun.index, this.setRun.drills.length - 1)];
    this.numberText.setText(fill(WORDS.defenseShort, { n: d.number }));
    speak(fill(WORDS.callNumber, { n: d.number }), { rate: 0.9 });
    if (!reducedMotion()) this.scene.tweens.add({ targets: this.numberText, scale: { from: 1.5, to: 1 }, duration: 260, ease: 'Back.Out' });
    this.setHooks.next?.(d);
  }

  /** The next technique's run and buttons. */
  private swap(): void {
    this.run = this.setRun.run;
    this.drill = this.setRun.drills[this.setRun.index];
    this.clearMoves();
    this.moves = drillButtons(this.drill, this.allMoves);
    const { width, height } = view(this.scene);
    this.layoutSides(width, height);
    this.demoKey = null;
    this.refresh();
    this.announce();
  }

  /** Watch first: every technique of the set in turn, each step lit, said and shown. */
  protected demoBeat(): void {
    const s = this.setRun;
    if (setDone(s)) {
      this.demoKey = null;
      this.refresh();
      this.demoTimer = this.scene.time.delayedCall(700, () => this.setHooks.watched?.());
      return;
    }
    const index = s.run.index;
    const beat = s.run.beats[index];
    const move = this.move(beat.move);
    this.demoKey = beat.move;
    this.demoIndex = index;
    const r = tapSet(s, beat.move);
    this.press(beat.move);
    sfx.kataRight(index, false);
    speak(move.name);
    this.setHooks.beat(beat, move, index);
    this.refresh();
    if (r === 'next')
      this.demoTimer = this.scene.time.delayedCall(1700, () => {
        this.swap();
        this.demoTimer = this.scene.time.delayedCall(1500, () => this.demoBeat());
      });
    else this.demoTimer = this.scene.time.delayedCall(1700, () => this.demoBeat());
  }

  /** Dec 20: a full set is noted as a set (it was counted as its last technique). */
  protected finished(wrong: number): void {
    track('set_done', { belt: this.setRun.drills[0].belt, wrong, clean: setCleanCount(this.setRun), of: this.setRun.drills.length, watch: this.watch });
    this.hooks.done(wrong);
  }

  protected get wrongCount(): number {
    return setWrong(this.setRun);
  }

  protected tapMove(id: string): void {
    if (!this.active) return;
    sfx.unlock();
    const index = this.setRun.run.index;
    const beat = this.setRun.run.beats[index];
    const r = tapSet(this.setRun, id);
    if (r === 'wrong') this.miss(id);
    else {
      this.press(id);
      sfx.kataRight(index, false);
      this.setHooks.beat(beat, this.move(id), index);
      if (r === 'next') {
        // A short pause while the last step plays, then the next technique with its own buttons.
        this.active = false;
        this.scene.time.delayedCall(1100, () => {
          if (!this.layer.active) return;
          this.swap();
          this.active = true;
        });
      } else if (r === 'done') this.finish();
    }
    this.refresh();
  }

  protected refresh(): void {
    if (!this.setRun) return;
    const s = this.setRun;
    const total = s.drills.length;
    // The run on the pad (during the pause before the next technique, still the one just finished).
    const r = this.run;
    const of = fill(WORDS.setOf, { i: Math.min(r === s.run ? s.index + 1 : s.index, total), total });
    const n = r.beats.length;
    const step = this.watch ? fill(WORDS.stepOf, { i: Math.min(this.demoIndex + 1, n), total: n }) : fill(WORDS.stepOf, { i: Math.min(r.index + 1, n), total: n });
    this.stepText.setText(`${of}  ·  ${step}`);
    this.missText.setText(fill(WORDS.misses, { n: setWrong(s) }));
    const hint = r === s.run ? drillHint(r) : null;
    this.applyGlow(this.demoKey ?? (hint ? hint.move : null));
  }

  /** The set's card: how many techniques were clean, the misses, and the coins. */
  showSetResult(o: { coins: number; allClean: boolean; wrong: number; again: () => void; done: () => void }): void {
    const total = this.setRun.drills.length;
    const lines = [{ text: o.allClean ? WORDS.setPerfect : fill(WORDS.setClean, { n: setCleanCount(this.setRun), total }), size: 17 }];
    if (o.wrong > 0) lines.push({ text: fill(WORDS.misses, { n: o.wrong }), size: 13 });
    this.resultCard({
      title: WORDS.setDone,
      lines,
      coinsLine: o.coins > 0 ? fill(o.coins === 1 ? WORDS.oneCoin : WORDS.coins, { coins: o.coins }) : WORDS.noCoinsToday,
      again: o.again,
      done: o.done,
    });
  }
}
