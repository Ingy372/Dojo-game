// Make it real (Jay, Dec 3): friendly training partners for kata and self-defense practice. A partner is a student
// in a plain white gi (the hero's own model with a different face, skin and hair colour), never a monster. They step
// in and feed the attack slowly; it stops short of the hero and never lands. Each of the hero's steps gets a small
// reaction (a flinch, a stagger, or a fall for a throw); a self-defense partner then gets up and bows, and a kata
// attacker leaves with a comic spin off screen (or just fades). Nobody is hurt. The cues come from
// packages/sim/src/makeItReal.ts; this file only draws them. Until the partner animations are made, the kata
// motions stand in for the attacks and the reactions are code tweens.

import Phaser from 'phaser';
import type { BeltInfo, Facing, PartnerCue } from '@dojo/sim';
import type { LayeredSprite } from '../art/LayeredSprite';
import { addKataMoves, makePlayerSprite } from '../art/player';
import { reducedMotion } from '../game/motion';
import type { PlayerLook } from '../game/look';

/** The partner animations (incoming-art/claude-drill-moves), and the kata motion that stands in for each until then. */
const ATTACK_STAND_IN: Record<string, string> = {
  partner_jab: 'kata_punch',
  partner_hook_punch: 'kata_reverse_punch',
  partner_reach: 'kata_spear_hand',
  partner_stick_swing: 'kata_backfist',
  partner_low_kick: 'kata_rear_leg_front_kick',
  partner_overhead: 'kata_backfist',
};

const VEC: Record<Facing, { x: number; y: number }> = { F: { x: 0, y: -1 }, B: { x: 0, y: 1 }, L: { x: -1, y: 0 }, R: { x: 1, y: 0 } };
/** How far in front of the hero a partner stands (tiles): the attack stops short of the hero. */
const GAP_TILES = 1.35;
/** Kata attackers start a little further out: the hero steps toward them with each move. */
const KATA_GAP_TILES = 1.6;
/** Never more than two attackers on screen. */
const MAX_OUT = 2;

interface Partner {
  sprite: LayeredSprite;
  dir: Facing;
  down: boolean;
}

export interface PartnerStage {
  scene: Phaser.Scene;
  /** Where partners are added (the room's standing layer, depth-sorted by y). */
  layer: Phaser.GameObjects.Container;
  tile: number;
  /** The hero's feet now, in tiles. */
  heroPos: () => { x: number; y: number };
  /** For drills: the way the hero faces ('F' cues are placed there). */
  drillFace?: Facing;
  look: PlayerLook;
  belt: BeltInfo;
}

/** A different face, skin and hair colour from the hero's, so partners read as other students. */
export function partnerLook(hero: PlayerLook, n: number): PlayerLook {
  const faces = ['face-01', 'face-02', 'face-03', 'face-04', 'face-05', 'face-06'];
  const face = faces[(faces.indexOf(hero.face) + 2 + n) % faces.length];
  return { body: hero.body, hair: hero.hair, face, skin: (hero.skin + 3 + n * 2) % 10, hairColor: (hero.hairColor + 4 + n) % 10, gi: 0 };
}

/** Plays a practice's partner cues beat by beat. */
export class PracticePartner {
  private readonly out = new Map<Facing, Partner>();
  private count = 0;
  private timers: Phaser.Time.TimerEvent[] = [];
  /** Partner moves still waiting (leaving, stepping in, starting the attack): run at once if the next tap comes first. */
  private pending: Array<{ timer: Phaser.Time.TimerEvent; fn: () => void }> = [];
  private dead = false;

  constructor(
    private readonly stage: PartnerStage,
    private readonly cues: readonly PartnerCue[],
    /** True for a self-defense partner (gets up and bows at the end), false for kata attackers (fly off). */
    private readonly drill: boolean,
    /** Defense #2: done to the other side. */
    private readonly mirrored: (beat: number) => boolean = () => false,
  ) {}

  /** The pad is up: the first partner steps in and feeds the attack. */
  begin(): void {
    this.appearAt(0);
  }

  /**
   * Beat `i` was played (facing `dir` in a kata): hits land, partners leave, and the next beat's partner steps in. A
   * quick tap first finishes whatever the partners were still about to do, so they never fall out of step.
   */
  beat(i: number, dir?: Facing): void {
    if (this.dead) return;
    this.flush();
    for (const c of this.cues) if (c.at === i && c.kind === 'hit') this.hit(c.react, dir);
    const leaves = this.cues.filter((c) => c.at === i && c.kind === 'leave').length;
    this.later(this.drill ? 650 : 420, () => {
      for (let n = 0; n < leaves; n++) this.leave();
      this.later(this.drill ? 0 : 260, () => this.appearAt(i + 1));
    });
  }

  /** The next attack is fed again (a new step on the same partner). */
  private appearAt(i: number): void {
    for (const c of this.cues) if (c.at === i && c.kind === 'appear') this.appear(c.dir, c.attack, i);
  }

  /** Removes every partner, including those who have bowed. */
  destroy(): void {
    this.dead = true;
    this.timers.forEach((t) => t.remove());
    this.timers = [];
    this.pending.forEach((p) => p.timer.remove());
    this.pending = [];
    for (const p of this.out.values()) p.sprite.destroy();
    this.out.clear();
    for (const sp of this.leftovers) sp.destroy();
    this.leftovers.length = 0;
  }

  private later(ms: number, fn: () => void): void {
    if (ms <= 0) return fn();
    const entry = {
      timer: this.stage.scene.time.delayedCall(ms, () => {
        this.pending = this.pending.filter((p) => p !== entry);
        if (!this.dead) fn();
      }),
      fn,
    };
    this.pending.push(entry);
  }

  /** Runs every waiting partner move now, in order (moves they start may wait again; those run too). */
  private flush(): void {
    for (let guard = 0; this.pending.length && guard < 20; guard++) {
      const now = this.pending;
      this.pending = [];
      for (const p of now) {
        p.timer.remove();
        p.fn();
      }
    }
  }

  private place(dir: Facing): { x: number; y: number; face: { x: number; y: number } } {
    const d = dir === 'F' && this.stage.drillFace ? this.stage.drillFace : dir;
    const v = VEC[d];
    const h = this.stage.heroPos();
    const gap = this.drill ? GAP_TILES : KATA_GAP_TILES;
    return { x: h.x + v.x * gap, y: h.y + v.y * gap, face: { x: -v.x, y: -v.y } };
  }

  private appear(dir: Facing, attack: string, beat: number): void {
    if (this.out.has(dir) || this.out.size >= MAX_OUT) return;
    const s = this.stage.scene;
    const look = partnerLook(this.stage.look, this.count++);
    const sprite = makePlayerSprite(s, this.stage.belt, 0, look);
    if (!sprite) return;
    addKataMoves(s, sprite, look);
    const at = this.place(dir);
    const T = this.stage.tile;
    sprite.face(at.face.x, at.face.y);
    sprite.setMirrored(this.mirrored(beat));
    sprite.container.setPosition(at.x * T, at.y * T).setDepth(at.y * T);
    sprite.autoUpdate();
    this.stage.layer.add(sprite.container);
    this.out.set(dir, { sprite, dir, down: false });
    // Steps in from a little further out, then feeds the attack slowly (it stops short and holds).
    if (!reducedMotion()) {
      s.tweens.add({ targets: sprite.container, x: { from: (at.x - at.face.x * 0.9) * T, to: at.x * T }, y: { from: (at.y - at.face.y * 0.9) * T, to: at.y * T }, alpha: { from: 0, to: 1 }, duration: 280, ease: 'Quad.Out' });
    }
    const anim = sprite.has(attack) ? attack : ATTACK_STAND_IN[attack];
    this.later(300, () => {
      if (anim && sprite.has(anim)) sprite.play(anim, { restart: true, speed: 0.45 });
    });
  }

  /** The hero's step lands on the partner nearest in front (a kata hits the attacker the hero faces). */
  private hit(react: 'flinch' | 'stagger' | 'fall' | undefined, dir?: Facing): void {
    const p = (dir && this.out.get(dir)) || [...this.out.values()].pop();
    if (!p || reducedMotion()) return;
    const s = this.stage.scene;
    const c = p.sprite.container;
    const at = this.place(p.dir);
    const T = this.stage.tile;
    const back = { x: -at.face.x, y: -at.face.y };
    const kind = react ?? (this.drill ? undefined : 'flinch');
    if (!kind || p.down) return;
    if (kind === 'fall') {
      // A throw: tips over onto the mat (rotated about the feet) and lies still until the end.
      p.down = true;
      s.tweens.add({ targets: c, angle: back.x >= 0 ? 80 : -80, x: c.x + back.x * 0.5 * T, y: c.y + 0.15 * T, duration: 360, ease: 'Quad.In' });
      return;
    }
    if (!this.drill) {
      // Kata: the hero steps in with every move, so the attacker is driven back a step (and keeps their distance).
      s.tweens.add({ targets: c, x: c.x + back.x * 0.34 * T, y: c.y + back.y * 0.34 * T, duration: 160, ease: 'Quad.Out' });
      s.tweens.add({ targets: c, angle: { from: (back.x >= 0 ? 1 : -1) * 6, to: 0 }, duration: 260 });
      return;
    }
    const dist = kind === 'stagger' ? 0.35 : 0.12;
    s.tweens.add({ targets: c, x: c.x + back.x * dist * T, y: c.y + back.y * dist * T, angle: (back.x >= 0 ? 1 : -1) * (kind === 'stagger' ? 10 : 4), duration: 120, yoyo: kind === 'flinch', ease: 'Quad.Out' });
    if (kind === 'stagger') s.tweens.add({ targets: c, angle: 0, delay: 260, duration: 220 });
  }

  /** A self-defense partner gets up and bows; a kata attacker spins off screen (or fades with reduced motion). */
  private leave(): void {
    const p = [...this.out.values()][0];
    if (!p) return;
    this.out.delete(p.dir);
    const s = this.stage.scene;
    const c = p.sprite.container;
    if (this.drill) {
      const bow = (): void => {
        if (p.sprite.has('bow')) p.sprite.play('bow', { restart: true });
      };
      if (p.down && !reducedMotion()) s.tweens.add({ targets: c, angle: 0, duration: 420, delay: 250, ease: 'Back.Out', onComplete: bow });
      else bow();
      // Stays until the practice ends (destroy).
      this.leftovers.push(p.sprite);
      return;
    }
    if (reducedMotion()) {
      s.tweens.add({ targets: c, alpha: 0, duration: 250, onComplete: () => p.sprite.destroy() });
      return;
    }
    const at = this.place(p.dir);
    const T = this.stage.tile;
    const away = { x: -at.face.x, y: -at.face.y };
    // Every other attacker just vanishes in a puff; the rest fly off spinning (a joke, not an injury).
    if (this.count % 2 === 0) {
      s.tweens.add({ targets: c, alpha: 0, scale: c.scale * 1.25, duration: 260, onComplete: () => p.sprite.destroy() });
      return;
    }
    s.tweens.add({ targets: c, x: c.x + away.x * 9 * T, y: c.y + away.y * 9 * T - 2 * T, angle: (away.x >= 0 ? 1 : -1) * 720, duration: 750, ease: 'Quad.In', onComplete: () => p.sprite.destroy() });
  }

  /** Self-defense partners who have bowed stay until the practice ends. */
  private readonly leftovers: LayeredSprite[] = [];
}
