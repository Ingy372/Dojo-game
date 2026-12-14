import Phaser from 'phaser';
import { frameOf, staticArt } from '../art/art';

/** B13 (Jay OK Dec 13): the Blender sparrow (still, hop, fly) and butterfly (wings tinted here, body on top). */
export const TOWNLIFE_PACK = 'townlife-b13';
/** The butterflies' wing tints (B13 preview): yellow, sky, pink. */
const WING_TINTS = [0xffd84a, 0x7ab8ff, 0xff9ccf];

/** A Blender sprite playing one of its loops (stepped in update(), so there are no extra timers). */
interface ArtLoop {
  images: Phaser.GameObjects.Image[];
  id: string;
  start: number;
  /** Play once, then show `then` (still). */
  once?: string;
  shown: number;
}

/**
 * VISUAL POLISH (Jay, Dec 3, plan item 3): a town that is never still. All drawn in code (no download size):
 * trees, bamboo and banners sway; bushes and flowers rustle and drop a leaf when the hero brushes past; the pond
 * ripples and glints; cloud shadows drift over the ground (day); petals fall from the sakura trees; small birds
 * hop on the paving and fly off when the hero comes close; butterflies wander near the flowers (day); the hero
 * kicks up a little dust while running.
 *
 * Kept light for phones: every moving thing is made once and reused, and if the phone drops below about 40
 * frames a second for a few seconds the extras (clouds, butterflies, half the ripples and petals) switch off.
 * With reduced motion nothing here is made at all.
 */
export interface TownPiece {
  id: string;
  images: Phaser.GameObjects.Image[];
  /** The piece's foot point, in world pixels. */
  x: number;
  y: number;
}

export interface TownLifeOptions {
  tile: number;
  night: boolean;
  pieces: TownPiece[];
  /** Open ground cells (tile centres) birds may land on. */
  openCells: { x: number; y: number }[];
  /** Adds something to the floor layer (under everything that stands). */
  addFloor: (o: Phaser.GameObjects.GameObject) => void;
  /** Adds something above the standing things (things in the air). */
  addAir: (o: Phaser.GameObjects.GameObject) => void;
  /** The pond's middle and half-sizes in tiles, or null when this town has none. */
  pond: { x: number; y: number; rx: number; ry: number } | null;
  /** The town's size in tiles. */
  width: number;
  height: number;
}

const SWAYS: [RegExp, number, number][] = [
  // which pieces sway, how far (degrees) and how slowly (ms)
  [/sakura|town-tree|maple/, 0.9, 2600],
  [/pine/, 0.5, 3200],
  [/bamboo/, 1.6, 2100],
  [/banner/, 1.4, 1500],
  [/az-palm/, 1.2, 2400],
];
const RUSTLES = /shrub|flowers|az-bed/;
const DOT = 'town-life-dot';

interface Bird {
  box: Phaser.GameObjects.Container;
  wings: Phaser.GameObjects.Ellipse[];
  /** The Blender sparrow (B13), when its art is loaded; then `wings` is empty. */
  art?: ArtLoop;
  state: 'ground' | 'flying' | 'away';
  nextHop: number;
}

export class TownLife {
  private readonly made: Phaser.GameObjects.GameObject[] = [];
  private readonly timers: Phaser.Time.TimerEvent[] = [];
  private readonly extras: Phaser.GameObjects.GameObject[] = [];
  private readonly rustlers: { piece: TownPiece; until: number }[] = [];
  private readonly birds: Bird[] = [];
  /** Blender sprites to step each frame (birds and butterflies). */
  private readonly loops: ArtLoop[] = [];
  private readonly dust: Phaser.GameObjects.Ellipse[] = [];
  private dustAt = 0;
  private slowMs = 0;
  private low = false;
  private checkAt = 0;

  constructor(private readonly scene: Phaser.Scene, private readonly o: TownLifeOptions) {
    if (!scene.textures.exists(DOT)) {
      const g = scene.make.graphics({ x: 0, y: 0 }, false);
      for (let r = 16; r > 0; r--) g.fillStyle(0xffffff, (1 - r / 16) * 0.22).fillCircle(16, 16, r);
      g.generateTexture(DOT, 32, 32);
      g.destroy();
    }
    this.sway();
    if (o.pond) this.pond(o.pond);
    if (!o.night) this.clouds();
    this.petals();
    this.makeBirds(o.night ? 0 : 4);
    if (!o.night) this.butterflies();
    for (let i = 0; i < 6; i++) {
      const d = scene.add.ellipse(0, 0, 12, 7, 0xfff8ea, 0.6).setVisible(false);
      o.addFloor(d);
      this.dust.push(this.own(d));
    }
  }

  private own<T extends Phaser.GameObjects.GameObject>(obj: T, extra = false): T {
    this.made.push(obj);
    if (extra) this.extras.push(obj);
    return obj;
  }

  /** Trees, bamboo and banners lean a little one way, then the other, each on its own clock. */
  private sway(): void {
    for (const p of this.o.pieces) {
      const rule = SWAYS.find(([re]) => re.test(p.id));
      if (rule) {
        const [, deg, ms] = rule;
        const off = Math.random();
        this.scene.tweens.add({ targets: p.images, angle: { from: -deg, to: deg }, duration: ms * (0.85 + off * 0.3), yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: off * ms });
      }
      if (RUSTLES.test(p.id)) this.rustlers.push({ piece: p, until: 0 });
    }
  }

  /** Slow rings spreading on the pond, and little glints of light on the water. */
  private pond(pond: NonNullable<TownLifeOptions['pond']>): void {
    const T = this.o.tile;
    const spot = () => {
      const a = Math.random() * Math.PI * 2;
      const r = Math.sqrt(Math.random()) * 0.8;
      return { x: (pond.x + Math.cos(a) * pond.rx * r) * T, y: (pond.y + Math.sin(a) * pond.ry * r) * T };
    };
    for (let i = 0; i < 4; i++) {
      const ring = this.own(this.scene.add.ellipse(0, 0, T * 0.9, T * 0.42).setStrokeStyle(2, 0xffffff, 0.7).setFillStyle(0, 0).setVisible(false), i >= 2);
      this.o.addFloor(ring);
      const go = () => {
        if (!ring.active || (this.low && i >= 2)) return;
        const s = spot();
        ring.setPosition(s.x, s.y).setScale(0.15).setAlpha(0.75).setVisible(true);
        this.scene.tweens.add({ targets: ring, scale: 1, alpha: 0, duration: 2200, ease: 'Sine.Out', onComplete: () => this.timers.push(this.scene.time.delayedCall(600 + Math.random() * 2400, go)) });
      };
      this.timers.push(this.scene.time.delayedCall(Math.random() * 3000, go));
    }
    for (let i = 0; i < 6; i++) {
      const s = spot();
      const glint = this.own(this.scene.add.image(s.x, s.y, DOT).setDisplaySize(T * 0.28, T * 0.1).setBlendMode(Phaser.BlendModes.ADD).setAlpha(0));
      this.o.addFloor(glint);
      this.scene.tweens.add({ targets: glint, alpha: this.o.night ? 0.5 : 0.95, duration: 500 + Math.random() * 700, yoyo: true, repeat: -1, repeatDelay: 900 + Math.random() * 2600, delay: Math.random() * 3000 });
    }
  }

  /** Big soft shadows sliding slowly across the whole town, like clouds passing over. */
  private clouds(): void {
    const T = this.o.tile;
    for (let i = 0; i < 3; i++) {
      const c = this.own(this.scene.add.image(0, 0, DOT).setTint(0x1c2440).setAlpha(0.3).setDisplaySize(T * (9 + i * 3), T * (4.5 + i)), true);
      this.o.addAir(c);
      const y = (this.o.height * (0.2 + i * 0.3)) * T;
      c.setPosition(-T * 10, y);
      this.scene.tweens.add({ targets: c, x: (this.o.width + 10) * T, duration: 70000 + i * 16000, repeat: -1, delay: i * 9000 - 4000 * i, onRepeat: () => c.setY(y + (Math.random() - 0.5) * T * 4) });
      // start part-way across so the town is not bare for the first minute
      c.setX(this.o.width * T * (0.15 + i * 0.3));
    }
  }

  /** Petals drifting down from each sakura tree. */
  private petals(): void {
    const T = this.o.tile;
    const trees = this.o.pieces.filter((p) => /sakura/.test(p.id));
    trees.forEach((tree, ti) => {
      for (let i = 0; i < 2; i++) {
        const petal = this.own(this.scene.add.ellipse(0, 0, 7, 4.5, i ? 0xffd3e2 : 0xffb7d0, 0.95).setVisible(false), i === 1);
        this.o.addAir(petal);
        const fall = () => {
          if (!petal.active || (this.low && i === 1)) return;
          petal.setPosition(tree.x + (Math.random() - 0.5) * T * 1.4, tree.y - T * (1.3 + Math.random() * 0.8)).setAngle(Math.random() * 360).setAlpha(0.95).setVisible(true);
          const life = 3800 + Math.random() * 2200;
          this.scene.tweens.add({ targets: petal, y: tree.y + T * (0.1 + Math.random() * 0.5), angle: petal.angle + 240, duration: life, ease: 'Sine.In' });
          this.scene.tweens.add({ targets: petal, x: petal.x + T * (0.5 + Math.random() * 1.1), duration: life, ease: 'Sine.InOut' });
          this.scene.tweens.add({ targets: petal, alpha: 0, duration: 600, delay: life - 300, onComplete: () => this.timers.push(this.scene.time.delayedCall(Math.random() * 2500, fall)) });
        };
        this.timers.push(this.scene.time.delayedCall(Math.random() * 5000 + ti * 150, fall));
      }
    });
  }

  /** One image per layer of a B13 sprite, on its feet point, or null when the pack isn't loaded. */
  private artImages(id: string): Phaser.GameObjects.Image[] | null {
    const s = staticArt(this.scene, TOWNLIFE_PACK, id);
    if (!s) return null;
    const out: Phaser.GameObjects.Image[] = [];
    for (const ids of Object.values(s.layers)) {
      const f = frameOf(this.scene, TOWNLIFE_PACK, ids[0]);
      if (!f) return null;
      out.push(this.scene.add.image(0, 0, f[0], f[1]).setOrigin(s.anchor[0] / s.frameWidth, s.anchor[1] / s.frameHeight));
    }
    return out;
  }

  /** Starts a sprite's loop (or plays it once, then holds the still `then`). */
  private play(loop: ArtLoop, id: string, then?: string): void {
    loop.id = id;
    loop.start = this.scene.time.now;
    loop.once = then;
    loop.shown = -1;
  }

  /** Shows each looping sprite's current frame. */
  private stepLoops(now: number): void {
    for (const l of this.loops) {
      const s = staticArt(this.scene, TOWNLIFE_PACK, l.id);
      if (!s) continue;
      let i = Math.floor(((now - l.start) * (s.fps ?? 12)) / 1000);
      if (l.once && i >= s.frames) {
        this.play(l, l.once);
        continue;
      }
      i %= s.frames;
      if (i === l.shown) continue;
      l.shown = i;
      Object.values(s.layers).forEach((ids, k) => {
        const f = frameOf(this.scene, TOWNLIFE_PACK, ids[i] ?? ids[0]);
        if (f && l.images[k]?.active) l.images[k].setTexture(f[0], f[1]);
      });
    }
  }

  private makeBirds(n: number): void {
    for (let i = 0; i < n; i++) {
      const sparrow = this.artImages('bird');
      if (sparrow) {
        // B13: the Blender sparrow on its feet point; the shadow stays code.
        const shadow = this.scene.add.ellipse(0, 0, 12, 4, 0x14121c, 0.22);
        const box = this.own(this.scene.add.container(0, 0, [shadow, ...sparrow]).setVisible(false));
        this.o.addFloor(box);
        const art: ArtLoop = { images: sparrow, id: 'bird', start: 0, shown: -1 };
        this.loops.push(art);
        const bird: Bird = { box, wings: [], art, state: 'away', nextHop: 0 };
        this.birds.push(bird);
        this.timers.push(this.scene.time.delayedCall(400 + i * 900, () => this.land(bird)));
        continue;
      }
      const body = this.scene.add.ellipse(0, -5, 13, 9, 0x6c5a4a);
      const belly = this.scene.add.ellipse(1, -3.5, 8, 5, 0xe9dcc4);
      const head = this.scene.add.ellipse(5, -10, 7, 7, 0x6c5a4a);
      const beak = this.scene.add.triangle(9.5, -10, 0, -1.5, 0, 1.5, 4, 0, 0xe0a13a);
      const eye = this.scene.add.circle(6, -11, 0.9, 0x14121c);
      const wingA = this.scene.add.ellipse(-2, -8, 12, 5, 0x55463a).setOrigin(0.8, 0.5).setVisible(false);
      const wingB = this.scene.add.ellipse(-2, -8, 12, 5, 0x55463a).setOrigin(0.8, 0.5).setVisible(false);
      const shadow = this.scene.add.ellipse(0, 0, 12, 4, 0x14121c, 0.22);
      const box = this.own(this.scene.add.container(0, 0, [shadow, wingB, body, belly, head, beak, eye, wingA]).setVisible(false));
      this.o.addFloor(box);
      const bird: Bird = { box, wings: [wingA, wingB], state: 'away', nextHop: 0 };
      this.birds.push(bird);
      this.timers.push(this.scene.time.delayedCall(400 + i * 900, () => this.land(bird)));
    }
  }

  private land(bird: Bird, hero?: { x: number; y: number }): void {
    if (!bird.box.active) return;
    const T = this.o.tile;
    const cells = this.o.openCells;
    if (!cells.length) return;
    let pick = cells[Math.floor(Math.random() * cells.length)];
    for (let k = 0; k < 6 && hero && Math.hypot(pick.x * T - hero.x, pick.y * T - hero.y) < T * 5; k++) pick = cells[Math.floor(Math.random() * cells.length)];
    const x = (pick.x + (Math.random() - 0.5) * 0.5) * T;
    const y = (pick.y + (Math.random() - 0.5) * 0.5) * T;
    bird.wings.forEach((w) => w.setVisible(true));
    bird.box.setPosition(x - T * 2, y - T * 3).setAlpha(0).setVisible(true).setScale(Math.random() < 0.5 ? 1 : -1, 1);
    bird.state = 'flying';
    this.flap(bird, 5);
    this.scene.tweens.add({
      targets: bird.box,
      x,
      y,
      alpha: 1,
      duration: 900,
      ease: 'Sine.Out',
      onComplete: () => {
        bird.state = 'ground';
        bird.wings.forEach((w) => w.setVisible(false));
        if (bird.art) this.play(bird.art, 'bird');
        bird.nextHop = this.scene.time.now + 600 + Math.random() * 1500;
      },
    });
  }

  private flap(bird: Bird, times: number): void {
    if (bird.art) this.play(bird.art, 'bird-fly');
    bird.wings.forEach((w, i) => {
      w.setAngle(i ? 30 : -30);
      this.scene.tweens.add({ targets: w, angle: i ? -40 : 40, duration: 90, yoyo: true, repeat: times });
    });
  }

  private flee(bird: Bird, hero: { x: number; y: number }): void {
    const T = this.o.tile;
    bird.state = 'flying';
    this.scene.tweens.killTweensOf(bird.box);
    const dx = bird.box.x - hero.x || 1;
    const dir = dx > 0 ? 1 : -1;
    bird.box.setScale(dir, 1);
    bird.wings.forEach((w) => w.setVisible(true));
    this.flap(bird, 7);
    this.scene.tweens.add({
      targets: bird.box,
      x: bird.box.x + dir * T * (3 + Math.random() * 2),
      y: bird.box.y - T * (3.5 + Math.random() * 1.5),
      alpha: 0,
      duration: 1100,
      ease: 'Quad.In',
      onComplete: () => {
        bird.state = 'away';
        bird.box.setVisible(false);
        this.timers.push(this.scene.time.delayedCall(5000 + Math.random() * 7000, () => this.land(bird, hero)));
      },
    });
  }

  /** Two or three butterflies wandering near the flowers and shrubs. */
  private butterflies(): void {
    const T = this.o.tile;
    const homes = this.o.pieces.filter((p) => RUSTLES.test(p.id));
    if (!homes.length) return;
    const colours = [0xfff0a8, 0xffffff, 0xffc2dc];
    for (let i = 0; i < Math.min(3, homes.length); i++) {
      const home = homes[Math.floor((i / 3) * homes.length)];
      // B13: the Blender butterfly (white wings tinted, body on top, flapping loop); code triangles as the fallback.
      const art = this.artImages('butterfly-fly');
      const parts = art ?? [this.scene.add.triangle(-1, 0, 0, 0, -5, -4, -5, 4, colours[i % 3]), this.scene.add.triangle(1, 0, 0, 0, 5, -4, 5, 4, colours[i % 3])];
      const b = this.own(this.scene.add.container(home.x, home.y - T * 0.6, parts), true);
      this.o.addAir(b);
      if (art) {
        art[0].setTint(WING_TINTS[i % WING_TINTS.length]);
        const loop: ArtLoop = { images: art, id: 'butterfly-fly', start: 0, shown: -1 };
        this.play(loop, 'butterfly-fly');
        loop.start -= i * 140; // each on its own beat
        this.loops.push(loop);
      } else this.scene.tweens.add({ targets: parts, scaleX: 0.2, duration: 110, yoyo: true, repeat: -1 });
      const wander = () => {
        if (!b.active || this.low) return;
        this.scene.tweens.add({
          targets: b,
          x: home.x + (Math.random() - 0.5) * T * 2.4,
          y: home.y - T * (0.3 + Math.random() * 0.9),
          duration: 1400 + Math.random() * 1600,
          ease: 'Sine.InOut',
          onComplete: wander,
        });
      };
      wander();
    }
  }

  /** Call every frame with the hero's feet (world pixels) and whether the hero is moving. */
  update(hero: { x: number; y: number }, moving: boolean, delta: number): void {
    const now = this.scene.time.now;
    const T = this.o.tile;

    // Footstep dust: a small puff behind the feet while running.
    if (moving && now >= this.dustAt) {
      this.dustAt = now + 230;
      const d = this.dust.find((e) => !e.visible);
      if (d) {
        d.setPosition(hero.x + (Math.random() - 0.5) * 8, hero.y + 2).setScale(0.6).setAlpha(0.6).setVisible(true);
        this.scene.tweens.add({ targets: d, scale: 1.7, alpha: 0, y: d.y - 5, duration: 420, ease: 'Sine.Out', onComplete: () => d.setVisible(false) });
      }
    }

    this.stepLoops(now);

    if (now < this.checkAt) return;
    this.checkAt = now + 120;

    // Bushes and flowers rustle when the hero brushes past, and drop a leaf.
    if (moving) {
      for (const r of this.rustlers) {
        if (now < r.until || Math.hypot(r.piece.x - hero.x, (r.piece.y - T * 0.2 - hero.y) * 1.4) > T * 0.95) continue;
        r.until = now + 900;
        this.scene.tweens.add({ targets: r.piece.images, angle: { from: -4, to: 4 }, duration: 70, yoyo: true, repeat: 3, onComplete: () => r.piece.images.forEach((img) => img.setAngle(0)) });
        const leaf = this.scene.add.ellipse(r.piece.x + (Math.random() - 0.5) * T * 0.5, r.piece.y - T * 0.45, 6, 4, /flowers|bed/.test(r.piece.id) ? 0xffe27a : 0x6fbf5f, 1);
        this.o.addAir(leaf);
        this.scene.tweens.add({ targets: leaf, x: leaf.x + (Math.random() - 0.5) * T * 0.9, y: leaf.y - T * 0.35, angle: 200, duration: 260, ease: 'Sine.Out' });
        this.scene.tweens.add({ targets: leaf, y: leaf.y + T * 0.3, alpha: 0, duration: 520, delay: 260, ease: 'Sine.In', onComplete: () => leaf.destroy() });
      }
    }

    // Birds: a hop and a peck now and then; off they go when the hero comes close.
    for (const bird of this.birds) {
      if (bird.state !== 'ground') continue;
      if (Math.hypot(bird.box.x - hero.x, bird.box.y - hero.y) < T * 1.7) {
        this.flee(bird, hero);
        continue;
      }
      if (now >= bird.nextHop) {
        bird.nextHop = now + 900 + Math.random() * 2200;
        if (Math.random() < 0.5) {
          const dir = Math.random() < 0.5 ? 1 : -1;
          bird.box.setScale(dir, 1);
          if (bird.art) this.play(bird.art, 'bird-hop', 'bird');
          this.scene.tweens.add({ targets: bird.box, x: bird.box.x + dir * 9, duration: 160 });
          this.scene.tweens.add({ targets: bird.box, y: bird.box.y - 5, duration: 80, yoyo: true });
        } else {
          this.scene.tweens.add({ targets: bird.box, angle: bird.box.scaleX * 28, duration: 110, yoyo: true, repeat: 1 });
        }
      }
    }

    // A slow phone sheds the extras for the rest of this visit.
    if (!this.low) {
      this.slowMs = delta > 25 ? this.slowMs + 120 : Math.max(0, this.slowMs - 60);
      if (this.slowMs > 3000) {
        this.low = true;
        for (const e of this.extras) {
          this.scene.tweens.killTweensOf(e);
          (e as unknown as Phaser.GameObjects.Components.Visible).setVisible(false);
        }
      }
    }
  }

  destroy(): void {
    this.timers.forEach((t) => t.remove());
    for (const p of this.o.pieces) this.scene.tweens.killTweensOf(p.images);
    for (const m of this.made) {
      this.scene.tweens.killTweensOf(m);
      m.destroy();
    }
  }
}
