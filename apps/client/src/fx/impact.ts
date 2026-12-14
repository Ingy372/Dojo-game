import Phaser from 'phaser';
import { addStatic, setStaticFrame, staticArt } from '../art/art';

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 2): hits that feel like hits. All drawn in code (no download size):
 *  - sparks: glowing four-point stars and a quick flash where the hit lands (instead of plain dots);
 *  - slash: a bright crescent across the enemy, on the line from the hero's hand;
 *  - burst: the Perfect Counter's burst of light streaks;
 *  - motes: a beaten Shade's light flying to the hero (the story: the Shades hold pieces of the light).
 *
 * Everything is small, see-through (drawn as added light) and gone in well under half a second, so the red
 * warning circles and wind-ups always stay readable. Pieces are made once and reused, and no more than MAX are
 * ever alive, so a crowded fight on a mid-range phone costs the same as a quiet one. The fight scene does not
 * call this at all when reduced motion is on.
 */
const STAR = 'fx-star';
const GLOW = 'fx-glow';
const ARC = 'fx-arc';
const STREAK = 'fx-streak';
const POW = 'fx-pow';
const PUFF = 'fx-puff';
const MAX = 90;
/** Dec 13 (Jay: make combat look better): the painted light of the power effects is also played on ordinary hits. */
const PAINT_PACK = 'power-fx';
const PAINT_SCALE = 0.75;
const PAINT_MAX = 14;
const DEPTH = 10;

function makeTextures(scene: Phaser.Scene): void {
  if (scene.textures.exists(STAR)) return;
  const canvas = (key: string, w: number, h: number, draw: (ctx: CanvasRenderingContext2D) => void) => {
    const tex = scene.textures.createCanvas(key, w, h)!;
    draw(tex.getContext());
    tex.refresh();
  };
  canvas(STAR, 48, 48, (ctx) => {
    // A four-point star with a soft glow behind it.
    const g = ctx.createRadialGradient(24, 24, 0, 24, 24, 24);
    g.addColorStop(0, 'rgba(255,255,255,0.9)');
    g.addColorStop(0.35, 'rgba(255,255,255,0.25)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 48, 48);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    const pts = [
      [24, 1], [28, 20], [47, 24], [28, 28], [24, 47], [20, 28], [1, 24], [20, 20],
    ];
    pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.closePath();
    ctx.fill();
  });
  canvas(GLOW, 96, 96, (ctx) => {
    const g = ctx.createRadialGradient(48, 48, 0, 48, 48, 48);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.3, 'rgba(255,255,255,0.5)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 96, 96);
  });
  canvas(ARC, 128, 128, (ctx) => {
    // A crescent: thick in the middle, fading to points, opening to the left (the blow travels to the right).
    ctx.translate(64, 64);
    for (let i = 0; i < 26; i++) {
      const t = i / 25;
      const a = -1.15 + t * 2.3;
      const w = Math.sin(t * Math.PI);
      ctx.strokeStyle = `rgba(255,255,255,${0.15 + w * 0.85})`;
      ctx.lineWidth = 2 + w * 13;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.arc(-22, 0, 68, a - 0.06, a + 0.06);
      ctx.stroke();
    }
  });
  // Jay, Dec 14: a basic strike is blunt, so it gets a chunky "pow" star and soft puffs, not a cut of light.
  canvas(POW, 128, 128, (ctx) => {
    const pts = 9;
    ctx.beginPath();
    for (let i = 0; i < pts * 2; i++) {
      const a = (i / (pts * 2)) * Math.PI * 2 - Math.PI / 2;
      const r = i % 2 ? 34 + (i % 3) * 3 : 58 - (i % 4) * 4;
      ctx[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
    }
    ctx.closePath();
    ctx.lineJoin = 'round';
    ctx.lineWidth = 7;
    ctx.strokeStyle = 'rgba(255,255,255,0.55)';
    ctx.stroke();
    const g = ctx.createRadialGradient(64, 64, 4, 64, 64, 58);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.7, 'rgba(255,255,255,0.95)');
    g.addColorStop(1, 'rgba(255,255,255,0.8)');
    ctx.fillStyle = g;
    ctx.fill();
  });
  canvas(PUFF, 64, 64, (ctx) => {
    for (const [x, y, r] of [[32, 34, 20], [20, 30, 13], [44, 30, 13], [30, 20, 13], [40, 42, 11]]) {
      const g = ctx.createRadialGradient(x, y, 1, x, y, r);
      g.addColorStop(0, 'rgba(255,255,255,0.95)');
      g.addColorStop(0.75, 'rgba(255,255,255,0.8)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
  });
  canvas(STREAK, 64, 8, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 64, 0);
    g.addColorStop(0, 'rgba(255,255,255,0)');
    g.addColorStop(0.7, 'rgba(255,255,255,0.9)');
    g.addColorStop(1, 'rgba(255,255,255,1)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(32, 4, 32, 4, 0, 0, Math.PI * 2);
    ctx.fill();
  });
}

export class ImpactFx {
  alive = true;
  private readonly pool: Phaser.GameObjects.Image[] = [];
  private busy = 0;
  private painting = 0;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly tile: number,
    /** Registers a new piece with the scene (the fight scene keeps world art off its HUD camera). */
    private readonly adopt: (img: Phaser.GameObjects.Image) => void,
  ) {
    makeTextures(scene);
    scene.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.alive = false;
      this.pool.length = 0;
    });
  }

  private take(key: string): Phaser.GameObjects.Image | null {
    if (!this.alive || this.busy >= MAX) return null;
    let img = this.pool.pop();
    if (img && !img.active) img = undefined;
    if (!img) {
      img = this.scene.add.image(0, 0, key);
      this.adopt(img);
    }
    this.busy++;
    return img.setTexture(key).setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH).setAngle(0).setScale(1).setAlpha(1).setOrigin(0.5).setVisible(true);
  }

  private give = (img: Phaser.GameObjects.Image): void => {
    this.busy--;
    if (!this.alive || !img.active) return;
    img.setVisible(false);
    this.pool.push(img);
  };

  /**
   * Plays one painted piece of light (a short flip-book from the power-fx pack) at a spot, in pixels. Its soft glow
   * takes the colour and its white-hot middle is added light. Returns false when the pack isn't loaded or too many
   * are already playing, so the caller keeps its code-drawn look.
   */
  private painted(name: string, px: number, py: number, size: number, o: { rot?: number; tint?: number; alpha?: number; core?: number } = {}): boolean {
    if (!this.alive || this.painting >= PAINT_MAX) return false;
    const st = staticArt(this.scene, PAINT_PACK, name);
    if (!st) return false;
    const images = addStatic(this.scene, PAINT_PACK, name, px, py);
    const [glow, core] = images;
    glow?.setTint(o.tint ?? 0xffffff);
    core?.setTint(o.core ?? 0xffffff);
    for (const im of images) {
      im.setBlendMode(im === core ? Phaser.BlendModes.ADD : Phaser.BlendModes.NORMAL).setDepth(DEPTH).setScale(size / PAINT_SCALE).setRotation(o.rot ?? 0).setAlpha(o.alpha ?? 1);
      this.adopt(im);
    }
    this.painting++;
    this.scene.tweens.addCounter({
      from: 0,
      to: st.frames - 0.01,
      duration: (st.frames / (st.fps ?? 24)) * 1000,
      onUpdate: (tw) => {
        if (images[0]?.active) setStaticFrame(this.scene, PAINT_PACK, name, images, Math.floor(tw.getValue() ?? 0));
      },
      onComplete: () => {
        this.painting--;
        images.forEach((im) => im.destroy());
      },
    });
    return true;
  }

  /** Star sparks flying out from a hit, with a quick flash at the spot. Positions are in tiles. */
  sparks(x: number, y: number, count: number, colour: number): void {
    const T = this.tile;
    const px = x * T;
    const py = y * T;
    // The painted burst of light where the hit lands: small for a jab, big for a heavy hit.
    if (count >= 10) this.painted('pw-burst', px, py, 1.25 * (T / 96), { tint: colour, rot: Math.random() * Math.PI * 2 });
    const flash = this.take(GLOW);
    if (flash) {
      const big = count >= 10;
      flash.setPosition(px, py).setTint(colour).setScale((big ? 1.0 : 0.6) * (T / 96)).setAlpha(0.9);
      this.scene.tweens.add({ targets: flash, scale: flash.scale * 2.2, alpha: 0, duration: big ? 200 : 140, ease: 'Cubic.Out', onComplete: () => this.give(flash) });
    }
    for (let i = 0; i < count; i++) {
      const s = this.take(STAR);
      if (!s) return;
      const a = Math.random() * Math.PI * 2;
      const dist = T * (0.45 + Math.random() * 0.85);
      const size = (0.22 + Math.random() * 0.3) * (T / 48);
      s.setPosition(px, py).setTint(colour).setScale(size).setAngle(Math.random() * 90);
      this.scene.tweens.add({
        targets: s,
        x: px + Math.cos(a) * dist,
        y: py + Math.sin(a) * dist * 0.8,
        angle: s.angle + 120,
        scale: size * 0.2,
        alpha: 0.2,
        duration: 240 + Math.random() * 180,
        ease: 'Cubic.Out',
        onComplete: () => this.give(s),
      });
    }
  }

  /**
   * A basic strike landing (Jay, Dec 14: blunt force, not a cut): a chunky "pow" star pops on the target and a few
   * soft puffs are knocked away from the attacker. Drawn normally (not as added light) so it reads on pale floors.
   */
  thump(fromX: number, fromY: number, x: number, y: number, colour: number): void {
    const T = this.tile;
    const angle = Math.atan2(y - fromY, x - fromX);
    const px = x * T;
    const py = (y - 0.35) * T;
    const pow = this.take(POW);
    if (pow) {
      const size = 0.62 * (T / 128) * 1.6;
      pow.setBlendMode(Phaser.BlendModes.NORMAL).setPosition(px, py).setTint(colour).setAngle(Math.random() * 40 - 20).setScale(size * 0.45).setAlpha(1);
      this.scene.tweens.add({ targets: pow, scale: size, duration: 90, ease: 'Back.Out', onComplete: () => this.scene.tweens.add({ targets: pow, scale: size * 1.12, alpha: 0, duration: 110, onComplete: () => this.give(pow) }) });
    }
    for (let i = 0; i < 4; i++) {
      const puff = this.take(PUFF);
      if (!puff) return;
      const a = angle + (Math.random() - 0.5) * 2.2;
      const dist = T * (0.35 + Math.random() * 0.4);
      const size = (0.28 + Math.random() * 0.2) * (T / 64);
      puff.setBlendMode(Phaser.BlendModes.NORMAL).setPosition(px, py).setTint(0xffffff).setScale(size * 0.5).setAlpha(0.85);
      this.scene.tweens.add({ targets: puff, x: px + Math.cos(a) * dist, y: py + Math.sin(a) * dist * 0.8 - T * 0.08, scale: size, alpha: 0, duration: 240 + Math.random() * 100, ease: 'Cubic.Out', onComplete: () => this.give(puff) });
    }
  }

  /** A crescent of light across the target, on the line from the attacker. `heavy` = STRIKE and other big moves. */
  slash(fromX: number, fromY: number, x: number, y: number, heavy: boolean, colour: number): void {
    const T = this.tile;
    const angle = Math.atan2(y - fromY, x - fromX);
    // The painted sweep of light across the target; the code-drawn crescent stays as the fallback.
    if (this.painted('pw-arc', x * T - Math.cos(angle) * T * 0.25, (y - 0.35) * T - Math.sin(angle) * T * 0.25, ((heavy ? 0.8 : 0.52) * T) / 110, { tint: colour, rot: angle + (Math.random() - 0.5) * 0.4 })) return;
    const arc = this.take(ARC);
    if (!arc) return;
    const size = (heavy ? 1.25 : 0.8) * (T / 128) * 1.6;
    arc.setPosition(x * T - Math.cos(angle) * T * 0.2, (y - 0.35) * T - Math.sin(angle) * T * 0.2).setRotation(angle + (Math.random() - 0.5) * 0.5).setTint(colour).setScale(size * 0.6, size).setAlpha(0.95);
    this.scene.tweens.add({ targets: arc, scaleX: size * 1.15, scaleY: size * 1.05, alpha: 0, duration: heavy ? 190 : 130, ease: 'Cubic.Out', onComplete: () => this.give(arc) });
  }

  /** The Perfect Counter: streaks of light shooting out from the hero, and a bright flash. */
  burst(x: number, y: number, colour: number): void {
    const T = this.tile;
    const px = x * T;
    const py = (y - 0.35) * T;
    // The Perfect Counter's ring of light racing out, with a burst at its heart.
    // Jay, Dec 14: turned down (it pulled the eye from the fight): one soft ring, no burst.
    this.painted('pw-ring', px, py, (1.25 * T) / 120, { tint: colour, core: 0xfff3c0, alpha: 0.55 });
    const flash = this.take(GLOW);
    if (flash) {
      flash.setPosition(px, py).setTint(0xffffff).setScale(0.8 * (T / 96)).setAlpha(0.7);
      this.scene.tweens.add({ targets: flash, scale: flash.scale * 3, alpha: 0, duration: 260, ease: 'Cubic.Out', onComplete: () => this.give(flash) });
    }
    const n = 8;
    for (let i = 0; i < n; i++) {
      const s = this.take(STREAK);
      if (!s) return;
      const a = (i / n) * Math.PI * 2 + Math.random() * 0.2;
      const len = (0.7 + Math.random() * 0.5) * (T / 64);
      s.setOrigin(0, 0.5).setPosition(px + Math.cos(a) * T * 0.3, py + Math.sin(a) * T * 0.3).setRotation(a).setTint(i % 2 ? colour : 0xffffff).setScale(len * 0.4, 1.4);
      this.scene.tweens.add({ targets: s, x: px + Math.cos(a) * T * 1.1, y: py + Math.sin(a) * T * 1.1, scaleX: len * 1.1, alpha: 0, duration: 260 + Math.random() * 90, ease: 'Cubic.Out', onComplete: () => this.give(s) });
    }
  }

  /**
   * A beaten Shade's light: a few motes pop out, hang for a blink, then fly to the hero. `hero` is asked each frame,
   * so the motes follow a hero who keeps moving. `arrive` runs once, when the first mote lands.
   */
  motes(x: number, y: number, count: number, hero: () => { x: number; y: number } | null, arrive?: () => void): void {
    const T = this.tile;
    let landed = false;
    for (let i = 0; i < count; i++) {
      const m = this.take(GLOW);
      if (!m) return;
      const a = Math.random() * Math.PI * 2;
      const size = (0.16 + Math.random() * 0.12) * (T / 96) * 2;
      const sx = x * T;
      const sy = (y - 0.3) * T;
      const ox = sx + Math.cos(a) * T * (0.4 + Math.random() * 0.5);
      const oy = sy + Math.sin(a) * T * (0.3 + Math.random() * 0.4);
      m.setPosition(sx, sy).setTint(i % 3 ? 0xffe9a0 : 0xffffff).setScale(size).setAlpha(0.95);
      const fly = { t: 0 };
      this.scene.tweens.add({
        targets: m,
        x: ox,
        y: oy,
        duration: 180,
        ease: 'Cubic.Out',
        onComplete: () => {
          this.scene.tweens.add({
            targets: fly,
            t: 1,
            delay: 60 + i * 35,
            duration: 330,
            ease: 'Quad.In',
            onUpdate: () => {
              const h = hero();
              if (!h || !m.active) return;
              m.setPosition(ox + (h.x * T - ox) * fly.t, oy + ((h.y - 0.45) * T - oy) * fly.t);
            },
            onComplete: () => {
              this.give(m);
              if (!landed) {
                landed = true;
                arrive?.();
              }
            },
          });
        },
      });
    }
  }

  /**
   * A beaten Shade lets its light go: a warm ring of light races out along the floor, a burst pops where it stood,
   * and a few painted glints drift up and fade. `big` is for Guardians and other bosses.
   */
  release(x: number, y: number, big: boolean): void {
    const T = this.tile;
    const px = x * T;
    const py = y * T;
    const warm = 0xffe9a0;
    // Turned down about a fifth (Jay, Dec 14): smaller, fainter, one glint fewer.
    this.painted('pw-ring', px, py, ((big ? 2.15 : 1.02) * T) / 120, { tint: warm, core: 0xfff6d8, alpha: 0.7 });
    this.painted('pw-burst', px, py - T * 0.35, (big ? 1.55 : 0.82) * (T / 96), { tint: warm, alpha: 0.74, rot: Math.random() * Math.PI * 2 });
    const n = big ? 6 : 2;
    for (let i = 0; i < n; i++) {
      const gx = px + (Math.random() - 0.5) * T * (big ? 1.8 : 0.9);
      const gy = py - T * (0.2 + Math.random() * (big ? 1.2 : 0.7));
      this.scene.time.delayedCall(80 + i * 55, () => this.painted('pw-glint', gx, gy, (T / 90) * (0.58 + Math.random() * 0.4), { tint: warm }));
    }
  }

  /**
   * The room is won: two wide rings of warm light sweep out from the hero along the floor, and glints twinkle
   * around the room for a moment. Smaller and shorter than any real-achievement celebration.
   */
  clear(x: number, y: number): void {
    const T = this.tile;
    const px = x * T;
    const py = y * T;
    const warm = 0xffe9a0;
    this.painted('pw-ring', px, py, (3.2 * T) / 120, { tint: warm, core: 0xfff6d8, alpha: 0.8 });
    this.scene.time.delayedCall(140, () => this.painted('pw-ring', px, py, (5 * T) / 120, { tint: warm, core: 0xfff6d8, alpha: 0.5 }));
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + Math.random() * 0.5;
      const d = T * (1.4 + Math.random() * 2.2);
      const gx = px + Math.cos(a) * d;
      const gy = py + Math.sin(a) * d * 0.7 - T * 0.3;
      this.scene.time.delayedCall(160 + i * 60, () => this.painted('pw-glint', gx, gy, (T / 90) * (0.8 + Math.random() * 0.6), { tint: warm }));
    }
  }

  /** A door opens: a ring of light in the door's own colour, and a few glints drifting up from it. */
  door(x: number, y: number, colour: number): void {
    const T = this.tile;
    const px = x * T;
    const py = y * T;
    this.painted('pw-ring', px, py, (1.5 * T) / 120, { tint: colour, alpha: 0.85 });
    for (let i = 0; i < 4; i++) {
      const gx = px + (Math.random() - 0.5) * T * 1.1;
      const gy = py - T * (0.2 + Math.random() * 0.9);
      this.scene.time.delayedCall(120 + i * 80, () => this.painted('pw-glint', gx, gy, (T / 90) * (0.7 + Math.random() * 0.5), { tint: colour }));
    }
  }

  /** A soft pulse on the hero as the light arrives. */
  pulse(x: number, y: number, colour: number): void {
    const g = this.take(GLOW);
    if (!g) return;
    const T = this.tile;
    g.setPosition(x * T, (y - 0.45) * T).setTint(colour).setScale(0.5 * (T / 96)).setAlpha(0.7);
    this.scene.tweens.add({ targets: g, scale: g.scale * 2.6, alpha: 0, duration: 260, ease: 'Sine.Out', onComplete: () => this.give(g) });
  }
}
