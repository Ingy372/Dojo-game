import { TOWNLIFE_PACK, TownLife, type TownPiece } from '../fx/townLife';
import Phaser from 'phaser';
import { findPath, loadTownWalk, pieceShown, townRoom, townStage, MOVEMENT, type MoveInput, type Room, type TownDoor, type Vec2 } from '@dojo/sim';
import { addStatic, staticSprites, type StaticSprite } from '../art/art';
import { makePlayerSprite, playLocomotion } from '../art/player';
import type { LayeredSprite } from '../art/LayeredSprite';
import { testFlags } from '../game/beta';
import { reducedMotion } from '../game/motion';
import { loadLook, SWATCHES } from '../game/look';
import { currentTraining } from '../game/student';
import { addExitCue } from '../ui/exitCue';
import { DPR, FONT, MIN_TAP, S2, TYPE, crisp, view } from '../ui/theme';
import { TownSocial, type SocialPlayer } from '../ui/townSocial';
import { ICONS_B4_PACK } from '../art/iconsB4';
import { STORY_PACK } from '../art/storyArt';
import { PATH_TOWER_PACK } from '../art/pathTower';
import { TownMiniMap, placeSign, type MapPlace, type PlaceKind } from '../ui/townMap';
import { playIntro } from '../ui/introCutscene';
import type { RunState } from '@dojo/sim';
import { button as roundButton } from '../ui/button';
import { openShop, type ShopScreen } from '../ui/shop';
import { SHOP_WORDS } from '../game/shop';
import { GUIDE, TOUR, senseiBubble, setTownTourStep, tourGlow, tourLine, townTourStep } from '../ui/homeTour';
import { trackTutorial } from '../game/track';

import { loadSave, writeSave } from '../game/save';
import { TILE, WalkScene, inRect, type Facing } from './WalkScene';
import townWalk from '../../../../content/dojo/action-zone/town-walk.json';

export const TOWN_PACK = 'town';
/** The map and door-sign place icons (B4) and the small Path Tower icon used for the Tower. */
const TOWN_UI_PACKS = [ICONS_B4_PACK, PATH_TOWER_PACK, TOWNLIFE_PACK];
/**
 * Visual polish (Dec 3, plan item 8): the daylight changes with the phone's clock. Early morning (6 to 9) is soft
 * gold, the hour or two before night (5 to 7 pm) is sunset orange; the middle of the day is unchanged and night
 * has its own look. Test link `?light=morning`, `?light=sunset` or `?light=day` (never in beta builds).
 */
function townLight(now = new Date()): { colour: number; glow: number; glowAlpha: number } | null {
  const asked = testFlags().get('light');
  const h = now.getHours();
  const kind = asked === 'morning' || asked === 'sunset' || asked === 'day' ? asked : h >= 6 && h < 9 ? 'morning' : h >= 17 && h < 19 ? 'sunset' : 'day';
  if (kind === 'morning') return { colour: 0xfff5e2, glow: 0xffe2a0, glowAlpha: 0.06 };
  if (kind === 'sunset') return { colour: 0xffe0c8, glow: 0xff9a5c, glowAlpha: 0.07 };
  return null;
}

/** Visual polish (Dec 3): where the koi pond is, in tiles, for its ripples and glints. */
const POND = { x: 39.5, y: 26.25, rx: 3.5, ry: 1.5 };
const WALK = loadTownWalk(townWalk);
/** Every door in town: home, the Action Zone, and (Nov 23) the Street Smarts House. */
const DOORS = [WALK.homeDoor, WALK.dojoDoor, ...(WALK.streetDoor ? [WALK.streetDoor] : [])];
/** Jay, Nov 24: each door's picture on its sign and on the mini map. */
const doorKind = (door: TownDoor): PlaceKind => (door === WALK.homeDoor ? 'home' : door === WALK.dojoDoor ? 'dojo' : 'street');
/** The mini map's first row (the rows above are the hills) and where the Tower path ends, in room tiles. */
const MAP_TOP_ROW = 4;
const MAP_TOWER: Vec2 = { x: 30.3, y: 5.2 };
/**
 * Nov 26 (Grok playtest, section 7): the mini map's legend, and Sensei's call when a promotion waits at home.
 * The Tower's gate in town stays closed: the Tower is entered from My Dojo's Training Board, so its row says so
 * and a tap on it walks home. Placeholder words, waiting on Jay's OK.
 */
const MAP_WORDS: Record<PlaceKind, string> = {
  home: 'My Dojo · Training',
  dojo: 'Action Zone',
  street: 'Street Smarts',
  tower: 'Tower · via My Dojo',
};
const SENSEI_CALL = 'Sensei is waiting at your dojo!';

/** The town's stage: the student's real belt tier. Test link `?townstage=N` shows another stage (never in beta builds). */
export function currentTownStage(): number {
  const asked = Number(testFlags().get('townstage'));
  return townStage(WALK, asked > 0 ? asked : currentTraining().belt.tier);
}

/**
 * Night in town (Jay, Nov 19: "a night time mode that is supposed to feel very warm and welcoming"): from 7 pm to
 * 6 am on the phone's clock. Test link `?night=1` or `?night=0` (never in beta builds).
 */
export function isTownNight(now = new Date()): boolean {
  const asked = testFlags().get('night');
  if (asked === '1' || asked === '0') return asked === '1';
  const h = now.getHours();
  return h >= 19 || h < 6;
}

/** Night: the town takes this blue-violet, the hero a lighter one; the lit windows and lanterns stay warm and bright. */
const NIGHT_TINT = 0x8578ae;
const NIGHT_HERO_TINT = 0xbab2dc;
const GLOW_COLOUR = 0xffc46e;

/** The Tower path: walking up it, the camera pulls back and up so the Tower shows above the gate. */
const TOWER_PATH: [number, number, number] = [28.6, 32.0, 9.3];
const TOWER_LOOK = { x: 30.3, rows: 15 };

type TownSprite = StaticSprite & { stage?: number; until?: number; drawScale?: number; glows?: [number, number, number][] };

/**
 * Night light on a character (the hero and the classmates). The layers keep their own colours (skin, hair, gi,
 * belt) and are darkened with the night colour; a plain tint would replace them and turn the hero one flat colour.
 */
function nightLight(sprite: LayeredSprite, colour: number): void {
  sprite.setShade(colour);
}

/** Where the hero came from: out of their own dojo (home), or out of the Action Zone (outside). */
export interface TownSceneData {
  from?: 'home' | 'outside' | 'street';
  /** Nov 23: play the opening cutscene here, then start this tutorial run. */
  intro?: { run: RunState };
  /** Back from the shop: stand here again (tiles), so the new look shows where the hero was. */
  at?: Vec2;
}

const SHOP_GOLD = 0xc8962e;
const SHOP_W = 96;

/** A pretend classmate for the crowd test (`?crowd=N`): walks between open spots, never blocks anyone. */
interface Walker {
  id: string;
  name: string;
  belt: number;
  sprite: LayeredSprite;
  box: Phaser.GameObjects.Container;
  label: Phaser.GameObjects.Text;
  pos: Vec2;
  path: Vec2[];
  rest: number;
  /** Pretend classmates are bots (they answer on their own). */
  bot: true;
  /** Nov 23: a party member following its leader (the social layer sets it); null = wander. */
  follow: Vec2 | null;
}

const CROWD_NAMES = ['Ava M.', 'Leo R.', 'Mia T.', 'Kai B.', 'Zoe L.', 'Eli P.', 'Ivy C.', 'Max D.', 'Ana S.', 'Ben W.', 'Lily G.', 'Noah F.', 'Ruby H.', 'Sam K.', 'Nia J.', 'Owen V.', 'Maya N.', 'Theo A.', 'Isla Q.', 'Jude Y.'];

/**
 * The town (Nov 18 redesign, Jay: "bigger, very martial artsy, sakura trees, and it gets nicer and nicer as you
 * play"). A wide main street in front of the Action Zone, the market and the Hall of Masters lot; a big open plaza
 * with the statue; the practice yard; the torii gate into the garden; My Dojo and the koi pond. Walking out of the
 * Home Dojo's south door brings you out of My Dojo's door; the Action Zone's door goes to the real dojo.
 * The pieces shown follow the student's real belt (WALK.pieces' stages): every promotion makes the town nicer.
 */
export class TownScene extends WalkScene {
  private stage = 1;
  private roomAt: Room = townRoom(WALK, 1);
  private walkers: Walker[] = [];
  private night = false;
  /** Visual polish (Dec 3): the town's small living details (fx/townLife.ts). Off in the cutscene and with reduced motion. */
  private life: TownLife | null = null;
  private lifePieces: TownPiece[] = [];
  /** How many rows tall the view is now (eases between 7 on the streets and 12 on the Tower path). */
  private rowsNow = 7;
  /** Jay, Nov 22: the looks shop opens from town too (the button at the top right). */
  private shopButton: Phaser.GameObjects.Container | null = null;
  private shopRect: Phaser.Geom.Rectangle | null = null;
  private shop: ShopScreen | null = null;
  /** Nov 23 (Jay): phrases and parties in town. */
  private social: TownSocial | null = null;
  /** Jay, Nov 24: the mini map, top left. Nov 26: tapping a place on it walks the hero there on foot. */
  private miniMap: TownMiniMap | null = null;
  /** Nov 26: Sensei's call ("waiting at your dojo") when a promotion ceremony is waiting; tapping it walks home. */
  private callSign: Phaser.GameObjects.Container | null = null;
  private callRect: Phaser.Geom.Rectangle | null = null;
  /** Nov 23: the opening cutscene is playing (the camera and the hero belong to it). */
  private intro: { run: RunState } | null = null;
  private introRows = 7;
  /** An animation the intro has the hero play once (the catch-and-tuck), and what comes after it. */
  private acting: { name: string; done: () => void } | null = null;

  protected heroBusy(): boolean {
    const a = this.acting;
    if (!a) return false;
    if (this.hero.current !== a.name || this.hero.finished) {
      this.acting = null;
      a.done();
      return false;
    }
    return true;
  }

  constructor() {
    super('ActionZoneTown');
  }

  protected room(): Room {
    return this.roomAt;
  }

  /** Home Tour "go home" stop: a push toward the home door goes in, even from where the hero came out. */
  private tourHomeWait = false;

  protected onInput(input: MoveInput, pos: Vec2): void {
    const d = WALK.homeDoor.enterRect;
    if (!this.tourHomeWait || !inRect(pos, [d[0] - 0.6, d[1] + 0.6, d[2], d[3] + 1.2])) return;
    if ((input.kind === 'stick' && input.y < -0.3) || (input.kind === 'moveTo' && input.y < pos.y - 0.2)) this.arm('home-door');
  }

  /** Read before preload, so the cutscene's art (the Shades) loads with the town. */
  init(data?: unknown): void {
    this.intro = (data as TownSceneData | undefined)?.intro ?? null;
  }

  create(data?: unknown): void {
    this.tourHomeWait = false;
    this.lifted = false;
    // The cutscene shows the town at its first stage, in daylight.
    this.stage = this.intro ? 1 : currentTownStage();
    this.night = this.intro ? false : isTownNight();
    this.rowsNow = 7;
    this.roomAt = townRoom(WALK, this.stage);
    super.create(data);
    if (this.night) nightLight(this.hero, NIGHT_HERO_TINT);
    this.shop = null;
    this.miniMap = null;
    this.drawShopButton();
    this.scale.on(Phaser.Scale.Events.RESIZE, this.drawShopButton, this);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => this.scale.off(Phaser.Scale.Events.RESIZE, this.drawShopButton, this));
    if (this.intro) {
      this.startIntro(this.intro.run);
      return;
    }
    this.makeCrowd(Math.min(30, Math.max(0, Number(testFlags().get('crowd')) || 0)));
    this.startLife();
    this.makeSocial();
    this.makeMiniMap();
    this.tourStop((data as TownSceneData | undefined)?.from);
  }

  /**
   * Home Tour, town stop (Jay, Nov 18): "This is our town", the real dojo's door glows, then the way home.
   * Back out of the real dojo mid-tour, Sensei only points home.
   */
  private tourStop(from: TownSceneData['from']): void {
    if (loadSave().homeTour !== 'town') return;
    const glowAt = (door: TownDoor) => {
      const g = tourGlow(this, door.cue[0] * TILE, (door.cue[1] + 0.2) * TILE, TILE * 0.7, { shortArrow: true });
      this.worldLayer.add(g);
      return g;
    };
    const goHome = () => {
      this.paused = false;
      this.tourHomeWait = true;
      this.lookAt = null;
      glowAt(WALK.homeDoor);
      // Dec 15: Sensei starts the hero on the way home (it can be across town now).
      const [hx0, hx1, , hy1] = WALK.homeDoor.enterRect;
      this.guideWalk = { x: (hx0 + hx1) / 2, y: hy1 - 0.3 };
      senseiBubble(this, GUIDE.goHome, undefined, TOUR.next, 'bottom');
    };
    // Dec 15 (Jay): the guide goes inside Action Zone and the Street Smarts house. A stop with no button
    // waits for the player to walk through the glowing door.
    const walkTo = (door: TownDoor, line: string) => {
      this.paused = false;
      this.lookAt = null;
      glowAt(door);
      // Sensei starts the hero on the way: the door can be across town.
      const [x0, x1, , y1] = door.enterRect;
      this.guideWalk = { x: (x0 + x1) / 2, y: y1 - 0.3 };
      senseiBubble(this, line, undefined, TOUR.next, 'bottom');
    };
    const talk = (stops: Array<{ line: string; door?: TownDoor }>, then: () => void) => {
      this.paused = true;
      const say = (i: number, glow?: Phaser.GameObjects.Container): void => {
        glow?.destroy();
        const stop = stops[i];
        if (!stop) return then();
        const g = stop.door ? glowAt(stop.door) : undefined;
        if (stop.door) this.lookAt = { x: stop.door.cue[0], y: stop.door.cue[1] };
        senseiBubble(this, stop.line, () => say(i + 1, g), TOUR.next, 'bottom');
      };
      this.time.delayedCall(this.fade(450), () => say(0));
    };
    void from;
    const step = townTourStep();
    const street = WALK.streetDoor;
    if (step === 'town-home' || (step === 'town-street' && !street)) return goHome();
    if (step === 'town-street' && street) return talk([{ line: GUIDE.street, door: street }], () => walkTo(street, GUIDE.walkIn));
    if (step === 'town-az') return walkTo(WALK.dojoDoor, GUIDE.walkIn);
    trackTutorial('town');
    this.lookAt = { x: 23, y: 18 };
    talk([{ line: GUIDE.town }, { line: tourLine(GUIDE.realDojo, { dojo: WALK.dojoDoor.label }), door: WALK.dojoDoor }], () => {
      setTownTourStep('town-az');
      walkTo(WALK.dojoDoor, GUIDE.walkIn);
    });
  }

  protected roomPacks(): string[] {
    // the cutscene's Shades come from the white belt monsters
    return this.intro ? [TOWN_PACK, 'enemies-t1', STORY_PACK] : [TOWN_PACK, ...TOWN_UI_PACKS];
  }

  /** The opening cutscene (Jay, Nov 23), then the tutorial run. */
  private startIntro(run: RunState): void {
    this.paused = true;
    this.shopButton?.destroy();
    this.shopButton = null;
    this.shopRect = null;
    // four kids training in the practice yard
    this.makeCrowd(4);
    const yard = [{ x: 35.6, y: 6.2 }, { x: 37.4, y: 6.2 }, { x: 39.2, y: 6.2 }, { x: 38, y: 7.7 }]; // Dec 20 (Jay): the fourth kid stood inside the wooden stack (x 34.5-36.5); now on open grass
    this.walkers.forEach((w, i) => {
      w.pos = { ...yard[i % yard.length] };
      w.path = [];
      w.rest = 1e9;
      w.label.setVisible(false);
      w.box.setPosition(w.pos.x * TILE, w.pos.y * TILE).setDepth(w.pos.y * TILE);
    });
    const me = this.world.players.p1;
    playIntro({
      scene: this,
      world: this.worldLayer,
      tile: TILE,
      look: (p, rows) => {
        this.lookAt = p;
        this.introRows = rows;
      },
      heroVisible: (on) => this.player.setVisible(on),
      placeHero: (p, face) => {
        me.pos = { ...p };
        me.path = null;
        me.facing = { ...face };
      },
      walkHero: (path) => (me.path = path.map((p) => ({ ...p }))),
      heroPos: () => me.pos,
      heroBody: () => this.player,
      heroAct: (name, done) => {
        if (!this.hero.has(name)) return done();
        this.hero.play(name, { restart: true });
        this.acting = { name, done };
      },
      kids: this.walkers.map((w) => w.sprite),
      done: () => this.scene.start('Game', { run, skipStory: true }),
    });
  }

  protected viewRows(): number {
    // Jay, Nov 18: zoomed in close so details read; the town scrolls both ways. Wider on the Tower path.
    return this.rowsNow;
  }

  /**
   * The mini map in the top-left corner, sized to the screen (Jay, Nov 24), with its legend. Nov 26: a tap on a
   * place (its picture or its legend row) walks the hero there on foot.
   */
  private makeMiniMap(): void {
    const places: MapPlace[] = [
      ...DOORS.map((d) => ({ kind: doorKind(d), at: { x: d.cue[0], y: d.cue[1] }, label: MAP_WORDS[doorKind(d)] })),
      { kind: 'tower' as const, at: MAP_TOWER, label: MAP_WORDS.tower },
    ];
    this.miniMap = new TownMiniMap(this, this.roomAt, places, MAP_TOP_ROW);
    const calling = this.promotionWaiting();
    const place = () => {
      const { width } = view(this);
      this.miniMap?.layout(S2 + 4, S2 + 4, Math.max(110, Math.min(170, width * 0.17)));
      if (calling) this.drawCallSign();
    };
    place();
    if (calling) {
      this.miniMap.call('home');
      // The same gold ring and arrow Sensei's tour uses, on My Dojo's door.
      const d = WALK.homeDoor;
      this.worldLayer.add(tourGlow(this, d.cue[0] * TILE, (d.cue[1] + 0.2) * TILE, TILE * 0.7, { shortArrow: true }));
    }
    // A tap (not a drag) that starts and ends on the same place picks it.
    let downOn: PlaceKind | 'call' | null = null;
    const pick = (x: number, y: number): PlaceKind | 'call' | null => (this.callRect?.contains(x, y) ? 'call' : (this.miniMap?.placeAt(x, y) ?? null));
    const down = (p: Phaser.Input.Pointer) => (downOn = pick(p.x / DPR, p.y / DPR));
    const up = (p: Phaser.Input.Pointer) => {
      const from = downOn;
      downOn = null;
      if (!from || pick(p.x / DPR, p.y / DPR) !== from) return;
      this.walkToPlace(from === 'call' ? 'home' : from);
    };
    this.input.on('pointerdown', down);
    this.input.on('pointerup', up);
    this.scale.on(Phaser.Scale.Events.RESIZE, place);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.scale.off(Phaser.Scale.Events.RESIZE, place);
      this.input.off('pointerdown', down);
      this.input.off('pointerup', up);
      this.miniMap = null;
      this.callSign = null;
      this.callRect = null;
    });
  }

  /**
   * True when a real promotion is waiting to be celebrated at home: the belt is higher than the last one the
   * game showed this student. (Not during Sensei's town tour, which already points home.)
   */
  private promotionWaiting(): boolean {
    const save = loadSave();
    if (save.homeTour === 'town') return false;
    const t = currentTraining();
    return !!save.seen && save.seen.studentId === t.studentId && t.tier > save.seen.tier;
  }

  /** Sensei's call, top middle under the safe edge: My Dojo's picture and the words. A tap walks home. */
  private drawCallSign(): void {
    this.callSign?.destroy();
    const { width } = view(this);
    const sign = placeSign(this, 'home', SENSEI_CALL, width / 2, 0, TYPE.body).setDepth(46);
    const b = sign.getBounds();
    // Below the top edge, and never under the map or the Shop button on a narrow screen.
    const left = (this.miniMap ? S2 + 4 + Math.max(110, Math.min(170, width * 0.17)) + 12 : S2) + b.width / 2;
    const right = width - S2 - SHOP_W - 12 - b.width / 2;
    sign.setPosition(Phaser.Math.Clamp(width / 2, left, Math.max(left, right)), S2 + b.height + 4);
    const fits = right >= left;
    // On a very small screen there's no room beside the buttons: it sits under the Shop button instead.
    if (!fits) sign.setPosition(width - S2 - b.width / 2, S2 + MIN_TAP + 8 + b.height);
    if (!reducedMotion()) this.tweens.add({ targets: sign, y: sign.y - 3, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    this.callSign = sign;
    const r = sign.getBounds();
    // A comfortable tap area around the sign (MIN_TAP tall at least).
    const padY = Math.max(0, (MIN_TAP - r.height) / 2);
    this.callRect = new Phaser.Geom.Rectangle(r.x - 6, r.y - padY - 3, r.width + 12, r.height + padY * 2 + 6);
  }

  /** Walks the hero to a place's door (the Tower is reached from My Dojo, so it walks home). */
  private walkToPlace(kind: PlaceKind): void {
    if (this.paused || this.leaving || this.shop) return;
    const door = kind === 'dojo' ? WALK.dojoDoor : kind === 'street' && WALK.streetDoor ? WALK.streetDoor : WALK.homeDoor;
    const [x0, x1, , y1] = door.enterRect;
    const me = this.world.players.p1;
    const path = findPath(this.roomAt, me.pos, { x: (x0 + x1) / 2, y: y1 - 0.3 }, MOVEMENT.playerRadius);
    if (!path) return;
    this.controls.reset();
    me.path = path;
    this.miniMap?.flash(kind === 'tower' ? 'home' : kind);
  }

  /** The Shop button, top right (redrawn when the screen changes size). */
  private drawShopButton(): void {
    this.shopButton?.destroy();
    this.shopButton = null;
    this.shopRect = null;
    // Not during Sensei's town tour: one thing at a time (the button shows on the next visit).
    if (loadSave().homeTour === 'town') return;
    const { width } = view(this);
    const box = this.add.container(0, 0).setDepth(50);
    const b = roundButton(this, { x: width - S2 - SHOP_W, y: S2, w: SHOP_W, h: MIN_TAP, label: SHOP_WORDS.button, color: SHOP_GOLD, size: TYPE.body, onTap: () => this.openTownShop() }, box);
    this.shopButton = box;
    this.shopRect = b.hit.getBounds();
  }

  private openTownShop(): void {
    if (this.shop || this.paused || this.leaving) return;
    const { width, height } = view(this);
    this.paused = true;
    this.shopButton?.setVisible(false);
    this.social?.setHidden(true);
    const before = JSON.stringify(loadSave().shop.wearing);
    this.shop = openShop(this, width, height, loadSave(), currentTraining(), () => {
      this.shop?.layer.destroy();
      this.shop = null;
      // A new look needs its art loaded: come back to the same spot with it on.
      if (JSON.stringify(loadSave().shop.wearing) !== before) {
        const p = this.world.players.p1.pos;
        this.scene.restart({ at: { x: p.x, y: p.y } } satisfies TownSceneData);
        return;
      }
      this.paused = false;
      this.shopButton?.setVisible(true);
      this.social?.setHidden(false);
    });
  }

  protected overUi(x: number, y: number): boolean {
    if (this.shop || (this.shopRect && this.shopRect.contains(x, y))) return true;
    if (this.miniMap?.contains(x, y) || this.callRect?.contains(x, y)) return true;
    // Nov 23: the Say / Party buttons and their cards, and a tap on a classmate (opens their card, doesn't walk)
    return !!this.social && (this.social.hits(x, y) || this.social.playerAt(x, y) !== null);
  }

  /**
   * Phrases and parties (Jay, Nov 23). A tap on a classmate opens their card; tap-to-move keeps working everywhere
   * else, and the stick's corner always steers. Hidden during Sensei's town tour.
   */
  private makeSocial(): void {
    const social = new TownSocial({
      scene: this,
      world: this.worldLayer,
      tile: TILE,
      myPos: () => this.world.players.p1.pos,
      myName: () => currentTraining().firstName,
      others: (): SocialPlayer[] => this.walkers,
      toScreen: (p) => ({ x: this.worldLayer.x + p.x * TILE * this.zoom, y: this.worldLayer.y + p.y * TILE * this.zoom }),
      setPaused: (on) => {
        this.paused = on;
        if (on) {
          this.world.players.p1.path = null;
          this.controls.reset();
        }
      },
      botGoTo: (id, to) => {
        const w = this.walkers.find((x) => x.id === id);
        if (!w) return;
        w.follow = to;
        if (to) {
          w.path = findPath(this.roomAt, w.pos, to, MOVEMENT.playerRadius) ?? [];
          w.rest = 0.4;
        }
      },
      setNameColour: (id, colour) => this.walkers.find((x) => x.id === id)?.label.setColor(colour),
    });
    this.social = social;
    if (loadSave().homeTour === 'town') social.setHidden(true);
    let downAt: { x: number; y: number } | null = null;
    // A tap that starts on a button or card belongs to it, even if the card closes before the finger lifts.
    const down = (p: Phaser.Input.Pointer) => {
      const x = p.x / DPR;
      const y = p.y / DPR;
      downAt = social.hits(x, y) || (this.shopRect?.contains(x, y) ?? false) ? null : { x, y };
    };
    const up = (p: Phaser.Input.Pointer) => {
      const x = p.x / DPR;
      const y = p.y / DPR;
      const from = downAt;
      downAt = null;
      if (!from || Math.hypot(x - from.x, y - from.y) > 12 || this.paused || this.shop || this.leaving) return;
      const who = social.playerAt(x, y);
      if (who) social.tapPlayer(who);
    };
    this.input.on('pointerdown', down);
    this.input.on('pointerup', up);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.input.off('pointerdown', down);
      this.input.off('pointerup', up);
      this.social = null;
    });
  }

  protected spawn(data: unknown): { pos: Vec2; facing: Facing } {
    const at = (data as TownSceneData | undefined)?.at;
    if (at) return { pos: { ...at }, facing: 'south' };
    const from = (data as TownSceneData | undefined)?.from;
    const door = from === 'outside' ? WALK.dojoDoor : from === 'street' && WALK.streetDoor ? WALK.streetDoor : WALK.homeDoor;
    return { pos: { x: door.spawn[0], y: door.spawn[1] }, facing: 'south' };
  }

  /** Visual polish (Dec 3): swaying trees, pond ripples, birds, petals and footstep dust. */
  private startLife(): void {
    this.life = null;
    // Morning gold or sunset orange over the whole town (a still tint, so it also shows with reduced motion).
    const light = this.night ? null : townLight();
    if (light) {
      const [x0, x1, y0, y1] = this.bounds;
      const w = (x1 - x0) * TILE;
      const h = (y1 - y0) * TILE;
      this.worldLayer.add(this.add.rectangle(x0 * TILE, y0 * TILE, w, h, light.colour, 1).setOrigin(0).setBlendMode(Phaser.BlendModes.MULTIPLY));
      this.worldLayer.add(this.add.rectangle(x0 * TILE, y0 * TILE, w, h, light.glow, light.glowAlpha).setOrigin(0).setBlendMode(Phaser.BlendModes.ADD));
    }
    if (reducedMotion()) return;
    const room = this.roomAt;
    const open: Vec2[] = [];
    for (let y = 9; y < room.height - 1; y++) for (let x = 1; x < room.width - 1; x++) if (!room.walls[y][x]) open.push({ x: x + 0.5, y: y + 0.5 });
    const life = new TownLife(this, {
      tile: TILE,
      night: this.night,
      pieces: this.lifePieces,
      openCells: open,
      addFloor: (o) => this.worldLayer.addAt(o, this.worldLayer.getIndex(this.standLayer)),
      addAir: (o) => this.worldLayer.add(o),
      pond: POND,
      width: room.width,
      height: room.height,
    });
    this.life = life;
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => life.destroy());
  }

  protected drawRoom(): void {
    this.lifePieces = [];
    const w = WALK.tiles[0].length;
    const all = Object.entries(staticSprites(this, TOWN_PACK)) as [string, TownSprite][];
    // The picture starts above row 0: the hills, the sky and the Tower.
    const top = Math.min(0, ...all.filter(([, s]) => s.place === 'ground').map(([, s]) => s.anchorTile?.[1] ?? 0));
    this.bounds = [0, w, top, WALK.tiles.length];
    const back: Phaser.GameObjects.GameObject[] = [this.sky(w, top)];
    if (this.night) back.push(...this.stars(w, top));
    const ground: Phaser.GameObjects.GameObject[] = [];
    const flat: [number, Phaser.GameObjects.GameObject[]][] = [];
    const pools: Phaser.GameObjects.GameObject[] = [];
    for (const [id, s] of all) {
      if (!s.anchorTile || s.place === 'outside' || !pieceShown({ stage: s.stage ?? 1, until: s.until }, this.stage)) continue;
      const lit = s.place === 'lit' || s.place === 'lit-ground';
      if (lit && !this.night) continue;
      const images = addStatic(this, TOWN_PACK, id, s.anchorTile[0] * TILE, s.anchorTile[1] * TILE);
      // The Action Zone is packed at twice the detail and drawn at half size, so it stays sharp up close.
      if (s.drawScale) for (const img of images) img.setScale(s.drawScale);
      if (this.night && !lit) for (const img of images) img.setTint(NIGHT_TINT);
      const glows = lit ? this.glows(s, pools) : [];
      if (s.place === 'ground') ground.push(...images);
      else if (s.place === 'lit-ground' || s.place === 'flat') flat.push([s.sortRow ?? -1, [...images, ...glows]]);
      else {
        for (const img of [...images, ...glows]) img.setDepth((s.sortRow ?? s.anchorTile[1]) * TILE + (lit ? 0.5 : 0));
        this.standLayer.add([...images, ...glows]);
        if (!lit) this.lifePieces.push({ id, images, x: s.anchorTile[0] * TILE, y: s.anchorTile[1] * TILE });
      }
    }
    flat.sort((a, b) => a[0] - b[0]);

    const marks: Phaser.GameObjects.GameObject[] = [];
    for (const door of DOORS) {
      const [cx, cy] = door.cue;
      // The Action Zone's tag sits between its doors and its own CMA MARTIAL ARTS sign.
      marks.push(addExitCue(this, cx * TILE, cy * TILE, TILE * 1.3, TILE * 0.8, 'up'));
      // Jay, Nov 24: each sign has the place's picture beside its name, so a non-reader knows the door too.
      marks.push(placeSign(this, doorKind(door), door.label, cx * TILE, (cy - (door === WALK.dojoDoor ? 1.95 : door === WALK.homeDoor ? 1.25 : 1.6)) * TILE).setDepth(door.cue[1] * TILE + 1));
    }
    // Door labels sort with the pieces so a roof never covers them.
    this.standLayer.add(marks.filter((_m, i) => i % 2 === 1));
    if (this.night) this.fireflies();
    this.worldLayer.add([...back, ...ground, ...pools, ...flat.flatMap(([, imgs]) => imgs), ...marks.filter((_m, i) => i % 2 === 0), this.standLayer]);
    this.standLayer.sort('depth');
  }

  /** A soft round light texture, made once: white in the middle, fading to nothing. */
  private glowTexture(): string {
    const key = 'town-glow';
    if (!this.textures.exists(key)) {
      const c = this.textures.createCanvas(key, 128, 128)!;
      const ctx = c.getContext();
      const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
      g.addColorStop(0, 'rgba(255,255,255,1)');
      g.addColorStop(0.35, 'rgba(255,255,255,0.45)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 128, 128);
      c.refresh();
    }
    return key;
  }

  /** The warm glow around each night light, and a pool of light on the ground below the ones that stand on it. */
  private glows(s: TownSprite, pools: Phaser.GameObjects.GameObject[]): Phaser.GameObjects.Image[] {
    const tex = this.glowTexture();
    const out: Phaser.GameObjects.Image[] = [];
    const ground = s.place === 'lit' ? (s.sortRow ?? s.anchorTile![1]) : null;
    for (const [gx, gy, gr] of s.glows ?? []) {
      const size = Math.min(gr, 1.2) * 3 * TILE;
      out.push(this.add.image(gx * TILE, gy * TILE, tex).setDisplaySize(size, size).setTint(GLOW_COLOUR).setBlendMode(Phaser.BlendModes.ADD).setAlpha(0.42));
      if (ground !== null && ground - gy < 3.2) {
        pools.push(this.add.image(gx * TILE, (ground + 0.35) * TILE, tex).setDisplaySize(size * 1.2, size * 0.42).setTint(GLOW_COLOUR).setBlendMode(Phaser.BlendModes.ADD).setAlpha(0.32));
      }
    }
    return out;
  }

  /** The sky behind the hills and the Tower: soft blue by day, a deep warm violet at night. */
  private sky(w: number, top: number): Phaser.GameObjects.Image {
    const key = this.night ? 'town-sky-night' : 'town-sky-day';
    if (!this.textures.exists(key)) {
      const c = this.textures.createCanvas(key, 4, 256)!;
      const ctx = c.getContext();
      const g = ctx.createLinearGradient(0, 0, 0, 256);
      g.addColorStop(0, this.night ? '#121640' : '#8fcbef');
      g.addColorStop(0.7, this.night ? '#3a2f66' : '#cfe9f6');
      g.addColorStop(1, this.night ? '#6a4a78' : '#e8f5fa');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 4, 256);
      c.refresh();
    }
    return this.add.image(0, top * TILE, key).setOrigin(0, 0).setDisplaySize(w * TILE, (-top + 4) * TILE);
  }

  /** A few twinkling stars in the night sky (they sit behind the hills). */
  private stars(w: number, top: number): Phaser.GameObjects.Image[] {
    const tex = this.glowTexture();
    const out: Phaser.GameObjects.Image[] = [];
    for (let i = 0; i < 70; i++) {
      const star = this.add.image(Math.random() * w * TILE, (top + Math.random() * 4) * TILE, tex).setDisplaySize(5, 5).setAlpha(0.5 + Math.random() * 0.5);
      if (!reducedMotion()) this.tweens.add({ targets: star, alpha: 0.2, duration: 900 + Math.random() * 1800, yoyo: true, repeat: -1, delay: Math.random() * 1500 });
      out.push(star);
    }
    return out;
  }

  /** Warm fireflies drifting over the plaza, the garden, the practice yard, the pond and the street. */
  private fireflies(): void {
    const tex = this.glowTexture();
    const areas: [number, number, number, number][] = [[15, 31, 14, 25], [16, 30, 25, 29], [2, 13, 15, 28], [33, 45, 21, 29], [1, 45, 9, 14]];
    for (let i = 0; i < 46; i++) {
      const [x0, x1, y0, y1] = areas[i % areas.length];
      const x = (x0 + Math.random() * (x1 - x0)) * TILE;
      const y = (y0 + Math.random() * (y1 - y0)) * TILE;
      const f = this.add.image(x, y, tex).setDisplaySize(9, 9).setTint(0xffe08a).setBlendMode(Phaser.BlendModes.ADD).setAlpha(0.8).setDepth(1e6);
      this.standLayer.add(f);
      if (reducedMotion()) continue;
      this.tweens.add({ targets: f, x: x + (Math.random() - 0.5) * TILE * 2.4, y: y - TILE * (0.4 + Math.random()), duration: 2600 + Math.random() * 2600, yoyo: true, repeat: -1, ease: 'Sine.easeInOut', delay: Math.random() * 2000 });
      this.tweens.add({ targets: f, alpha: 0.15, duration: 700 + Math.random() * 900, yoyo: true, repeat: -1, delay: Math.random() * 1500 });
    }
  }

  /** A tap on a door (or the building front around it) walks to the spot in front of it, inside its doorway. */
  protected tapTile(tile: Vec2): Vec2 {
    for (const door of DOORS) {
      const [x0, x1, y0, y1] = door.enterRect;
      if (tile.x >= x0 - 0.8 && tile.x <= x1 + 0.8 && tile.y >= y0 - 3 && tile.y <= y1) return { x: (x0 + x1) / 2, y: y1 - 0.3 };
    }
    return tile;
  }

  protected afterTick(p: Vec2): void {
    // Dec 15: while the guide is on its way to Action Zone or the Street Smarts house, home waits.
    const guide = townTourStep();
    if (guide !== 'town-az' && guide !== 'town-street' && this.entered('home-door', WALK.homeDoor.enterRect, p)) {
      // Home Tour: back home, Sensei's last stop is the training station.
      const save = loadSave();
      if (save.homeTour === 'town') {
        save.homeTour = 'board';
        save.story.step = null;
        writeSave(save);
      }
      this.leave('Dojo', { from: 'town' });
      return;
    }
    if (this.entered('dojo-door', WALK.dojoDoor.enterRect, p)) {
      this.leave('ActionZoneOutside', { from: 'town' });
      return;
    }
    if (WALK.streetDoor && this.entered('street-door', WALK.streetDoor.enterRect, p)) this.leave('StreetHouse');
  }

  // ------------------------------------------------------------------ crowd test (?crowd=N): how roomy is the town?
  private openCells: Vec2[] = [];

  private makeCrowd(n: number): void {
    this.walkers = [];
    if (n <= 0) return;
    const room = this.roomAt;
    this.openCells = [];
    for (let y = 9; y < room.height - 1; y++) for (let x = 1; x < room.width - 1; x++) if (!room.walls[y][x]) this.openCells.push({ x: x + 0.5, y: y + 0.5 });
    const look = loadLook();
    const belts = currentTraining().belts;
    for (let i = 0; i < n; i++) {
      const pick = this.openCells[Math.floor(Math.random() * this.openCells.length)];
      const belt = belts[Math.floor(Math.random() * Math.min(belts.length, 10))];
      const sprite = makePlayerSprite(this, { id: belt.id, name: belt.name, color: belt.color, color2: belt.color2, tier: 1, degree: belt.degree }, Math.floor(Math.random() * 3), {
        ...look,
        skin: Math.floor(Math.random() * SWATCHES),
        hairColor: Math.floor(Math.random() * SWATCHES),
        gi: Math.floor(Math.random() * SWATCHES),
      });
      if (!sprite) return;
      const name = this.add
        .text(0, -TILE * 1.55, CROWD_NAMES[i % CROWD_NAMES.length], { fontFamily: FONT, fontStyle: 'bold', fontSize: '11px', color: '#ffffff', stroke: '#14121c', strokeThickness: 3 })
        .setOrigin(0.5, 1)
        .setResolution(crisp() * 2);
      if (this.night) nightLight(sprite, NIGHT_HERO_TINT);
      const box = this.add.container(pick.x * TILE, pick.y * TILE, [sprite.container, name]);
      this.standLayer.add(box);
      const beltColour = Phaser.Display.Color.HexStringToColor(belt.color).color;
      this.walkers.push({ id: `c${i}`, name: CROWD_NAMES[i % CROWD_NAMES.length], belt: beltColour, sprite, box, label: name, pos: { ...pick }, path: [], rest: Math.random() * 2, bot: true, follow: null });
    }
  }

  /** True while the camera is lifted by the code below (not by a Home Tour stop). */
  private lifted = false;

  update(time: number, delta: number): void {
    // Near the buildings along the main street the camera looks a little higher, so the Action Zone's sign shows.
    // On the Tower path it pulls back and up, so the Tower rises above the gate.
    const p = this.world?.players.p1.pos;
    let rows = this.intro ? this.introRows : 7;
    if (p && !this.intro && (this.lookAt === null || this.lifted)) {
      const onPath = p.x >= TOWER_PATH[0] && p.x <= TOWER_PATH[1] && p.y < TOWER_PATH[2];
      this.lifted = p.y < 12.5 && !this.paused;
      if (this.lifted && onPath) rows = TOWER_LOOK.rows;
      this.lookAt = !this.lifted ? null : onPath ? { x: TOWER_LOOK.x, y: p.y - 6.6 } : { x: p.x, y: p.y - 1.4 };
    }
    if (Math.abs(rows - this.rowsNow) > 0.01) {
      this.rowsNow = reducedMotion() ? rows : this.rowsNow + (rows - this.rowsNow) * Math.min(1, delta / 300);
      this.refreshZoom();
    }
    super.update(time, delta);
    if (this.life && p) this.life.update({ x: p.x * TILE, y: p.y * TILE }, this.world.players.p1.moving && !this.paused, delta);
    this.social?.update();
    if (this.miniMap && this.world) this.miniMap.update(this.world.players.p1.pos, this.walkers.map((w) => w.pos), time);
    if (!this.walkers.length) return;
    const dt = Math.min(delta, 100) / 1000;
    const speed = MOVEMENT.speedTilesPerSecond * 0.7;
    for (const w of this.walkers) {
      let moving = false;
      if (w.path.length) {
        const t = w.path[0];
        const dx = t.x - w.pos.x;
        const dy = t.y - w.pos.y;
        const d = Math.hypot(dx, dy);
        const step = speed * dt;
        if (d <= step) {
          w.pos = { ...t };
          w.path.shift();
          if (!w.path.length) w.rest = w.follow ? 0.3 : 1 + Math.random() * 4;
        } else {
          w.pos = { x: w.pos.x + (dx / d) * step, y: w.pos.y + (dy / d) * step };
          w.sprite.face(dx, dy);
        }
        moving = true;
      } else if ((w.rest -= dt) <= 0) {
        if (w.follow) {
          // a party member waits by its leader until the leader walks off again
          w.rest = 0.5;
          w.box.setPosition(w.pos.x * TILE, w.pos.y * TILE).setDepth(w.pos.y * TILE);
          playLocomotion(w.sprite, 0);
          w.sprite.update();
          continue;
        }
        const to = this.openCells[Math.floor(Math.random() * this.openCells.length)];
        w.path = findPath(this.roomAt, w.pos, to, MOVEMENT.playerRadius) ?? [];
        if (!w.path.length) w.rest = 0.5;
      }
      w.box.setPosition(w.pos.x * TILE, w.pos.y * TILE).setDepth(w.pos.y * TILE);
      playLocomotion(w.sprite, moving ? speed : 0);
      w.sprite.update();
    }
    this.standLayer.sort('depth');
  }
}

/** For tests: true when `p` (tiles) is inside the home door. */
export const inHomeDoor = (p: Vec2): boolean => inRect(p, WALK.homeDoor.enterRect);
