import Phaser from 'phaser';
import META from '../../../../assets/art/title-alive/title-alive.json';
import type { TitleBackdrop } from './titleBackdrop';

/**
 * ART ALIVE, piece 1 (Jay, Dec 3: "the home screen of the game should be a huge hook"): the title screen as a rendered,
 * moving dawn scene. The pictures are Blender renders in the house look (incoming-art/claude-title, the Tower from
 * incoming-art/tools/tower_model.py); this file only lays them out and brings them to life:
 *
 * - depth: far mountains, drifting clouds, the valley, the Tower, the grassy rise and two sakura trees sit on their
 *   own layers and sway apart very slowly, as if the camera were breathing; on opening, the view settles in;
 * - the Tower's light breathes, with slow rays and a soft beam rising into the sky; its windows and the lanterns
 *   glow and flicker on their own clocks; village windows twinkle;
 * - the two sakura trees sway like the town's, petals blow across, specks of light rise around the Tower and a few
 *   birds cross the sky now and then.
 *
 * With reduced motion it is the same picture, standing still. Test link: `?art=alive` (fx/artAlive.ts).
 * Phone cost: about 0.2 MB download, about 23 MB of memory while the title shows (freed when it closes).
 */
interface LayerMeta {
  file: string;
  x: number;
  y: number;
  w: number;
  h: number;
}
const LAYERS = META.layers as Record<string, LayerMeta>;
const [IW, IH] = META.size as [number, number];
const texName = (name: string) => `title-alive:${name}`;
const GLOW = 'title-alive-glow';
const SKY = 'title-alive-sky';
const PETAL = 'title-alive-petal';
const VIGNETTE = 'title-alive-vignette';

/** Queues the title pictures (call from preload). */
export function loadTitleAlive(scene: Phaser.Scene): void {
  for (const [name, l] of Object.entries(LAYERS)) if (!scene.textures.exists(texName(name))) scene.load.image(texName(name), `art/${l.file}`);
}

/** Frees the title pictures' memory (call when the title closes). */
export function releaseTitleAlive(scene: Phaser.Scene): void {
  for (const name of Object.keys(LAYERS)) if (scene.textures.exists(texName(name))) scene.textures.remove(texName(name));
}

function ensureTextures(scene: Phaser.Scene): void {
  if (!scene.textures.exists(SKY)) {
    const tex = scene.textures.createCanvas(SKY, 4, 256)!;
    const ctx = tex.getContext();
    const g = ctx.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, '#1b1f55');
    g.addColorStop(0.3, '#3d3a86');
    g.addColorStop(0.55, '#a5679c');
    g.addColorStop(0.72, '#ec9a96');
    g.addColorStop(0.86, '#ffc890');
    g.addColorStop(1, '#ffe4b0');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 4, 256);
    tex.refresh();
  }
  if (!scene.textures.exists(GLOW)) {
    const tex = scene.textures.createCanvas(GLOW, 128, 128)!;
    const ctx = tex.getContext();
    const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.25, 'rgba(255,255,255,0.55)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
    tex.refresh();
  }
  if (!scene.textures.exists(VIGNETTE)) {
    const tex = scene.textures.createCanvas(VIGNETTE, 256, 128)!;
    const ctx = tex.getContext();
    const g = ctx.createRadialGradient(128, 58, 30, 128, 64, 150);
    g.addColorStop(0, 'rgba(16,12,40,0)');
    g.addColorStop(0.6, 'rgba(16,12,40,0.08)');
    g.addColorStop(1, 'rgba(16,12,40,0.5)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 128);
    tex.refresh();
  }
  if (!scene.textures.exists(PETAL)) {
    // A petal in the house look: soft pink with a darker rim, like the sakura trees.
    const tex = scene.textures.createCanvas(PETAL, 24, 16)!;
    const ctx = tex.getContext();
    ctx.beginPath();
    ctx.moveTo(2, 8);
    ctx.quadraticCurveTo(10, -1, 21, 5);
    ctx.lineTo(18, 8);
    ctx.lineTo(21, 11);
    ctx.quadraticCurveTo(10, 17, 2, 8);
    ctx.closePath();
    ctx.fillStyle = '#f9c6d8';
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = '#c9789a';
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(5, 8);
    ctx.quadraticCurveTo(11, 4, 17, 6);
    ctx.strokeStyle = 'rgba(255,255,255,0.7)';
    ctx.stroke();
    tex.refresh();
  }
}

export function addTitleAlive(scene: Phaser.Scene, width: number, height: number, still: boolean, settle: boolean): TitleBackdrop {
  ensureTextures(scene);
  const made: Phaser.GameObjects.GameObject[] = [];
  const timers: Phaser.Time.TimerEvent[] = [];
  const loops: Phaser.Tweens.Tween[] = [];
  const own = <T extends Phaser.GameObjects.GameObject>(o: T, depth: number): T => {
    (o as unknown as Phaser.GameObjects.Components.Depth).setDepth(depth);
    made.push(o);
    return o;
  };
  const ADD = Phaser.BlendModes.ADD;

  // The picture covers the screen, a little larger than needed so the layers can sway apart without showing an edge.
  // On narrow screens it is cut from the left first, so the Tower always stays in view.
  const scale = Math.max(width / IW, height / IH) * 1.04;
  const ox = Phaser.Math.Clamp(width * 0.5 - IW * scale * 0.56, width - IW * scale, 0);
  const oy = (height - IH * scale) * 0.6;
  const at = (fx: number, fy: number) => ({ x: ox + fx * IW * scale, y: oy + fy * IH * scale });

  own(scene.add.image(0, 0, SKY).setOrigin(0).setDisplaySize(width, height), -60);
  // A few stars still out at the top of the dawn sky, and a warm glow along the horizon.
  for (let i = 0; i < 26; i++) {
    const s = own(scene.add.image(Math.random() * width, Math.random() * height * 0.28, GLOW).setDisplaySize(4, 4).setAlpha(0.75).setBlendMode(ADD), -59);
    if (!still) scene.tweens.add({ targets: s, alpha: 0.12, duration: 900 + Math.random() * 1800, yoyo: true, repeat: -1, delay: Math.random() * 1500 });
  }
  const horizon = at(0.5, 0.42);
  own(scene.add.image(width * 0.6, horizon.y, GLOW).setDisplaySize(width * 1.6, height * 0.5).setTint(0xffd2a0).setAlpha(0.45).setBlendMode(ADD), -58);

  /** A rendered layer, placed where it sits in the full picture; `sway` is how far (screen points) it drifts. */
  const sways: { o: Phaser.GameObjects.Image; amp: number; baseX: number; baseY: number }[] = [];
  const layer = (name: string, depth: number, amp: number, blend?: Phaser.BlendModes, originAt?: [number, number]): Phaser.GameObjects.Image => {
    const l = LAYERS[name];
    let img: Phaser.GameObjects.Image;
    if (originAt) {
      // Pinned at a point of the picture (a tree's foot), so it can lean from there.
      const p = at(originAt[0], originAt[1]);
      img = scene.add.image(p.x, p.y, texName(name)).setOrigin((originAt[0] * IW - l.x) / l.w, (originAt[1] * IH - l.y) / l.h);
    } else {
      const p = at(l.x / IW, l.y / IH);
      img = scene.add.image(p.x, p.y, texName(name)).setOrigin(0);
    }
    img.setScale(scale);
    if (blend !== undefined) img.setBlendMode(blend);
    own(img, depth);
    sways.push({ o: img, amp, baseX: img.x, baseY: img.y });
    return img;
  };

  layer('far', -50, 2);
  const clouds = ['cloud0', 'cloud1', 'cloud2'].map((n) => layer(n, -48, 3));
  layer('mid', -40, 5);
  const midGlow = layer('mid-glow', -39, 5, ADD);

  // The Tower's light: slow rays and a breathing halo behind the Tower, a soft beam rising into the sky.
  const light = at(META.light[0], META.light[1]);
  const towerH = (META.door[1] - META.top[1]) * IH * scale;
  const rays = own(scene.add.graphics().setPosition(light.x, light.y).setBlendMode(ADD), -49);
  for (let i = 0; i < 14; i++) {
    const a = (i / 14) * Math.PI * 2;
    rays.fillStyle(0xfff1b8, i % 2 ? 0.06 : 0.035);
    rays.slice(0, 0, height * 0.75, a, a + 0.14).fillPath();
  }
  const beam = own(scene.add.image(light.x, light.y, GLOW).setOrigin(0.5, 1).setDisplaySize(towerH * 0.16, light.y + height * 0.05).setTint(0xfff3c4).setAlpha(0.35).setBlendMode(ADD), -49);
  const halo = own(scene.add.image(light.x, light.y, GLOW).setDisplaySize(towerH * 0.75, towerH * 0.75).setTint(0xffe2a0).setAlpha(0.7).setBlendMode(ADD), -49);
  // Warm light from the open door spilling on the stairs.
  const door = at(META.door[0], META.door[1]);
  const doorGlow = own(scene.add.image(door.x, door.y - towerH * 0.02, GLOW).setDisplaySize(towerH * 0.5, towerH * 0.12).setTint(0xffd9a0).setAlpha(0.4).setBlendMode(ADD), -33);
  sways.push({ o: doorGlow, amp: 6, baseX: doorGlow.x, baseY: doorGlow.y });

  const tower = layer('tower', -34, 6);
  const towerGlow = layer('tower-glow', -33, 6, ADD);
  const core = own(scene.add.image(light.x, light.y, GLOW).setDisplaySize(towerH * 0.16, towerH * 0.16).setBlendMode(ADD), -32);
  // The near ground, its lanterns, and the two sakura trees that frame the picture.
  layer('near', -20, 9);
  const nearGlow = layer('near-glow', -19, 9, ADD);
  const treeL = layer('treeL', -8, 12, undefined, [META.treeL[0], META.treeL[1]]);
  const treeR = layer('treeR', -8, 12, undefined, [META.treeR[0], META.treeR[1]]);

  if (!still) {
    // Breathing depth: every layer drifts on one slow clock, nearer layers further, so the picture has real depth.
    const clock = { t: 0, settle: settle ? 1 : 0 };
    loops.push(scene.tweens.add({
      targets: clock,
      t: Math.PI * 2,
      duration: 16000,
      repeat: -1,
      onUpdate: () => {
        for (const s of sways) {
          s.o.x = s.baseX + Math.sin(clock.t) * s.amp;
          s.o.y = s.baseY + Math.sin(clock.t * 2 + 1) * s.amp * 0.15 + clock.settle * s.amp * 5;
        }
        rays.setPosition(tower.x - sways.find((s) => s.o === tower)!.baseX + light.x, light.y);
        halo.x = core.x = beam.x = rays.x;
        halo.y = core.y = beam.y = rays.y = light.y + clock.settle * 30;
      },
    }));
    // On opening, the layers rise into place, the nearest furthest, so the depth shows at once.
    if (settle) loops.push(scene.tweens.add({ targets: clock, settle: 0, duration: 2600, ease: 'Cubic.Out' }));
    // Clouds slide slowly across on their own (on top of the breathing).
    for (const [i, c] of clouds.entries()) {
      const s = sways.find((w) => w.o === c)!;
      scene.tweens.add({ targets: s, baseX: s.baseX + width * 0.06 * (i % 2 ? -1 : 1), duration: 30000 + i * 7000, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    }
    scene.tweens.add({ targets: rays, angle: 360, duration: 70000, repeat: -1 });
    scene.tweens.add({ targets: halo, scale: halo.scale * 1.15, alpha: 0.95, duration: 2400, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    scene.tweens.add({ targets: core, scale: core.scale * 1.3, duration: 1200, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    scene.tweens.add({ targets: beam, alpha: 0.18, duration: 3100, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    // Windows and lanterns: warm light that brightens and dims on its own clock.
    towerGlow.setAlpha(0.25);
    scene.tweens.add({ targets: towerGlow, alpha: 0.7, duration: 1900, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    nearGlow.setAlpha(0.4);
    scene.tweens.add({ targets: nearGlow, alpha: { from: 0.25, to: 0.8 }, duration: 260, yoyo: true, repeat: -1, repeatDelay: 700, ease: 'Stepped', delay: 400 });
    midGlow.setAlpha(0.3);
    scene.tweens.add({ targets: midGlow, alpha: 0.8, duration: 2600, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: 900 });
    // The sakura trees sway from their feet, each on its own clock, like the town's.
    scene.tweens.add({ targets: treeL, angle: { from: -1.1, to: 1.1 }, duration: 2700, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    scene.tweens.add({ targets: treeR, angle: { from: 1.0, to: -1.0 }, duration: 3100, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: 500 });

    // Specks of light rising around the Tower.
    for (let i = 0; i < 16; i++) {
      const s = own(scene.add.image(0, 0, GLOW).setTint(i % 3 ? 0xffe6a0 : 0xcfe9ff).setBlendMode(ADD).setAlpha(0), -31);
      const rise = () => {
        if (!s.active) return;
        s.setPosition(light.x + (Math.random() - 0.5) * towerH * 0.6, door.y - Math.random() * towerH * 0.85);
        const size = 4 + Math.random() * 6;
        s.setDisplaySize(size, size).setAlpha(0);
        const life = 3200 + Math.random() * 3000;
        scene.tweens.add({ targets: s, y: s.y - height * (0.1 + Math.random() * 0.12), x: s.x + (Math.random() - 0.5) * 30, duration: life, ease: 'Sine.Out', onComplete: rise });
        scene.tweens.add({ targets: s, alpha: { from: 0, to: 0.9 }, duration: life / 2, yoyo: true, ease: 'Sine.InOut' });
      };
      timers.push(scene.time.delayedCall(Math.random() * 3500, rise));
    }
    // Petals blowing across, some far (small, behind the near ground) and some close (big, in front of everything).
    for (let i = 0; i < 18; i++) {
      const near = i % 3 === 0;
      const p = own(scene.add.image(0, 0, PETAL).setAlpha(0.95), near ? 5 : -21);
      const fall = () => {
        if (!p.active) return;
        const size = near ? 1.1 + Math.random() * 0.5 : 0.45 + Math.random() * 0.3;
        p.setScale(size).setPosition(width * (0.2 + Math.random() * 1.0), -12 - Math.random() * height * 0.25).setAngle(Math.random() * 360);
        const life = (near ? 6500 : 9500) + Math.random() * 4000;
        scene.tweens.add({ targets: p, y: height + 14, angle: p.angle + 280 + Math.random() * 360, duration: life, onComplete: fall });
        scene.tweens.add({ targets: p, x: p.x - width * (0.25 + Math.random() * 0.25), duration: life, ease: 'Sine.InOut' });
        scene.tweens.add({ targets: p, scaleY: size * 0.35, duration: 500 + Math.random() * 500, yoyo: true, repeat: Math.ceil(life / 1000) });
      };
      timers.push(scene.time.delayedCall(Math.random() * 7000, fall));
    }
    // Now and then a few birds cross the far sky.
    const flock = () => {
      const n = 3 + Math.floor(Math.random() * 3);
      const y0 = height * (0.12 + Math.random() * 0.18);
      const dir = Math.random() < 0.5 ? 1 : -1;
      for (let i = 0; i < n; i++) {
        const b = own(scene.add.graphics(), -47);
        b.lineStyle(1.6, 0x2a2440, 0.75).beginPath().moveTo(-5, -2).lineTo(0, 1).lineTo(5, -2).strokePath();
        b.setPosition(dir > 0 ? -20 - i * 14 : width + 20 + i * 14, y0 + (i % 2) * 7 + i * 2);
        scene.tweens.add({ targets: b, scaleY: -0.4, duration: 220 + i * 20, yoyo: true, repeat: -1 });
        scene.tweens.add({ targets: b, x: b.x + dir * (width + 80 + i * 14), y: b.y - height * 0.05, duration: 16000, onComplete: () => b.destroy() });
      }
      timers.push(scene.time.delayedCall(14000 + Math.random() * 12000, flock));
    };
    timers.push(scene.time.delayedCall(2500, flock));

  }

  // Dawn light over the whole valley, a soft dark edge to hold the eye, and a shade behind the words so they read.
  own(scene.add.image(light.x, horizon.y, GLOW).setDisplaySize(width * 1.3, height * 0.9).setTint(0xffb27a).setAlpha(0.22).setBlendMode(ADD), -18);
  own(scene.add.image(width / 2, height / 2, VIGNETTE).setDisplaySize(width, height), -2);
  own(scene.add.image(width * 0.33, height * 0.33, GLOW).setDisplaySize(width * 0.7, height * 0.58).setTint(0x14123a).setAlpha(0.6), -1);

  const heroAt = at(META.hero[0], META.hero[1]);
  return {
    // The hero stands on the path's first stones, looking on.
    hero: { x: Phaser.Math.Clamp(heroAt.x - width * 0.06, width * 0.42, width * 0.62), y: Math.min(heroAt.y, height * 0.87), r: height * 0.08 },
    words: { x: width * 0.33, y: height * 0.3 },
    destroy: () => {
      timers.forEach((t) => t.remove());
      for (const o of made) {
        scene.tweens.killTweensOf(o);
        if (o.active) o.destroy();
      }
      loops.forEach((t) => t.remove());
      scene.tweens.killTweensOf(sways);
    },
  };
}
