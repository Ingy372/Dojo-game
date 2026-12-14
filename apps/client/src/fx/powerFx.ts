// Three Powers (docs/superpowers/specs/2026-12-03-three-powers-design.md, "How the powers look"):
// one effect per power, in the colour of the belt the power belongs to. Each lasts a
// second or less, is drawn under enemy warnings (FX_DEPTH), and removes itself when it ends.
// Practice looks: Polished adds a gold edge to the same shapes; Mastered also ends with a short sparkle.
// Effects v2 (Dec 13; Jay: "redo all of the effects in the game to this standard"): when the power-fx pack is
// loaded, each power plays painted light (incoming-art/claude-auras-v2/source/power_fx.py): a wide glow tinted the
// belt colour and a white-hot core added on top as light. The code drawing stays as the fallback.
import Phaser from 'phaser';
import type { PowerLook } from '@dojo/sim';
import { reducedMotion } from '../game/motion';
import { addStatic, setStaticFrame, staticArt } from '../art/art';

/** The painted light for the powers (one small pack, loaded with the Tower). */
export const POWER_FX_PACK = 'power-fx';
/** The pack is stored at 75% of the size it was painted at. */
const ART_SCALE = 0.75;

type Pt = { x: number; y: number };

/** Where an effect plays: pixels per tile, the depth under enemy warnings, and how to put an object on the world camera. */
export interface PowerFxPlace {
  tile: number;
  depth: number;
  add: (o: Phaser.GameObjects.GameObject) => void;
}

export interface PowerFxOpts {
  /** The belt colour of the power (from the belt data). */
  color: number;
  /** 1 to 5 for a self-defense power; 1 for a kata power. */
  level: number;
  look: PowerLook;
  place: PowerFxPlace;
  /** The power's target (the closest enemy), when there is one. */
  target?: Pt;
  /** Where the hero was before the move (Lightning Slip, Kick Rush). */
  from?: Pt;
  /** The hero's facing (Breaker Punch's guard). */
  facing?: Pt;
  /** Tiles: Thunder Throw's ground shake, Kiai! and Breaker Punch's reach. */
  radius?: number;
}

const GOLD = 0xffd166;
/** The longest any power effect lasts (spec: about a second or less). */
export const POWER_FX_MAX_MS = 1000;

/** A pale belt colour (white) is warmed toward gold, so the white belt's light reads as white-gold. */
export function powerTint(hex: string): number {
  const c = parseInt(hex.replace('#', ''), 16);
  const r = (c >> 16) & 255;
  const g = (c >> 8) & 255;
  const b = c & 255;
  if (r + g + b < 690) return c;
  // Mix 35% gold into a near-white colour.
  const mix = (a: number, gold: number) => Math.round(a * 0.65 + gold * 0.35);
  return (mix(r, 0xff) << 16) | (mix(g, 0xd1) << 8) | mix(b, 0x66);
}

/** Plays the effect for this power id at `at` (tiles). Unknown ids play nothing. */
export function playPowerFx(scene: Phaser.Scene, id: string, at: Pt, opts: PowerFxOpts): void {
  const fx = new Fx(scene, opts);
  switch (id) {
    case 'lightning-slip':
      fx.slip(opts.from ?? at, at, opts.target);
      break;
    case 'iron-grip':
      fx.grip(opts.target ?? at);
      break;
    case 'thunder-throw':
      fx.throwDown(opts.target ?? at, opts.radius ?? 1);
      break;
    case 'kiai':
      fx.kiai(at, opts.radius ?? 2);
      break;
    case 'kick-rush':
      fx.rush(opts.from ?? at, at);
      break;
    case 'breaker-punch':
      fx.breaker(at, opts.facing ?? { x: 1, y: 0 }, opts.radius ?? 1.6);
      break;
    default:
      return;
  }
  if (opts.look === 'mastered') fx.sparkle(opts.target ?? at);
}

class Fx {
  private readonly t: number;
  private readonly calm = reducedMotion();
  constructor(
    private readonly scene: Phaser.Scene,
    private readonly o: PowerFxOpts,
  ) {
    this.t = o.place.tile;
  }

  private gfx(): Phaser.GameObjects.Graphics {
    const g = this.scene.add.graphics().setDepth(this.o.place.depth);
    this.o.place.add(g);
    return g;
  }

  /** Fades an object out and removes it. */
  private fade(target: Phaser.GameObjects.Graphics, ms: number, delay = 0, extra: Record<string, unknown> = {}): void {
    this.scene.tweens.add({ targets: target, alpha: 0, duration: Math.min(ms, POWER_FX_MAX_MS - delay), delay, ease: 'Cubic.In', ...extra, onComplete: () => target.destroy() });
  }

  /**
   * Plays one painted piece at a spot (pixels) and removes it. `size` is screen pixels per painted pixel (sx, and sy
   * when the piece is stretched along its length). False when the art isn't loaded (the caller draws in code).
   */
  private art(name: string, at: Pt, size: number, o: { sy?: number; rot?: number; delay?: number; tint?: number; alpha?: number } = {}): boolean {
    const s = staticArt(this.scene, POWER_FX_PACK, name);
    if (!s) return false;
    const images = addStatic(this.scene, POWER_FX_PACK, name, at.x, at.y);
    const [glow, core] = images;
    const gold = this.polished && o.tint === undefined;
    glow?.setTint(o.tint ?? this.o.color);
    // Polished and Mastered: the white-hot middle turns gold.
    core?.setTint(gold || o.tint === GOLD ? 0xffe9a8 : 0xffffff);
    for (const im of images) {
      // The coloured glow is drawn normally, so the belt colour stays true on a pale floor; only the core is added light.
      im.setBlendMode(im === core ? Phaser.BlendModes.ADD : Phaser.BlendModes.NORMAL).setDepth(this.o.place.depth).setScale(size / ART_SCALE, (o.sy ?? size) / ART_SCALE).setRotation(o.rot ?? 0).setAlpha(o.alpha ?? 1).setVisible(false);
      this.o.place.add(im);
    }
    if (gold && glow) {
      // The gold edge: a second, slightly larger glow in gold.
      const [edge, spare] = addStatic(this.scene, POWER_FX_PACK, name, at.x, at.y);
      spare?.destroy();
      edge.setTint(GOLD).setDepth(this.o.place.depth).setScale((size * 1.06) / ART_SCALE, ((o.sy ?? size) * 1.06) / ART_SCALE).setRotation(o.rot ?? 0).setAlpha(0.55 * (o.alpha ?? 1)).setVisible(false);
      this.o.place.add(edge);
      images.push(edge);
    }
    const ms = Math.min((s.frames / (s.fps ?? 24)) * 1000, POWER_FX_MAX_MS - (o.delay ?? 0));
    // Reduced motion: one bright still picture that fades, instead of the flicker.
    const still = Math.floor(s.frames * 0.35);
    this.scene.tweens.addCounter({
      from: 0,
      to: s.frames - 0.01,
      duration: ms,
      delay: o.delay ?? 0,
      onStart: () => images.forEach((im) => im.setVisible(true)),
      onUpdate: (tw) => {
        const v = tw.getValue() ?? 0;
        if (this.calm) images.forEach((im, i) => im.setAlpha((i === 2 ? 0.55 : 1) * (o.alpha ?? 1) * (1 - v / s.frames)));
        setStaticFrame(this.scene, POWER_FX_PACK, name, images.slice(0, 2), this.calm ? still : Math.floor(v));
        if (images[2]) setStaticFrame(this.scene, POWER_FX_PACK, name, [images[2]], this.calm ? still : Math.floor(v));
      },
      onComplete: () => images.forEach((im) => im.destroy()),
    });
    return true;
  }

  /** A painted piece stretched from one spot to another (the bolt and the rush trail run 300 painted pixels). */
  private artAlong(name: string, a: Pt, b: Pt, thick: number, delay = 0): boolean {
    const len = Math.hypot(b.x - a.x, b.y - a.y);
    if (len < 4) return !!staticArt(this.scene, POWER_FX_PACK, name);
    return this.art(name, a, len / 300, { sy: thick, rot: Math.atan2(b.y - a.y, b.x - a.x), delay });
  }

  private get polished(): boolean {
    return this.o.look !== 'plain';
  }

  private px(p: Pt): Pt {
    return { x: p.x * this.t, y: p.y * this.t };
  }

  /** A line with a soft glow; Polished draws a thin gold edge on both sides. */
  private glowLine(g: Phaser.GameObjects.Graphics, a: Pt, b: Pt, width: number, alpha = 1): void {
    if (this.polished) g.lineStyle(width + 6, GOLD, 0.9 * alpha).lineBetween(a.x, a.y, b.x, b.y);
    g.lineStyle(width + 4, this.o.color, 0.35 * alpha).lineBetween(a.x, a.y, b.x, b.y);
    g.lineStyle(width, this.o.color, alpha).lineBetween(a.x, a.y, b.x, b.y);
    g.lineStyle(Math.max(1, width / 3), 0xffffff, 0.9 * alpha).lineBetween(a.x, a.y, b.x, b.y);
  }

  private ringStroke(g: Phaser.GameObjects.Graphics, c: Pt, r: number, width: number, alpha = 1): void {
    if (this.polished) g.lineStyle(width + 4, GOLD, 0.9 * alpha).strokeCircle(c.x, c.y, r);
    g.lineStyle(width, this.o.color, alpha).strokeCircle(c.x, c.y, r);
  }

  /** Small star bursts (hits landing), one after another. */
  private bursts(at: Pt, count: number, startMs: number, gapMs: number): void {
    const c = this.px(at);
    for (let i = 0; i < count; i++) {
      const a = (i * 2.4) % (Math.PI * 2);
      const x = c.x + Math.cos(a) * this.t * 0.18;
      const y = c.y + Math.sin(a) * this.t * 0.18 - this.t * 0.3;
      if (this.art('pw-burst', { x, y }, this.t / 96, { rot: a, delay: startMs + i * gapMs })) continue;
      const g = this.gfx();
      const r = this.t * 0.2;
      g.fillStyle(this.polished ? GOLD : this.o.color, 1);
      g.fillPoints(starPoints(x, y, r, r * 0.35, 4), true);
      g.setAlpha(0);
      this.scene.tweens.add({ targets: g, alpha: 1, duration: 40, delay: startMs + i * gapMs, onComplete: () => this.fade(g, 160) });
    }
  }

  /** Lightning Slip: a streak of light from the old spot to the new one (longer and brighter with level), then quick punches. */
  slip(from: Pt, to: Pt, target?: Pt): void {
    const a = this.px(from);
    const b = this.px(to);
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const len = Math.hypot(dx, dy) || 1;
    // Level 1 streak starts at the old spot; each level reaches a little further back.
    const back = (this.o.level - 1) * 0.12 * this.t;
    const start = { x: a.x - (dx / len) * back, y: a.y - (dy / len) * back };
    if (this.artAlong('pw-bolt', start, b, (this.t / 80) * (0.85 + this.o.level * 0.07))) {
      if (target) this.bursts(target, this.o.level + 1, 60, 60);
      return;
    }
    const g = this.gfx();
    this.glowLine(g, start, b, 4 + this.o.level, 0.55 + this.o.level * 0.09);
    // A few zigzag sparks along the streak.
    for (let i = 1; i <= 3; i++) {
      const f = i / 4;
      const m = { x: start.x + (b.x - start.x) * f, y: start.y + (b.y - start.y) * f };
      const n = { x: -dy / len, y: dx / len };
      const k = (i % 2 ? 1 : -1) * this.t * 0.18;
      g.lineStyle(2, 0xffffff, 0.9).lineBetween(m.x, m.y, m.x + n.x * k, m.y + n.y * k);
    }
    this.fade(g, 420);
    if (target) this.bursts(target, this.o.level + 1, 60, 60);
  }

  /** Iron Grip: a ring that closes on the target (thicker with level), then a strike flash. */
  grip(target: Pt): void {
    const c = this.px(target);
    if (this.art('pw-grip', c, (this.t * 1.1) / 120, { alpha: 0.7 + this.o.level * 0.06 })) {
      this.bursts(target, 1, 280, 0);
      return;
    }
    const g = this.gfx();
    const width = 3 + this.o.level;
    const r0 = this.t * 1.1;
    const r1 = this.t * 0.45;
    const state = { r: r0 };
    const draw = () => {
      g.clear();
      this.ringStroke(g, c, state.r, width);
    };
    draw();
    this.scene.tweens.add({ targets: state, r: r1, duration: this.calm ? 1 : 260, ease: 'Cubic.Out', onUpdate: draw, onComplete: draw });
    this.fade(g, 300, 300);
    this.bursts(target, 1, 280, 0);
  }

  /** Thunder Throw: cracks in the ground and a ring the size of the shake's reach, with a short shake. */
  throwDown(target: Pt, radius: number): void {
    const c = this.px(target);
    const reach = radius * this.t;
    if (this.art('pw-cracks', c, reach / 120)) {
      this.art('pw-ring', c, reach / 120, { delay: 60 });
      if (!this.calm) this.scene.cameras.main.shake(140, 0.004 + radius * 0.001);
      return;
    }
    const g = this.gfx();
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + 0.3;
      let p = { x: c.x, y: c.y };
      const steps = 3;
      for (let s = 1; s <= steps; s++) {
        const d = (reach * s) / steps;
        const wob = (s % 2 ? 0.22 : -0.22);
        const q = { x: c.x + Math.cos(a + wob) * d, y: c.y + Math.sin(a + wob) * d };
        if (this.polished) g.lineStyle(5, GOLD, 0.85).lineBetween(p.x, p.y, q.x, q.y);
        g.lineStyle(3, 0x2a1d12, 0.85).lineBetween(p.x, p.y, q.x, q.y);
        g.lineStyle(1.5, this.o.color, 1).lineBetween(p.x, p.y, q.x, q.y);
        p = q;
      }
    }
    this.fade(g, 450, 350);
    const ring = this.gfx();
    const state = { r: reach * 0.3 };
    const draw = () => {
      ring.clear();
      this.ringStroke(ring, c, state.r, 5);
    };
    draw();
    this.scene.tweens.add({ targets: state, r: reach, duration: this.calm ? 1 : 320, ease: 'Cubic.Out', onUpdate: draw, onComplete: draw });
    this.fade(ring, 320, 120);
    if (!this.calm) this.scene.cameras.main.shake(140, 0.004 + radius * 0.001);
  }

  /** Kiai!: an expanding ring around the hero. */
  kiai(at: Pt, radius: number): void {
    const c = this.px(at);
    if (this.art('pw-ring', c, (radius * this.t) / 120)) {
      this.art('pw-ring', c, (radius * this.t * 0.8) / 120, { delay: 110, alpha: 0.7 });
      return;
    }
    for (let i = 0; i < 2; i++) {
      const g = this.gfx();
      const state = { r: this.t * 0.4 };
      const draw = () => {
        g.clear();
        this.ringStroke(g, c, state.r, 6 - i * 2);
      };
      draw();
      this.scene.tweens.add({ targets: state, r: radius * this.t, duration: this.calm ? 1 : 360, delay: i * 90, ease: 'Cubic.Out', onUpdate: draw, onComplete: draw });
      this.fade(g, 360, i * 90);
    }
  }

  /** Kick Rush: a trail along the charge, with three kick flashes on the way. */
  rush(from: Pt, to: Pt): void {
    const a = this.px(from);
    const b = this.px(to);
    if (!this.artAlong('pw-rush', a, b, this.t / 80)) {
      const g = this.gfx();
      this.glowLine(g, a, b, 10, 0.6);
      this.fade(g, 500, 100);
    }
    for (let i = 1; i <= 3; i++) {
      const f = i / 3;
      this.bursts({ x: (from.x + (to.x - from.x) * f), y: (from.y + (to.y - from.y) * f) + 0.3 }, 1, i * 90, 0);
    }
  }

  /** Breaker Punch: a short guard arc in front of the hero, then a blast ring. */
  breaker(at: Pt, facing: Pt, radius: number): void {
    const c = this.px(at);
    const angle = Math.atan2(facing.y, facing.x);
    if (this.art('pw-arc', c, (this.t * 0.75) / 110, { rot: angle })) {
      this.art('pw-ring', c, (radius * this.t) / 120, { delay: 300 });
      return;
    }
    const arc = this.gfx();
    const r = this.t * 0.75;
    if (this.polished) arc.lineStyle(10, GOLD, 0.9).beginPath().arc(c.x, c.y, r, angle - 1, angle + 1).strokePath();
    arc.lineStyle(7, this.o.color, 0.95).beginPath().arc(c.x, c.y, r, angle - 1, angle + 1).strokePath();
    this.fade(arc, 160, 220);
    const blast = this.gfx();
    blast.setAlpha(0);
    const state = { r: this.t * 0.5 };
    const draw = () => {
      blast.clear();
      this.ringStroke(blast, c, state.r, 7);
    };
    draw();
    this.scene.tweens.add({ targets: blast, alpha: 1, duration: 1, delay: 300 });
    this.scene.tweens.add({ targets: state, r: radius * this.t, duration: this.calm ? 1 : 280, delay: 300, ease: 'Cubic.Out', onUpdate: draw, onComplete: draw });
    this.fade(blast, 300, 600);
  }

  /** Mastered: a short sparkle at the end. */
  sparkle(at: Pt): void {
    const c = this.px(at);
    for (let i = 0; i < 5; i++) {
      const g = this.gfx();
      const a = (i / 5) * Math.PI * 2;
      const x = c.x + Math.cos(a) * this.t * 0.55;
      const y = c.y + Math.sin(a) * this.t * 0.55 - this.t * 0.2;
      if (this.art('pw-glint', { x, y }, this.t / 90, { delay: 450 + i * 40, tint: GOLD })) {
        g.destroy();
        continue;
      }
      g.fillStyle(GOLD, 1).fillPoints(starPoints(x, y, this.t * 0.12, this.t * 0.04, 4), true);
      g.setAlpha(0);
      this.scene.tweens.add({ targets: g, alpha: 1, duration: 60, delay: 450 + i * 40, onComplete: () => this.fade(g, 220) });
    }
  }
}

function starPoints(x: number, y: number, outer: number, inner: number, points: number): Phaser.Math.Vector2[] {
  const out: Phaser.Math.Vector2[] = [];
  for (let i = 0; i < points * 2; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / points;
    const r = i % 2 === 0 ? outer : inner;
    out.push(new Phaser.Math.Vector2(x + Math.cos(a) * r, y + Math.sin(a) * r));
  }
  return out;
}
