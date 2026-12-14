import Phaser from 'phaser';

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 4): the title screen is a living picture instead of words on a dark screen.
 * A dawn sky, drifting clouds, soft hills, the Tower with its light glowing at the top, petals on the wind and
 * specks of light rising. All drawn in code (no download size). With reduced motion everything stands still.
 *
 * Sizes are in screen points (the scene's camera is hiDpi). Call again after a resize: it rebuilds itself.
 */
export interface TitleBackdrop {
  /** Where the hero should stand (feet), and how big (the radius makeStandingCharacter takes). */
  hero: { x: number; y: number; r: number };
  /** The centre of the clear sky left for the title words. */
  words: { x: number; y: number };
  destroy(): void;
}

const SKY_TEX = 'title-sky';
const GLOW_TEX = 'title-glow';

function ensureTextures(scene: Phaser.Scene): void {
  if (!scene.textures.exists(SKY_TEX)) {
    const tex = scene.textures.createCanvas(SKY_TEX, 4, 256)!;
    const ctx = tex.getContext();
    const g = ctx.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, '#1d2157');
    g.addColorStop(0.38, '#4b3f8a');
    g.addColorStop(0.66, '#c9769a');
    g.addColorStop(0.84, '#ffb37a');
    g.addColorStop(1, '#ffe0a3');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 4, 256);
    tex.refresh();
  }
  if (!scene.textures.exists(GLOW_TEX)) {
    const tex = scene.textures.createCanvas(GLOW_TEX, 128, 128)!;
    const ctx = tex.getContext();
    const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.25, 'rgba(255,255,255,0.55)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
    tex.refresh();
  }
}

/** A row of rolling hills as one filled shape. */
function hills(g: Phaser.GameObjects.Graphics, width: number, baseY: number, height: number, bottom: number, colour: number, seed: number): void {
  const pts: Phaser.Math.Vector2[] = [new Phaser.Math.Vector2(0, bottom)];
  const steps = 48;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const y = baseY - height * (0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 1.3 + seed)) * (0.6 + 0.4 * Math.sin(t * Math.PI * 2 * 0.47 + seed * 2.1));
    pts.push(new Phaser.Math.Vector2(t * width, y));
  }
  pts.push(new Phaser.Math.Vector2(width, bottom));
  g.fillStyle(colour, 1).fillPoints(pts, true);
}

/** The Tower: five tapering tiers with gold rims and lit windows, its feet at (x, groundY). Returns the top's y. */
function tower(g: Phaser.GameObjects.Graphics, x: number, groundY: number, h: number): number {
  const tiers = 5;
  const baseW = h * 0.46;
  const tierH = h / tiers;
  for (let i = 0; i < tiers; i++) {
    const w0 = baseW * (1 - i * 0.11);
    const w1 = baseW * (1 - (i + 1) * 0.11);
    const y0 = groundY - i * tierH;
    const y1 = y0 - tierH;
    g.fillStyle(0x8f95c4, 1).fillPoints([new Phaser.Math.Vector2(x - w0 / 2, y0), new Phaser.Math.Vector2(x + w0 / 2, y0), new Phaser.Math.Vector2(x + w1 / 2, y1), new Phaser.Math.Vector2(x - w1 / 2, y1)], true);
    // The shaded side (the light comes from the upper left, as in all the art).
    g.fillStyle(0x5f6497, 1).fillPoints([new Phaser.Math.Vector2(x + w0 * 0.12, y0), new Phaser.Math.Vector2(x + w0 / 2, y0), new Phaser.Math.Vector2(x + w1 / 2, y1), new Phaser.Math.Vector2(x + w1 * 0.12, y1)], true);
    // The gold rim under each tier, and a warm window.
    g.fillStyle(0xd9a441, 1).fillRoundedRect(x - w0 * 0.54, y0 - tierH * 0.1, w0 * 1.08, tierH * 0.1, tierH * 0.04);
    if (i > 0) g.fillStyle(0xffe9a0, 1).fillRoundedRect(x - w0 * 0.07, y0 - tierH * 0.62, w0 * 0.14, tierH * 0.3, 2);
  }
  // The door.
  g.fillStyle(0x4a2c1d, 1).fillRoundedRect(x - baseW * 0.1, groundY - tierH * 0.6, baseW * 0.2, tierH * 0.6, { tl: baseW * 0.1, tr: baseW * 0.1, bl: 0, br: 0 });
  // The cap.
  const topY = groundY - h;
  const capW = baseW * (1 - tiers * 0.11);
  g.fillStyle(0x3d4275, 1).fillTriangle(x - capW * 0.75, topY, x + capW * 0.75, topY, x, topY - tierH * 0.45);
  return topY - tierH * 0.45;
}

export function addTitleBackdrop(scene: Phaser.Scene, width: number, height: number, still: boolean): TitleBackdrop {
  ensureTextures(scene);
  const made: Phaser.GameObjects.GameObject[] = [];
  const timers: Phaser.Time.TimerEvent[] = [];
  const own = <T extends Phaser.GameObjects.GameObject>(o: T, depth: number): T => {
    (o as unknown as Phaser.GameObjects.Components.Depth).setDepth(depth);
    made.push(o);
    return o;
  };
  const ADD = Phaser.BlendModes.ADD;
  const groundY = height * 0.86;
  const towerX = width * 0.76;
  const towerH = height * 0.58;

  own(scene.add.image(0, 0, SKY_TEX).setOrigin(0).setDisplaySize(width, height), -50);

  // A few stars still out at the top of the dawn sky.
  for (let i = 0; i < 22; i++) {
    const s = own(scene.add.image(Math.random() * width, Math.random() * height * 0.32, GLOW_TEX).setDisplaySize(5, 5).setAlpha(0.7).setBlendMode(ADD), -49);
    if (!still) scene.tweens.add({ targets: s, alpha: 0.15, duration: 900 + Math.random() * 1600, yoyo: true, repeat: -1, delay: Math.random() * 1500 });
  }

  // Clouds: long soft bands drifting slowly across.
  for (let i = 0; i < 4; i++) {
    const y = height * (0.2 + i * 0.11);
    const w = width * (0.3 + (i % 2) * 0.16);
    const c = own(scene.add.image(((i * 0.31 + 0.1) % 1) * width, y, GLOW_TEX).setDisplaySize(w, height * 0.09).setTint(0xffd9c2).setAlpha(0.28), -48);
    if (!still) scene.tweens.add({ targets: c, x: c.x + width * 0.16 * (i % 2 ? -1 : 1), duration: 26000 + i * 5000, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
  }

  const far = own(scene.add.graphics(), -40);
  hills(far, width, height * 0.7, height * 0.16, height, 0x6b5fa0, 0.6);
  const mid = own(scene.add.graphics(), -38);
  hills(mid, width, height * 0.8, height * 0.13, height, 0x4a4585, 2.4);

  // The light behind the Tower's top: slow rays and a breathing glow.
  const g = own(scene.add.graphics(), -30);
  const lightY = tower(g, towerX, groundY, towerH);
  const rays = own(scene.add.graphics().setPosition(towerX, lightY).setBlendMode(ADD), -36);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    rays.fillStyle(0xfff1b8, i % 2 ? 0.05 : 0.03);
    rays.slice(0, 0, height * 0.6, a, a + 0.16).fillPath();
  }
  const halo = own(scene.add.image(towerX, lightY, GLOW_TEX).setDisplaySize(height * 0.7, height * 0.7).setTint(0xffe9a0).setAlpha(0.75).setBlendMode(ADD), -35);
  const core = own(scene.add.image(towerX, lightY, GLOW_TEX).setDisplaySize(height * 0.16, height * 0.16).setBlendMode(ADD), -29);
  if (!still) {
    scene.tweens.add({ targets: rays, angle: 360, duration: 60000, repeat: -1 });
    scene.tweens.add({ targets: halo, scale: halo.scale * 1.12, alpha: 0.95, duration: 2200, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    scene.tweens.add({ targets: core, scale: core.scale * 1.25, duration: 1100, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
  }

  // The near ground: a dark grassy rise the hero stands on, with a path up to the Tower door.
  const near = own(scene.add.graphics(), -20);
  near.fillStyle(0x2c2a5a, 1).fillRect(0, groundY, width, height - groundY);
  hills(near, width, groundY + height * 0.015, height * 0.035, height, 0x2c2a5a, 4.2);
  near.fillStyle(0x4b4788, 0.9).fillPoints(
    [new Phaser.Math.Vector2(towerX - towerH * 0.035, groundY), new Phaser.Math.Vector2(towerX + towerH * 0.035, groundY), new Phaser.Math.Vector2(towerX - width * 0.1, height), new Phaser.Math.Vector2(towerX - width * 0.22, height)],
    true,
  );
  // Warm light spilling on the ground from the Tower.
  own(scene.add.image(towerX, groundY + 4, GLOW_TEX).setDisplaySize(towerH * 0.9, height * 0.09).setTint(0xffd9a0).setAlpha(0.35).setBlendMode(ADD), -19);

  if (!still) {
    // Specks of light rising around the Tower.
    for (let i = 0; i < 16; i++) {
      const s = own(scene.add.image(0, 0, GLOW_TEX).setTint(i % 3 ? 0xffe6a0 : 0xcfe9ff).setBlendMode(ADD).setAlpha(0), -28);
      const rise = () => {
        if (!s.active) return;
        s.setPosition(towerX + (Math.random() - 0.5) * towerH * 0.9, groundY - Math.random() * towerH * 0.8);
        const size = 5 + Math.random() * 7;
        s.setDisplaySize(size, size).setAlpha(0);
        const life = 3200 + Math.random() * 3000;
        scene.tweens.add({ targets: s, y: s.y - height * (0.1 + Math.random() * 0.12), x: s.x + (Math.random() - 0.5) * 30, duration: life, ease: 'Sine.Out', onComplete: rise });
        scene.tweens.add({ targets: s, alpha: { from: 0, to: 0.9 }, duration: life / 2, yoyo: true, ease: 'Sine.InOut' });
      };
      timers.push(scene.time.delayedCall(Math.random() * 3500, rise));
    }
    // Petals on the wind, in front of everything but the words.
    for (let i = 0; i < 14; i++) {
      const p = own(scene.add.ellipse(0, 0, 8, 5, i % 4 ? 0xffb7d0 : 0xffd9e6, 0.9), 5);
      const fall = () => {
        if (!p.active) return;
        p.setPosition(Math.random() * width * 1.1, -10 - Math.random() * height * 0.2).setAngle(Math.random() * 360);
        const life = 7000 + Math.random() * 5000;
        scene.tweens.add({ targets: p, y: height + 12, angle: p.angle + 300 + Math.random() * 300, duration: life, onComplete: fall });
        scene.tweens.add({ targets: p, x: p.x - width * (0.12 + Math.random() * 0.16), duration: life, ease: 'Sine.InOut' });
      };
      timers.push(scene.time.delayedCall(Math.random() * 6000, fall));
    }
  }

  return {
    hero: { x: width * 0.54, y: groundY - height * 0.075, r: height * 0.085 },
    words: { x: width * 0.36, y: height * 0.36 },
    destroy: () => {
      timers.forEach((t) => t.remove());
      for (const o of made) {
        scene.tweens.killTweensOf(o);
        o.destroy();
      }
    },
  };
}
