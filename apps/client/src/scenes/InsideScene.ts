import Phaser from 'phaser';
import {
  TICKS_PER_SECOND,
  bowAtMat,
  characterSetup,
  createWorld,
  holdAtMat,
  loadEnemy,
  matBowHere,
  modsFrom,
  newMatGate,
  callableDrills,
  drillPartnerCues,
  kataPartnerCues,
  realUnlocked,
  drillButtons,
  drillFilmed,
  newCallRound,
  recordCallRound,
  type CallRound,
  drillCleanKey,
  defenseSets,
  newSetRun,
  recordSetRun,
  setCleanKey,
  setWrong,
  type DrillSetDef,
  type SetRun,
  drillCoins,
  kataCoins,
  practiceDrills,
  recordPracticeClean,
  type DrillBeat,
  type DrillDef,
  type DrillKind,
  type DrillMoveDef,
  practiceKatas,
  recordKataRun,
  type Facing as KataFacing,
  FACING_VEC,
  type KataDef,
  type KataMoveDef,
  type MatGate,
  type PlayerInput,
  type PracticeBeat,
  type Room,
  type Vec2,
  type WalkUpSpot,
} from '@dojo/sim';
import heavyBagJson from '../../../../content/dojo/action-zone/heavy-bag.json';
import { INSIDE, INSIDE_PACK } from '../game/actionZone';
import { CONTENT, DRILLS, DRILL_MOVES, KATAS, KATA_MOVES } from '../game/content';
import { testFlags } from '../game/beta';
import { localDay } from '../game/lessons';
import { PRAYERS } from '../game/prayers';
import { reducedMotion } from '../game/motion';
import { loadSave, writeSave } from '../game/save';
import { currentTraining } from '../game/student';
import { MAPPED_KATAS, drillPacks, kataPacks, loadLook, mappedKataPacks } from '../game/look';
import { addStatic, loadArt, staticArt, staticSprites } from '../art/art';
import { UI_ICON_PACK } from '../art/uiIcons';
import { ICONS_B4_PACK } from '../art/iconsB4';
import { MOVES_B5_PACK } from '../art/moveIcons';
import { SENSEI_BADGE_PACK } from '../ui/senseiCalls';
import { addDrillMoves, addKataMoves, addMappedKata } from '../art/player';
import { sfx } from '../audio/Sfx';
import { ActionButtons } from '../input/ActionButtons';
import { closeX, openBoardReader } from '../ui/boardReader';
import { KataMenu, KataPad } from '../ui/kataPractice';
import { DrillMenu, DrillPad, PracticeMenu, SetPad, type PracticeKind } from '../ui/drillPractice';
import { CallPad } from '../ui/senseiCalls';
import { PracticePartner } from '../ui/practicePartner';
import type { RowReal } from '../ui/kataPractice';
import type { PracticePad } from '../ui/practicePad';
import PRACTICE_WORDS from '../../../../content/dojo/practice-words.json';
import { PrayerMenu } from '../ui/prayerMenu';
import { playBow } from '../ui/bow';
import { addExitCue, addStandMarker } from '../ui/exitCue';
import { GUIDE, TOUR, senseiBubble, setTownTourStep, tourGlow, townTourStep } from '../ui/homeTour';
import { STAR_WALL_PACK, StarWall } from '../ui/starWall';
import { FONT, crisp, view } from '../ui/theme';
import { WalkUpButton } from '../ui/walkUpButton';
import { openShop } from '../ui/shop';
import { makeStaffSprite, staffIn, staffLine, type StaffLine, type StaffMember } from '../game/staff';
import { speechBubble, type Bubble } from '../ui/speechBubble';
import type { LayeredSprite } from '../art/LayeredSprite';
import { SHOP_WORDS } from '../game/shop';
import { TILE, WalkScene, type Facing } from './WalkScene';

/**
 * The Action Zone dojo, inside (A4-DOJO-i). One room, drawn from the artist's pieces:
 * floor, walls and props at the back; then everything that stands (props, the wings, the hero)
 * sorted by the row it stands on; then the seat backs and bag tops, which show only while the
 * hero is north of them; then the front wall, which is always on top. The door at the bottom leads
 * back outside (A4-DOJO-ii), where you stand at the double doors; a glowing mat with an arrow marks it.
 *
 * Nov 20 (Jay): walking up to something shows a big button, bottom right:
 * - Read at the Class Creed and the belt verse board: the board opens large, with an X to close.
 * - Bow at the mat's edge: bow facing the mat to step on; turn back to the mat and bow to step off.
 * - Throw at the yellow targets: the Star Wall game.
 * - Train at a punching bag: the fight buttons appear and the bags take hits forever (like the practice dummy).
 * - Practice Kata in the middle of the floor logo: pick a kata you have reached, then tap the direction and the
 *   technique for each move while the hero performs it (ui/kataPractice.ts).
 */
/**
 * Q-PREMIUM-2 QA: the exit glow's middle and height, in tiles. The exit rectangle (inside-room.json) starts 0.1 tile
 * inside the glow's top edge, so a tap anywhere on the glow walks the hero into the exit. A test pins the pair.
 */
export const EXIT_CUE_Y = 18.2;
export const EXIT_CUE_H = 0.8;

/** How close (tiles, from the hero's feet to the thing's footprint) the hero must be for its button. */
const NEAR = 1.3;
/** The kinds of spot that offer a button when the hero stands by them. */
const USED_KINDS = new Set(['read', 'target-wall', 'heavy-bag', 'shop']);
/** The Bible on the red box (Jay, Nov 25): its picture is drawn at 160 px per tile, and heights show at cos(35 deg). */
const BIBLE_TEX = 'prop-bible';
const BIBLE_PPT = 160;
const RISE = Math.cos((35 * Math.PI) / 180);
/** Bag practice ends by itself once the hero walks this far from every bag. */
const TRAIN_LEAVE = 3.5;
const HEAVY_BAG = loadEnemy(heavyBagJson);
/** Kata practice: how far one beat steps the hero (tiles), how far from the logo's middle it may wander, and its speed. */
const KATA_STEP = 0.3;
const KATA_ROAM = 1.6;
const KATA_SPEED = 0.09;
/** The hero's Open Leg Stance for kata (the fight stance stands in if the kata art isn't loaded). */
const KATA_READY_ANIM = 'kata_open_leg';
const KATA_READY_FALLBACK = 'stance_rooted';
/** Dec 17: the diagonals too (FL is up-left on screen). */
const KATA_VEC: Readonly<Record<KataFacing, Vec2>> = FACING_VEC;

/** Playtest Nov 22: beats that waited for the special turn play this far apart, so each one shows. */
const KATA_QUEUE_GAP_MS = 260;

/** Turns a direction clockwise on screen by `deg` degrees (negative = counter-clockwise). */
function kataRotate(v: Vec2, deg: number): Vec2 {
  const a = Math.atan2(v.y, v.x) + (deg * Math.PI) / 180;
  return { x: Math.round(Math.cos(a) * 1e6) / 1e6, y: Math.round(Math.sin(a) * 1e6) / 1e6 };
}

type Mode = 'walk' | 'bow' | 'read' | 'game' | 'train' | 'kata' | 'shop';

const distToRect = (p: Vec2, r: readonly [number, number, number, number]): number =>
  Math.hypot(Math.max(r[0] - p.x, 0, p.x - r[1]), Math.max(r[2] - p.y, 0, p.y - r[3]));
const centre = (s: WalkUpSpot): Vec2 => ({ x: (s.footprint[0] + s.footprint[1]) / 2, y: (s.footprint[2] + s.footprint[3]) / 2 });

export class InsideScene extends WalkScene {
  /** Seat backs and bag tops, each hidden unless the hero's feet are north of its sort row. */
  private tops: Array<{ images: Phaser.GameObjects.Image[]; sortRow: number }> = [];
  /** Every sprite's images by id (the bags swing when hit). */
  private sprites = new Map<string, Phaser.GameObjects.Image[]>();
  private gate: MatGate = newMatGate();
  private mode: Mode = 'walk';
  private walkUp!: WalkUpButton;
  private buttons: ActionButtons | null = null;
  private trainClose: Phaser.GameObjects.Container | null = null;
  private comboText: Phaser.GameObjects.Text | null = null;
  private combo = 0;
  private comboAt = 0;
  /** Enemy id -> bag sprite id, while training. */
  private bagOf = new Map<string, string>();
  private heroAction: string | null = null;
  private heldHintAt = -1e9;
  private refusedHint = false;
  /** The room the rules step: the plain room, or (while training) the one with the bags as targets. */
  private activeRoom: Room = INSIDE.room;
  /** Kata practice: the pad while playing, where the hero is stepping to, and whether it holds the Open Leg Stance. */
  private kataPad: PracticePad | null = null;
  /** Drill practice (Dec 3): the stance the hero holds between steps (null: kata's Open Leg Stance). */
  private readyAnim: string | null = null;
  /** Make it real (Dec 3): the training partners for the practice being played, or null in the air. */
  private partner: PracticePartner | null = null;
  private kataTarget: Vec2 | null = null;
  /** Dec 16 test: a mapped kata is playing; the spot its floor pattern is measured from. */
  private kataMappedFrom: Vec2 | null = null;
  private kataReady = false;
  /** A front kick's step forward still to hand over to the hero's position when the next move starts (tiles). */
  private kataPendingStep: Vec2 | null = null;
  /** The move a special turn lands in (its held end pose is redrawn as this move once the hero faces a new way). */
  private kataAfterTurn: { anim: string; lead?: 'L' | 'R' } | null = null;
  /** Beats tapped while the special turn was still playing; they play in order once it finishes, a moment apart. */
  private kataQueued: Array<() => void> = [];
  private kataQueuedAt = 0;
  /** The kata moves' art has been added to the hero (loaded when Practice Kata is first tapped). */
  private kataArtReady = false;
  /** Hannah behind the pro shop counter (Jay, Nov 23), her speech bubble, and whether she said hello this visit. */
  private shopkeeper: { who: StaffMember; sprite: LayeredSprite } | null = null;
  private shopBubble: Bubble | null = null;
  private greeted = false;
  /** The camera is looking up at the counter (so walking away hands the camera back to the hero). */
  private counterLook = false;
  private lineCount = 0;

  constructor() {
    super('ActionZoneInside');
  }

  preload(): void {
    super.preload();
    loadArt(this, [UI_ICON_PACK, STAR_WALL_PACK, ICONS_B4_PACK, MOVES_B5_PACK, SENSEI_BADGE_PACK]);
    for (const s of INSIDE.spots) if (s.image) this.load.image(`board-${s.image}`, `boards/${s.image}.webp`);
    if (INSIDE.prayerSpot) this.load.image(BIBLE_TEX, `props/${INSIDE.prayerSpot.image}.png`);
  }

  create(data?: unknown): void {
    this.activeRoom = INSIDE.room;
    this.mode = 'walk';
    this.gate = newMatGate();
    this.buttons = null;
    this.trainClose = null;
    this.heroAction = null;
    this.combo = 0;
    this.refusedHint = false;
    this.kataPad = null;
    this.kataTarget = null;
    this.kataReady = false;
    this.kataPendingStep = null;
    this.kataQueued = [];
    this.kataArtReady = false;
    this.shopkeeper = null;
    this.shopBubble = null;
    this.counterLook = false;
    this.greeted = (data as { from?: string } | undefined)?.from === 'shop';
    super.create(data);
    this.placeStaff();
    this.walkUp = new WalkUpButton(this);
    this.comboText = this.add
      .text(0, 0, '', { fontFamily: FONT, fontStyle: 'bold', fontSize: '26px', color: '#fff6e0', stroke: '#0d1233', strokeThickness: 6 })
      .setOrigin(0.5, 0)
      .setResolution(crisp())
      .setDepth(70)
      .setAlpha(0);
    const relayout = () => {
      this.walkUp.layout();
      this.buttons?.layout();
      this.comboText?.setPosition(view(this).width / 2, 12);
    };
    relayout();
    this.scale.on(Phaser.Scale.Events.RESIZE, relayout);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => this.scale.off(Phaser.Scale.Events.RESIZE, relayout));
    this.guideStop();
  }

  /**
   * Dec 15 (Jay): the guide's stop inside Action Zone: Miss Hannah and her Pro Shop, then the Heavy Bag,
   * each shown as Sensei names it. Then the way back out.
   */
  private guideStop(): void {
    const step = townTourStep();
    if (step === 'town-street' || step === 'town-home') return void senseiBubble(this, GUIDE.walkOut, undefined, TOUR.next, 'top');
    if (step !== 'town-az') return;
    this.paused = true;
    const hannah = staffIn('inside').find((s) => s.role === 'shop');
    const bag = this.bagSpots()[0];
    const stops: Array<{ line: string; spot?: Vec2 }> = [
      { line: GUIDE.hannah, spot: hannah ? { x: hannah.spot[0], y: hannah.spot[1] } : undefined },
      { line: GUIDE.bag, spot: bag ? centre(bag) : undefined },
      // Dec 17 (Jay): the practice spot on the logo, and the gold rings that mark every spot with something to do.
      { line: GUIDE.practice, spot: INSIDE.kataSpot ? { ...INSIDE.kataSpot.center } : undefined },
      { line: GUIDE.rings },
    ];
    let glow: Phaser.GameObjects.Container | null = null;
    const say = (i: number): void => {
      glow?.destroy();
      glow = null;
      const stop = stops[i];
      if (!stop) {
        setTownTourStep('town-street');
        this.paused = false;
        this.lookAt = null;
        senseiBubble(this, GUIDE.walkOut, undefined, TOUR.next, 'top');
        return;
      }
      if (stop.spot) {
        glow = tourGlow(this, stop.spot.x * TILE, (stop.spot.y + 0.4) * TILE, TILE * 0.7, { shortArrow: true });
        this.worldLayer.add(glow);
        // Look a little below the spot, so it sits above Sensei's words instead of behind them.
        this.lookAt = { x: stop.spot.x, y: stop.spot.y + 1.7 };
      }
      senseiBubble(this, stop.line, () => say(i + 1), TOUR.next, 'bottom');
    };
    this.time.delayedCall(500, () => say(0));
  }

  protected room(): Room {
    return this.activeRoom;
  }

  protected roomPacks(): string[] {
    return [INSIDE_PACK, ...staffIn('inside').map((s) => s.pack)];
  }

  protected spawn(data?: unknown): { pos: Vec2; facing: Facing } {
    // Back from the shop with a new look on: stand at the counter again.
    if ((data as { from?: string } | undefined)?.from === 'shop') {
      const counter = INSIDE.spots.find((s) => s.kind === 'shop');
      if (counter) return { pos: { x: counter.approachTile.x + 0.5, y: counter.approachTile.y + 0.5 }, facing: 'north' };
    }
    return { pos: INSIDE.spawn, facing: 'north' };
  }

  protected drawRoom(): void {
    this.tops = [];
    this.sprites.clear();
    const floor = addStatic(this, INSIDE_PACK, 'inside-main-floor', 0, 0);
    const [floorImg, wallsImg, propsImg, frontWall] = floor;
    const frame = staticArt(this, INSIDE_PACK, 'inside-main-floor');
    if (frame) {
      const [ax, ay] = frame.anchor;
      this.bounds = [-ax / TILE, (frame.frameWidth - ax) / TILE, -ay / TILE, (frame.frameHeight - ay) / TILE];
    }

    const topRow = new Map(INSIDE.foregroundSprites.map((f) => [f.id, f.sortRow]));
    const tops: Phaser.GameObjects.Image[][] = [];
    for (const [id, s] of Object.entries(staticSprites(this, INSIDE_PACK))) {
      if (!s.anchorTile || s.sortRow === undefined) continue;
      const images = addStatic(this, INSIDE_PACK, id, s.anchorTile[0] * TILE, s.anchorTile[1] * TILE);
      this.sprites.set(id, images);
      const row = topRow.get(id);
      if (row !== undefined) {
        this.tops.push({ images, sortRow: row });
        tops.push(images);
      } else {
        for (const img of images) img.setDepth(s.sortRow * TILE);
        this.standLayer.add(images);
      }
    }
    this.drawBible();
    // The way out: a glow on the floor in front of the door with an arrow pointing at it, drawn
    // under the hero and the props.
    const [x0, x1] = INSIDE.exit;
    const cue = addExitCue(this, ((x0 + x1) / 2) * TILE, EXIT_CUE_Y * TILE, (x1 - x0) * TILE, EXIT_CUE_H * TILE, 'down', 22);
    // Bottom to top: floor, walls, props; the exit cue; what stands and the hero; seat backs and
    // bag tops; the front wall.
    const topLayer = this.add.container(0, 0, tops.flat());
    this.worldLayer.add([floorImg, wallsImg, propsImg, cue, ...this.standMarkers(), this.standLayer, topLayer, frontWall].filter(Boolean));
  }

  /**
   * Dec 17 (Jay): a gold "stand here" ring at every spot that offers a button (Pro Shop, star wall, the two
   * boards, each Heavy Bag, the practice spot on the logo, the Bible), so little kids find every feature.
   */
  private standMarkers(): Phaser.GameObjects.Image[] {
    const at: Vec2[] = INSIDE.spots.filter((s) => USED_KINDS.has(s.kind)).map((s) => ({ x: s.approachTile.x + 0.5, y: s.approachTile.y + 0.5 }));
    if (INSIDE.kataSpot) at.push({ ...INSIDE.kataSpot.center });
    if (INSIDE.prayerSpot) at.push({ ...INSIDE.prayerSpot.approach });
    return at.map((p) => addStandMarker(this, p.x * TILE, p.y * TILE, TILE * 0.46));
  }

  /** The Bible lies in the middle of the red box's top, with a soft gold glow so it reads as something to walk up to. */
  private drawBible(): void {
    const b = INSIDE.prayerSpot;
    if (!b || !this.textures.exists(BIBLE_TEX)) return;
    const x = b.center.x * TILE;
    const y = (b.center.y - b.height * RISE) * TILE;
    const depth = b.footprint[3] * TILE + 1;
    const glow = this.add.ellipse(x, y, TILE * 1.25, TILE * 1.25, 0xffe08a, 0.3).setDepth(depth);
    const book = this.add.image(x, y, BIBLE_TEX).setScale(TILE / BIBLE_PPT).setDepth(depth + 1);
    this.standLayer.add([glow, book]);
    if (!reducedMotion()) this.tweens.add({ targets: glow, alpha: 0.08, scale: 1.2, duration: 1400, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
  }

  /** A tap on the Bible walks the hero to the mat in front of it. */
  private onBible(tile: Vec2): boolean {
    const b = INSIDE.prayerSpot;
    if (!b) return false;
    return Math.abs(tile.x - b.center.x) <= 0.6 && Math.abs(tile.y - (b.center.y - b.height * RISE)) <= 0.75;
  }

  protected isTapTarget(tile: Vec2): boolean {
    return this.mode === 'walk' && this.onBible(tile);
  }

  protected tapTile(tile: Vec2): Vec2 {
    return this.mode === 'walk' && this.onBible(tile) ? { ...INSIDE.prayerSpot!.approach } : tile;
  }

  protected onDraw(heroRow: number): void {
    // A seat back or bag top covers the hero only while the hero stands north of it.
    for (const t of this.tops) {
      const show = heroRow < t.sortRow;
      for (const img of t.images) if (img.visible !== show) img.setVisible(show);
    }
    if (this.mode === 'kata') this.kataPad?.update();
    if (this.mode === 'train') {
      this.buttons?.update(this.world.players.p1);
      if (this.combo > 0 && this.time.now - this.comboAt > 1800) {
        this.combo = 0;
        this.tweens.add({ targets: this.comboText, alpha: 0, duration: 300 });
      }
    }
  }

  protected overUi(x: number, y: number): boolean {
    if (this.mode === 'shop') return true;
    if (this.walkUp?.contains(x, y)) return true;
    if (this.mode !== 'train') return false;
    if (this.buttons?.contains(x, y)) return true;
    const c = this.trainClose;
    return !!c && Math.hypot(x - c.x, y - c.y) < 40;
  }

  protected heroBusy(): boolean {
    if (this.mode === 'kata') {
      // The hero holds each kata move's finished pose until the next tap (the moves end on it); before the first
      // move it stands in the Open Leg Stance. Walking animations never play.
      if (this.kataQueued.length && !this.kataTurning() && this.time.now - this.kataQueuedAt >= KATA_QUEUE_GAP_MS) {
        this.kataQueuedAt = this.time.now;
        this.kataQueued.shift()!();
      }
      // Dec 13: the steps cut from Jay's video (smooth_...) hold their last picture too: the next step starts from it.
      const holds = this.heroAction?.startsWith('kata_') || this.heroAction?.startsWith('drill_') || this.heroAction?.startsWith('smooth_') || this.heroAction?.startsWith('mapped_');
      if (this.heroAction && (this.hero.current !== this.heroAction || (this.hero.finished && !holds))) this.heroAction = null;
      if (!this.heroAction && this.kataReady && this.readyAnim) this.hero.play(this.hero.has(this.readyAnim) ? this.readyAnim : 'idle');
      else if (!this.heroAction && this.kataReady) this.hero.play(this.hero.has(KATA_READY_ANIM) ? KATA_READY_ANIM : this.hero.has(KATA_READY_FALLBACK) ? KATA_READY_FALLBACK : 'idle');
      return true;
    }
    if (!this.heroAction) return false;
    if (this.hero.current === this.heroAction && !this.hero.finished) return true;
    this.heroAction = null;
    return false;
  }

  /** A whole-body turn (the special turn) is playing and hasn't finished. */
  private kataTurning(): boolean {
    const a = this.heroAction;
    return !!a && this.hero.current === a && !this.hero.finished && !!this.hero.art.animations[a]?.turn;
  }

  private heroDo(name: string, from?: number): void {
    if (!this.hero.has(name)) return;
    this.heroAction = name;
    this.hero.play(name, { restart: true, from });
  }

  protected onInput(input: PlayerInput): void {
    if (this.mode === 'train') {
      const action = this.buttons?.takeAction();
      if (action) input.action = action;
    }
  }

  protected afterTick(p: Vec2): void {
    const me = this.world.players.p1;
    // The mat's edge: no stepping on or off without the bow.
    if (INSIDE.matBow && holdAtMat(INSIDE.matBow, this.gate, me.pos)) {
      me.path = null;
      if (this.mode === 'walk' && this.time.now - this.heldHintAt > 3500) {
        this.heldHintAt = this.time.now;
        this.say(this.gate.onMat ? 'Turn and bow to the mat first' : 'Bow before you step on the mat');
      }
    }
    if (this.mode === 'train') this.trainTick();
    if (this.mode === 'kata') this.kataTick();

    const [x0, x1, y0, y1] = INSIDE.exit;
    if (this.mode !== 'train' && p.x >= x0 && p.x <= x1 && p.y >= y0 && p.y <= y1) {
      this.walkUp.hide();
      this.leave('ActionZoneOutside', { from: 'inside' });
      return;
    }
    this.offerButton(me.pos);
  }

  /** Shows the button for what the hero stands at (the mat's edge first), or hides it. */
  private offerButton(pos: Vec2): void {
    // At the pro shop the camera looks up a little, so Hannah and her words are on screen (lookAt is only ours here).
    const counter = INSIDE.spots.find((s) => s.kind === 'shop');
    const atCounter = !!counter && this.shopkeeper !== null && distToRect(pos, counter.footprint) < NEAR + 0.6;
    if (this.mode === 'walk' || this.mode === 'shop') {
      if (atCounter) this.lookAt = { x: pos.x, y: pos.y - 2.0 };
      else if (this.counterLook) this.lookAt = null;
      this.counterLook = atCounter;
    }
    if (this.mode !== 'walk' || this.leaving) {
      this.walkUp.hide();
      return;
    }
    const bow = INSIDE.matBow ? matBowHere(INSIDE.matBow, this.gate, pos) : null;
    if (bow) {
      this.walkUp.show('Bow', () => this.bow(bow));
      return;
    }
    const k = INSIDE.kataSpot;
    if (k && Math.hypot(pos.x - k.center.x, pos.y - k.center.y) <= k.radius) {
      // Dec 3: one Practice menu once there is more than kata to practise (until then, kata exactly as before).
      if (this.practiceKinds().length > 1) this.walkUp.show(PRACTICE_WORDS.walkUp, () => this.practiceMenu());
      else this.walkUp.show('Practice\nKata', () => this.kataMenu());
      return;
    }
    const bible = INSIDE.prayerSpot;
    if (bible && distToRect(pos, bible.footprint) < NEAR) {
      this.walkUp.show(PRAYERS.button, () => this.pray());
      return;
    }
    let best: WalkUpSpot | null = null;
    let bestD = NEAR;
    for (const s of INSIDE.spots) {
      if (!USED_KINDS.has(s.kind)) continue;
      const d = distToRect(pos, s.footprint);
      if (d < bestD) {
        best = s;
        bestD = d;
      }
    }
    if (!best) {
      this.walkUp.hide();
      // Walked away from the counter: Hannah says hello again next time.
      if (counter && distToRect(pos, counter.footprint) > 3) this.greeted = false;
      return;
    }
    const spot = best;
    if (spot.kind === 'shop') this.greet();
    if (spot.kind === 'read') this.walkUp.show('Read', () => this.read(spot));
    else if (spot.kind === 'shop') this.walkUp.show(SHOP_WORDS.button, () => this.openCounterShop());
    else if (spot.kind === 'target-wall') this.walkUp.show('Throw', () => this.starWall());
    else this.walkUp.show('Train', () => this.train());
  }

  /** A short line over the hero's head. */
  private say(line: string): void {
    const p = this.world.players.p1.pos;
    const t = this.add
      .text(p.x * TILE, (p.y - 1.6) * TILE, line, { fontFamily: FONT, fontStyle: 'bold', fontSize: '11px', color: '#fff6e0', stroke: '#0d1233', strokeThickness: 4, align: 'center' })
      .setOrigin(0.5, 1)
      .setResolution(crisp() * 2)
      .setDepth(1e6);
    this.worldLayer.add(t);
    this.tweens.add({ targets: t, y: t.y - 10, alpha: { from: 1, to: 0 }, delay: 1300, duration: 500, onComplete: () => t.destroy() });
  }

  // ---------- the pro shop (Jay, Nov 23: the shop lives at the Action Zone's pro shop counter) ----------

  private openCounterShop(): void {
    if (this.mode !== 'walk' || this.leaving) return;
    this.mode = 'shop';
    this.paused = true;
    this.world.players.p1.path = null;
    this.controls.reset();
    this.walkUp.hide();
    const { width, height } = view(this);
    const before = JSON.stringify(loadSave().shop.wearing);
    let said: StaffLine = 'bye';
    this.shopBubble?.dismiss();
    const shop = openShop(this, width, height, loadSave(), currentTraining(), () => {
      shop.layer.destroy();
      this.staffSays(said, said === 'bye' ? 'bow' : 'npc_wave');
      // A new look needs its art loaded: come back to the counter with it on.
      if (JSON.stringify(loadSave().shop.wearing) !== before) {
        this.scene.restart({ from: 'shop' });
        return;
      }
      this.paused = false;
      this.mode = 'walk';
    }, (e) => (said = e));
  }

  /** Puts the staff who work in this room at their spots (Hannah behind the pro shop counter). */
  private placeStaff(): void {
    const who = staffIn('inside').find((s) => s.role === 'shop');
    if (!who) return;
    const sprite = makeStaffSprite(this, who);
    if (!sprite) return;
    sprite.container.setPosition(who.spot[0] * TILE, who.spot[1] * TILE).setDepth(who.spot[1] * TILE);
    this.standLayer.add(sprite.container);
    this.shopkeeper = { who, sprite };
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => sprite.destroy());
  }

  /** Hannah waves and says hello, once per visit to the counter. */
  private greet(): void {
    if (this.greeted) return;
    this.greeted = true;
    this.staffSays('hello', 'npc_wave');
  }

  /** The shopkeeper says a line of a kind over her head, playing a short animation, then goes back to her idle. */
  private staffSays(kind: StaffLine, anim: 'npc_wave' | 'bow'): void {
    const k = this.shopkeeper;
    if (!k) return;
    this.shopBubble?.dismiss();
    const line = staffLine(k.who, kind, this.lineCount++ + Math.floor(this.time.now / 997));
    const top = (k.who.spot[1] - 1.72) * TILE;
    this.shopBubble = speechBubble(this, this.worldLayer, k.who.spot[0] * TILE, top, line, { name: k.who.name, holdMs: 2800 });
    if (k.sprite.has(anim)) {
      k.sprite.play(anim, { restart: true });
      const ms = anim === 'bow' ? 1900 : 1600;
      this.time.delayedCall(ms, () => k.sprite.play('npc_idle'));
    }
  }

  // ---------- the bow at the mat ----------

  private bow(which: 'enter' | 'leave'): void {
    const me = this.world.players.p1;
    this.mode = 'bow';
    this.paused = true;
    me.path = null;
    this.controls.reset();
    // Leaving, the hero turns around to face the mat before bowing.
    me.facing = { x: 0, y: -1 };
    this.heroAction = this.hero.has('bow') ? 'bow' : null;
    playBow(
      this,
      this.player,
      () => {
        bowAtMat(this.gate, which);
        this.heroAction = null;
        this.paused = false;
        this.mode = 'walk';
      },
      this.hero,
    );
  }

  // ---------- the wall boards ----------

  private read(spot: WalkUpSpot): void {
    this.mode = 'read';
    this.paused = true;
    this.world.players.p1.path = null;
    this.controls.reset();
    openBoardReader(this, `board-${spot.image}`, () => {
      this.paused = false;
      this.mode = 'walk';
    });
  }

  // ---------- the Bible on the red box: the prayer menu (Jay, Nov 25) ----------

  private pray(): void {
    const me = this.world.players.p1;
    this.mode = 'read';
    this.paused = true;
    me.path = null;
    me.facing = { x: 0, y: 1 };
    this.controls.reset();
    new PrayerMenu(this, PRAYERS, () => {
      this.paused = false;
      this.mode = 'walk';
    });
  }

  // ---------- the star wall ----------

  private starWall(): void {
    this.mode = 'game';
    this.paused = true;
    this.world.players.p1.path = null;
    this.controls.reset();
    new StarWall(this, () => {
      this.paused = false;
      this.mode = 'walk';
    });
  }

  // ---------- kata practice ----------

  private kataMenu(): void {
    const training = currentTraining();
    const katas = practiceKatas(KATAS, training.belts.map((b) => b.id), training.belt.id, KATA_MOVES);
    if (katas.length === 0) {
      this.say('Your kata will be here soon');
      return;
    }
    this.mode = 'game';
    this.paused = true;
    this.world.players.p1.path = null;
    this.controls.reset();
    this.withKataArt(() => this.openKataMenu(katas, training));
  }

  /** The kata moves' art is only fetched the first time (it isn't needed anywhere else; drills stand in with it). */
  private withKataArt(then: () => void): void {
    if (!this.kataArtReady) {
      const look = loadLook();
      if (addKataMoves(this, this.hero, look)) this.kataArtReady = true;
      else {
        this.say(PRACTICE_WORDS.gettingReady);
        loadArt(this, kataPacks(look));
        this.load.once(Phaser.Loader.Events.COMPLETE, () => {
          this.kataArtReady = addKataMoves(this, this.hero, look);
          if (this.mode === 'game') then();
        });
        this.load.start();
        return;
      }
    }
    then();
  }

  // ---------- self-defense and kick-combo practice (Dec 3) ----------

  /** The testing flag ?drills=all shows drills still on stand-in motions. */
  private drillsTesting(): boolean {
    return testFlags().get('drills') === 'all';
  }

  /** The belts whose filmed techniques this student can play: one art pack each (see drillPacks). */
  private filmedBelts(): string[] {
    return [...new Set(this.drillsFor('defense').filter(drillFilmed).map((d) => d.belt))];
  }

  private drillsFor(kind: DrillKind, training = currentTraining()): DrillDef[] {
    return practiceDrills(DRILLS, kind, training.belts.map((b) => b.id), training.belt.id, DRILL_MOVES, this.drillsTesting());
  }

  /** The kinds of practice this student has something in. */
  private practiceKinds(): PracticeKind[] {
    const training = currentTraining();
    const kinds: PracticeKind[] = [];
    if (practiceKatas(KATAS, training.belts.map((b) => b.id), training.belt.id, KATA_MOVES).length) kinds.push('kata');
    if (this.drillsFor('defense', training).length) kinds.push('defense');
    if (this.drillsFor('kick', training).length) kinds.push('kick');
    if (this.callPool(training).length >= 2) kinds.push('calls');
    return kinds;
  }

  private practiceMenu(): void {
    const kinds = this.practiceKinds();
    if (kinds.length <= 1 && kinds[0] !== 'defense' && kinds[0] !== 'kick') {
      this.kataMenu();
      return;
    }
    this.mode = 'game';
    this.paused = true;
    this.world.players.p1.path = null;
    this.controls.reset();
    const back = (): void => {
      this.paused = false;
      this.mode = 'walk';
    };
    this.withKataArt(() =>
      new PracticeMenu(
        this,
        kinds,
        (k) => {
          const training = currentTraining();
          if (k === 'kata') this.openKataMenu(practiceKatas(KATAS, training.belts.map((b) => b.id), training.belt.id, KATA_MOVES), training);
          else if (k === 'defense' || k === 'kick') this.openDrillMenu(k);
          else this.startCalls();
        },
        back,
      ),
    );
  }

  private openDrillMenu(kind: DrillKind): void {
    const training = currentTraining();
    const profile = loadSave();
    // The drill animation pack, when the art exists (else the kata motions stand in). Fetched the first time.
    const look = loadLook();
    if (!addDrillMoves(this, this.hero, look, this.filmedBelts())) {
      this.say(PRACTICE_WORDS.gettingReady);
      loadArt(this, drillPacks(look, this.filmedBelts()));
      this.load.once(Phaser.Loader.Events.COMPLETE, () => {
        addDrillMoves(this, this.hero, look, this.filmedBelts());
        if (this.mode === 'game') this.openDrillMenu(kind);
      });
      this.load.start();
      return;
    }
    new DrillMenu(
      this,
      this.drillsFor(kind, training),
      new Map(training.belts.map((b) => [b.id, b])),
      (d) => profile.practiceClean[drillCleanKey(d)] ?? 0,
      (d, watch) => this.startDrill(d, watch),
      () => {
        this.paused = false;
        this.mode = 'walk';
      },
      // Make it real is for self-defense (and kata), not kick combos.
      // Make it real is for self-defense (and kata), not kick combos. Dec 14: not for a technique played from Jay's
      // video either, until the partner's side is filmed too (the partner art stands side on, the filmed hero does not).
      kind === 'defense' ? (d) => (drillFilmed(d) ? undefined : this.realRow(drillCleanKey(d))) : undefined,
      // Dec 20 (Jay): each belt's full set, played in a row.
      kind === 'defense'
        ? {
            list: defenseSets(this.drillsFor('defense', training), DRILLS, DRILL_MOVES, this.drillsTesting()),
            clean: (s) => profile.practiceClean[setCleanKey(s)] ?? 0,
            onPick: (s, watch) => this.startSet(s, watch),
          }
        : undefined,
    );
  }

  // ---------- Make it real (Dec 3) ----------

  private static readonly REAL_KEY = 'dojo.practiceReal';

  /** The items whose Make it real switch is on (kept on this phone, like the Time Trial switch). */
  private realOnKeys(): Set<string> {
    try {
      const v = JSON.parse(localStorage.getItem(InsideScene.REAL_KEY) ?? '[]') as unknown;
      return new Set(Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []);
    } catch {
      return new Set();
    }
  }

  /** Make it real is shown for this item: switched on, and unlocked by a clean run. */
  private realOn(key: string): boolean {
    return this.realOnKeys().has(key) && realUnlocked(loadSave(), key);
  }

  /** A row's Make it real switch: locked (with a short line) until the item's first clean run. */
  private realRow(key: string): RowReal {
    const unlocked = realUnlocked(loadSave(), key);
    return {
      on: unlocked && this.realOnKeys().has(key),
      unlocked,
      toggle: () => {
        if (!unlocked) {
          this.toast(PRACTICE_WORDS.realLocked);
          return;
        }
        const keys = this.realOnKeys();
        if (keys.has(key)) keys.delete(key);
        else keys.add(key);
        try {
          localStorage.setItem(InsideScene.REAL_KEY, JSON.stringify([...keys]));
        } catch {
          // Private windows: the switch just isn't remembered.
        }
      },
    };
  }

  /** A short line in the middle of the screen, over any menu. */
  private toast(line: string): void {
    const { width, height } = view(this);
    const t = this.add
      .text(width / 2, height - 30, line, { fontFamily: FONT, fontStyle: 'bold', fontSize: '15px', color: '#fff6e0', stroke: '#14121c', strokeThickness: 5, align: 'center' })
      .setOrigin(0.5)
      .setResolution(crisp())
      .setDepth(130);
    this.tweens.add({ targets: t, y: t.y - 10, alpha: { from: 1, to: 0 }, delay: 1500, duration: 400, onComplete: () => t.destroy() });
  }

  /** Training partners for a practice, drawn into the room. */
  private makePartner(cues: ReturnType<typeof kataPartnerCues>, drill: DrillDef | null): PracticePartner {
    const training = currentTraining();
    return new PracticePartner(
      {
        scene: this,
        layer: this.standLayer,
        tile: TILE,
        heroPos: () => this.world.players.p1.pos,
        drillFace: InsideScene.DRILL_FACE,
        look: loadLook(),
        // Partners wear the first belt's colour: plain students, whatever the hero's rank.
        belt: training.belts[0] ? { ...training.belts[0], tier: 1 } : training.belt,
      },
      cues,
      drill !== null,
      (i) => !!drill?.beats[i]?.mirror,
    );
  }

  /** The techniques Sensei may call. */
  private callPool(training = currentTraining()): DrillDef[] {
    return callableDrills(DRILLS, training.belts.map((b) => b.id), training.belt.id, DRILL_MOVES, this.drillsTesting());
  }

  /** Sensei Calls: the hero bows in like a drill, then Sensei calls five numbers. */
  private startCalls(): void {
    const pool = this.callPool();
    // The seed only picks which numbers are called; the rules stay deterministic for a given seed.
    const round = newCallRound(pool, Math.floor(Math.random() * 2 ** 31));
    if (!round) {
      this.stopKata();
      return;
    }
    const look = loadLook();
    if (!addDrillMoves(this, this.hero, look, this.filmedBelts())) {
      loadArt(this, drillPacks(look, this.filmedBelts()));
      this.load.once(Phaser.Loader.Events.COMPLETE, () => {
        addDrillMoves(this, this.hero, look, this.filmedBelts());
        this.startCalls();
      });
      this.load.start();
      return;
    }
    const pad: CallPad = new CallPad(this, round, pool, DRILL_MOVES, {
      beat: (beat, move, index) => this.drillBeat(beat, move, index),
      called: () => {
        this.heroAction = null;
      },
      done: (r) => this.finishCalls(r),
      quit: () => this.stopKata(),
    });
    // Filmed techniques start toward the camera, as Jay filmed them.
    this.beginDrillPad(pad, null, pool.every(drillFilmed) ? InsideScene.FILMED_FACE : InsideScene.DRILL_FACE);
  }

  private finishCalls(round: CallRound): void {
    const pad = this.kataPad as CallPad | null;
    if (!pad) return;
    const profile = loadSave();
    const res = recordCallRound(profile, round, localDay());
    writeSave(profile);
    this.bowOutKata(() => {
      sfx.kataDone();
      pad.showRoundResult({
        ...res,
        bestCount: profile.senseiCallsBest,
        again: () => {
          this.stopKata();
          this.startCalls();
        },
        done: () => this.stopKata(),
      });
    });
  }

  /** The way the hero faces for a drill (side on, so kicks and strikes read clearly). */
  private static readonly DRILL_FACE: KataFacing = 'R';
  /** Dec 13: a technique cut from Jay's video is drawn one way only, as filmed: he starts facing the camera. */
  private static readonly FILMED_FACE: KataFacing = 'B';

  /** A self-defense technique or kick combo on the drill pad (Watch first plays it). */
  private startDrill(drill: DrillDef, watch = false): void {
    const real = drill.kind === 'defense' && !drillFilmed(drill) && this.realOn(drillCleanKey(drill));
    const pad: DrillPad = new DrillPad(this, drill, drillButtons(drill, DRILL_MOVES), {
      beat: (beat, move, index) => this.drillBeat(beat, move, index),
      done: (wrong) => this.finishDrill(drill, wrong),
      quit: () => this.stopKata(),
      watched: () =>
        this.bowOutKata(() =>
          pad.showWatchEnd({
            tryIt: () => {
              this.stopKata();
              this.startDrill(drill);
            },
            done: () => this.stopKata(),
          }),
        ),
    }, watch);
    this.beginDrillPad(pad, real ? this.makePartner(drillPartnerCues(drill), drill) : null, drillFilmed(drill) ? InsideScene.FILMED_FACE : InsideScene.DRILL_FACE);
  }

  /** Like kata: the hero steps to the logo's middle and bows in; then turns side on in a fighting stance and the pad shows. */
  private beginDrillPad(pad: DrillPad, partner: PracticePartner | null = null, face: KataFacing = InsideScene.DRILL_FACE): void {
    const k = INSIDE.kataSpot!;
    const me = this.world.players.p1;
    this.mode = 'kata';
    this.paused = true;
    this.controls.reset();
    me.path = null;
    me.facing = { ...KATA_VEC.F };
    this.kataReady = false;
    this.kataPendingStep = null;
    this.kataAfterTurn = null;
    this.kataQueued = [];
    this.readyAnim = 'idle';
    this.hero.setMirrored(false);
    this.kataTarget = { ...k.center };
    this.kataPad = pad;
    this.partner = partner;
    this.lookAt = { x: k.center.x + (view(this).width / 2 - pad.freeCenterX) / (TILE * this.zoom), y: k.center.y };
    this.time.delayedCall(450, () => {
      if (this.kataPad !== pad) return;
      me.facing = { ...KATA_VEC.F };
      this.heroAction = this.hero.has('bow') ? 'bow' : null;
      playBow(
        this,
        this.player,
        () => {
          if (this.kataPad !== pad) return;
          this.heroAction = null;
          me.facing = { ...KATA_VEC[face] };
          this.hero.face(me.facing.x, me.facing.y);
          this.kataReady = true;
          // The partner steps in as the pad shows.
          this.partner?.begin();
          pad.start();
        },
        this.hero,
      );
    });
  }

  /** One step: the hero does it (its real animation once imported, else the stand-in), then glides back to the middle. */
  private drillBeat(beat: DrillBeat, move: DrillMoveDef, index: number): void {
    const me = this.world.players.p1;
    this.kataSettleStep();
    // Dec 13: a step cut from Jay's own video plays as he filmed it, starting toward the camera.
    const filmed = !!beat.art && this.hero.has(beat.art);
    const v = KATA_VEC[filmed ? InsideScene.FILMED_FACE : InsideScene.DRILL_FACE];
    me.facing = { ...v };
    this.hero.face(v.x, v.y);
    const name = filmed ? beat.art! : this.hero.has(move.art) ? move.art : move.anim;
    const travel = this.hero.art.animations[name]?.travel;
    this.hero.setMirrored(!filmed && !!beat.mirror); // filmed art is already the side Jay did it on
    this.heroDo(name);
    this.kataTarget = { ...INSIDE.kataSpot!.center };
    if (travel) {
      // A stepping kick: its picture starts behind the feet point (as in kata); the hero glides back afterwards.
      this.kataStepBy({ x: -v.x * travel.startOffset, y: -v.y * travel.startOffset });
      this.kataPendingStep = { x: v.x * travel.endOffset, y: v.y * travel.endOffset };
    }
    this.sparks({ x: me.pos.x + v.x * 0.6, y: me.pos.y + v.y * 0.6 }, 5, 0xffffff);
    if (index % 2 === 1 && !reducedMotion()) this.cameras.main.shake(60, 0.0015);
    this.partner?.beat(index);
  }

  /** Coins, the clean-run count, then the bow out and the result card. */
  private finishDrill(drill: DrillDef, wrong: number): void {
    const pad = this.kataPad as DrillPad | null;
    if (!pad) return;
    const profile = loadSave();
    const hinted = pad.hinted;
    const pay = drillCoins(profile, drill, wrong, hinted, localDay());
    if (wrong === 0 && !hinted) recordPracticeClean(profile, drillCleanKey(drill));
    writeSave(profile);
    this.bowOutKata(() => {
      sfx.kataDone();
      pad.showResult({
        wrong,
        hinted,
        coins: pay.coins,
        firstClean: pay.firstClean,
        cleanRuns: profile.practiceClean[drillCleanKey(drill)] ?? 0,
        again: () => {
          this.stopKata();
          this.startDrill(drill);
        },
        done: () => this.stopKata(),
      });
    });
  }

  // ---------- a belt's full self-defense set (Jay, Dec 20) ----------

  /** Every technique of one belt in a row on the drill pad (Watch first plays them all). */
  private startSet(set: DrillSetDef, watch = false): void {
    const run = newSetRun(set);
    const pad: SetPad = new SetPad(
      this,
      run,
      DRILL_MOVES,
      {
        beat: (beat, move, index) => this.drillBeat(beat, move, index),
        next: () => {
          this.heroAction = null;
        },
        done: () => this.finishSet(set, run),
        quit: () => this.stopKata(),
        watched: () =>
          this.bowOutKata(() =>
            pad.showWatchEnd({
              tryIt: () => {
                this.stopKata();
                this.startSet(set);
              },
              done: () => this.stopKata(),
            }),
          ),
      },
      watch,
    );
    this.beginDrillPad(pad, null, set.drills.every(drillFilmed) ? InsideScene.FILMED_FACE : InsideScene.DRILL_FACE);
  }

  /** Coins and clean-run counts for each technique (as if done alone), then the bow out and the set's card. */
  private finishSet(set: DrillSetDef, run: SetRun): void {
    const pad = this.kataPad as SetPad | null;
    if (!pad) return;
    const profile = loadSave();
    const res = recordSetRun(profile, set, run, localDay());
    writeSave(profile);
    this.bowOutKata(() => {
      sfx.kataDone();
      pad.showSetResult({
        coins: res.coins,
        allClean: res.allClean,
        wrong: setWrong(run),
        again: () => {
          this.stopKata();
          this.startSet(set);
        },
        done: () => this.stopKata(),
      });
    });
  }

  private openKataMenu(katas: KataDef[], training: ReturnType<typeof currentTraining>): void {
    new KataMenu(
      this,
      katas,
      new Map(katas.map((k) => [k.id, training.belts.find((b) => `${b.id}-kata` === k.requirement)])),
      loadSave().kataBests,
      (kata, timeTrial, watch) => this.withMappedKata(kata, () => this.startKata(kata, timeTrial, watch)),
      () => {
        this.paused = false;
        this.mode = 'walk';
      },
      (k) => this.realRow(`kata:${k.id}`),
    );
  }

  /** Dec 16: a kata mapped from Jay's video fetches its own clips the first time it is played. */
  private withMappedKata(kata: KataDef, then: () => void): void {
    const look = loadLook();
    const packs = mappedKataPacks(look, kata.id);
    if (packs.length === 0 || testFlags().get('kata') === 'posed' || addMappedKata(this, this.hero, look, kata.id)) return then();
    this.say(PRACTICE_WORDS.gettingReady);
    loadArt(this, packs);
    this.load.once(Phaser.Loader.Events.COMPLETE, () => {
      addMappedKata(this, this.hero, look, kata.id);
      then();
    });
    this.load.start();
  }

  /** The hero steps to the logo's middle, faces the front, bows in and takes the Open Leg Stance; then the pad shows. */
  private startKata(kata: KataDef, timeTrial: boolean, watch = false): void {
    const k = INSIDE.kataSpot!;
    const me = this.world.players.p1;
    this.mode = 'kata';
    this.paused = true;
    this.controls.reset();
    me.path = null;
    me.facing = { ...KATA_VEC.F };
    this.kataReady = false;
    this.kataPendingStep = null;
    this.kataAfterTurn = null;
    this.kataQueued = [];
    this.hero.setMirrored(false);
    this.kataTarget = { ...k.center };
    this.kataMappedFrom = null;
    // Dec 16 test: Basic Form 1 mapped from Jay's video, one clip per move (the turn and the step are in the clip).
    const mapped = testFlags().get('kata') !== 'posed' && this.hero.has(`${MAPPED_KATAS[kata.id]}_s1`) ? MAPPED_KATAS[kata.id] : null;
    // Playtest Nov 22: a move tapped while the special turn is still playing waits for the turn to finish (it cut off
    // the Low Block at the end of the turn).
    const beatFn = (beat: PracticeBeat, move: KataMoveDef, index: number, fromQueue = false): void => {
      if (!fromQueue && (this.kataTurning() || this.kataQueued.length)) {
        this.kataQueued.push(() => beatFn(beat, move, index, true));
        return;
      }
      if (mapped && this.hero.has(`${mapped}_s${index + 1}`)) {
        // The clip carries the turn, the step and the move; the hero's spot follows the clip's own floor track.
        me.facing = { ...KATA_VEC.F };
        this.hero.face(me.facing.x, me.facing.y);
        this.hero.setMirrored(false);
        this.kataMappedFrom ??= { ...k.center };
        this.kataTarget = null;
        this.heroDo(`${mapped}_s${index + 1}`);
        this.kataTick();
        const v = KATA_VEC[beat.dir];
        this.sparks({ x: me.pos.x + v.x * 0.6, y: me.pos.y + v.y * 0.6 }, beat.kiai ? 14 : 5, beat.kiai ? 0xffd166 : 0xffffff);
        if (beat.kiai) this.kiai();
        else if (index % 2 === 1 && !reducedMotion()) this.cameras.main.shake(60, 0.0015);
        return;
      }
      me.facing = { ...KATA_VEC[beat.dir] };
      // Playtest Nov 22: face the new way at once, so the move's first frame isn't drawn facing the old way.
      this.hero.face(me.facing.x, me.facing.y);
      this.kataSettleStep();
      // A beat's own animation (e.g. the special turn) falls back to the move's usual one if its art isn't loaded.
      const name = beat.anim && this.hero.has(beat.anim) ? beat.anim : move.anim;
      const turn = this.hero.has(name) ? this.hero.art.animations[name]?.turn : undefined;
      if (turn) {
        // A move that turns the whole hero (the Basic Forms' special turn): it plays from the direction the hero
        // faced before the turn (its row ends facing the beat's direction) and is never mirrored.
        const start = kataRotate(KATA_VEC[beat.dir], -turn.degrees);
        const right = kataRotate(start, 90);
        const at = (o: { right: number; forward: number }): Vec2 => ({ x: right.x * o.right + start.x * o.forward, y: right.y * o.right + start.y * o.forward });
        me.facing = { ...start };
        this.hero.face(start.x, start.y);
        this.hero.setMirrored(false);
        this.heroDo(name);
        this.kataAfterTurn = { anim: move.anim, lead: beat.lead };
        const s = at(turn.startOffset);
        this.kataStepBy({ x: -s.x, y: -s.y });
        this.kataPendingStep = at(turn.endOffset);
        this.sparks({ x: me.pos.x + KATA_VEC[beat.dir].x * 0.6, y: me.pos.y + KATA_VEC[beat.dir].y * 0.6 }, 5, 0xffffff);
        return;
      }
      const travel = this.hero.art.animations[name]?.travel;
      // The art is drawn left foot forward: a right-foot-forward beat shows its mirror image. (A kick picks its
      // left- or right-leg art instead.)
      this.hero.setMirrored(beat.lead === 'R' && !travel);
      this.heroDo(name);
      const v = KATA_VEC[beat.dir];
      if (travel) {
        // A front kick steps forward a whole stance: its picture starts behind the feet point, so the hero's spot
        // moves up to meet it now, and the rest of the step is handed over when the next move starts.
        this.kataStepBy({ x: -v.x * travel.startOffset, y: -v.y * travel.startOffset });
        this.kataPendingStep = { x: v.x * travel.endOffset, y: v.y * travel.endOffset };
      } else {
        // Each move steps the hero a little the way it faces, staying on the logo.
        const from = this.kataTarget ?? me.pos;
        const nx = from.x + v.x * KATA_STEP;
        const ny = from.y + v.y * KATA_STEP;
        if (Math.hypot(nx - k.center.x, ny - k.center.y) <= KATA_ROAM) this.kataTarget = { x: nx, y: ny };
      }
      const at = { x: me.pos.x + v.x * 0.6, y: me.pos.y + v.y * 0.6 };
      this.sparks(at, beat.kiai ? 14 : 5, beat.kiai ? 0xffd166 : 0xffffff);
      if (beat.kiai) this.kiai();
      else if (index % 2 === 1 && !reducedMotion()) this.cameras.main.shake(60, 0.0015);
      };
    const pad = new KataPad(this, kata, KATA_MOVES, timeTrial, {
      face: (d, beat) => {
        if (mapped) return; // the turn is part of the mapped clip
        // Playtest Nov 22: a special turn plays from the way the hero already faces, so its arrow doesn't turn the
        // hero first (the kiai pose flicked right, then the turn started facing away); and an arrow tapped while a
        // turn is still playing waits (it switched the picture to the end direction mid-spin).
        if (this.kataTurning() || this.kataQueued.length || (beat.anim && this.hero.has(beat.anim) && this.hero.art.animations[beat.anim]?.turn)) return;
        // Jay, Nov 25: after a special turn the hero holds its last picture, which is drawn from the direction faced
        // before the turn; facing a new way turned that picture too (it faced down at moves 10 and 18). Hold the
        // landed move's own end pose instead, so the arrow turns the hero from the way he really faces.
        const after = this.kataAfterTurn;
        this.kataAfterTurn = null;
        if (after && this.heroAction && this.hero.art.animations[this.heroAction]?.turn && this.hero.has(after.anim)) {
          this.hero.setMirrored(after.lead === 'R');
          this.heroDo(after.anim, Math.max(0, (this.hero.art.animations[after.anim]?.frames ?? 1) - 1));
        }
        me.facing = { ...KATA_VEC[d] };
        this.hero.face(me.facing.x, me.facing.y);
        // Jay, Nov 25: some turns pass through a pose first (Basic Form 1 moves 5 and 13: a Cat Stance facing the new
        // way, then the Low Block steps out into the front stance).
        if (beat.pivot && this.hero.has(beat.pivot)) {
          this.kataSettleStep();
          this.hero.face(me.facing.x, me.facing.y);
          this.hero.setMirrored(beat.lead === 'R');
          this.heroDo(beat.pivot);
        }
      },
      beat: (beat, move, index) => {
        beatFn(beat, move, index);
        this.partner?.beat(index, beat.dir);
      },
      done: (wrong, ms) => this.finishKata(kata, timeTrial, wrong, ms),
      quit: () => this.stopKata(),
      clipMs: () => {
        const a = mapped && this.heroAction ? this.hero.art.animations[this.heroAction] : undefined;
        return a?.rootTrack ? (a.frames / a.fps) * 1000 : undefined;
      },
      // Jay, Nov 24: Watch first ends with the bow out and "Your turn!" (Try it plays the same kata).
      watched: () => this.bowOutKata(() =>
        pad.showWatchEnd({
          tryIt: () => {
            this.stopKata();
            this.startKata(kata, timeTrial);
          },
          done: () => this.stopKata(),
        }),
      ),
    }, watch);
    this.kataPad = pad;
    // Dec 3: Make it real brings training partners, worked out from the kata's beats.
    this.partner = !mapped && this.realOn(`kata:${kata.id}`) ? this.makePartner(kataPartnerCues(kata, KATA_MOVES), null) : null;
    // The camera puts the logo's middle in the open space between the arrow pad and the technique buttons.
    this.lookAt = { x: k.center.x + (view(this).width / 2 - pad.freeCenterX) / (TILE * this.zoom), y: k.center.y };
    // Bow in once the hero stands in the middle.
    this.time.delayedCall(450, () => {
      if (this.kataPad !== pad) return;
      me.facing = { ...KATA_VEC.F };
      this.heroAction = this.hero.has('bow') ? 'bow' : null;
      playBow(
        this,
        this.player,
        () => {
          if (this.kataPad !== pad) return;
          this.heroAction = null;
          const begin = (): void => {
            this.kataReady = true;
            pad.start();
            this.partner?.begin();
          };
          // Jay, Dec 20: a kata's ready position that is no tap (Nahanchi's salutation: the hands meet) is the mapped
          // clip numbered 0. It plays by itself after the bow, then the pad shows.
          const ready = mapped ? `${mapped}_s0` : null;
          const clip = ready && this.hero.has(ready) ? this.hero.art.animations[ready] : undefined;
          if (!ready || !clip) {
            this.say('Open Leg Stance');
            return begin();
          }
          me.facing = { ...KATA_VEC.F };
          this.hero.face(me.facing.x, me.facing.y);
          this.hero.setMirrored(false);
          this.kataMappedFrom ??= { ...k.center };
          this.kataTarget = null;
          this.heroDo(ready);
          this.kataTick();
          this.time.delayedCall((clip.frames / clip.fps) * 1000, () => {
            if (this.kataPad === pad) begin();
          });
        },
        this.hero,
      );
    });
  }

  /** Moves the hero's spot at once (the picture already shows it there). */
  private kataStepBy(d: Vec2): void {
    const me = this.world.players.p1;
    me.pos = { x: me.pos.x + d.x, y: me.pos.y + d.y };
    if (this.kataTarget) this.kataTarget = { x: this.kataTarget.x + d.x, y: this.kataTarget.y + d.y };
  }

  /** Hands over the rest of a front kick's step (the held landing pose is drawn ahead of the hero's spot). */
  private kataSettleStep(): void {
    if (!this.kataPendingStep) return;
    this.kataStepBy(this.kataPendingStep);
    this.kataPendingStep = null;
    this.kataQueued = [];
  }

  private kataTick(): void {
    const me = this.world.players.p1;
    const t = this.kataTarget;
    const track = this.heroAction ? this.hero.art.animations[this.heroAction]?.rootTrack : undefined;
    if (!t && this.kataMappedFrom && track && this.hero.current === this.heroAction) {
      const at = track[Math.min(this.hero.frame, track.length - 1)];
      me.pos = { x: this.kataMappedFrom.x + at[0], y: this.kataMappedFrom.y + at[1] };
      return;
    }
    if (!t) return;
    const dx = t.x - me.pos.x;
    const dy = t.y - me.pos.y;
    const d = Math.hypot(dx, dy);
    if (d <= KATA_SPEED) me.pos = { ...t };
    else me.pos = { x: me.pos.x + (dx / d) * KATA_SPEED, y: me.pos.y + (dy / d) * KATA_SPEED };
  }

  /** The spirit yell: big gold letters and a short shake. */
  private kiai(): void {
    const { width, height } = view(this);
    const t = this.add
      .text(width / 2, height * 0.32, 'KIAI!', { fontFamily: FONT, fontStyle: 'bold', fontSize: '44px', color: '#ffd166', stroke: '#0d1233', strokeThickness: 8 })
      .setOrigin(0.5)
      .setResolution(crisp())
      .setDepth(105);
    if (reducedMotion()) {
      this.time.delayedCall(700, () => t.destroy());
      return;
    }
    this.cameras.main.shake(140, 0.004);
    this.tweens.add({ targets: t, scale: { from: 1.6, to: 1 }, duration: 200, ease: 'Back.Out' });
    this.tweens.add({ targets: t, alpha: 0, y: t.y - 16, delay: 600, duration: 300, onComplete: () => t.destroy() });
  }

  /** Back to the middle, face the front and bow out; then the result card. The bests are saved. */
  private finishKata(kata: KataDef, timeTrial: boolean, wrong: number, ms: number | null): void {
    const pad = this.kataPad as KataPad | null;
    if (!pad) return;
    const profile = loadSave();
    // Nov 23 (Jay): kata practice earns coins: a big one-time amount for each kata's first clean run, then an ok amount per clean run.
    // Jay, Nov 24: a run that used the Hint button pays like a run with mistakes and sets no bests.
    const hinted = pad.hinted;
    const pay = kataCoins(profile, kata.id, wrong, hinted);
    // kataCoins also counts a clean run toward the Polished and Mastered looks (once).
    const result = recordKataRun(profile.kataBests[kata.id], wrong, ms, hinted);
    profile.kataBests = { ...profile.kataBests, [kata.id]: result.best };
    writeSave(profile);
    const me = this.world.players.p1;
    // Playtest Nov 22: beats still waiting for the special turn play first, then the bow out.
    const whenFree = (fn: () => void): void => {
      if (this.kataPad !== pad) return;
      if (this.kataQueued.length || this.kataTurning()) this.time.delayedCall(120, () => whenFree(fn));
      else fn();
    };
    this.time.delayedCall(350, () => whenFree(() => {
      if (this.kataPad !== pad) return;
      this.kataSettleStep();
      this.kataTarget = { ...INSIDE.kataSpot!.center };
      this.hero.setMirrored(false);
      me.facing = { ...KATA_VEC.F };
      this.kataReady = false;
      this.heroAction = this.hero.has('bow') ? 'bow' : null;
      playBow(
        this,
        this.player,
        () => {
          if (this.kataPad !== pad) return;
          this.heroAction = null;
          sfx.kataDone();
          pad.showResult({
            wrong,
            ms,
            ...result,
            coins: pay.coins,
            firstClean: pay.firstClean,
            hinted,
            again: () => {
              this.stopKata();
              this.startKata(kata, timeTrial);
            },
            done: () => this.stopKata(),
          });
        },
        this.hero,
      );
    }));
  }

  /** Back to the middle, face the front and bow out, then `then` (Watch first's ending). */
  private bowOutKata(then: () => void): void {
    const pad = this.kataPad;
    if (!pad) return;
    const me = this.world.players.p1;
    const whenFree = (fn: () => void): void => {
      if (this.kataPad !== pad) return;
      if (this.kataQueued.length || this.kataTurning()) this.time.delayedCall(120, () => whenFree(fn));
      else fn();
    };
    this.time.delayedCall(350, () => whenFree(() => {
      if (this.kataPad !== pad) return;
      this.kataSettleStep();
      this.kataTarget = { ...INSIDE.kataSpot!.center };
      this.hero.setMirrored(false);
      me.facing = { ...KATA_VEC.F };
      this.kataReady = false;
      this.heroAction = this.hero.has('bow') ? 'bow' : null;
      playBow(this, this.player, () => {
        if (this.kataPad !== pad) return;
        this.heroAction = null;
        then();
      }, this.hero);
    }));
  }

  private stopKata(): void {
    this.kataPad?.destroy();
    this.kataPad = null;
    this.partner?.destroy();
    this.partner = null;
    this.readyAnim = null;
    this.kataSettleStep();
    this.hero.setMirrored(false);
    this.kataTarget = null;
    this.kataMappedFrom = null;
    this.kataReady = false;
    this.heroAction = null;
    this.lookAt = null;
    this.paused = false;
    this.mode = 'walk';
  }

  // ---------- the punching bags ----------

  private bagSpots(): WalkUpSpot[] {
    return INSIDE.spots.filter((s) => s.kind === 'heavy-bag');
  }

  /** Swaps in a world with (or without) the bags as practice targets, keeping where the hero stands. */
  private swapWorld(withBags: boolean): void {
    const old = this.world.players.p1;
    const bags = this.bagSpots();
    // While training, the bags' floor squares open up and each bag's round body is what the hero bumps into,
    // so it can be punched from every side.
    const walls = INSIDE.room.walls.map((row, y) =>
      row.map((wall, x) => wall && !(withBags && bags.some((b) => x + 1 > b.footprint[0] && x < b.footprint[1] && y + 1 > b.footprint[2] && y < b.footprint[3]))),
    );
    const room: Room = withBags ? { ...INSIDE.room, walls, enemySpawns: bags.map((b) => ({ enemy: HEAVY_BAG.id, pos: centre(b), wave: 1 })) } : INSIDE.room;
    const setup = characterSetup(loadSave(), currentTraining(), CONTENT.abilities);
    this.activeRoom = room;
    this.world = createWorld(room, ['p1'], {
      enemyTypes: withBags ? { [HEAVY_BAG.id]: HEAVY_BAG } : {},
      respawnEnemies: true,
      player: { ...setup, mods: modsFrom(setup.effects, TICKS_PER_SECOND) },
    });
    const me = this.world.players.p1;
    me.pos = { ...old.pos };
    me.facing = { ...old.facing };
    this.bagOf.clear();
    if (withBags) this.world.enemies.forEach((e, i) => this.bagOf.set(e.id, bags[i].id));
  }

  private train(): void {
    this.mode = 'train';
    this.swapWorld(true);
    this.combo = 0;
    if (!this.buttons) {
      this.buttons = new ActionButtons(this, () => sfx.unlock(), { virtue: !!this.world.players.p1.virtue });
      this.buttons.layout();
    }
    this.buttons.enable();
    this.trainClose = closeX(this, () => this.stopTraining());
    this.say('Punch the bag! STRIKE when the ring is full.');
  }

  private stopTraining(): void {
    if (this.mode !== 'train') return;
    this.mode = 'walk';
    this.buttons?.disable();
    this.trainClose?.destroy();
    this.trainClose = null;
    this.combo = 0;
    this.comboText?.setAlpha(0);
    this.swapWorld(false);
    // Standing where a bag's square closes again: step out in front of the nearest bag.
    const me = this.world.players.p1;
    if (INSIDE.room.walls[Math.floor(me.pos.y)]?.[Math.floor(me.pos.x)] !== false) {
      const near = this.bagSpots().sort((a, b) => Math.hypot(me.pos.x - centre(a).x, me.pos.y - centre(a).y) - Math.hypot(me.pos.x - centre(b).x, me.pos.y - centre(b).y))[0];
      if (near) me.pos = { x: near.approachTile.x + 0.5, y: near.approachTile.y + 0.5 };
    }
  }

  private trainTick(): void {
    const me = this.world.players.p1;
    // The dojo keeps its bags full: they never run out.
    for (const e of this.world.enemies) e.health = e.def.maxHealth;
    for (const ev of this.world.events) {
      switch (ev.kind) {
        case 'playerAttack': {
          const e = this.world.enemies.find((o) => o.id === ev.enemyId);
          const bag = this.bagOf.get(ev.enemyId);
          if (!e || !bag) break;
          const heavy = ev.move !== 'basic';
          if (ev.move === 'basic' && !me.moving && !this.heroAction) this.heroDo('jab');
          else if (ev.move === 'strike') this.heroDo('strike');
          if (heavy) sfx.strike();
          else sfx.hit();
          this.swing(bag, me.pos.x < e.pos.x ? 1 : -1, heavy);
          this.sparks(e.pos, heavy ? 12 : 5, heavy ? 0xffd166 : 0xffffff);
          this.floatNumber(e.pos, `${ev.damage}`, heavy ? '#7fd4ff' : '#ffffff', heavy ? 15 : 11);
          this.combo++;
          this.comboAt = this.time.now;
          if (this.combo >= 2 && this.comboText) {
            this.comboText.setText(`${this.combo} hits`).setAlpha(1);
            if (!reducedMotion()) this.tweens.add({ targets: this.comboText, scale: { from: 1.15, to: 1 }, duration: 120 });
          }
          break;
        }
        case 'counterPressed':
          this.heroDo('counter', 8);
          break;
        case 'dash':
          sfx.dash();
          break;
        case 'strikeRefused':
          this.buttons?.refuse('strike');
          if (!this.refusedHint) {
            this.refusedHint = true;
            this.say(ev.reason === 'focus' ? 'Punch the bag to fill the ring' : 'Get closer to a bag');
          }
          break;
        default:
          break;
      }
    }
    // Walked away from the bags: practice is over.
    if (this.bagSpots().every((b) => Math.hypot(me.pos.x - centre(b).x, me.pos.y - centre(b).y) > TRAIN_LEAVE)) this.stopTraining();
  }

  /** The bag rocks on its base, away from the hit. */
  private swing(bag: string, dir: number, heavy: boolean): void {
    const images = [...(this.sprites.get(bag) ?? []), ...(this.sprites.get(`${bag}-top`) ?? [])];
    if (images.length === 0 || reducedMotion()) return;
    this.tweens.killTweensOf(images);
    const angle = dir * (heavy ? 9 : 4);
    this.tweens.add({
      targets: images,
      angle: { from: angle, to: 0 },
      duration: heavy ? 650 : 380,
      ease: 'Elastic.Out',
      easeParams: [1.2, 0.35],
    });
  }

  private sparks(at: Vec2, count: number, color: number): void {
    if (reducedMotion()) return;
    for (let i = 0; i < count; i++) {
      const a = Math.random() * Math.PI * 2;
      const dist = TILE * (0.4 + Math.random() * 0.5);
      const s = this.add.circle(at.x * TILE, (at.y - 0.8) * TILE, 1.5 + Math.random() * 2, color).setDepth(1e6);
      this.worldLayer.add(s);
      this.tweens.add({ targets: s, x: s.x + Math.cos(a) * dist, y: s.y + Math.sin(a) * dist, alpha: 0, duration: 240, ease: 'Cubic.Out', onComplete: () => s.destroy() });
    }
  }

  private floatNumber(at: Vec2, text: string, color: string, size: number): void {
    const t = this.add
      .text(at.x * TILE + (Math.random() - 0.5) * 16, (at.y - 1.3) * TILE, text, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${size}px`, color, stroke: '#0d1233', strokeThickness: 3 })
      .setOrigin(0.5)
      .setResolution(crisp() * 2)
      .setDepth(1e6);
    this.worldLayer.add(t);
    this.tweens.add({ targets: t, y: t.y - TILE * 0.7, alpha: 0, duration: 650, ease: 'Cubic.Out', onComplete: () => t.destroy() });
  }
}
