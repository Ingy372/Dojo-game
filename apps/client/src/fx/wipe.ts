import Phaser from 'phaser';
import { reducedMotion } from '../game/motion';

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 7): screen changes close and open like a camera iris instead of only fading
 * to black. One small scene that sits on top of every other screen and draws a dark sheet with a round hole:
 *
 *  - when any screen starts its usual fade-out, the hole closes to the middle in the same time;
 *  - when the next screen appears (or a screen fades back in), the hole opens again.
 *
 * It only listens to the fades the screens already do, so no screen's own code changed and nothing waits on it.
 * Safety: if a fade-out is not followed by a new screen or a fade-in, the hole opens by itself, so the game can
 * never be left behind a closed iris. It never takes taps. Reduced motion: it does nothing (plain fades stay).
 */
const COLOUR = 0x0a0810;

export class WipeScene extends Phaser.Scene {
  private sheet!: Phaser.GameObjects.Graphics;
  /** How open the hole is: 1 = fully open (nothing drawn), 0 = closed. */
  private open = 1;
  private tween: Phaser.Tweens.Tween | null = null;
  private failsafe: Phaser.Time.TimerEvent | null = null;

  constructor() {
    super('Wipe');
  }

  create(): void {
    this.sheet = this.add.graphics();
    const cams = Phaser.Cameras.Scene2D.Events;
    for (const s of this.game.scene.scenes) {
      if (s === this) continue;
      // A screen (re)starts: its cameras are new, so listen to them again, and open the hole.
      s.events.on(Phaser.Scenes.Events.CREATE, () => {
        this.watch(s, cams);
        this.to(1, 380);
      });
      if (s.sys.isActive()) this.watch(s, cams);
    }
  }

  private watch(s: Phaser.Scene, cams: typeof Phaser.Cameras.Scene2D.Events): void {
    for (const cam of s.cameras.cameras) {
      cam.off(cams.FADE_OUT_START, this.onOut, this);
      cam.off(cams.FADE_IN_START, this.onIn, this);
      cam.on(cams.FADE_OUT_START, this.onOut, this);
      cam.on(cams.FADE_IN_START, this.onIn, this);
    }
  }

  private onOut(_cam: unknown, _fx: unknown, duration: number): void {
    if (duration < 120) return;
    this.to(0, duration);
    // Nothing followed the fade-out (no new screen, no fade-in): open again rather than stay shut.
    this.failsafe?.remove();
    this.failsafe = this.time.delayedCall(duration + 1500, () => this.to(1, 300));
  }

  private onIn(_cam: unknown, _fx: unknown, duration: number): void {
    this.to(1, Math.max(300, duration));
  }

  private to(target: number, ms: number): void {
    if (reducedMotion()) {
      this.open = 1;
      this.sheet.clear();
      return;
    }
    if (target === 1) {
      this.failsafe?.remove();
      this.failsafe = null;
      if (this.open >= 1) return;
    }
    this.tween?.stop();
    this.tween = this.tweens.add({ targets: this, open: target, duration: ms, ease: target ? 'Cubic.Out' : 'Cubic.In', onUpdate: () => this.draw(), onComplete: () => this.draw() });
  }

  private draw(): void {
    const g = this.sheet;
    g.clear();
    if (this.open >= 1) return;
    const { width, height } = this.scale.gameSize;
    const full = Math.hypot(width, height) / 2;
    const r = full * this.open;
    // A very thick ring from the hole's edge outwards covers the rest of the screen.
    const thick = full * 2;
    g.lineStyle(thick, COLOUR, 1).strokeCircle(width / 2, height / 2, r + thick / 2);
    // A thin warm rim on the hole's edge.
    if (r > 2) g.lineStyle(Math.max(2, width * 0.004), 0xffd166, 0.55).strokeCircle(width / 2, height / 2, r);
  }
}
