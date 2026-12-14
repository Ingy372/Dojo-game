import Phaser from 'phaser';

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 5): the celebration ladder. Reward cards used to be words on a flat dark
 * screen. Now every card arrives with a small pop, and has light behind it; how much depends on what it is for:
 *
 *  - 'top'  : a real promotion. The warmest glow, the most falling sparkles, and twinkles at the edges.
 *  - 'real' : anything else earned in real training (a stripe, a sign-off, test approval, class coins,
 *             the Class Chest). A warm glow and falling sparkles.
 *  - 'game' : things that happen only in the game (a Keeper's title, Sensei's lines, picks). A soft glow, no sparkles.
 *
 * So a real achievement is always celebrated more than a game one (CLAUDE.md hard rule). Faith scrolls get none
 * of this: they stay calm. All drawn in code; with reduced motion the glow stands still and nothing falls.
 */
export type CelebrationTier = 'top' | 'real' | 'game';

const GLOW = 'celebrate-glow';
const STAR = 'celebrate-star';

function textures(scene: Phaser.Scene): void {
  if (scene.textures.exists(GLOW)) return;
  const glow = scene.textures.createCanvas(GLOW, 128, 128)!;
  let ctx = glow.getContext();
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.45, 'rgba(255,255,255,0.35)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  glow.refresh();
  const star = scene.textures.createCanvas(STAR, 32, 32)!;
  ctx = star.getContext();
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  [[16, 0], [19, 13], [32, 16], [19, 19], [16, 32], [13, 19], [0, 16], [13, 13]].forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.closePath();
  ctx.fill();
  star.refresh();
}

const LOOK: Record<CelebrationTier, { glow: number; alpha: number; size: number; sparkles: number; twinkles: number }> = {
  top: { glow: 0xffc65c, alpha: 0.5, size: 1.5, sparkles: 26, twinkles: 10 },
  real: { glow: 0xffd98a, alpha: 0.36, size: 1.25, sparkles: 14, twinkles: 0 },
  game: { glow: 0x8f9cff, alpha: 0.2, size: 1.1, sparkles: 0, twinkles: 0 },
};

/**
 * Adds the light behind a card. Everything goes into `layer` (at the back), so it is cleared with the card.
 * Sizes are screen points.
 */
export function addCelebrationLight(scene: Phaser.Scene, layer: Phaser.GameObjects.Container, width: number, height: number, tier: CelebrationTier, still: boolean): void {
  textures(scene);
  const look = LOOK[tier];
  const ADD = Phaser.BlendModes.ADD;
  const back: Phaser.GameObjects.GameObject[] = [];
  const glow = scene.add.image(width / 2, height * 0.42, GLOW).setDisplaySize(height * 1.5 * look.size, height * 1.15 * look.size).setTint(look.glow).setAlpha(look.alpha).setBlendMode(ADD);
  back.push(glow);
  // A soft floor of light along the bottom, so the card does not float in the dark.
  back.push(scene.add.image(width / 2, height, GLOW).setDisplaySize(width * 1.3, height * 0.5).setTint(look.glow).setAlpha(look.alpha * 0.5).setBlendMode(ADD));
  if (!still) scene.tweens.add({ targets: glow, alpha: look.alpha * 0.7, scaleX: glow.scaleX * 1.06, scaleY: glow.scaleY * 1.06, duration: 1800, yoyo: true, repeat: -1, ease: 'Sine.InOut' });

  if (!still) {
    for (let i = 0; i < look.sparkles; i++) {
      const s = scene.add.image(0, 0, STAR).setBlendMode(ADD).setTint(i % 3 === 0 ? 0xffffff : 0xffe08a);
      back.push(s);
      const fall = () => {
        if (!s.active) return;
        const size = 5 + Math.random() * 9;
        s.setPosition(Math.random() * width, -12 - Math.random() * height * 0.3).setDisplaySize(size, size).setAlpha(0.2 + Math.random() * 0.6).setAngle(Math.random() * 90);
        const life = 2600 + Math.random() * 2600;
        scene.tweens.add({ targets: s, y: height + 14, x: s.x + (Math.random() - 0.5) * 60, angle: s.angle + 180, duration: life, onComplete: fall });
      };
      fall();
      // spread the first fall down the screen so the card does not start bare
      s.setY(Math.random() * height);
    }
    for (let i = 0; i < look.twinkles; i++) {
      const edge = i % 2 ? 0.08 + Math.random() * 0.16 : 0.76 + Math.random() * 0.16;
      const t = scene.add.image(width * edge, height * (0.12 + Math.random() * 0.7), STAR).setBlendMode(ADD).setTint(0xfff3c4).setDisplaySize(14, 14).setAlpha(0);
      back.push(t);
      scene.tweens.add({ targets: t, alpha: 0.95, scale: t.scale * 1.8, angle: 45, duration: 420, yoyo: true, repeat: -1, repeatDelay: 700 + Math.random() * 1800, delay: Math.random() * 1500 });
    }
  }
  back.reverse().forEach((o) => layer.addAt(o, 0));
}

/** The card arrives: a quick fade and a small grow from the middle of the screen. */
export function popIn(scene: Phaser.Scene, layer: Phaser.GameObjects.Container, width: number, height: number, still: boolean): void {
  if (still) return;
  const from = 0.94;
  const state = { s: from };
  const place = () => layer.setScale(state.s).setPosition((width / 2) * (1 - state.s), (height / 2) * (1 - state.s));
  place();
  layer.setAlpha(0);
  scene.tweens.add({ targets: state, s: 1, duration: 260, ease: 'Back.Out', onUpdate: () => layer.active && place(), onComplete: () => layer.active && layer.setScale(1).setPosition(0, 0) });
  scene.tweens.add({ targets: layer, alpha: 1, duration: 180 });
}

/** A burst of star sparkles from a point (the Class Chest's gift, coins arriving). Added to `layer`. */
export function sparkleBurst(scene: Phaser.Scene, layer: Phaser.GameObjects.Container, x: number, y: number, count: number, still: boolean): void {
  if (still) return;
  textures(scene);
  for (let i = 0; i < count; i++) {
    const s = scene.add.image(x, y, STAR).setBlendMode(Phaser.BlendModes.ADD).setTint(i % 3 ? 0xffe08a : 0xffffff);
    const size = 6 + Math.random() * 10;
    s.setDisplaySize(size, size);
    layer.add(s);
    const a = Math.random() * Math.PI * 2;
    const d = 40 + Math.random() * 110;
    scene.tweens.add({ targets: s, x: x + Math.cos(a) * d, y: y + Math.sin(a) * d * 0.7 + 20, angle: 200, alpha: 0, duration: 700 + Math.random() * 500, ease: 'Cubic.Out', onComplete: () => s.destroy() });
  }
}
