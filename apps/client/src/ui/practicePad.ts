// The practice pad shared by kata practice (ui/kataPractice.ts) and drill practice (ui/drillPractice.ts, Dec 3):
// the title and step line, the misses counter, the optional time-trial clock, the Hint button, the step buttons
// with their glow, press and shake, the keyboard, Watch first's "Your turn!" card and the result card. Each kind of
// practice adds its own rules (kata has the arrow pad; drills do not).

import Phaser from 'phaser';
import { addMoveIcon, animateMoveIcon } from '../art/moveIcons';
import { formatKataTime, type KataMoveDef } from '@dojo/sim';
import { sfx } from '../audio/Sfx';
import { hush, speak } from '../audio/voice';
import VOICE from '../../../../content/dojo/kata-voice.json';
import { hasTouch } from '../input/TouchControls';
import { reducedMotion } from '../game/motion';
import { closeX } from './boardReader';
import { button } from './button';
import { FONT, crisp, view } from './theme';

export const MARGIN = 22;
export const MOVE_W = 132;
export const MOVE_H = 54;
export const GAP = 10;
export const INK = '#fff6e0';
export const STROKE = '#14121c';
export const GOLD = 0xffd166;
/**
 * Blocks blue, punches red, open-hand strikes purple, kicks orange, escapes green: the same colour for the same family
 * in every kata. Dec 3: steps (side step, spin, stance) teal, and grabs and throws join the escapes' green.
 */
export const FAMILY_COLOR: Record<string, number> = { block: 0x2f6fb5, punch: 0xb8432f, backfist: 0x8a3fb0, spear: 0x8a3fb0, kick: 0xc97a16, break: 0x2a8a6a, step: 0x1f7f8a };
export const NUMBER_KEYS = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE'];

export const text = (scene: Phaser.Scene, x: number, y: number, s: string, size: number, color = INK): Phaser.GameObjects.Text =>
  scene.add
    .text(x, y, s, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${size}px`, color, stroke: STROKE, strokeThickness: Math.max(3, size / 5), align: 'center' })
    .setResolution(crisp());

export interface PadButton {
  key: string;
  box: Phaser.GameObjects.Container;
  glow: Phaser.GameObjects.Graphics;
  x: number;
  y: number;
  hw: number;
  hh: number;
  round: boolean;
}

/** One line of a result card. */
export interface ResultLine {
  text: string;
  size: number;
  color?: string;
}

export abstract class PracticePad {
  protected readonly layer: Phaser.GameObjects.Container;
  /** The step buttons (inside `layer`), so a pad can swap them (Sensei Calls). */
  protected readonly moveLayer: Phaser.GameObjects.Container;
  protected readonly hud: Phaser.GameObjects.Container;
  protected readonly close: Phaser.GameObjects.Container;
  protected readonly title: Phaser.GameObjects.Text;
  protected readonly stepText: Phaser.GameObjects.Text;
  protected readonly missText: Phaser.GameObjects.Text;
  protected readonly timeText: Phaser.GameObjects.Text | null;
  protected readonly buttons: PadButton[] = [];
  protected startedAt: number | null = null;
  protected finishedMs: number | null = null;
  protected active = false;
  protected card: Phaser.GameObjects.Container | null = null;
  protected keyCleanup: Array<() => void> = [];
  /** Screen x of the middle of the open space the hero stands in. */
  freeCenterX = 0;
  /** The Hint button's box (practice only). */
  protected hintBtn: { x: number; y: number; w: number; h: number } | null = null;
  protected demoTimer: Phaser.Time.TimerEvent | null = null;
  /** In Watch first: the button lit by the demo. */
  protected demoKey: string | null = null;

  constructor(
    protected readonly scene: Phaser.Scene,
    titleText: string,
    /** The step buttons, in the order they sit on the pad. */
    protected moves: KataMoveDef[],
    protected readonly timeTrial: boolean,
    private readonly quitFn: () => void,
    /** Watch first: the pad plays the practice itself, lighting and saying each step. */
    protected readonly watch: boolean,
  ) {
    this.layer = scene.add.container(0, 0).setDepth(100).setAlpha(0);
    this.moveLayer = scene.add.container(0, 0);
    this.layer.add(this.moveLayer);
    this.hud = scene.add.container(0, 0).setDepth(100);
    this.title = text(scene, MARGIN, MARGIN - 6, titleText, 20, '#ffd166');
    this.stepText = text(scene, MARGIN, MARGIN + 20, '', 14);
    this.missText = text(scene, 0, MARGIN - 4, '', 20).setOrigin(0.5, 0);
    this.timeText = timeTrial ? text(scene, 0, MARGIN + 22, '0:00.0', 16, '#7fd4ff').setOrigin(0.5, 0) : null;
    this.hud.add([this.title, this.stepText, this.missText, ...(this.timeText ? [this.timeText] : [])]);
    this.close = closeX(scene, () => this.quitFn());
  }

  /** Called by the subclass once its own state is set up. */
  protected init(): void {
    this.build();
    this.refresh();
    this.bindKeys();
  }

  // ---- what each kind of practice decides

  /** Builds the controls left of the step buttons (the kata arrow pad) and lays out the step buttons. */
  protected abstract buildControls(width: number, height: number): void;
  /** Watch first: shows the next step (or ends). */
  protected abstract demoBeat(): void;
  /** The Hint button: lights the next step and returns the word to say, or null. */
  protected abstract askHint(): string | null;
  /** A step button was tapped. */
  protected abstract tapMove(id: string): void;
  /** Updates the step line, the misses and the glow. */
  protected abstract refresh(): void;
  /** Wrong taps so far. */
  protected abstract get wrongCount(): number;
  /** The last step was played (after the pad has faded). */
  protected abstract finished(wrong: number, ms: number | null): void;
  /** True once the Hint button was used in this run. */
  abstract get hinted(): boolean;
  /** Extra keys (the kata arrows). */
  protected extraKeys(_on: (name: string, fn: () => void) => void): void {}

  /** Shows the pad and starts listening to taps (after the bow and the ready stance). */
  start(): void {
    this.scene.tweens.add({ targets: this.layer, alpha: 1, duration: reducedMotion() ? 0 : 200 });
    if (this.watch) {
      this.say(VOICE.watchLine);
      speak(VOICE.watchLine);
      this.demoTimer = this.scene.time.delayedCall(2400, () => this.demoBeat());
      return;
    }
    this.active = true;
  }

  /** Hint (Jay, Nov 24): lights and says the next step. The run pays like a run with mistakes. */
  protected useHint(): void {
    if (!this.active) return;
    sfx.unlock();
    this.startClock();
    const word = this.askHint();
    if (word === null) return;
    sfx.tap();
    speak(word);
    this.refresh();
  }

  /** Watch first is over: "Your turn!" with Try it (plays the same practice) and Done. */
  showWatchEnd(o: { tryIt: () => void; done: () => void }): void {
    const s = this.scene;
    const { width, height } = view(s);
    const cw = Math.min(360, width - 2 * MARGIN);
    const ch = 180;
    const c = s.add.container(width / 2, height / 2).setDepth(115);
    const g = s.add.graphics();
    g.fillStyle(0x221a33, 0.96).fillRoundedRect(-cw / 2, -ch / 2, cw, ch, 18).lineStyle(3, GOLD, 0.8).strokeRoundedRect(-cw / 2, -ch / 2, cw, ch, 18);
    c.add(g);
    c.add(text(s, 0, -ch / 2 + 16, VOICE.yourTurn, 26, '#ffd166').setOrigin(0.5, 0));
    c.add(text(s, 0, -ch / 2 + 58, VOICE.yourTurnLine, 16).setOrigin(0.5, 0));
    speak(VOICE.yourTurn);
    const bw = (cw - 60) / 2;
    button(s, { x: -cw / 2 + 20, y: ch / 2 - 62, w: bw, h: 44, label: VOICE.tryIt, color: 0x6a3fb0, size: 18, onTap: o.tryIt }, c);
    button(s, { x: cw / 2 - 20 - bw, y: ch / 2 - 62, w: bw, h: 44, label: VOICE.done, color: 0x3a3150, size: 18, onTap: o.done }, c);
    if (!reducedMotion()) s.tweens.add({ targets: c, scale: { from: 0.8, to: 1 }, alpha: { from: 0, to: 1 }, duration: 220, ease: 'Back.Out' });
    this.card = c;
  }

  /** Called every frame: the running clock. */
  update(): void {
    if (this.timeText && this.startedAt !== null && this.finishedMs === null) this.timeText.setText(formatKataTime(this.scene.time.now - this.startedAt));
  }

  /** True for a screen point on any of the pad's controls (so the scene ignores it). */
  contains(x: number, y: number): boolean {
    const hb = this.hintBtn;
    if (hb && x >= hb.x - 4 && x <= hb.x + hb.w + 4 && y >= hb.y - 4 && y <= hb.y + hb.h + 4) return true;
    return this.buttons.some((b) => (b.round ? Math.hypot(x - b.x, y - b.y) <= b.hw + 6 : Math.abs(x - b.x) <= b.hw + 4 && Math.abs(y - b.y) <= b.hh + 4)) || Math.hypot(x - this.close.x, y - this.close.y) < 40;
  }

  destroy(): void {
    this.demoTimer?.remove();
    this.demoTimer = null;
    hush();
    this.keyCleanup.forEach((f) => f());
    this.keyCleanup = [];
    this.close.destroy();
    this.card?.destroy();
    this.layer.destroy();
    this.hud.destroy();
  }

  // ---- building

  private build(): void {
    const s = this.scene;
    const { width, height } = view(s);
    this.missText.setX(width / 2);
    this.timeText?.setX(width / 2);
    if (this.watch) this.missText.setVisible(false);
    else {
      // The Hint button: top right, left of the close X.
      const hw = 92;
      const hh = 44;
      const hx = width - MARGIN - 56 - hw;
      const hy = MARGIN - 6;
      this.hintBtn = { x: hx, y: hy, w: hw, h: hh };
      button(s, { x: hx, y: hy, w: hw, h: hh, label: VOICE.hintButton, color: 0x3a3150, size: 17, onTap: () => this.useHint() }, this.layer);
      this.layer.add(text(s, hx + hw / 2, hy + hh + 4, this.hintNote(), 10, '#d8cdee').setOrigin(0.5, 0));
    }
    this.buildControls(width, height);
  }

  /** The small line under the Hint button. */
  protected hintNote(): string {
    return VOICE.hintNote;
  }

  /**
   * The step buttons in columns from the right edge, with `padRight` the right edge of whatever sits left of them. A
   * short list gets big buttons; a long one (up to 9) packs them four high and a little smaller.
   */
  protected layoutRight(padRight: number, width: number, height: number): void {
    const n = this.moves.length;
    const big = n <= 3;
    const compact = n > 6;
    const w = big ? MOVE_W + 30 : MOVE_W;
    const h = big ? MOVE_H + 14 : compact ? MOVE_H - 8 : MOVE_H;
    const rowsMax = Math.max(1, Math.min(compact ? 4 : 3, Math.floor((height - 80) / (h + GAP))));
    const cols = Math.ceil(n / rowsMax);
    const rows = Math.ceil(n / cols);
    const movesLeft = width - MARGIN - cols * w - (cols - 1) * GAP;
    this.freeCenterX = (padRight + movesLeft) / 2;
    this.moves.forEach((m, i) => {
      const c = cols - 1 - Math.floor(i / rows);
      const r = i % rows;
      const x = width - MARGIN - w / 2 - c * (w + GAP);
      const y = height - MARGIN - h / 2 - (rows - 1 - r) * (h + GAP);
      this.addMove(m, i, x, y, w, h);
    });
  }

  protected addMove(m: KataMoveDef, i: number, x: number, y: number, w: number, h: number): void {
    const s = this.scene;
    const family = m.icon.split('-')[0];
    const color = FAMILY_COLOR[family] ?? FAMILY_COLOR.punch;
    const glow = s.add.graphics().fillStyle(GOLD, 0.55).fillRoundedRect(-w / 2 - 8, -h / 2 - 8, w + 16, h + 16, 18).setVisible(false);
    const face = s.add.graphics();
    face.fillStyle(0x000000, 0.35).fillRoundedRect(-w / 2, -h / 2 + 4, w, h, 14);
    face.fillStyle(color, 1).fillRoundedRect(-w / 2, -h / 2, w, h, 14).lineStyle(3, 0xffffff, 0.75).strokeRoundedRect(-w / 2, -h / 2, w, h, 14);
    face.fillStyle(0xffffff, 0.14).fillRoundedRect(-w / 2 + 4, -h / 2 + 3, w - 8, h * 0.42, 10);
    const iconSize = h * 0.62;
    // B5 (Jay OK Dec 13): the Blender step picture; the code drawing is the fallback.
    const icon = (addMoveIcon(s, m.icon, iconSize) ?? drawMoveIcon(s, m.icon, iconSize)).setPosition(-w / 2 + iconSize / 2 + 8, 0).setName('moveIcon');
    const label = s.add
      .text(-w / 2 + iconSize + 14, 0, m.name, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${m.name.length > 12 ? 12 : 15}px`, color: INK, stroke: STROKE, strokeThickness: 3, wordWrap: { width: w - iconSize - 30 } })
      .setOrigin(0, 0.5)
      .setResolution(crisp());
    const parts: Phaser.GameObjects.GameObject[] = [glow, face, icon, label];
    if (!hasTouch() && i < NUMBER_KEYS.length) parts.push(text(s, w / 2 - 10, -h / 2 + 2, String(i + 1), 11).setOrigin(1, 0));
    const box = s.add.container(x, y, parts);
    const zone = s.add.zone(x, y, w + 8, h + 8).setInteractive();
    zone.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => this.tapMove(m.id));
    this.moveLayer.add([box, zone]);
    this.buttons.push({ key: m.id, box, glow, x, y, hw: w / 2, hh: h / 2, round: false });
  }

  /** Removes the step buttons (not the arrows), ready for a new set. */
  protected clearMoves(): void {
    this.moveLayer.removeAll(true);
    for (let i = this.buttons.length - 1; i >= 0; i--) if (!this.buttons[i].round) this.buttons.splice(i, 1);
  }

  private bindKeys(): void {
    const kb = this.scene.input.keyboard;
    if (!kb) return;
    const on = (name: string, fn: () => void) => {
      const k = kb.addKey(name, true).on('down', fn);
      this.keyCleanup.push(() => k.off('down', fn));
    };
    this.extraKeys(on);
    // Read the button at press time: Sensei Calls swaps the buttons between calls.
    NUMBER_KEYS.forEach((k, i) =>
      on(k, () => {
        const m = this.moves[i];
        if (m) this.tapMove(m.id);
      }),
    );
    on('ESC', () => this.quitFn());
    if (!this.watch) on('H', () => this.useHint());
  }

  // ---- taps

  protected startClock(): void {
    if (this.startedAt === null) this.startedAt = this.scene.time.now;
  }

  protected miss(key: string): void {
    sfx.kataWrong();
    this.shake(key);
    if (!reducedMotion()) this.scene.tweens.add({ targets: this.missText, scale: { from: 1.35, to: 1 }, duration: 220, ease: 'Back.Out' });
    this.missText.setColor('#ff9a8a');
    this.scene.time.delayedCall(300, () => this.missText.setColor(INK));
  }

  protected finish(): void {
    this.active = false;
    this.finishedMs = this.timeTrial && this.startedAt !== null ? Math.round(this.scene.time.now - this.startedAt) : null;
    if (this.timeText && this.finishedMs !== null) this.timeText.setText(formatKataTime(this.finishedMs));
    this.scene.tweens.add({ targets: this.layer, alpha: 0, duration: reducedMotion() ? 0 : 250, delay: 300 });
    this.scene.time.delayedCall(450, () => this.finished(this.wrongCount, this.finishedMs));
  }

  /** A result card: a title, lines, a coins line, and Again / Done. */
  protected resultCard(o: { title: string; lines: ResultLine[]; coinsLine: string | null; again: () => void; done: () => void }): void {
    const s = this.scene;
    const { width, height } = view(s);
    const cw = Math.min(380, width - 2 * MARGIN);
    const ch = o.coinsLine ? 250 : 220;
    const c = s.add.container(width / 2, height / 2).setDepth(115);
    const g = s.add.graphics();
    g.fillStyle(0x221a33, 0.96).fillRoundedRect(-cw / 2, -ch / 2, cw, ch, 18).lineStyle(3, GOLD, 0.8).strokeRoundedRect(-cw / 2, -ch / 2, cw, ch, 18);
    c.add(g);
    c.add(text(s, 0, -ch / 2 + 14, o.title, 24, '#ffd166').setOrigin(0.5, 0));
    o.lines.forEach((l, i) => c.add(text(s, 0, -ch / 2 + 54 + i * 26, l.text, l.size, l.color ?? INK).setOrigin(0.5, 0)));
    if (o.coinsLine) c.add(text(s, 0, -ch / 2 + 54 + o.lines.length * 26 + 2, o.coinsLine, 18, '#ffd166').setOrigin(0.5, 0));
    const bw = (cw - 60) / 2;
    button(s, { x: -cw / 2 + 20, y: ch / 2 - 62, w: bw, h: 44, label: 'Again', color: 0x6a3fb0, size: 18, onTap: o.again }, c);
    button(s, { x: cw / 2 - 20 - bw, y: ch / 2 - 62, w: bw, h: 44, label: 'Done', color: 0x3a3150, size: 18, onTap: o.done }, c);
    if (!reducedMotion()) s.tweens.add({ targets: c, scale: { from: 0.8, to: 1 }, alpha: { from: 0, to: 1 }, duration: 220, ease: 'Back.Out' });
    this.card = c;
  }

  // ---- looks

  /** Lights the button `glowKey` (pulsing) and any button `lit` says stays lit. */
  protected applyGlow(glowKey: string | null, lit: (key: string) => boolean = () => false): void {
    for (const b of this.buttons) {
      const on = b.key === glowKey || lit(b.key);
      if (b.glow.visible !== on) {
        b.glow.setVisible(on);
        const icon = b.box.getByName('moveIcon');
        if (icon) animateMoveIcon(this.scene, icon, on);
        this.scene.tweens.killTweensOf(b.glow);
        b.glow.setAlpha(1);
        // The hint pulses; a chosen arrow just stays lit.
        if (on && b.key === glowKey && !reducedMotion()) this.scene.tweens.add({ targets: b.glow, alpha: 0.35, duration: 450, yoyo: true, repeat: -1 });
      }
    }
  }

  protected find(key: string): PadButton | undefined {
    return this.buttons.find((b) => b.key === key);
  }

  protected press(key: string): void {
    const b = this.find(key);
    if (!b || reducedMotion()) return;
    this.scene.tweens.killTweensOf(b.box);
    b.box.setPosition(b.x, b.y).setScale(1);
    this.scene.tweens.add({ targets: b.box, scale: { from: 0.88, to: 1 }, duration: 160, ease: 'Back.Out' });
  }

  protected shake(key: string): void {
    const b = this.find(key);
    if (!b) return;
    this.scene.tweens.killTweensOf(b.box);
    b.box.setPosition(b.x, b.y).setScale(1);
    if (reducedMotion()) return;
    this.scene.tweens.add({ targets: b.box, x: { from: b.x - 6, to: b.x }, duration: 260, ease: 'Elastic.Out', easeParams: [1.5, 0.25] });
  }

  protected say(line: string): void {
    const { width, height } = view(this.scene);
    const t = text(this.scene, width / 2, height * 0.3, line, 18).setOrigin(0.5).setDepth(105);
    this.scene.tweens.add({ targets: t, y: t.y - 14, alpha: { from: 1, to: 0 }, delay: 700, duration: 400, onComplete: () => t.destroy() });
  }
}

// ---------------------------------------------------------------- icons

/**
 * Small code-drawn pictures for the step buttons (placeholders until real icons are drawn): a fist, a foot,
 * a forearm with an arrow for the blocks. `size` is the box they fit in. Unknown icons fall back by family.
 */
export function drawMoveIcon(scene: Phaser.Scene, icon: string, size: number): Phaser.GameObjects.Graphics {
  const g = scene.add.graphics();
  const u = size / 2;
  const white = 0xfff6e0;
  g.fillStyle(0x000000, 0.25).fillCircle(0, 0, u);
  const fist = (x: number, y: number, r: number) => {
    g.fillStyle(white, 1).fillRoundedRect(x - r, y - r * 0.8, r * 2, r * 1.6, r * 0.5);
    g.lineStyle(1.5, 0x5a4030, 0.9);
    for (let i = 1; i < 4; i++) g.lineBetween(x - r + (i * r * 2) / 4, y - r * 0.8, x - r + (i * r * 2) / 4, y - r * 0.2);
  };
  const arrow = (x0: number, y0: number, x1: number, y1: number) => {
    g.lineStyle(3, GOLD, 1).lineBetween(x0, y0, x1, y1);
    const a = Math.atan2(y1 - y0, x1 - x0);
    const h = u * 0.32;
    g.fillStyle(GOLD, 1).fillTriangle(x1 + Math.cos(a) * h * 0.6, y1 + Math.sin(a) * h * 0.6, x1 + Math.cos(a + 2.4) * h, y1 + Math.sin(a + 2.4) * h, x1 + Math.cos(a - 2.4) * h, y1 + Math.sin(a - 2.4) * h);
  };
  const forearm = (x0: number, y0: number, x1: number, y1: number) => g.lineStyle(u * 0.32, white, 1).lineBetween(x0, y0, x1, y1);
  const foot = () => g.fillStyle(white, 1).fillRoundedRect(-u * 0.6, -u * 0.18, u * 1.0, u * 0.4, u * 0.18).fillRect(-u * 0.6, -u * 0.6, u * 0.36, u * 0.6);
  const arc = (r: number, a0: number, a1: number) => g.lineStyle(3, GOLD, 1).beginPath().arc(0, 0, r, a0, a1).strokePath();
  // Dec 14: the self-defense step buttons. Sizes below are in parts of the icon (1 = its half-width).
  // White is the student, the dark shape is the other person (never a face, never an injury), gold is the motion.
  const dark = 0x241a2e;
  const tip = (x: number, y: number, a: number) => {
    const h = u * 0.32;
    g.fillStyle(GOLD, 1).fillTriangle(x + Math.cos(a) * h * 0.6, y + Math.sin(a) * h * 0.6, x + Math.cos(a + 2.4) * h, y + Math.sin(a + 2.4) * h, x + Math.cos(a - 2.4) * h, y + Math.sin(a - 2.4) * h);
  };
  /** A thick line through the points (x, y, x, y, ...) with round ends and joints: an arm or a leg. */
  const seg = (color: number, w: number, p: number[]) => {
    g.lineStyle(u * w, color, 1);
    for (let i = 2; i < p.length; i += 2) g.lineBetween(p[i - 2] * u, p[i - 1] * u, p[i] * u, p[i + 1] * u);
    g.fillStyle(color, 1);
    for (let i = 0; i < p.length; i += 2) g.fillCircle(p[i] * u, p[i + 1] * u, (u * w) / 2);
  };
  const dot = (color: number, x: number, y: number, r: number) => g.fillStyle(color, 1).fillCircle(x * u, y * u, r * u);
  const box = (color: number, x: number, y: number, w: number, h: number, r: number) => g.fillStyle(color, 1).fillRoundedRect(x * u, y * u, w * u, h * u, r * u);
  const shoe = (color: number, x: number, y: number) => g.fillStyle(color, 1).fillEllipse(x * u, y * u, u * 0.3, u * 0.55);
  const fi = (x: number, y: number, r: number) => fist(x * u, y * u, r * u);
  const ar = (x0: number, y0: number, x1: number, y1: number) => arrow(x0 * u, y0 * u, x1 * u, y1 * u);
  /** A thick curved band (a hand or arm wrapped round something); angles in half-turns. */
  const curve = (color: number, w: number, cx: number, cy: number, r: number, a0: number, a1: number) =>
    g.lineStyle(u * w, color, 1).beginPath().arc(cx * u, cy * u, r * u, a0 * Math.PI, a1 * Math.PI).strokePath();
  /** A curved gold arrow from angle a0 to a1 (in half-turns; a1 below a0 turns the other way). */
  const turn = (cx: number, cy: number, r: number, a0: number, a1: number) => {
    const back = a1 < a0;
    g.lineStyle(3, GOLD, 1).beginPath().arc(cx * u, cy * u, r * u, a0 * Math.PI, a1 * Math.PI, back).strokePath();
    tip((cx + Math.cos(a1 * Math.PI) * r) * u, (cy + Math.sin(a1 * Math.PI) * r) * u, a1 * Math.PI + (back ? -1 : 1) * Math.PI * 0.5);
  };
  const gold = (x0: number, y0: number, x1: number, y1: number) => g.lineStyle(3, GOLD, 1).lineBetween(x0 * u, y0 * u, x1 * u, y1 * u);
  switch (icon) {
    case 'punch-strike-low':
    case 'punch-strike-high': {
      // The other person as a plain shape, a fist arriving low or high.
      dot(dark, 0.52, -0.52, 0.2);
      box(dark, 0.34, -0.28, 0.36, 0.95, 0.16);
      const y = icon.endsWith('low') ? 0.38 : -0.5;
      fi(0, y, 0.24);
      ar(-0.85, y, -0.5, y);
      break;
    }
    case 'block-x':
      seg(white, 0.3, [-0.5, 0.55, 0.4, -0.55]);
      seg(white, 0.3, [0.5, 0.55, -0.4, -0.55]);
      break;
    case 'block-hands-up':
      seg(white, 0.26, [-0.42, 0.6, -0.42, -0.2]);
      seg(white, 0.26, [0.42, 0.6, 0.42, -0.2]);
      dot(white, -0.42, -0.4, 0.2);
      dot(white, 0.42, -0.4, 0.2);
      ar(0, 0.6, 0, -0.4);
      break;
    case 'punch-arm':
      seg(dark, 0.26, [-0.65, 0.42, 0.65, 0.42]);
      fi(0.12, -0.05, 0.27);
      ar(-0.55, -0.65, -0.55, 0);
      break;
    case 'kick-knee':
      seg(white, 0.3, [-0.5, 0.35, 0.15, -0.3, 0.1, 0.5]);
      ar(0.62, 0.45, 0.62, -0.4);
      break;
    case 'kick-knee-pin':
      box(dark, -0.6, 0.4, 1.2, 0.24, 0.12);
      seg(white, 0.3, [-0.5, -0.5, 0, 0.2, 0.5, -0.35]);
      break;
    case 'kick-high':
      g.fillStyle(white, 1).fillRoundedRect(-u * 0.8, -u * 0.13, u * 1.0, u * 0.4, u * 0.18).fillRect(-u * 0.8, -u * 0.55, u * 0.36, u * 0.6);
      ar(0.6, 0.65, 0.6, -0.5);
      break;
    case 'kick-sweep':
      seg(dark, 0.26, [-0.1, -0.65, -0.1, 0.2]);
      box(white, 0.1, -0.05, 0.6, 0.28, 0.12);
      turn(0, -0.3, 0.85, 0.25, 0.75);
      break;
    case 'spear-chin-head':
      dot(dark, 0, 0, 0.36);
      box(white, -0.72, 0.14, 0.42, 0.26, 0.1);
      box(white, 0.3, -0.4, 0.42, 0.26, 0.1);
      turn(0, 0, 0.8, 1.1, 1.5);
      turn(0, 0, 0.8, 0.1, 0.5);
      break;
    case 'spear-palms-head':
      dot(dark, 0, 0, 0.33);
      box(white, -0.72, -0.42, 0.24, 0.84, 0.1);
      box(white, 0.48, -0.42, 0.24, 0.84, 0.1);
      break;
    case 'spear-thumbs':
      // Two thumbs-up hands going forward: the hand shape only, never the target.
      fi(-0.38, 0.32, 0.26);
      fi(0.38, 0.32, 0.26);
      box(white, -0.47, -0.4, 0.18, 0.55, 0.09);
      box(white, 0.29, -0.4, 0.18, 0.55, 0.09);
      ar(0, 0.15, 0, -0.5);
      break;
    case 'spear-ridge':
      box(white, -0.3, -0.42, 0.9, 0.34, 0.14);
      box(white, -0.62, -0.46, 0.36, 0.42, 0.1);
      turn(0, -0.25, 0.8, 0.82, 0.2);
      break;
    case 'step-slide':
      shoe(white, 0.22, 0.05);
      shoe(white, 0.6, 0.05);
      gold(-0.75, -0.25, -0.3, -0.25);
      gold(-0.75, 0.35, -0.3, 0.35);
      ar(-0.85, 0.05, -0.3, 0.05);
      break;
    case 'step-45':
      seg(dark, 0.08, [-0.4, 0, -0.4, -0.7]);
      shoe(white, -0.4, 0.4);
      ar(-0.2, 0.15, 0.45, -0.5);
      break;
    case 'step-jump':
      shoe(white, -0.2, 0.5);
      shoe(white, 0.2, 0.5);
      turn(0, 0.15, 0.6, 1.1, 1.9);
      break;
    case 'step-between':
      shoe(dark, -0.5, -0.25);
      shoe(dark, 0.5, -0.25);
      shoe(white, 0, 0.45);
      ar(0, 0.1, 0, -0.5);
      break;
    case 'step-around':
      dot(dark, 0, 0, 0.22);
      shoe(white, 0.15, 0.6);
      turn(0, 0, 0.62, 0.65, 1.95);
      break;
    case 'break-grab-head':
      dot(dark, -0.1, 0.2, 0.38);
      curve(white, 0.24, -0.1, 0.2, 0.52, 1.15, 1.85);
      ar(0.7, -0.35, 0.7, 0.4);
      break;
    case 'break-reach-back':
      seg(white, 0.26, [0.5, 0.6, 0.5, 0.15]);
      fi(-0.47, 0.38, 0.24);
      turn(0, 0.05, 0.5, 1.95, 1.1);
      break;
    case 'break-reach-across':
      seg(dark, 0.24, [0.55, -0.6, 0.55, 0.6]);
      seg(white, 0.28, [-0.7, 0.15, 0.05, 0.15]);
      fi(0.18, 0.15, 0.24);
      ar(-0.6, -0.4, 0.05, -0.4);
      break;
    case 'break-reach-behind':
      seg(dark, 0.26, [0, -0.6, 0, 0.65]);
      fi(-0.5, 0.35, 0.22);
      turn(0, 0.1, 0.5, 1.1, 1.95);
      break;
    case 'break-trap-elbow':
      seg(dark, 0.26, [-0.55, -0.55, 0.05, 0, -0.55, 0.55]);
      curve(white, 0.26, 0.05, 0, 0.45, -0.42, 0.42);
      break;
    case 'break-arm-bar':
      seg(dark, 0.26, [-0.65, -0.05, 0.65, -0.05]);
      seg(white, 0.28, [-0.05, 0.65, -0.05, 0.3]);
      ar(0.55, -0.78, 0.55, -0.42);
      break;
    case 'break-wrist-lock':
      seg(dark, 0.26, [-0.1, 0.7, -0.1, -0.05, 0.35, -0.4]);
      seg(white, 0.26, [-0.36, 0.3, 0.16, 0.3]);
      turn(-0.1, -0.05, 0.55, 0.95, 1.42);
      break;
    case 'break-shoulder-crank':
      seg(dark, 0.26, [-0.5, -0.4, 0, 0.35, 0.4, -0.1]);
      dot(dark, -0.5, -0.4, 0.22);
      dot(white, 0.4, -0.1, 0.2);
      ar(0.74, 0.4, 0.74, -0.35);
      break;
    case 'break-shoulder-lock':
      // The four-corner lock: two arms closing a square.
      seg(dark, 0.26, [-0.42, 0.45, -0.42, -0.42, 0.42, -0.42]);
      seg(white, 0.26, [-0.42, 0.45, 0.42, 0.45, 0.42, -0.42]);
      dot(GOLD, 0, 0.02, 0.14);
      break;
    case 'break-neck-control':
      dot(dark, 0, -0.2, 0.34);
      curve(white, 0.28, 0, -0.2, 0.55, 0.08, 0.92);
      break;
    case 'break-headlock':
      dot(dark, -0.15, 0.22, 0.32);
      seg(white, 0.28, [-0.65, -0.3, 0.35, -0.3, 0.35, 0.55]);
      break;
    case 'break-redirect':
      gold(0.42, -0.6, 0.42, 0.15);
      g.lineStyle(3, GOLD, 1).beginPath().arc(0, u * 0.15, u * 0.42, 0, Math.PI).strokePath();
      ar(-0.42, 0.15, -0.42, -0.4);
      fi(0, -0.2, 0.22);
      break;
    case 'break-push-down':
      box(white, -0.5, -0.55, 1.0, 0.32, 0.12);
      g.lineStyle(1.5, 0x5a4030, 0.9).lineBetween(0, -u * 0.39, u * 0.45, -u * 0.39);
      ar(0, -0.08, 0, 0.5);
      break;
    case 'break-throw-back':
      dot(dark, -0.38, -0.38, 0.22);
      turn(-0.1, 0.25, 0.65, 1.5, 1.98);
      ar(0.15, 0.6, -0.4, 0.6);
      break;
    case 'break-slam':
      ar(0, -0.7, 0, -0.05);
      box(dark, -0.55, 0.2, 1.1, 0.24, 0.12);
      gold(-0.7, 0.6, 0.7, 0.6);
      break;
    case 'block-low':
      forearm(-u * 0.55, -u * 0.35, u * 0.35, u * 0.25);
      arrow(u * 0.45, -u * 0.5, u * 0.45, u * 0.55);
      break;
    case 'block-inside':
      forearm(-u * 0.15, u * 0.55, -u * 0.15, -u * 0.45);
      arrow(u * 0.6, 0, -u * 0.05, 0);
      break;
    case 'block-high':
      forearm(-u * 0.6, -u * 0.25, u * 0.6, -u * 0.25);
      arrow(0, u * 0.6, 0, -u * 0.05);
      break;
    case 'block-knife':
      forearm(-u * 0.5, u * 0.5, -u * 0.25, -u * 0.5);
      forearm(u * 0.5, u * 0.5, u * 0.25, -u * 0.5);
      break;
    case 'block-outside':
      forearm(u * 0.15, u * 0.55, u * 0.15, -u * 0.45);
      arrow(-u * 0.05, 0, u * 0.65, 0);
      break;
    case 'block-parry':
      g.fillStyle(white, 1).fillRoundedRect(-u * 0.2, -u * 0.5, u * 0.4, u * 0.8, u * 0.15);
      arrow(u * 0.55, -u * 0.35, -u * 0.55, -u * 0.35);
      break;
    case 'block-strike-low':
    case 'block-strike-high':
      forearm(-u * 0.45, u * 0.55, -u * 0.45, -u * 0.35);
      fist(u * 0.3, icon.endsWith('low') ? u * 0.25 : -u * 0.25, u * 0.28);
      break;
    case 'punch-reverse':
      fist(u * 0.2, 0, u * 0.35);
      g.lineStyle(3, GOLD, 1).beginPath().arc(-u * 0.1, 0, u * 0.6, Math.PI * 0.6, Math.PI * 1.35).strokePath();
      break;
    case 'punch-double':
    case 'punch-double-low':
      fist(u * 0.1, -u * 0.3, u * 0.26);
      fist(u * 0.1, u * 0.3, u * 0.26);
      if (icon.endsWith('low')) arrow(-u * 0.6, -u * 0.1, -u * 0.6, u * 0.6);
      break;
    case 'punch-high':
      fist(u * 0.15, -u * 0.15, u * 0.34);
      arrow(-u * 0.6, u * 0.6, -u * 0.6, -u * 0.4);
      break;
    case 'punch-low':
      fist(u * 0.15, u * 0.15, u * 0.34);
      arrow(-u * 0.6, -u * 0.5, -u * 0.6, u * 0.5);
      break;
    case 'punch-hook':
      fist(u * 0.25, 0, u * 0.32);
      arc(u * 0.62, Math.PI * 0.75, Math.PI * 1.6);
      break;
    case 'backfist':
      fist(u * 0.15, -u * 0.1, u * 0.35);
      g.lineStyle(3, GOLD, 1).beginPath().arc(u * 0.15, u * 0.2, u * 0.55, Math.PI * 1.1, Math.PI * 1.9).strokePath();
      break;
    case 'backfist-elbow':
      forearm(-u * 0.55, -u * 0.3, u * 0.1, u * 0.2);
      forearm(u * 0.1, u * 0.2, u * 0.45, -u * 0.5);
      arc(u * 0.7, Math.PI * 0.1, Math.PI * 0.6);
      break;
    case 'kick':
      foot();
      arrow(u * 0.2, u * 0.45, u * 0.7, u * 0.45);
      break;
    case 'kick-inside':
    case 'kick-outside':
    case 'kick-round':
      foot();
      if (icon === 'kick-inside') arc(u * 0.75, Math.PI * 0.2, Math.PI * 0.8);
      else if (icon === 'kick-outside') arc(u * 0.75, Math.PI * 1.2, Math.PI * 1.8);
      else arc(u * 0.75, Math.PI * 0.6, Math.PI * 1.9);
      break;
    case 'kick-side':
      g.fillStyle(white, 1).fillRoundedRect(-u * 0.6, -u * 0.15, u * 1.15, u * 0.32, u * 0.1);
      arrow(-u * 0.3, u * 0.5, u * 0.7, u * 0.5);
      break;
    case 'kick-spin':
    case 'kick-jump-spin':
    case 'kick-butterfly':
      foot();
      g.lineStyle(3, GOLD, 1).strokeCircle(0, 0, u * 0.78);
      if (icon !== 'kick-spin') arrow(-u * 0.75, u * 0.6, -u * 0.75, -u * 0.3);
      break;
    case 'kick-stomp':
      foot();
      arrow(u * 0.5, -u * 0.7, u * 0.5, u * 0.1);
      break;
    case 'block-reverse-inside':
      forearm(u * 0.15, u * 0.55, u * 0.15, -u * 0.45);
      arrow(-u * 0.6, 0, u * 0.05, 0);
      break;
    case 'spear-hand':
    case 'spear-chin':
      // A flat open hand, fingers together, thrusting forward (up, for the chin strike).
      g.fillStyle(white, 1).fillRoundedRect(-u * 0.35, -u * 0.2, u * 0.95, u * 0.36, u * 0.14).fillRoundedRect(-u * 0.6, -u * 0.24, u * 0.36, u * 0.44, u * 0.1);
      g.lineStyle(1.5, 0x5a4030, 0.9).lineBetween(-u * 0.05, -u * 0.02, u * 0.55, -u * 0.02);
      if (icon === 'spear-chin') arrow(u * 0.6, u * 0.6, u * 0.6, -u * 0.55);
      else arrow(-u * 0.2, u * 0.5, u * 0.65, u * 0.5);
      break;
    case 'spear-palm':
      g.fillStyle(white, 1).fillCircle(u * 0.05, 0, u * 0.35).fillRoundedRect(-u * 0.6, -u * 0.18, u * 0.5, u * 0.36, u * 0.1);
      arrow(u * 0.3, u * 0.6, u * 0.75, u * 0.6);
      break;
    case 'step-side':
      g.fillStyle(white, 1).fillEllipse(-u * 0.35, u * 0.1, u * 0.3, u * 0.55).fillEllipse(u * 0.35, -u * 0.1, u * 0.3, u * 0.55);
      arrow(-u * 0.3, -u * 0.55, u * 0.6, -u * 0.55);
      break;
    case 'step-spin':
      g.lineStyle(u * 0.2, white, 1).beginPath().arc(0, 0, u * 0.5, Math.PI * 0.2, Math.PI * 1.7).strokePath();
      arrow(u * 0.45, -u * 0.35, u * 0.5, u * 0.1);
      break;
    case 'step-stance':
      g.fillStyle(white, 1).fillEllipse(-u * 0.45, u * 0.35, u * 0.3, u * 0.5).fillEllipse(u * 0.45, u * 0.35, u * 0.3, u * 0.5);
      arrow(0, u * 0.2, 0, -u * 0.6);
      break;
    case 'break-hold':
      g.lineStyle(u * 0.26, white, 1).beginPath().arc(0, 0, u * 0.55, Math.PI * 1.15, Math.PI * 1.85).strokePath();
      arrow(-u * 0.55, -u * 0.1, -u * 0.55, u * 0.6);
      arrow(u * 0.55, -u * 0.1, u * 0.55, u * 0.6);
      break;
    case 'break-wrap':
      forearm(-u * 0.6, 0, u * 0.6, 0);
      g.lineStyle(3, GOLD, 1).strokeEllipse(0, 0, u * 0.7, u * 1.0);
      break;
    case 'break-grab':
      forearm(-u * 0.6, u * 0.1, u * 0.6, u * 0.1);
      fist(0, -u * 0.05, u * 0.3);
      break;
    case 'break-throw':
      g.lineStyle(u * 0.22, white, 1).beginPath().arc(0, u * 0.1, u * 0.5, Math.PI, Math.PI * 2).strokePath();
      arrow(u * 0.5, u * 0.1, u * 0.5, u * 0.7);
      break;
    case 'punch':
    default:
      fist(u * 0.15, 0, u * 0.38);
      g.lineStyle(2.5, GOLD, 1).lineBetween(-u * 0.75, -u * 0.25, -u * 0.35, -u * 0.25).lineBetween(-u * 0.85, 0, -u * 0.35, 0).lineBetween(-u * 0.75, u * 0.25, -u * 0.35, u * 0.25);
      break;
  }
  return g;
}
