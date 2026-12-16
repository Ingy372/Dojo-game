// Kata practice (Jay, Nov 20): stand in the middle of the logo on the Action Zone floor and tap "Kata".
// The menu lists the katas this student has reached (Basic Form 1 at white belt, then one more per belt) with a
// Time Trial switch. Playing: the hero bows in and takes the Open Leg Stance, walking is locked, an arrow pad (left)
// and the kata's technique buttons (right) appear. Tap the direction the hero faces, then the technique. A wrong
// tap gives a gentle buzz and counts as a miss; after two misses on one beat the right button glows. The finish
// is kept small (real promotions get the big celebrations): misses, time if timed, and the bests. No power,
// no Experience, no items (the rules are in packages/sim/src/kataPractice.ts).

import Phaser from 'phaser';
import {
  askKataHint,
  formatKataTime,
  kataHint,
  kataMoveIds,
  newKataRun,
  tapKataDir,
  tapKataMove,
  type Facing,
  type KataBest,
  type KataDef,
  type KataMoveDef,
  type KataRun,
  type PracticeBeat,
} from '@dojo/sim';
import { sfx } from '../audio/Sfx';
import { speak } from '../audio/voice';
import VOICE from '../../../../content/dojo/kata-voice.json';
import PRACTICE_WORDS from '../../../../content/dojo/practice-words.json';
import { reducedMotion } from '../game/motion';
import { drawBelt, hex, type BeltColors } from './belt';
import { closeX } from './boardReader';
import { GAP, GOLD, INK, MARGIN, PracticePad, text } from './practicePad';
import { view } from './theme';
import { track } from '../game/track';
import { addUiIcon, playUiIcon } from '../art/uiIcons';

const TIME_TRIAL_KEY = 'dojo.kataTimeTrial';
function savedTimeTrial(): boolean {
  try {
    return localStorage.getItem(TIME_TRIAL_KEY) === '1';
  } catch {
    return false;
  }
}
function saveTimeTrial(on: boolean): void {
  try {
    localStorage.setItem(TIME_TRIAL_KEY, on ? '1' : '0');
  } catch {
    // Private windows: the switch just isn't remembered.
  }
}

function bestLine(b: KataBest | undefined, timeTrial: boolean): string {
  if (!b || b.runs === 0) return 'Not tried yet';
  const parts = [`Fewest misses: ${b.fewestWrong ?? '-'}`];
  if (timeTrial || b.bestMs !== null) parts.push(`Best time: ${b.bestMs !== null ? formatKataTime(b.bestMs) : '-'}`);
  return parts.join('   ');
}

// ---------------------------------------------------------------- the menu

/** The kata picker. Calls `onPick` with the kata and whether the time trial is on, or `onClose`. */
export class KataMenu {
  private readonly layer: Phaser.GameObjects.Container;
  private readonly close: Phaser.GameObjects.Container;
  private timeTrial = savedTimeTrial();
  private done = false;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly katas: readonly KataDef[],
    /** The belt each kata belongs to (its colour shows on the kata's row). */
    private readonly belts: ReadonlyMap<string, BeltColors | undefined>,
    private readonly bests: Readonly<Record<string, KataBest>>,
    /** `watch`: Watch first (Jay, Nov 24): the kata is shown and said aloud, nothing to tap. */
    private readonly onPick: (k: KataDef, timeTrial: boolean, watch: boolean) => void,
    private readonly onClose: () => void,
    /** Dec 3: the Make it real switch for each kata (absent: no switch). */
    private readonly real?: (k: KataDef) => RowReal,
  ) {
    this.layer = scene.add.container(0, 0).setDepth(110);
    this.close = closeX(scene, () => this.finish(null));
    this.draw();
    if (!reducedMotion()) scene.tweens.add({ targets: this.layer, alpha: { from: 0, to: 1 }, duration: 180 });
  }

  private draw(): void {
    const s = this.scene;
    this.layer.removeAll(true);
    const { width, height } = view(s);
    this.layer.add(s.add.rectangle(0, 0, width, height, 0x0a0810, 0.82).setOrigin(0).setInteractive());
    const n = this.katas.length;
    const cw = Math.min(width - 2 * MARGIN, 620);
    // Dec 3: with the Make it real switch, up to four katas get one wide column so their names stay readable.
    const cols = n > 2 && cw > 440 && !(this.real && n <= 4) ? 2 : 1;
    const rows = Math.ceil(n / cols);
    const HEAD = 86;
    const FOOT = 70;
    const maxCh = height - 2 * MARGIN;
    const rh = Math.max(42, Math.min(58, (maxCh - HEAD - FOOT + GAP) / rows - GAP));
    const ch = Math.min(maxCh, HEAD + rows * (rh + GAP) - GAP + FOOT);
    const x0 = (width - cw) / 2;
    const y0 = (height - ch) / 2;

    menuCard(s, this.layer, width, x0, y0, cw, ch, HEAD, 'Practice Kata', 'Tap the arrow, then the move.');

    const bw = (cw - 36 - (cols - 1) * GAP) / cols;
    this.katas.forEach((k, i) => this.kataRow(k, x0 + 18 + (i % cols) * (bw + GAP), y0 + HEAD + Math.floor(i / cols) * (rh + GAP), bw, rh));
    this.toggle(width / 2, y0 + ch - FOOT / 2 - 4);
  }

  /** One kata: its belt's colour, its name, its length and the bests; tap to play. */
  private kataRow(k: KataDef, x: number, y: number, w: number, h: number): void {
    const best = this.bests[k.id];
    const parts = [`${k.steps.length} steps`];
    if (!best || best.runs === 0) parts.push('Not tried yet');
    else {
      parts.push(`Fewest misses ${best.fewestWrong ?? '-'}`);
      if (best.bestMs !== null) parts.push(`Best ${formatKataTime(best.bestMs)}`);
    }
    practiceRow(this.scene, this.layer, {
      x,
      y,
      w,
      h,
      belt: this.belts.get(k.id),
      name: k.name,
      info: parts.join('  ·  '),
      // A small gold star once the kata has been played with no misses.
      star: best?.fewestWrong === 0,
      real: this.realRow(k),
      onPick: () => this.finish(k),
      onWatch: () => this.finish(k, true),
    });
  }

  /** The Make it real switch for a kata: toggling it redraws the menu. */
  private realRow(k: KataDef): RowReal | undefined {
    const r = this.real?.(k);
    return r && { ...r, toggle: () => {
      r.toggle();
      this.draw();
    } };
  }

  /** The Time Trial switch: a stopwatch, the words, and a slider that turns green when on. */
  private toggle(cx: number, cy: number): void {
    const s = this.scene;
    const on = this.timeTrial;
    const W = 236;
    const H = 46;
    const c = s.add.container(cx, cy);
    const g = s.add.graphics();
    g.fillStyle(0x000000, 0.4).fillRoundedRect(-W / 2, -H / 2 + 4, W, H, H / 2);
    g.fillStyle(on ? 0x1f5e44 : 0x2c2440, 1).fillRoundedRect(-W / 2, -H / 2, W, H, H / 2);
    g.fillStyle(0xffffff, 0.08).fillRoundedRect(-W / 2 + 6, -H / 2 + 3, W - 12, H * 0.4, H * 0.2);
    g.lineStyle(2, on ? 0x7fe0a8 : GOLD, on ? 0.9 : 0.55).strokeRoundedRect(-W / 2, -H / 2, W, H, H / 2);
    // Stopwatch.
    const sx = -W / 2 + 26;
    // Art audit B1: the Blender stopwatch (its hand sweeps while the Time Trial is on); drawn if the art isn't loaded.
    const watch = addUiIcon(s, on ? 'stopwatch-tick' : 'stopwatch', sx, 0, 36);
    if (watch && on) playUiIcon(s, watch, 'stopwatch-tick');
    if (!watch) {
      g.lineStyle(2.5, 0xfff6e0, 1).strokeCircle(sx, 2, 10);
      g.fillStyle(0xfff6e0, 1).fillRect(sx - 3, -12, 6, 4).fillRect(sx + 7, -9, 3, 3);
      g.lineStyle(2, on ? 0x7fe0a8 : GOLD, 1).lineBetween(sx, 2, sx, -4).lineBetween(sx, 2, sx + 4, 4);
    }
    // The slider.
    const tx = W / 2 - 34;
    g.fillStyle(on ? 0x3ad17f : 0x5a5070, 1).fillRoundedRect(tx - 23, -12, 46, 24, 12);
    g.lineStyle(1.5, 0x14121c, 0.8).strokeRoundedRect(tx - 23, -12, 46, 24, 12);
    g.fillStyle(0x000000, 0.3).fillCircle(tx + (on ? 11 : -11), 2, 10);
    g.fillStyle(0xffffff, 1).fillCircle(tx + (on ? 11 : -11), 0, 10);
    c.add(g);
    if (watch) c.add(watch);
    c.add(text(s, -W / 2 + 46, 0, 'Time Trial', 17).setOrigin(0, 0.5));
    c.add(text(s, tx - 34, 0, on ? 'ON' : 'OFF', 12, on ? '#7fe0a8' : '#b8acd0').setOrigin(1, 0.5));
    const zone = s.add.zone(cx, cy, W, H + 8).setInteractive({ useHandCursor: true });
    zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
      sfx.unlock();
      sfx.tap();
      this.timeTrial = !this.timeTrial;
      saveTimeTrial(this.timeTrial);
      this.draw();
    });
    this.layer.add([c, zone]);
  }

  private finish(k: KataDef | null, watch = false): void {
    if (this.done) return;
    this.done = true;
    this.close.destroy();
    this.layer.destroy();
    if (k) this.onPick(k, watch ? false : this.timeTrial, watch);
    else this.onClose();
  }
}

/** The Make it real switch on a practice row (Dec 3): locked until the item's first clean run. */
export interface RowReal {
  on: boolean;
  unlocked: boolean;
  toggle: () => void;
}

/**
 * One practice row (a kata, a self-defense technique, a kick combo): its belt's colour in a round badge, the name, a
 * line of info, a gold star once done clean, a Watch button, and (Dec 3) an optional Make it real switch. Tap to play.
 */
export function practiceRow(
  s: Phaser.Scene,
  layer: Phaser.GameObjects.Container,
  o: { x: number; y: number; w: number; h: number; belt: BeltColors | undefined; name: string; info: string; star: boolean; real?: RowReal; onPick: () => void; onWatch: () => void },
): void {
  const { x, y, w, h } = o;
  const c = s.add.container(x + w / 2, y + h / 2);
  const g = s.add.graphics();
  g.fillStyle(0x000000, 0.4).fillRoundedRect(-w / 2, -h / 2 + 4, w, h, 12);
  g.fillStyle(0x45297a, 1).fillRoundedRect(-w / 2, -h / 2, w, h, 12);
  g.fillStyle(0x6a3fb0, 1).fillRoundedRect(-w / 2, -h / 2, w, h - 4, 12);
  g.fillStyle(0xffffff, 0.13).fillRoundedRect(-w / 2 + 4, -h / 2 + 3, w - 8, h * 0.38, 9);
  g.lineStyle(2, 0xffffff, 0.5).strokeRoundedRect(-w / 2, -h / 2, w, h, 12);
  // A round badge holding a little belt in this item's belt colour.
  const bx = -w / 2 + 26;
  g.fillStyle(0x1b1429, 0.85).fillCircle(bx, -2, 18).lineStyle(2, GOLD, 0.7).strokeCircle(bx, -2, 18);
  c.add(g);
  const belt = o.belt;
  if (belt) {
    const bg = s.add.graphics();
    drawBelt(bg, bx, -2, 28, 8, belt, 0);
    // The knot and its two hanging ends.
    bg.fillStyle(hex(belt.color)).fillRect(bx - 4, -7, 8, 10).fillRect(bx - 5, 3, 4, 9).fillRect(bx + 1, 3, 4, 9);
    bg.lineStyle(1.5, 0x14121c).strokeRect(bx - 4, -7, 8, 10).strokeRect(bx - 5, 3, 4, 9).strokeRect(bx + 1, 3, 4, 9);
    c.add(bg);
  }
  const left = -w / 2 + 52;
  const avail = w - 52 - 34;
  const name = text(s, left, -h / 2 + h * 0.34 - 2, o.name, h < 50 ? 16 : 18).setOrigin(0, 0.5);
  const info = text(s, left, h / 2 - h * 0.28, o.info, 11, '#e3d9f5').setOrigin(0, 0.5);
  for (const t of [name, info]) if (t.width > avail) t.setScale(avail / t.width);
  c.add([name, info]);
  if (o.star) {
    // Art audit B1: the Blender star; drawn if the art isn't loaded.
    const art = addUiIcon(s, 'star', w / 2 - 14, -h / 2 + 12, 22);
    if (art) c.add(art);
    else {
      const st = s.add.graphics();
      star(st, w / 2 - 14, -h / 2 + 12, 6, GOLD);
      c.add(st);
    }
  }
  const chev = s.add.graphics().lineStyle(3, INK_NUM, 0.9);
  chev.beginPath().moveTo(w / 2 - 22, -6).lineTo(w / 2 - 15, 1).lineTo(w / 2 - 22, 8).strokePath();
  c.add(chev);
  // Jay, Nov 24: a Watch button on each row: Sensei shows it and says each move before the student tries.
  const ww = 74;
  const wh = Math.min(34, h - 12);
  const wx = w / 2 - 34 - ww / 2;
  const wg = s.add.graphics();
  wg.fillStyle(0x1b1429, 0.9).fillRoundedRect(wx - ww / 2, -wh / 2, ww, wh, wh / 2).lineStyle(2, GOLD, 0.85).strokeRoundedRect(wx - ww / 2, -wh / 2, ww, wh, wh / 2);
  c.add([wg, text(s, wx, 0, VOICE.watchButton, 14, '#ffd166').setOrigin(0.5)]);
  let room = avail - ww - 8;
  // Dec 3: the Make it real switch, left of Watch (a padlock until the first clean run).
  const rw = 62;
  const rx = wx - ww / 2 - 8 - rw / 2;
  if (o.real) {
    const r = o.real;
    const rg = s.add.graphics();
    rg.fillStyle(r.on ? 0x1f5e44 : 0x1b1429, 0.9).fillRoundedRect(rx - rw / 2, -wh / 2, rw, wh, wh / 2);
    rg.lineStyle(2, r.unlocked ? (r.on ? 0x7fe0a8 : GOLD) : 0x7a6f90, 0.85).strokeRoundedRect(rx - rw / 2, -wh / 2, rw, wh, wh / 2);
    c.add(rg);
    if (!r.unlocked) {
      // A small padlock (art audit B1: the Blender one; drawn if the art isn't loaded).
      const lock = addUiIcon(s, 'padlock-locked', rx, 1, 30);
      if (lock) c.add(lock);
      else {
        rg.fillStyle(0xb8acd0, 1).fillRoundedRect(rx - 7, -2, 14, 10, 2);
        rg.lineStyle(2, 0xb8acd0, 1).beginPath().arc(rx, -2, 5, Math.PI, 0).strokePath();
      }
    }
    if (r.unlocked) c.add(text(s, rx, 0, r.on ? PRACTICE_WORDS.realOn : PRACTICE_WORDS.realOff, 11, r.on ? '#7fe0a8' : '#ffd166').setOrigin(0.5));
    room -= rw + 8;
  }
  for (const t of [name, info]) if (t.width * t.scaleX > room) t.setScale(room / t.width);
  const zone = s.add.zone(x + w / 2, y + h / 2, w, h).setInteractive({ useHandCursor: true });
  zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => {
    if (!reducedMotion()) s.tweens.add({ targets: c, scale: 0.96, duration: 70 });
  });
  zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_OUT, () => c.setScale(1));
  zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
    sfx.unlock();
    sfx.tap();
    o.onPick();
  });
  const watchZone = s.add.zone(x + w / 2 + wx, y + h / 2, ww + 8, h).setInteractive({ useHandCursor: true });
  watchZone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
    sfx.unlock();
    sfx.tap();
    o.onWatch();
  });
  layer.add([c, zone, watchZone]);
  if (o.real) {
    const r = o.real;
    const realZone = s.add.zone(x + w / 2 + rx, y + h / 2, rw + 8, h).setInteractive({ useHandCursor: true });
    realZone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => {
      sfx.unlock();
      sfx.tap();
      r.toggle();
    });
    layer.add(realZone);
  }
}

/** A practice menu's card: a drop shadow, a header band, a gold frame with corner studs, and the title with flourishes. */
export function menuCard(s: Phaser.Scene, layer: Phaser.GameObjects.Container, width: number, x0: number, y0: number, cw: number, ch: number, HEAD: number, titleText: string, subtitle: string): void {
  // The card: a drop shadow, a lighter header band, a gold frame with a thin inner line and gold corner studs.
  const g = s.add.graphics();
  g.fillStyle(0x000000, 0.45).fillRoundedRect(x0 + 3, y0 + 9, cw, ch, 20);
  g.fillStyle(0x1b1429, 0.98).fillRoundedRect(x0, y0, cw, ch, 20);
  g.fillStyle(0x2d2245, 1).fillRoundedRect(x0, y0, cw, HEAD - 10, { tl: 20, tr: 20, bl: 0, br: 0 });
  g.fillStyle(0xffffff, 0.05).fillRoundedRect(x0 + 8, y0 + 6, cw - 16, 24, 12);
  g.lineStyle(3, GOLD, 0.9).strokeRoundedRect(x0, y0, cw, ch, 20);
  g.lineStyle(1, GOLD, 0.35).strokeRoundedRect(x0 + 7, y0 + 7, cw - 14, ch - 14, 14);
  g.lineStyle(1.5, GOLD, 0.45).lineBetween(x0 + 18, y0 + HEAD - 10, x0 + cw - 18, y0 + HEAD - 10);
  for (const [dx, dy] of [
    [x0 + 16, y0 + 16],
    [x0 + cw - 16, y0 + 16],
    [x0 + 16, y0 + ch - 16],
    [x0 + cw - 16, y0 + ch - 16],
  ])
    diamond(g, dx, dy, 4, GOLD, 0.85);
  layer.add(g);

  // The title, with a gold flourish on each side.
  const title = text(s, width / 2, y0 + 12, titleText, 26, '#ffd166').setOrigin(0.5, 0);
  const fl = s.add.graphics();
  const ty = y0 + 12 + title.height / 2;
  for (const side of [-1, 1]) {
    const a = width / 2 + side * (title.width / 2 + 10);
    const b = a + side * 46;
    fl.lineStyle(2, GOLD, 0.7).lineBetween(a, ty, b, ty);
    diamond(fl, b + side * 5, ty, 5, GOLD, 0.9);
  }
  layer.add([fl, title]);
  layer.add(text(s, width / 2, y0 + 48, subtitle, 13, '#d8cdee').setOrigin(0.5, 0));
}

export const INK_NUM = 0xfff6e0;

export function diamond(g: Phaser.GameObjects.Graphics, x: number, y: number, r: number, color: number, alpha: number): void {
  g.fillStyle(color, alpha).fillTriangle(x, y - r, x + r, y, x, y + r).fillTriangle(x, y - r, x - r, y, x, y + r);
}

export function star(g: Phaser.GameObjects.Graphics, x: number, y: number, r: number, color: number): void {
  const pts: Phaser.Types.Math.Vector2Like[] = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const rr = i % 2 === 0 ? r : r * 0.45;
    pts.push({ x: x + Math.cos(a) * rr, y: y + Math.sin(a) * rr });
  }
  g.fillStyle(color, 1).fillPoints(pts, true).lineStyle(1.5, 0x14121c, 0.9).strokePoints(pts, true);
}

// ---------------------------------------------------------------- the pad

export interface KataPadHooks {
  /** The right arrow was tapped for `beat`: the hero turns to face it. */
  face(dir: Facing, beat: PracticeBeat): void;
  /** A beat was played right: the hero does the move. `index` counts beats from 0. */
  beat(beat: PracticeBeat, move: KataMoveDef, index: number): void;
  /** The last beat was played. The scene bows out, then calls `showResult`. */
  done(wrong: number, ms: number | null): void;
  /** The X: stop practising. */
  quit(): void;
  /** Watch first finished showing the kata: the scene bows out, then calls `showWatchEnd`. */
  watched?(): void;
  /** Dec 16 test: how long the move just started takes to play (a mapped clip), so Watch first waits for it. */
  clipMs?(): number | undefined;
}

const ARROW_R = 33;
const DIRS: Facing[] = ['F', 'L', 'R', 'B'];
const DIR_KEYS: Record<Facing, string[]> = { F: ['UP', 'W'], B: ['DOWN', 'S'], L: ['LEFT', 'A'], R: ['RIGHT', 'D'] };
const DIR_ANGLE: Record<Facing, number> = { F: -90, B: 90, L: 180, R: 0 };

/** Kata practice on the shared pad (ui/practicePad.ts), with the arrow pad: tap the direction, then the move. */
export class KataPad extends PracticePad {
  private run: KataRun;
  /** In Watch first: the step being shown. */
  private demoStep = 1;

  constructor(
    scene: Phaser.Scene,
    private readonly kata: KataDef,
    allMoves: readonly KataMoveDef[],
    timeTrial: boolean,
    private readonly hooks: KataPadHooks,
    /** Jay, Nov 24: Watch first. The pad plays the kata itself, lighting and saying each arrow and move. */
    watch = false,
  ) {
    const byId = new Map(allMoves.map((m) => [m.id, m]));
    super(scene, kata.name, kataMoveIds(kata).map((id) => byId.get(id)!), timeTrial, () => hooks.quit(), watch);
    this.run = newKataRun(kata);
    this.init();
  }

  /**
   * Watch first: one beat. The arrow lights and its direction is said (the hero turns), then the move lights and its
   * name is said (the hero does it). Slow on purpose, so a new belt can follow along.
   */
  protected demoBeat(): void {
    const r = this.run;
    if (r.index >= r.beats.length) {
      this.demoKey = null;
      this.refresh();
      this.demoTimer = this.scene.time.delayedCall(700, () => this.hooks.watched?.());
      return;
    }
    const beat = r.beats[r.index];
    const move = this.moves.find((m) => m.id === beat.move)!;
    this.demoKey = beat.dir;
    this.demoStep = beat.step;
    tapKataDir(r, beat.dir);
    this.press(beat.dir);
    sfx.kataArrow();
    speak(VOICE.dirs[beat.dir as keyof typeof VOICE.dirs]);
    this.hooks.face(beat.dir, beat);
    this.refresh();
    this.demoTimer = this.scene.time.delayedCall(900, () => {
      const index = r.index;
      this.demoKey = beat.move;
      tapKataMove(r, beat.move);
      this.press(beat.move);
      sfx.kataRight(index, beat.kiai);
      speak(beat.kiai ? `${move.name}. ${VOICE.kiai}` : move.name);
      this.hooks.beat(beat, move, index);
      this.refresh();
      // A special turn takes longer to play than a plain move.
      this.demoTimer = this.scene.time.delayedCall(Math.max(beat.anim ? 2600 : 1700, (this.hooks.clipMs?.() ?? 0) + 500), () => this.demoBeat());
    });
  }

  /** Hint (Jay, Nov 24): lights and says the next arrow, or the move once the arrow is chosen. The run pays 3 coins. */
  protected askHint(): string | null {
    const h = askKataHint(this.run);
    if (!h) return null;
    return 'dir' in h ? VOICE.dirs[h.dir as keyof typeof VOICE.dirs] : (this.moves.find((m) => m.id === h.move)?.name ?? '');
  }

  /** True once the Hint button was used in this run. */
  get hinted(): boolean {
    return this.run.hinted;
  }

  protected get wrongCount(): number {
    return this.run.wrong;
  }

  protected finished(wrong: number, ms: number | null): void {
    track('kata_done', { id: this.kata.id, wrong, timed: ms !== null, secs: ms === null ? 0 : Math.round(ms / 1000), watch: this.watch });
    this.hooks.done(wrong, ms);
  }

  // ---- building

  /** The arrow pad (a cross, bottom left), then the technique buttons in columns from the right edge. */
  protected buildControls(width: number, height: number): void {
    const cx = MARGIN + ARROW_R * 3 + 4;
    const cy = height - MARGIN - ARROW_R * 3 - 4;
    const off = ARROW_R * 2 + 6;
    const at: Record<Facing, [number, number]> = { F: [cx, cy - off], B: [cx, cy + off], L: [cx - off, cy], R: [cx + off, cy] };
    for (const d of DIRS) this.addArrow(d, at[d][0], at[d][1]);
    this.layoutRight(cx + off + ARROW_R, width, height);
  }

  private addArrow(d: Facing, x: number, y: number): void {
    const s = this.scene;
    const glow = s.add.graphics().fillStyle(GOLD, 0.55).fillCircle(0, 0, ARROW_R + 9).setVisible(false);
    const face = s.add.graphics();
    face.fillStyle(0x000000, 0.35).fillCircle(0, 4, ARROW_R);
    face.fillStyle(0x3a3150, 0.95).fillCircle(0, 0, ARROW_R).lineStyle(3, 0xffffff, 0.7).strokeCircle(0, 0, ARROW_R);
    face.fillStyle(0xffffff, 0.12).fillEllipse(0, -ARROW_R * 0.45, ARROW_R * 1.3, ARROW_R * 0.6);
    const arrow = s.add.graphics().fillStyle(0xfff6e0, 1);
    const a = ARROW_R * 0.5;
    arrow.fillTriangle(a, 0, -a * 0.55, -a * 0.85, -a * 0.55, a * 0.85).fillRect(-a * 1.05, -a * 0.28, a * 0.7, a * 0.56);
    arrow.setAngle(DIR_ANGLE[d]);
    const box = s.add.container(x, y, [glow, face, arrow]);
    const zone = s.add.zone(x, y, ARROW_R * 2 + 12, ARROW_R * 2 + 12).setInteractive();
    zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => this.tapDir(d));
    this.layer.add([box, zone]);
    this.buttons.push({ key: d, box, glow, x, y, hw: ARROW_R, hh: ARROW_R, round: true });
  }

  protected extraKeys(on: (name: string, fn: () => void) => void): void {
    for (const d of DIRS) for (const k of DIR_KEYS[d]) on(k, () => this.tapDir(d));
  }

  // ---- taps

  private tapDir(d: Facing): void {
    if (!this.active) return;
    sfx.unlock();
    this.startClock();
    const beat = this.run.beats[this.run.index];
    const r = tapKataDir(this.run, d);
    if (r === 'ok') {
      sfx.kataArrow();
      this.press(d);
      this.hooks.face(d, beat);
    } else if (r === 'wrong') this.miss(d);
    this.refresh();
  }

  protected tapMove(id: string): void {
    if (!this.active) return;
    sfx.unlock();
    this.startClock();
    const index = this.run.index;
    const beat = this.run.beats[index];
    const r = tapKataMove(this.run, id);
    if (r === 'need-dir') {
      sfx.kataWrong();
      this.shake(id);
      this.say('Arrow first!');
    } else if (r === 'wrong') this.miss(id);
    else if (r === 'ok') {
      this.press(id);
      sfx.kataRight(index, beat.kiai);
      this.hooks.beat(beat, this.moves.find((m) => m.id === id)!, index);
      if (this.run.index >= this.run.beats.length) this.finish();
    }
    this.refresh();
  }

  /** The finish card: misses, the time if timed, and the bests. "Again" plays the same kata. */
  showResult(o: { wrong: number; ms: number | null; best: KataBest; newBestTime: boolean; newFewest: boolean; coins?: number; firstClean?: boolean; hinted?: boolean; again: () => void; done: () => void }): void {
    const lines = [o.hinted ? (o.wrong === 0 ? VOICE.hintedResult : `${VOICE.hintedResult}  Misses: ${o.wrong}`) : o.wrong === 0 ? 'No misses. Clean form!' : `Misses: ${o.wrong}`];
    if (o.ms !== null) lines.push(`Time: ${formatKataTime(o.ms)}`);
    const bests: string[] = [];
    if (o.newFewest) bests.push('Fewest misses yet!');
    if (o.newBestTime) bests.push('Fastest time yet!');
    lines.push(bests.length ? bests.join('  ') : bestLine(o.best, o.ms !== null));
    this.resultCard({
      title: 'Kata complete!',
      lines: lines.map((l, i) => ({ text: l, size: i === 2 ? 13 : 17, color: i === 2 && bests.length ? '#7fe0a8' : INK })),
      // Nov 23: the coins this practice earned (hard work = reward)
      coinsLine: o.coins ? (o.firstClean ? `First clean kata! +${o.coins} coins` : `+${o.coins} coins`) : null,
      again: o.again,
      done: o.done,
    });
  }

  // ---- looks

  protected refresh(): void {
    const r = this.run;
    const beat = r.beats[Math.min(r.index, r.beats.length - 1)];
    const steps = this.kata.steps.length;
    this.stepText.setText(r.index >= r.beats.length ? `Step ${steps} of ${steps}` : `Step ${beat.step} of ${steps}`);
    this.missText.setText(`Misses: ${r.wrong}`);
    if (this.watch) this.stepText.setText(`${VOICE.watchTitle}: step ${this.demoStep} of ${steps}`);
    const hint = kataHint(r);
    const glowKey = this.demoKey ?? (hint ? ('dir' in hint ? hint.dir : hint.move) : null);
    this.applyGlow(glowKey, (key) => !this.watch && key === r.dir && DIRS.includes(key as Facing));
  }
}
