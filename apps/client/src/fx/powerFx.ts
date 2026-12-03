// Three Powers (docs/superpowers/specs/2026-12-03-three-powers-design.md, "How the powers look"):
// one code-drawn effect per power, in the colour of the belt the power belongs to. Each lasts a
// second or less, is drawn under enemy warnings (FX_DEPTH), and removes itself when it ends.
// Practice looks: Polished adds a gold edge to the same shapes; Mastered also ends with a short sparkle.
// DRAFT looks, waiting for Jay's OK.
import Phaser from 'phaser';
import type { PowerLook } from '@dojo/sim';
import { reducedMotion } from '../game/motion';

type Pt = { x: number; y: number };

/** Where an effect plays: pixels per tile, the depth under enemy warnings, and how to put an object on the world camera. */
export interface PowerFxPlace {
  tile: number;
  depth: number;
  add: (o: Phaser.GameObjects.Graphics) => void;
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
      const g = this.gfx();
      const a = (i * 2.4) % (Math.PI * 2);
      const x = c.x + Math.cos(a) * this.t * 0.18;
      const y = c.y + Math.sin(a) * this.t * 0.18 - this.t * 0.3;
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
    const g = this.gfx();
    this.glowLine(g, a, b, 10, 0.6);
    this.fade(g, 500, 100);
    for (let i = 1; i <= 3; i++) {
      const f = i / 3;
      this.bursts({ x: (from.x + (to.x - from.x) * f), y: (from.y + (to.y - from.y) * f) + 0.3 }, 1, i * 90, 0);
    }
  }

  /** Breaker Punch: a short guard arc in front of the hero, then a blast ring. */
  breaker(at: Pt, facing: Pt, radius: number): void {
    const c = this.px(at);
    const angle = Math.atan2(facing.y, facing.x);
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
