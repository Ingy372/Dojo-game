import Phaser from 'phaser';

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 6): a Home Dojo that feels warm and lived in. All drawn in code:
 * sunbeams slanting in from the back wall (cool moonlight in the evening), pools of light where they land, dust
 * motes drifting in the beams, soft shade in the corners and under the back wall, and, while the dojo is
 * spotless, a little twinkle on the clean floor now and then.
 *
 * Kept faint so mess, mats and decorations always read first. With reduced motion the light stands still and
 * nothing drifts or twinkles.
 */
export interface DojoWarmthOptions {
  tile: number;
  /** The room's size in tiles. */
  width: number;
  height: number;
  /** Adds something on the floor, under the hero and everything that stands. */
  addFloor: (o: Phaser.GameObjects.GameObject) => void;
  /** Adds something in the air, over the hero. */
  addAir: (o: Phaser.GameObjects.GameObject) => void;
  /** Evening or night on the phone's clock: the light is cool and softer. */
  night: boolean;
  still: boolean;
}

const DOT = 'dojo-warm-dot';

export class DojoWarmth {
  private readonly made: Phaser.GameObjects.GameObject[] = [];
  private readonly twinkles: Phaser.GameObjects.Image[] = [];
  private timer: Phaser.Time.TimerEvent | null = null;
  private spotless = false;

  constructor(private readonly scene: Phaser.Scene, private readonly o: DojoWarmthOptions) {
    if (!scene.textures.exists(DOT)) {
      const tex = scene.textures.createCanvas(DOT, 64, 64)!;
      const ctx = tex.getContext();
      const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
      g.addColorStop(0, 'rgba(255,255,255,1)');
      g.addColorStop(0.4, 'rgba(255,255,255,0.4)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 64, 64);
      tex.refresh();
    }
    const T = o.tile;
    const W = o.width * T;
    const H = o.height * T;
    const ADD = Phaser.BlendModes.ADD;
    const light = o.night ? 0xbfd4ff : 0xffe2a8;
    const strength = o.night ? 0.6 : 1;
    const own = <G extends Phaser.GameObjects.GameObject>(g: G): G => {
      this.made.push(g);
      return g;
    };

    // Soft shade: under the back wall and in the corners, so the room has depth.
    const shade = own(scene.add.graphics());
    for (let i = 0; i < 6; i++) shade.fillStyle(0x1a1024, 0.05).fillRect(T, T, W - T * 2, T * (0.9 - i * 0.14));
    o.addFloor(shade);
    for (const [cx, cy] of [[T, T], [W - T, T], [T, H - T], [W - T, H - T]] as const) {
      const c = own(scene.add.image(cx, cy, DOT).setTint(0x1a1024).setAlpha(0.3).setDisplaySize(T * 5, T * 4));
      o.addFloor(c);
    }

    // Sunbeams from the back wall, each with a pool of light where it lands.
    const beams = Math.max(2, Math.round(o.width / 5));
    for (let i = 0; i < beams; i++) {
      const w = T * (1.1 + (i % 2) * 0.4);
      const len = Math.min(H - T * 1.5, T * (4.2 + (i % 3) * 0.6));
      const slant = T * 1.5;
      // Spread across the floor, keeping each beam and its pool of light inside the side walls.
      const x = T * 1.4 + ((i + 0.5) / beams) * (W - T * 2.8 - slant - w * 1.9);
      const beam = own(scene.add.graphics().setBlendMode(ADD));
      beam.fillStyle(light, 0.085 * strength);
      beam.fillPoints([new Phaser.Math.Vector2(x, T * 0.9), new Phaser.Math.Vector2(x + w, T * 0.9), new Phaser.Math.Vector2(x + w * 1.5 + slant, T * 0.9 + len), new Phaser.Math.Vector2(x - w * 0.2 + slant, T * 0.9 + len)], true);
      beam.fillStyle(light, 0.06 * strength);
      beam.fillPoints([new Phaser.Math.Vector2(x + w * 0.3, T * 0.9), new Phaser.Math.Vector2(x + w * 0.7, T * 0.9), new Phaser.Math.Vector2(x + w * 0.95 + slant, T * 0.9 + len), new Phaser.Math.Vector2(x + w * 0.35 + slant, T * 0.9 + len)], true);
      o.addAir(beam);
      const pool = own(scene.add.image(x + slant + w * 0.6, T * 0.9 + len, DOT).setTint(light).setAlpha(0.3 * strength).setBlendMode(ADD).setDisplaySize(w * 2.6, T * 1.1));
      o.addFloor(pool);
      if (!o.still) {
        scene.tweens.add({ targets: beam, alpha: { from: 0.6, to: 1 }, duration: 2800 + i * 600, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: i * 500 });
        scene.tweens.add({ targets: pool, alpha: 0.2 * strength, duration: 2800 + i * 600, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: i * 500 });
        // Dust motes drifting in this beam.
        for (let k = 0; k < 5; k++) {
          const m = own(scene.add.image(0, 0, DOT).setTint(light).setBlendMode(ADD).setAlpha(0));
          o.addAir(m);
          const drift = () => {
            if (!m.active) return;
            const t = Math.random();
            const size = 3 + Math.random() * 4;
            m.setPosition(x + w * Math.random() + slant * t, T * 0.9 + len * t).setDisplaySize(size, size).setAlpha(0);
            const life = 3000 + Math.random() * 3000;
            scene.tweens.add({ targets: m, x: m.x + (Math.random() - 0.5) * T * 0.5, y: m.y + T * (0.15 + Math.random() * 0.3), duration: life, onComplete: drift });
            scene.tweens.add({ targets: m, alpha: 0.85 * strength, duration: life / 2, yoyo: true, ease: 'Sine.InOut' });
          };
          scene.time.delayedCall(Math.random() * 3500, drift);
        }
      }
    }

    // Twinkles for a spotless floor (hidden until setSpotless(true)).
    if (!o.still) {
      for (let i = 0; i < 3; i++) {
        const tw = own(scene.add.image(0, 0, DOT).setBlendMode(ADD).setTint(0xfff6d8).setVisible(false));
        o.addFloor(tw);
        this.twinkles.push(tw);
      }
      this.timer = scene.time.addEvent({ delay: 1300, loop: true, callback: () => this.twinkle() });
    }
  }

  /** The floor twinkles now and then only while there is nothing left to tidy. */
  setSpotless(on: boolean): void {
    this.spotless = on;
  }

  private twinkle(): void {
    if (!this.spotless) return;
    const tw = this.twinkles.find((t) => !t.visible);
    if (!tw) return;
    const T = this.o.tile;
    tw.setPosition(T * (1.5 + Math.random() * (this.o.width - 3)), T * (1.8 + Math.random() * (this.o.height - 3.2))).setDisplaySize(T * 0.12, T * 0.12).setAlpha(0).setVisible(true);
    const big = tw.scale * 4;
    this.scene.tweens.add({ targets: tw, alpha: 0.95, scaleX: big, scaleY: big * 0.45, duration: 380, yoyo: true, ease: 'Sine.Out', onComplete: () => tw.setVisible(false) });
  }

  destroy(): void {
    this.timer?.remove();
    for (const m of this.made) {
      this.scene.tweens.killTweensOf(m);
      m.destroy();
    }
  }
}
