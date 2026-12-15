import Phaser from 'phaser';
import { sfx } from '../audio/Sfx';
import { wantsThrough, type MoveInput, type Room, type Vec2 } from '@dojo/sim';
import { OUTSIDE, OUTSIDE_PACK } from '../game/actionZone';
import { addStatic, setStaticFrame, staticArt, staticSprites, type StaticSprite } from '../art/art';
import { testFlags } from '../game/beta';
import { reducedMotion } from '../game/motion';
import { addExitCue } from '../ui/exitCue';
import { GUIDE, TOUR, senseiBubble, tourGlow, townTourStep } from '../ui/homeTour';
import { TILE, WalkScene, type Facing } from './WalkScene';
import { TOWN_PACK } from './TownScene';

/**
 * Jay, Dec 12: the old entrance "looks very drawn still ... needs to be animated". Entrance v2 (incoming-art/claude-az-outside):
 * the same frame and tiles, rebuilt in Blender with cast shadows, a swaying palm, bobbing flower beds, glowing lamps and
 * doors that open on the way in. The old art only shows with `?art=old`.
 */
const V2_PACK = 'dojo-az-outside-v2';
const useV2 = () => testFlags().get('art') !== 'old';

/** The scenery that stands behind the building (its sort row is north of the building's row 6). */
const BEHIND_BUILDING_ROW = 6;

/**
 * Jay, Nov 19: the entrance should show the same detailed building as the town. The town's Action Zone pieces
 * (town pack, drawn at half size because they are packed at twice the detail) are placed here instead of the
 * old building layer and the old bench and chairs. Town tile (23, 9), the door front, is this room's (7, 6).
 */
const FROM_TOWN = { dx: -16, dy: -3 };
const TOWN_PIECES: Record<string, string[]> = {
  'town-az': [],
  'town-az-bench-a': ['outside-bench-a'],
  'town-az-chairs': ['outside-chair-a', 'outside-chair-b'],
  // Jay, Nov 19: a detailed palm in place of the old one (made with the town's pieces, shown only here).
  'town-az-palm': ['outside-palm'],
};
/** Jay, Nov 19: the little bush in the middle of the walkway is gone. */
const REMOVED = ['outside-shrub'];

/**
 * The Action Zone dojo, outside (A4-DOJO-ii): the entrance in daylight. Drawn bottom to top as the
 * artist ordered it: ground, the trees behind the building, the building with its blank phone and
 * address bars, then everything that stands (benches, chairs, beds, shrub, palm, tree and the hero)
 * sorted by the row it stands on. Walk up the path to the doorstep, or tap the double doors, to go
 * inside. Walking off either end of the walk along the bottom goes back to the town.
 */
export class OutsideScene extends WalkScene {
  constructor() {
    super('ActionZoneOutside');
  }

  protected room(): Room {
    return OUTSIDE.room;
  }

  protected roomPacks(): string[] {
    return useV2() ? [V2_PACK] : [OUTSIDE_PACK, TOWN_PACK];
  }

  /** Entrance v2's doors (null with the old art). */
  private doors: Phaser.GameObjects.Image[] | null = null;

  /** Plays a static sprite's frames on a timer (loops, or stops on the last frame). */
  private play(id: string, images: Phaser.GameObjects.Image[], s: StaticSprite, offset = 0, done?: () => void): void {
    let f = offset % s.frames;
    const ev = this.time.addEvent({
      delay: 1000 / (s.fps ?? 12),
      loop: true,
      callback: () => {
        f += 1;
        if (f >= s.frames) {
          if (!s.loop) {
            ev.remove();
            done?.();
            return;
          }
          f = 0;
        }
        setStaticFrame(this, V2_PACK, id, images, f);
      },
    });
    setStaticFrame(this, V2_PACK, id, images, f);
  }

  /** Entrance v2: ground, trees behind, building, doors, lamp glows, then everything that stands, sorted by row. */
  private drawV2(): boolean {
    const frame = staticArt(this, V2_PACK, 'azo-entrance');
    if (!frame) return false;
    const [ground, building] = addStatic(this, V2_PACK, 'azo-entrance', 0, 0);
    const [ax, ay] = frame.anchor;
    this.bounds = [-ax / TILE, (frame.frameWidth - ax) / TILE, -ay / TILE, (frame.frameHeight - ay) / TILE];
    const still = reducedMotion();
    const behind: Phaser.GameObjects.Image[] = [];
    const front: Phaser.GameObjects.Image[] = [];
    let k = 0;
    for (const [id, s] of Object.entries(staticSprites(this, V2_PACK))) {
      if (!s.anchorTile || id === 'azo-entrance') continue;
      const images = addStatic(this, V2_PACK, id, s.anchorTile[0] * TILE, s.anchorTile[1] * TILE);
      k += 1;
      if (s.place === 'door') {
        this.doors = images;
        front.unshift(...images);
      } else if (s.place === 'glow') {
        front.push(...images);
        if (!still) this.tweens.add({ targets: images, alpha: 0.55, duration: 1500 + k * 170, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
      } else if (s.sortRow !== undefined && s.sortRow < BEHIND_BUILDING_ROW) {
        behind.push(...images);
      } else {
        for (const img of images) img.setDepth((s.sortRow ?? s.anchorTile[1]) * TILE);
        this.standLayer.add(images);
      }
      if (still) continue;
      if (s.frames > 1 && s.loop) this.play(id, images, s, id === 'azo-bed-b' ? 5 : 0);
      if (s.place === 'scenery-tree') this.tweens.add({ targets: images, angle: 1.2, duration: 2600 + k * 230, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: k * 300 });
    }
    const cues = OUTSIDE.exits.map((e) =>
      addExitCue(this, e.cue.x * TILE, e.cue.y * TILE, e.cue.w * TILE, e.cue.h * TILE, e.rect[0] < 1 ? 'left' : 'right'),
    );
    this.worldLayer.add([ground, ...behind, building, ...front, ...cues, this.standLayer].filter(Boolean));
    return true;
  }

  create(data?: unknown): void {
    super.create(data);
    // Dec 15 (Jay): the guide's stop outside Action Zone: what this place is, then "walk in". On the way
    // back out, Sensei points to the street.
    const step = townTourStep();
    if (step === 'town-az') {
      this.paused = true;
      senseiBubble(this, GUIDE.azInside, () => senseiBubble(this, GUIDE.shop, () => {
        this.paused = false;
        const [x, y] = OUTSIDE.frontDoor.approachTile ? [OUTSIDE.frontDoor.approachTile.x, OUTSIDE.frontDoor.approachTile.y] : [7, 6.6];
        this.worldLayer.add(tourGlow(this, x * TILE, y * TILE, TILE * 0.7, { shortArrow: true }));
        const [x0, x1, y0, y1] = OUTSIDE.frontDoor.enterRect;
        this.guideWalk = { x: (x0 + x1) / 2, y: (y0 + y1) / 2 };
        senseiBubble(this, GUIDE.walkIn, undefined, TOUR.next, 'bottom');
      }, TOUR.next, 'bottom'), TOUR.next, 'bottom');
    } else if (step === 'town-street' || step === 'town-home') senseiBubble(this, GUIDE.walkOut, undefined, TOUR.next, 'top');
  }

  /** Going in: the doors swing open, then the screen fades (straight away with reduced motion or the old art). */
  private goInside(): void {
    const s = staticArt(this, V2_PACK, 'azo-doors');
    if (!this.doors || !s || reducedMotion()) return this.leave('ActionZoneInside');
    this.leaving = true; // holds the hero while the doors open
    sfx.doors();
    this.play('azo-doors', this.doors, s, 0);
    this.time.delayedCall(450, () => {
      this.leaving = false;
      this.leave('ActionZoneInside', undefined, false);
    });
  }

  /** Back from inside you stand at the doors; arriving from the town you stand on the walk below the beds. */
  protected spawn(data: unknown): { pos: Vec2; facing: Facing } {
    const fromInside = (data as { from?: string } | undefined)?.from === 'inside';
    return fromInside ? OUTSIDE.spawnFromInside : OUTSIDE.spawnFromTown;
  }

  protected drawRoom(): void {
    this.doors = null;
    if (useV2() && this.drawV2()) return;
    const [ground, building, phone, address] = addStatic(this, OUTSIDE_PACK, 'outside-entrance-day', 0, 0);
    const frame = staticArt(this, OUTSIDE_PACK, 'outside-entrance-day');
    if (frame) {
      const [ax, ay] = frame.anchor;
      this.bounds = [-ax / TILE, (frame.frameWidth - ax) / TILE, -ay / TILE, (frame.frameHeight - ay) / TILE];
    }

    // The detailed building from the town, when its art is here (else the old picture stays).
    const town = staticSprites(this, TOWN_PACK) as Record<string, StaticSprite & { drawScale?: number }>;
    const replaced = new Set<string>(REMOVED);
    let newBuilding: Phaser.GameObjects.Image[] = [];
    for (const [id, olds] of Object.entries(TOWN_PIECES)) {
      const s = town[id];
      if (!s?.anchorTile) continue;
      const images = addStatic(this, TOWN_PACK, id, (s.anchorTile[0] + FROM_TOWN.dx) * TILE, (s.anchorTile[1] + FROM_TOWN.dy) * TILE);
      for (const img of images) img.setScale(s.drawScale ?? 1);
      if (id === 'town-az') newBuilding = images;
      else {
        for (const img of images) img.setDepth(((s.sortRow ?? s.anchorTile[1]) + FROM_TOWN.dy) * TILE);
        this.standLayer.add(images);
      }
      olds.forEach((o) => replaced.add(o));
    }
    const oldBuilding = newBuilding.length ? [] : [building, phone, address];
    if (newBuilding.length) [building, phone, address].forEach((img) => img?.destroy());

    const behind: Phaser.GameObjects.Image[] = [];
    for (const [id, s] of Object.entries(staticSprites(this, OUTSIDE_PACK))) {
      if (!s.anchorTile || s.sortRow === undefined || replaced.has(id)) continue;
      const images = addStatic(this, OUTSIDE_PACK, id, s.anchorTile[0] * TILE, s.anchorTile[1] * TILE);
      if (s.sortRow < BEHIND_BUILDING_ROW) {
        behind.push(...images);
      } else {
        for (const img of images) img.setDepth(s.sortRow * TILE);
        this.standLayer.add(images);
      }
    }
    // The way off the walk, at both ends: a glow with an arrow, under the hero. Where it stands and
    // how big it is comes from the room file, with the exit rectangle it marks.
    const cues = OUTSIDE.exits.map((e) =>
      addExitCue(this, e.cue.x * TILE, e.cue.y * TILE, e.cue.w * TILE, e.cue.h * TILE, e.rect[0] < 1 ? 'left' : 'right'),
    );
    this.worldLayer.add([ground, ...behind, ...oldBuilding, ...newBuilding, ...cues, this.standLayer].filter(Boolean));
  }

  /** A tap on the double doors walks to the doorstep. */
  protected tapTile(tile: Vec2): Vec2 {
    const [x0, x1, y0, y1] = OUTSIDE.frontDoor.tapRect;
    return tile.x >= x0 && tile.x <= x1 && tile.y >= y0 && tile.y <= y1 ? OUTSIDE.frontDoor.approachTile : tile;
  }

  /** A press on a glow is a tap that walks there, even where the stick would otherwise start (the left one is under it). */
  protected isTapTarget(tile: Vec2): boolean {
    return OUTSIDE.exits.some((e) => Math.abs(tile.x - e.cue.x) <= e.cue.w / 2 && Math.abs(tile.y - e.cue.y) <= e.cue.h / 2);
  }

  /**
   * Coming out of the dojo you stand on the doorstep, which does nothing by itself (so you never bounce back
   * in). Pushing up, or tapping the doors, from the doorstep opens it: the player asked to go in.
   */
  protected onInput(input: MoveInput, pos: Vec2): void {
    if (wantsThrough(input, pos, OUTSIDE.frontDoor.enterRect)) this.arm('front-door');
  }

  /** The doorstep goes inside; either end of the bottom walk goes back to the town. */
  protected afterTick(p: Vec2): void {
    if (this.entered('front-door', OUTSIDE.frontDoor.enterRect, p)) {
      this.goInside();
      return;
    }
    for (const e of OUTSIDE.exits) {
      if (this.entered(e.id, e.rect, p)) {
        this.leave('ActionZoneTown', { from: 'outside' }, false);
        return;
      }
    }
  }
}

