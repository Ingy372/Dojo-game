import Phaser from 'phaser';
import { addStage } from '../art/uiIcons';
import { reducedMotion } from '../game/motion';
import { KIT, KIT_TONE, drawPanel, kitBackdrop, kitMedal } from './kit';

/**
 * U-KIT (Jay, Nov 23): the Training Board's old violet "glass" look is retired. These names stay so the
 * screens that use them keep working, but every one now draws the one kit look (kit.ts): the royal-blue
 * sky, navy panels with a dark outline, gold for what matters.
 */
export const GLASS = {
  bgTop: KIT.sky.top,
  bgBottom: KIT.sky.bottom,
  panel: KIT.panel.mid,
  panelHi: KIT.panel.top,
  edge: KIT.ink,
  edgeHi: KIT.panel.rim,
  gold: 0xffd23f,
  goldDeep: KIT_TONE.gold.lip,
  violet: KIT_TONE.blue.base,
  violetDim: KIT_TONE.dim.base,
  tile: 0x2c3f9e,
  tileDark: 0x16206b,
  tileLine: KIT.panel.rim,
  ink: '#ffffff',
  soft: KIT.soft,
} as const;

/** The board's backdrop: the kit sky. */
export function boardBackdrop(scene: Phaser.Scene, width: number, height: number): Phaser.GameObjects.GameObject[] {
  return kitBackdrop(scene, width, height);
}

/** A kit panel (gold inner rim when `gold`). */
export function glassPanel(scene: Phaser.Scene, x: number, y: number, w: number, h: number, opts: { gold?: boolean; radius?: number; alpha?: number } = {}): Phaser.GameObjects.Graphics {
  return drawPanel(scene.add.graphics(), x, y, w, h, { radius: opts.radius ?? 16, gold: opts.gold, alpha: opts.alpha });
}

/** A spotlight and a round pedestal for a standing hero whose feet are at (cx, footY); `r` is the hero's size. */
export function heroPedestal(scene: Phaser.Scene, cx: number, footY: number, r: number, glowColor = 0xb9a6ff): Phaser.GameObjects.GameObject[] {
  const out: Phaser.GameObjects.GameObject[] = [];
  for (let i = 4; i >= 1; i--) out.push(scene.add.circle(cx, footY - r * 0.9, r * (0.8 + i * 0.38), 0x8f7bd6, 0.04));
  const glow = scene.add.circle(cx, footY - r * 0.9, r * 1.3, glowColor, 0.12);
  out.push(glow);
  out.push(scene.add.ellipse(cx, footY + r * 0.3, r * 3.1, r * 0.85, 0x000000, 0.4));
  // Art audit B2: the Blender stage; the drawn one if the art isn't loaded.
  const stage = addStage(scene, cx, footY, r * 2.9);
  if (stage) out.push(stage);
  else {
    out.push(scene.add.ellipse(cx, footY + r * 0.1, r * 2.7, r * 0.68, 0x4a3f68, 1).setStrokeStyle(2, 0x8f7bd6, 0.85));
    out.push(scene.add.ellipse(cx, footY + r * 0.02, r * 1.9, r * 0.38, 0x6a5c94, 0.6));
  }
  if (!reducedMotion()) scene.tweens.add({ targets: glow, alpha: 0.24, duration: 1600, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
  return out;
}

/** A gold level medal with the level number. */
export function levelBadge(scene: Phaser.Scene, cx: number, cy: number, r: number, level: number, _font?: string): Phaser.GameObjects.GameObject[] {
  return kitMedal(scene, cx, cy, r + 2, `${level}`);
}
