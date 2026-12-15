import Phaser from 'phaser';
import { button, buttonIcon } from '../ui/button';
import { GREEN, GEAR, MOTION, RADIUS, S1, S2, S3, TYPE, XP_FILL, pageDots, panelSwap, xpFillFrom, BOARD, type PanelChange } from '../ui/tokens';
import { reducedMotion } from '../game/motion';
import playTimeText from '../../../../content/settings/play-time.json';
import BLESS from '../../../../content/settings/blessing.json';
import {
  BLESSING,
  GEAR_SLOTS,
  RARITIES,
  describeItem,
  describeVirtue,
  effectiveLevel,
  equip,
  letGo,
  unequip,
  pathView,
  pathIntroDue,
  creedDue,
  payRealCoins,
  rewardMoments,
  creditBlessing,
  snapshot,
  decorationDef,
  virtueSetupFor,
  virtueTitle,
  wornItem,
  sealBell,
  newTrophies,
  journalKinds,
  scrollLessons,
  xpToNext,
  type GearItem,
  type GearSlot,
  type Profile,
  type RequirementStatus,
  type TrainingState,
  kataArrows,
  activeDifficulty,
  seedFakeStudent,
  dismissSlotNote,
  earnedPicks,
  senseiPick,
} from '@dojo/sim';
import { sfx } from '../audio/Sfx';
import { trackTutorial, trackView } from '../game/track';
import { BOARD_PAPER, KATA_INK, MIN_TAP, TROPHY_UI, cubbyIconSize, cubbyTextW, unlockPopScales, type KataInk } from '../ui/tokens';
import { STYLE_WORDS, buildStyle, pickLineText, trayDots, trayPage, trayPaging, equipPick, styleScreenLayout, applyStyleTap, type StyleModel, type StylePick, type StyleSlot, type StyleSession } from '../ui/fightingStyle';
import { LASTRUN_WORDS, LASTRUN_MOTION, bestsRows as lastRunBests, buildLastRun, countAt, foundPage, lastRunLayout, newForYou, pinnedAgain, runId, headingSparkle, sparkleStars, SPARKLE_W, statStack, takeCountUp, takeLevelUpSound, type FoundTile, type KeyStore } from '../ui/lastRun';
import { TROPHY_WORDS, buildCubbies, shelfRows, trophyLayout, trophyPages, type Cubby } from '../ui/trophyCase';
import { ARROW, COMPARE_COLOR, COMPARE_CSS, GEAR_BOARD, GEAR_WORDS, compareWith, tileWForLabel, filterBag, gearBoardLayout, gearSheetBox, slotEmptyLine, tileBox, toggleFilter, bagScreenLayout, bagTileBox, BAG_SCREEN, bagPageCount, turnBagPage, sheetAtTop } from '../ui/gearBoard';
import { CONTENT, KATAS } from '../game/content';
import { loadSave, writeSave } from '../game/save';
import { TOUR, senseiBubble } from '../ui/homeTour';
import STORY from '../../../../content/tutorial/chapters.json';
import { GLASS, boardBackdrop, glassPanel, heroPedestal, levelBadge } from '../ui/boardTheme';
import { currentTraining, seedLoadout, selectProfile, shortDate } from '../game/student';
import { hex } from '../ui/belt';
import { startTowerRun } from '../game/tower';
import { isPlayTimeUp } from '../game/playTime';
import { KO, homePointer } from '../game/knockout';
import { addIcon } from '../art/icons';
import { STAGE_PACK, UI_ICON_PACK, addPackIcon, addUiIcon } from '../art/uiIcons';
import { ICONS_B4_PACK } from '../art/iconsB4';
import { FX_ICONS_PACK } from '../art/fxIcons';
import { FX_SHAPES_PACK } from '../fx/shopFx';
import { PATH_TOWER_PACK, drawPathTower, pathTowerIcon } from '../art/pathTower';
import { addGearIcon } from '../art/gearIcons';
import { loadBoardArt } from '../art/boardArt';
import { addSlotIcon } from '../art/slotIcons';
import { drawLevelPips } from '../art/levelPips';
import { addStatic, loadArt, staticArt, staticBounds } from '../art/art';
import { hasMenu2, menu2Fit, menu2Frames, menu2Image, menu2Slice, setMenu2, skinButton, woodSkin } from '../art/menu2';
import { artRarity } from '../art/menu2Frames';
import { makeStandingCharacter } from '../art/player';
import { loadLook, playerPacks } from '../game/look';
import { Celebrations, realPayCard } from '../ui/Celebrations';
import { drawBanner, drawFaithPage } from '../ui/faith';
import { BOOK_TABS, BOOK_WORDS, boardTab, bookCubbies, tabCubbies, type BookTab } from '../ui/book';
import { drawMonsterJournal } from '../ui/MonsterJournal';
import { isOpen } from '../game/unlocks';
import { NAMED_PACK } from '../game/named';
import { wornShop } from '../game/shop';
import { playFx } from '../fx/shopFx';
import { EquipmentScreen } from '../ui/equipment';
import { PATH_LABEL, PATH_LOCK_R, PATH_WORDS as PW, clampStart, fill, pathLayout, towerStart, type Box } from '../ui/pathScreen';
import { LESSONS, lessonTitle, takeLesson } from '../game/lessons';
import { TestingPanel } from '../ui/TestingPanel';
import { chestIcon } from '../ui/classChest';
import { BETA } from '../game/beta';
import { showGrades } from '../game/difficulty';
import { FONT, GRADE_COLOR, RARITY_COLOR, rarityName, crisp, css, view, hiDpi, WOOD } from '../ui/theme';
import type { GameSceneData } from './GameScene';

/** How Home was opened: after a run (cleared, lost, or rested at the play limit) the next goals may show. */
export interface HomeSceneData {
  /** Nov 17: which screen to open on (the Dojo's training board opens 'board', My Path opens 'path'). */
  view?: 'path' | 'board';
  fromRun?: boolean;
  /** Home Tour (Jay, Nov 18): opened from the tour's last stop; Sensei says one last line. */
  tourEnd?: boolean;
  /** Story Chapters (Nov 24): opened from a chapter's board step (2 = Home, Sweet Dojo). */
  story?: number;
  /** B-MASHER-d1: home after a knock-out ('run') or when play time ended ('rested'): Screen 3's welcome shows. */
  knockout?: 'run' | 'rested';
}

const SLOT_NAME: Record<GearSlot, string> = { hands: 'Hands', gi: 'Gi', charm: 'Charm' };
const KIND_MARK: Record<string, string> = { rest: '+' };
/** Nov 18 overhaul: each Last climb number in its own bright colour on the glass tiles. */
const STAT_INK: Record<string, string> = { xp: '#9ad1ff', perfects: '#ffd166', combo: '#ff9fd0', time: '#b6f0c2', rooms: '#fff6e6', coins: '#ffb547' };

/** The board's tabs (Last climb, Gear, Fighting Style), then the Book's (L10-B). */
type Tab = 'run' | 'gear' | 'style' | BookTab;
/**
 * Home (opened from the notice board in the Home Dojo). LP-B1: it opens on the one Path screen
 * (the Tower, the Gate, the next class step and the next game step); its Board button shows the
 * training board: the character with their real belt, level and Blessing, starting a run, the
 * last run's summary, gear and abilities.
 */
/** P-MENU2-i: the A-MENU2 stat icons (Rooms has none, so it shows its number only). */
/** QA: rarity words on the paper tiles, darkened to at least 4.5:1 on the paper (#efe0c4). */
/** A-LEGENDARY-wire: where the 9-slice's gold rim ends inside the tile box (CSS px; frame drawn 6 px outside the box at k 0.5): sides 22/2 - 6, bottom 33/2 - 6 (+0.5 for the inner highlight). */
/** LP-B4: the Shop button in the Path top bar (narrower than Dojo and Board, so the banner keeps its room). */
const SHOP_BUTTON_W = 80;
/** L10-B: Dojo and Board in the Path top bar (the Book button took 88 px from them and the chip). */
const PATH_BAR_W = 84;
const LEGEND_RIM = { side: 5, bottom: 11 } as const;
/** Clear paper between the rarity word (descenders included) and the rim. */
const LEGEND_CLEAR = 8;
const RARITY_INK: Record<GearItem['rarity'], string> = { common: '#6b5a48', uncommon: '#245a24', rare: '#174a7d', epic: '#5e2696', legendary: '#5a2e08' };
/** QA: the painted wood rim of the stat tile at k 0.5 (12 of its 32 @2x slice px; half at k 0.25), and the space kept inside it. */
const STAT_RIM = 6;
const STAT_PAD = S2;
/** P-MENU2-SPACE: the full left column's height (edges 16); shorter screens go compact. */
const LEFT_FULL_H = 369;
/** P-MENU2-SPACE: the height Last run and My Style get at 667x375, where they are clean; shorter panels scroll. */
const PANEL_FULL_H = 277;
const STAT_ICON: Record<string, string | undefined> = { perfects: 'stat-perfect', combo: 'stat-combo', time: 'stat-clock', xp: 'stat-xp' };

/** A-MENU2: only the Black belt gets the full knot sheen. */
const isBlack = (c: number): boolean => ((c >> 16) & 255) < 48 && ((c >> 8) & 255) < 48 && (c & 255) < 48;

export class HomeScene extends Phaser.Scene {
  private profile!: Profile;
  private training!: TrainingState;
  private tab: Tab = 'run';
  /** LP-B1: the Path screen, or the training board (Last climb, Gear, Fighting Style), or the Book (L10-B). Straight from a run, the board. */
  view: 'path' | 'board' | 'book' = 'path';
  /** L10-B: the Book's Faith page. */
  private faithPage = 0;
  /** LP-B4: the looks shop over the Path, while open. */
  /** LP-B1: the lowest Tower tier shown on the Path (null = around the current tier). */
  private towerFrom: number | null = null;
  /** PB-05: the open Fighting Style card. Null until a card is tapped. Shot scripts may set this. */
  styleSlot: StyleSlot | null = null;
  /** Which Seal card is open. */
  private styleSealIndex = 0;
  /** The family waiting for "Swap with which one?". */
  /** The pick last tapped, so its line shows before it equips. */
  private styleFocus: string | null = null;
  /** One first-use line per visit to this screen. */
  private styleHelpUsed = false;
  private styleHelpLine: string | null = null;
  private styleTriggers: string[] = ['open'];
  /** B-POLISH-2: which page of the tray is showing (reset when the slot changes). */
  private trayPageNo = 0;
  /** P-MENU2-b: the open cubby sheet, and how many Trophy Case pages there are. */
  private cubbySheet: Phaser.GameObjects.Container | null = null;
  trophyPages = 1;
  private page = 0;
  /** The bag item being looked at, if any. */
  private selected: string | null = null;
  private confirmLetGo = false;
  /** P-MENU-d: the gear detail sheet and what Wear pops. */
  private sheet: Phaser.GameObjects.Container | null = null;
  private sheetOpening = false;
  /** P-MENU2-f: the bag filter (null = everything), the Details toggle, and where rings/tiles are (for the wear flight). */
  private gearFilter: GearSlot | null = null;
  private gearDetails = false;
  private gearRings: Partial<Record<GearSlot, { visual: Phaser.GameObjects.Container; x: number; y: number; icon: Phaser.GameObjects.Image | null }>> = {};
  private gearTiles: Record<string, { x: number; y: number }> = {};
  private gearDollGlow: Phaser.GameObjects.Ellipse | null = null;
  /** MENU-BAG-01: the full-screen Bag (6 x 4 a page) is open; it sits on its own layer above the tab panel. */
  private bagOpen = false;
  /** MENU-BAG-01 B1: the Bag's own page. renderGear (the tab behind it) clamps `page` to its own page count, which reset the Bag's. */
  private bagPage = 0;
  private bagLayer: Phaser.GameObjects.Container | null = null;
  private bagTileViews: Record<string, Phaser.GameObjects.Container> = {};
  /** Where the draw helpers add things: the shell, the tab bar or the panel (P-MENU-b). */
  private ui!: Phaser.GameObjects.Container;
  /** P-MENU-b: background, left column and panel frame. Redrawn on create, refresh and resize. */
  private shell!: Phaser.GameObjects.Container;
  /** P-MENU-b: the tab buttons; redrawn on a tab change (colours, Gear count). */
  private tabBar!: Phaser.GameObjects.Container;
  /** P-MENU-b: the sliding underline under the picked tab. */
  private underline!: Phaser.GameObjects.Rectangle;
  /** P-MENU-b: the panel contents only. Tab, page and gear taps redraw just this. */
  private panel: Phaser.GameObjects.Container | null = null;
  private panelBox = { rx: 0, top: 0, rw: 0, panelH: 0 };
  /** Q-PREM-F6: height pinned under the scroll window (Last run's Again!), 0 for other tabs. */
  private runFooter = 0;
  /** P-MENU2-SPACE: the scrolling part of the panel, and how far it scrolls (0 = it all fits). */
  private panelContent: Phaser.GameObjects.Container | null = null;
  private panelScroll: { max: number; y: number; to: (y: number) => void } | null = null;
  /** Which tab the kept scroll belongs to, so a redraw in the same tab stays where it was. */
  private scrollKey = '';
  private scrollY = 0;
  private drag: { startY: number; from: number; moved: boolean } | null = null;
  /** P-MENU2-i: the code-drawn panel frame, hidden while the panel-frame art is drawn. */
  private codeFrame: Phaser.GameObjects.Graphics | null = null;
  private tabBox = { rx: 0, y: 0, tabW: 0, h: 34 };
  private testing: TestingPanel | null = null;
  private celebrating = false;
  /** Times the title was tapped recently (5 quick taps open the hidden testing screen). */
  private titleTaps: number[] = [];
  /** Came here straight from a run (the XP bar fills from what it last showed). */
  private fromRun = false;
  private tourEnd = false;
  private equipment: EquipmentScreen | null = null;
  private openOn: 'path' | 'board' | null = null;
  private knockout: HomeSceneData['knockout'] | null = null;
  private firstFloorDone = false;
  /** P-MENU2-g: the Found strip's page, and whether this view counted up (test hook). */
  private foundPageNo = 0;
  lastRunCounted = false;

  constructor() {
    super('Home');
  }

  preload(): void {
    loadArt(this, [...playerPacks(), NAMED_PACK, UI_ICON_PACK, ICONS_B4_PACK, FX_ICONS_PACK, FX_SHAPES_PACK, STAGE_PACK, PATH_TOWER_PACK, ...new Set(CONTENT.dojo.decorations.flatMap((d) => (d.art ? [d.art] : [])))]);
    loadBoardArt(this);
    // Grok playtest Nov 25 (B3): anything still loading shows a small line instead of a silent black screen.
    if (this.load.list.size > 0) {
      const { width, height } = view(this);
      const line = this.add
        .text(width / 2, height / 2, 'Loading...', { fontFamily: FONT, fontStyle: 'bold', fontSize: '18px', color: '#f2e9d8' })
        .setOrigin(0.5)
        .setResolution(crisp())
        .setAlpha(0);
      this.tweens.add({ targets: line, alpha: 1, delay: 400, duration: 200 });
      this.load.once(Phaser.Loader.Events.COMPLETE, () => line.destroy());
    }
  }

  init(data: HomeSceneData): void {
    this.fromRun = data?.fromRun === true;
    this.tourEnd = data?.tourEnd === true;
    this.openOn = data?.view ?? null;
    this.knockout = data?.knockout ?? null;
    this.firstFloorDone = false;
  }

  create(): void {
    hiDpi(this.cameras.main);
    this.profile = loadSave();
    this.tab = 'run';
    this.view = this.openOn ?? (this.fromRun || this.knockout ? 'board' : 'path');
    this.towerFrom = null;
    this.faithPage = 0;
    this.page = 0;
    this.selected = null;
    this.testing = null;
    this.celebrating = false;
    this.titleTaps = [];
    this.shell = this.add.container(0, 0);
    this.tabBar = this.add.container(0, 0);
    this.underline = this.add.rectangle(0, 0, 0, 3, 0xffd166).setOrigin(0).setVisible(false);
    this.panel = null;
    this.ui = this.shell;
    if (this.knockout) {
      // B-MASHER-d1 Screen 3: "Welcome home!" and one pointer first; the rest of the
      // homecoming (celebrations, goals) follows once it fades.
      const resting = this.knockout === 'rested';
      this.knockout = null;
      this.training = currentTraining();
      this.render();
      this.welcomeHome(homePointer(this.training.path.nextClassDay, resting || isPlayTimeUp(this.profile)), () => this.refresh());
    } else this.refresh();
    this.cameras.main.fadeIn(400, 10, 8, 16);
    this.winBurst();
    this.scale.on(Phaser.Scale.Events.RESIZE, this.render, this);
    this.listenPanelScroll();
    if (this.tourEnd) {
      // Dec 14 (Jay): the guide's last stop, once any celebrations are done: one line for each part
      // of the board, then a small "Tutorial complete!" (smaller than any real promotion).
      const name = this.training.displayName.split(' ')[0];
      const G = STORY.guide;
      // Dec 15 (Jay): Sensei opens each part as he names it: Gear, My Path, Fighting Style, the Book,
      // then back to the board. `show` runs just before its line.
      const board = (tab: Tab) => () => {
        this.equipment?.close();
        this.setView('board');
        this.setTab(tab);
      };
      const lines: Array<{ line: string; show?: () => void }> = [
        { line: G.gear, show: () => this.openEquipment() },
        { line: G.wearBest },
        { line: G.pathClimb, show: () => { this.equipment?.close(); this.setView('path'); } },
        { line: G.path },
        { line: G.style, show: board('style') },
        { line: G.book, show: () => this.openBook('moves') },
        { line: G.bookTabs },
        { line: G.climb, show: board('run') },
        { line: G.done.replace('{player}', name) },
      ];
      const say = (i: number): void => {
        if (i >= lines.length) return this.tutorialComplete();
        lines[i].show?.();
        senseiBubble(this, lines[i].line, () => say(i + 1), i === lines.length - 1 ? TOUR.ok : TOUR.next, 'bottom');
      };
      trackTutorial('board');
      const wait = this.time.addEvent({ delay: 300, loop: true, callback: () => {
        if (this.celebrating) return;
        wait.remove();
        say(0);
      } });
    }
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => this.scale.off(Phaser.Scale.Events.RESIZE, this.render, this));
  }

  /** The guide is over: a small gold banner that fades by itself. */
  private tutorialComplete(): void {
    this.tourEnd = false;
    trackTutorial('complete');
    const { width, height } = this.scale;
    const t = this.add.text(width / 2, height * 0.45, STORY.guide.complete, { fontFamily: FONT, fontSize: '30px', color: '#ffd166', fontStyle: 'bold', backgroundColor: '#14121c', padding: { x: 26, y: 14 } }).setOrigin(0.5).setDepth(5000).setAlpha(0).setScale(0.8);
    this.tweens.add({ targets: t, alpha: 1, scale: 1, duration: 300, ease: 'Back.Out' });
    this.tweens.add({ targets: t, alpha: 0, delay: 2400, duration: 500, onComplete: () => t.destroy() });
    sfx.doors();
  }

  /** LP-B4b: the win burst from the shop, once, when the student comes home from a cleared floor. */
  private winBurst(): void {
    const run = this.profile.lastRun?.summary;
    const win = wornShop().fx.win;
    if (!this.fromRun || !win || run?.result !== 'cleared' || run.test) return;
    const { width, height } = view(this);
    playFx(this, win, width / 2, height * 0.55, { tile: height / 4, depth: 58 });
  }

  /** Reads the student's real progress and celebrates anything new since last time. */
  private refresh(): void {
    // K23: straight back from the tutorial floor, a simple card comes first (grade, one
    // reward, Continue); Sensei's line, the cascade and the full summary wait until Continue.
    if (this.fromRun && this.profile.lastRun?.summary.tutorial && !this.firstFloorDone) {
      this.firstFloorDone = true;
      this.training = currentTraining();
      this.render();
      this.celebrating = true;
      this.firstFloorCard(() => {
        this.celebrating = false;
        this.refresh();
      });
      return;
    }
    this.training = currentTraining();
    const blessingAdded = creditBlessing(this.profile.blessing, this.training.classCheckIns);
    const moments = rewardMoments(this.profile.seen, this.training, CONTENT.abilities.stances[0].name, blessingAdded, CONTENT.abilities.families, CONTENT.abilities.defensePowers, CONTENT.abilities.kataSignatures);
    // OV-B1: Sensei's Pick puts new Kicks and Defenses in their slots; the lesson comes the first time one moves.
    const picked = senseiPick(this.profile, earnedPicks(this.training, CONTENT.abilities), this.training.tier, true);
    const picks = { lesson: [] as string[], lines: picked.map((l) => pickLineText(l, CONTENT.abilities)) };
    if (picked.some((l) => l.kind !== 'ready')) {
      const lesson = takeLesson('firstSenseiPick', null);
      if (lesson) {
        this.profile.lessons = loadSave().lessons;
        picks.lesson = lesson.screens;
      }
    }
    // First return home after the tutorial floor: Sensei's welcome line, once, then the
    // unlock cascade (M7-P4, Manager call: both play here, the line first).
    const sensei: string[] = [];
    if (this.profile.lastRun?.summary.tutorial) {
      const welcome = takeLesson('firstHomeReturn', null);
      if (welcome) {
        this.profile.lessons = loadSave().lessons;
        const name = this.training.firstName;
        sensei.push(...welcome.screens.map((l) => l.replace('{player}', name)));
      }
    }
    // LP-B2: Sensei shows the Creed Scroll once, after the first class check-in.
    const creed = creedDue(this.profile.creedSeen, this.training);
    // Grok playtest Nov 25 (B4): coins for real training are paid here too, inside the ceremony (they used to wait
    // for the next visit to the dojo, which looked like a reload). Saved at once, so nothing is paid twice.
    const coins = realPayCard(payRealCoins(this.profile, this.training));
    writeSave(this.profile);
    this.render();
    const remember = () => {
      this.profile.seen = snapshot(this.training);
      if (creed) this.profile.creedSeen = true;
      writeSave(this.profile);
    };
    if (moments.length === 0 && sensei.length === 0 && picks.lines.length === 0 && !creed && !coins) {
      remember();
      this.maybePathIntro();
      return;
    }
    this.celebrating = true;
    new Celebrations(
      this,
      moments,
      this.training,
      () => {
        this.celebrating = false;
        remember();
        this.render();
        this.maybePathIntro();
      },
      sensei,
      undefined,
      picks,
      creed,
      coins,
    );
  }

  /** B-MASHER-d1 Screen 3: a soft bell, "Welcome home!" and one pointer; fades after about 4 s or on a tap. */
  private welcomeHome(pointer: string | null, onDone: () => void): void {
    const { width, height } = view(this);
    const still = reducedMotion();
    const box = this.add.container(0, 0).setDepth(60);
    // Q-PREMIUM-2 L11: the card sits over the top of the right-hand panel, so the player card and the ENTER button
    // stay free and tappable; the dim layer is gone, and a tap on the card itself dismisses it.
    const pad = height < LEFT_FULL_H ? S2 : 16;
    const rightX = pad + Math.min(300, width * 0.38) + pad;
    const rightW = width - rightX - pad;
    const w = Math.min(420, rightW);
    const cx = rightX + rightW / 2;
    const h = pointer ? 92 : 60;
    const cy = pad + h / 2;
    const shade = this.add.rectangle(cx, cy, w, h, 0x221d2e).setStrokeStyle(3, 0xffd166);
    box.add(shade);
    const line = (y: number, str: string, size: number, color: string) =>
      box.add(
        this.add
          .text(cx, y, str, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${size}px`, color, align: 'center', wordWrap: { width: w - 24 } })
          .setOrigin(0.5)
          .setResolution(crisp()),
      );
    line(cy - (pointer ? 18 : 0), KO.welcome, 22, '#ffd166');
    if (pointer) line(cy + 20, pointer, 16, '#f2e9d8');
    sfx.seal();
    let done = false;
    const close = () => {
      if (done) return;
      done = true;
      this.tweens.add({ targets: box, alpha: 0, duration: still ? 0 : 300, onComplete: () => (box.destroy(), onDone()) });
    };
    // Grok playtest Nov 23 (B21/H5): the card covers the Board's tabs and ate the tap meant for them. Any tap
    // now closes it and still reaches what is underneath.
    this.input.once(Phaser.Input.Events.POINTER_DOWN, close);
    this.time.delayedCall(KO.pointerMs, close);
    box.setAlpha(0);
    this.tweens.add({ targets: box, alpha: 1, duration: still ? 0 : 300 });
  }

  /** K23: the first floor's results for a 6-year-old: the grade, one reward and Continue. */
  private firstFloorCard(onDone: () => void): void {
    const s = this.profile.lastRun!.summary;
    const { width, height } = view(this);
    const card = this.add.container(0, 0).setDepth(50);
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => (card.add(o), o);
    const label = (x: number, y: number, str: string, size: number, color: string, family = FONT) =>
      add(this.add.text(x, y, str, { fontFamily: family, fontSize: `${size}px`, color, fontStyle: 'bold', align: 'center', wordWrap: { width: 300, useAdvancedWrap: true } }).setOrigin(0.5).setResolution(crisp()));
    add(this.add.rectangle(0, 0, width, height, 0x000000, 0.7).setOrigin(0).setInteractive());
    const w = Math.min(340, width - 40);
    const h = Math.min(280, height - 30);
    const cx = width / 2;
    const top = (height - h) / 2;
    add(this.add.rectangle(cx, height / 2, w, h, 0x221d2e).setStrokeStyle(3, 0xffd166));
    label(cx, top + 26, 'Floor cleared!', 24, '#ffd166', 'Georgia, serif');
    const order = ['S', 'A', 'B'] as const;
    const grade = order.find((g) => s.results.some((r) => r.grade === g));
    if (grade && showGrades(s.difficulty)) label(cx, top + h * 0.36, grade, 64, GRADE_COLOR[grade], 'Georgia, serif');
    const best = s.items.slice().sort((a, b) => RARITY_ORDER(b) - RARITY_ORDER(a))[0];
    const deco = [...(s.decorations ?? []), ...(this.profile.lastRun!.earned ?? [])][0];
    const reward = best ? `You found: ${best.name}` : deco ? `For your dojo: ${decorationDef(CONTENT.dojo, deco).name}` : '';
    if (reward) {
      const t = label(cx, top + h * 0.6, reward, 17, best ? css(RARITY_COLOR[best.rarity]) : '#ffd166');
      const icon = best ? addGearIcon(this, best, 0, t.y, 32) : null;
      if (icon) {
        // K32: the item's slot + rarity icon sits left of the line; the pair stays centred.
        add(icon.setX(cx - (t.width + 38) / 2 + 16));
        t.setX(cx + 19);
      }
    }
    const bw = 160;
    const by = top + h - 58;
    // P-MENU-a: the shared button (press feedback, slide-off cancel), 44 tall.
    button(this, { x: cx - bw / 2, y: by, w: bw, h: 44, label: 'Continue', color: 0xd5713a, size: 19, onTap: () => {
      card.destroy();
      onDone();
    } }, card);
  }

  /** LP-B1: "This is your Path." once, for players who had the old screens; it dims all but the class step. */
  private maybePathIntro(): void {
    // Not while Sensei's guide is showing the screens (it comes on the next visit).
    if (this.tourEnd || this.view !== 'path' || this.celebrating || !pathIntroDue(this.profile)) return;
    const { width, height } = view(this);
    const c = pathLayout(width, height).classCard;
    const box = this.add.container(0, 0).setDepth(50);
    const dim = (x: number, y: number, w: number, h: number) => box.add(this.add.rectangle(x, y, w, h, 0x000000, 0.7).setOrigin(0).setInteractive());
    dim(0, 0, width, c.y);
    dim(0, c.y + c.h, width, height - c.y - c.h);
    dim(0, c.y, c.x, c.h);
    dim(c.x + c.w, c.y, width - c.x - c.w, c.h);
    box.add(this.add.graphics().lineStyle(3, 0xffd166).strokeRoundedRect(c.x - 2, c.y - 2, c.w + 4, c.h + 4, RADIUS.panel + 2));
    const bw = Math.min(c.w, 300);
    const bx = c.x + (c.w - bw) / 2;
    const bh = 106;
    const by = Math.max(S2, c.y - bh - S2);
    box.add(this.add.rectangle(bx, by, bw, bh, 0x221d2e).setOrigin(0).setStrokeStyle(3, 0xffd166));
    const line = (y: number, str: string, size: number, color: string) =>
      box.add(this.add.text(bx + bw / 2, y, str, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${size}px`, color, align: 'center', wordWrap: { width: bw - 24 } }).setOrigin(0.5, 0).setResolution(crisp()));
    line(by + 10, PW.introTitle, TYPE.title, '#ffd166');
    line(by + 10 + TYPE.title + 6, PW.introLine, TYPE.body, '#f2e9d8');
    this.celebrating = true;
    button(this, { x: bx + bw / 2 - 48, y: by + bh - MIN_TAP - 8, w: 96, h: MIN_TAP, label: PW.introOk, color: 0xd5713a, size: TYPE.body, onTap: () => {
      this.profile.pathIntroSeen = true;
      writeSave(this.profile);
      this.celebrating = false;
      box.destroy();
    } }, box);
  }

  /** LP-B1: Path or Board. */
  private setView(v: 'path' | 'board' | 'book'): void {
    if (this.celebrating) return;
    this.view = v;
    if (v === 'board') this.tab = boardTab(this.tab);
    trackView(v === 'board' ? `board-${this.tab}` : v === 'book' ? `book-${this.tab}` : 'path');
    this.bagOpen = false;
    this.selected = null;
    this.render();
    this.maybePathIntro();
  }

  /** Everything: the shell, the tab bar and the panel. */
  private render(): void {
    if (this.view === 'path') return this.renderPathScreen();
    if (this.view === 'book') this.renderBookShell();
    else this.renderShell();
    this.renderTabs(false);
    this.renderPanel('none');
  }

  /**
   * LP-B1 (L1, LP-A1 mock): the one Path screen. The next real step is the biggest card, the next
   * game step is smaller, and the Tower shows where you are. Drawn in code until the mock art is OK'd.
   */
  private renderPathScreen(): void {
    this.shell.removeAll(true);
    this.tabBar.removeAll(true);
    this.underline.setVisible(false);
    if (this.panel) {
      this.tweens.killTweensOf(this.panel);
      this.panel.destroy(true);
      this.panel = null;
    }
    this.panelScroll = null;
    this.panelContent = null;
    this.renderBagLayer();
    this.ui = this.shell;
    const { width, height } = view(this);
    const L = pathLayout(width, height);
    const t = this.training;
    const level = effectiveLevel(this.profile, t);
    const pv = pathView(this.profile, t, level);
    this.ui.add(this.add.rectangle(0, 0, width, height, 0x1e1a14).setOrigin(0));
    for (let x = 0; x < width; x += 48) this.ui.add(this.add.rectangle(x, 0, 2, height, 0x2a241c).setOrigin(0));

    // Top bar: Dojo, Board, the title, and the student chip.
    const { bar } = L;
    // L10-B: Dojo, Board, Shop and Book, a little narrower so the banner keeps its room.
    // On a small phone the buttons give the banner more room, so its letters stay clear.
    const tight = bar.w < 760 ? 1 : 0;
    // Dec 15 (Jay): the old Shop button is gone from here; the Pro Shop is in town, at Action Zone.
    const bw = [PATH_BAR_W - 12 * tight, PATH_BAR_W - 12 * tight, SHOP_BUTTON_W - 12 * tight];
    const bx = (i: number) => bar.x + bw.slice(0, i).reduce((a, w) => a + w + S2, 0);
    this.button(bx(0), bar.y, bw[0], bar.h, PW.back, 0x8a5a35, TYPE.body, () => this.backToDojo());
    this.button(bx(1), bar.y, bw[1], bar.h, PW.board, 0x3a3a4a, TYPE.body, () => this.setView('board'));
    const book = this.button(bx(2), bar.y, bw[2], bar.h, BOOK_WORDS.button, 0x6b5a2a, TYPE.body, () => this.openBook('moves'));
    buttonIcon(book, addPackIcon(this, ICONS_B4_PACK, 'book', 0, 0, bar.h * 0.72));
    const chipW = Math.min(220, Math.round(bar.w * 0.26));
    const chipX = bar.x + bar.w - chipW;
    const titleL = bx(3);
    // LP-B2: the FAITH DOES banner takes the title's place; it opens the Book on Faith (L10-B).
    drawBanner(this, (o) => this.ui.add(o), { x: titleL, y: bar.y, w: chipX - titleL - S2, h: bar.h }, t, () => this.openBook('faith'));
    const chip = this.add.graphics();
    chip.fillStyle(0x221d2e).fillRoundedRect(chipX, bar.y, chipW, bar.h, RADIUS.panel);
    this.ui.add(chip);
    this.ui.add(makeStandingCharacter(this, chipX + 20, bar.y + bar.h / 2, 14, t.belt, t.stripesThisBelt, loadLook()).container);
    const stripe = t.stripesThisBelt ? `  ·  ${t.stripesThisBelt} stripe${t.stripesThisBelt > 1 ? 's' : ''}` : '';
    this.oneLine(this.text(chipX + 40, bar.y + 4, t.displayName, TYPE.body, '#f2e9d8', true), chipW - 48, TYPE.label);
    this.oneLine(this.text(chipX + 40, bar.y + 4 + TYPE.body + 3, `${t.belt.name}${stripe}`, TYPE.label, beltTextColor(t.belt.color), true), chipW - 48, 10);

    this.renderTower(L.tower, L.tierH, pv.tower);
    this.renderPathGate(L.gate);
    this.renderClassStep(L.classCard, pv.classStep);
    this.renderGameStep(L.gameCard, pv.game, level);
  }

  /** L10-B: the Book, on one of its tabs. */
  private openBook(tab: BookTab): void {
    if (this.celebrating) return;
    this.tab = tab;
    this.page = 0;
    this.setView('book');
  }

  /**
   * L10-B: the Book's frame: Back and the four tabs on one row, and the page under them using
   * the whole screen (the Journal and Faith pages need the room).
   */
  private renderBookShell(): void {
    this.shell.removeAll(true);
    this.ui = this.shell;
    const { width, height } = view(this);
    const pad = height < LEFT_FULL_H + 20 ? S2 : 12;
    this.ui.add(this.add.rectangle(0, 0, width, height, 0x1e1a14).setOrigin(0));
    for (let x = 0; x < width; x += 48) this.ui.add(this.add.rectangle(x, 0, 2, height, 0x2a241c).setOrigin(0));
    this.button(pad, pad, 96, MIN_TAP, PW.boardBack, 0x8a5a35, TYPE.body, () => this.setView('path'));
    const rx = pad + 96 + S2;
    const rw = width - rx - pad;
    this.tabBox = { rx, y: pad, tabW: (rw - 6 * (BOOK_TABS.length - 1)) / BOOK_TABS.length, h: MIN_TAP };
    const top = pad + MIN_TAP + S2;
    this.panelBox = { rx: pad, top, rw: width - 2 * pad, panelH: height - top - pad };
    this.codeFrame = woodFrame(this, pad, top, width - 2 * pad, height - top - pad);
    this.ui.add(this.codeFrame);
  }

  /** LP-B1: the Tower, one tier per belt: cleared tiers lit, yours glowing with you on it, the next in mist, the rest grey. */
  private renderTower(b: Box, tierH: number, tiers: ReturnType<typeof pathView>['tower']): void {
    this.ui.add(woodFrame(this, b.x, b.y, b.w, b.h));
    const f = BOARD.frame;
    const inner = { x: b.x + f, y: b.y + f, w: b.w - 2 * f, h: b.h - 2 * f };
    const sky = this.add.graphics();
    sky.fillStyle(0x2a3a55).fillRect(inner.x, inner.y, inner.w, inner.h);
    this.ui.add(sky);
    const visible = Math.max(1, Math.floor(inner.h / tierH));
    const current = tiers.findIndex((tr) => tr.state === 'current');
    const start = this.towerFrom === null ? towerStart(tiers.length, current, visible) : clampStart(this.towerFrom, tiers.length, visible);
    const cx = inner.x + inner.w / 2;
    const tw = inner.w - 16;
    // Art audit B3 (Jay OK Dec 12): the Blender Tower; the drawing below only if its art isn't loaded.
    const art = drawPathTower(this, inner, tierH, tiers, start, visible);
    if (art) {
      this.ui.add(art.objects);
      const cur = tiers[current];
      if (cur && current >= start && current < start + visible) {
        const bottom = inner.y + inner.h - (current - start) * tierH;
        this.ui.add(makeStandingCharacter(this, cx - art.tierW * 0.2, bottom - 12, 13, this.training.belt, this.training.stripesThisBelt, loadLook()).container);
      }
    }
    const g = this.add.graphics();
    this.ui.add(g);
    for (let i = start; i < (art ? start : Math.min(tiers.length, start + visible)); i++) {
      const tr = tiers[i];
      const bottom = inner.y + inner.h - (i - start) * tierH;
      const top = bottom - tierH;
      const lit = tr.state === 'cleared' || tr.state === 'current';
      const roof = tr.state === 'ahead' ? 0x8a8296 : hex(tr.color);
      const wall = tr.state === 'ahead' ? 0x4a4656 : 0x6b5a48;
      const a = tr.state === 'next' ? 0.55 : 1;
      if (tr.state === 'current') g.fillStyle(0xffd166, 0.25).fillRect(inner.x, top, inner.w, tierH);
      g.fillStyle(wall, a).fillRect(cx - tw * 0.36, top + 12, tw * 0.72, tierH - 18);
      // Roof and sash in the belt's colour; grey for tiers still ahead.
      g.fillStyle(roof, a).fillTriangle(cx - tw / 2, top + 14, cx + tw / 2, top + 14, cx, top + 2);
      g.fillStyle(roof, a).fillRect(cx - tw / 2, top + 10, tw, 5);
      g.fillStyle(roof, a).fillRect(cx - tw * 0.4, bottom - 8, tw * 0.8, 5);
      for (const k of [-1, 0, 1]) g.fillStyle(lit ? 0xffd166 : 0x2a2536, a).fillRoundedRect(cx + k * tw * 0.2 - 4, top + 20, 8, 14, 3);
      if (tr.state === 'next') g.fillStyle(0xf2e9d8, 0.18).fillRect(inner.x, top, inner.w, tierH);
      if (tr.state === 'current') {
        g.lineStyle(2, 0xffd166).strokeRect(inner.x + 1, top + 1, inner.w - 2, tierH - 2);
        this.ui.add(makeStandingCharacter(this, cx - tw * 0.2, bottom - 18, 13, this.training.belt, this.training.stripesThisBelt, loadLook()).container);
        g.fillStyle(0xffd166).fillCircle(cx - tw * 0.2, top + 4, 5);
      }
    }
    // Scroll the Tower a tier at a time.
    const arrow = (y: number, label: string, to: number) =>
      this.button(inner.x + inner.w - MIN_TAP, y, MIN_TAP, MIN_TAP, label, 0x3a3150, TYPE.body, () => {
        this.towerFrom = to;
        this.render();
      });
    if (start + visible < tiers.length) arrow(inner.y, '▲', start + 1);
    if (start > 0) arrow(inner.y + inner.h - MIN_TAP, '▼', start - 1);
  }

  /** LP-B1: the Gate on the Path: one lock per requirement (Defense locks show their number under a Defense bracket), the sundial and Sensei's Seal. */
  private renderPathGate(b: Box): void {
    const g = this.training.gate;
    const box = this.add.graphics();
    box.fillStyle(0x221d2e).fillRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    box.lineStyle(2, 0x3a3150).strokeRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    this.ui.add(box);
    const x = b.x + 12;
    const w = b.w - 24;
    if (!g.toBelt) {
      this.text(x, b.y + 10, PW.top, TYPE.title, '#ffd166', true, FONT, w);
      return;
    }
    const lit = this.text(x + w, b.y + 12, fill(PW.lit, { n: g.lit, m: g.locks.length }), TYPE.body, g.ready ? '#ffd166' : '#b9ad99', true).setOrigin(1, 0);
    this.oneLine(this.text(x, b.y + 10, fill(PW.gateTo, { belt: g.toBelt.name }), 18, '#f2e9d8', true, 'Georgia, serif'), w - lit.width - S2, TYPE.body);
    const sideW = Math.min(150, w * 0.3);
    const lockW = w - sideW - S2;
    const slot = lockW / Math.max(1, g.locks.length);
    const r = Math.min(PATH_LOCK_R, slot * 0.42);
    const ly = b.y + 10 + 20 + 6 + PATH_LOCK_R;
    const labelY = ly + PATH_LOCK_R + 4;
    const next = this.training.path.next?.id;
    const isDefense = (lock: RequirementStatus) => lock.name.startsWith('Self-Defense ');
    g.locks.forEach((lock, i) => {
      const lx = x + slot * (i + 0.5);
      if (lock.signedOff) {
        this.ui.add(this.add.circle(lx, ly, r + 4, 0xffd166, 0.25));
        this.ui.add(this.add.circle(lx, ly, r, 0xffd166).setStrokeStyle(2, 0xffffff, 0.8));
        this.lockIcon(lx, ly, r, 'open', () => this.text(lx, ly, '✓', r, '#14121c', true).setOrigin(0.5));
      } else if (lock.id === next) {
        this.ui.add(this.add.circle(lx, ly, r + 4, 0xffd166, 0.3));
        this.ui.add(this.add.circle(lx, ly, r, 0xf2e9d8).setStrokeStyle(3, 0xffd166));
        this.lockIcon(lx, ly, r, 'next', () => this.text(lx, ly, '🔒', r * 0.8, '#8a6a20').setOrigin(0.5));
      } else {
        this.ui.add(this.add.circle(lx, ly, r, 0x2a2536).setStrokeStyle(2, 0x6b6478));
        this.lockIcon(lx, ly, r, 'later', () => this.text(lx, ly, '🔒', r * 0.8, '#8a8296').setOrigin(0.5).setAlpha(0.6));
      }
      const name = isDefense(lock) ? lock.name.slice('Self-Defense '.length) : shortName(lock);
      this.text(lx, labelY, name, PATH_LABEL.size, lock.signedOff ? '#ffd166' : '#b9ad99', false, FONT, slot - 4).setOrigin(0.5, 0).setAlign('center').setMaxLines(PATH_LABEL.lines);
    });
    // One "Defense" bracket under each run of Defense locks.
    for (let i = 0; i < g.locks.length; i++) {
      if (!isDefense(g.locks[i])) continue;
      let j = i;
      while (j + 1 < g.locks.length && isDefense(g.locks[j + 1])) j++;
      const x0 = x + slot * i + 6;
      const x1 = x + slot * (j + 1) - 6;
      const by = labelY + PATH_LABEL.lineH + 3;
      const br = this.add.graphics().lineStyle(1, 0x8a8296);
      br.lineBetween(x0, by - 3, x0, by).lineBetween(x0, by, x1, by).lineBetween(x1, by, x1, by - 3);
      this.ui.add(br);
      this.text((x0 + x1) / 2, by + 2, PW.defense, PATH_LABEL.size, '#b9ad99', false, FONT, x1 - x0 + 8).setOrigin(0.5, 0);
      i = j;
    }
    // Divider, then the classes sundial and Sensei's Seal.
    const sx0 = x + lockW + S2;
    this.ui.add(this.add.graphics().lineStyle(1, 0x3a3150).lineBetween(sx0 - S2 / 2, ly - PATH_LOCK_R, sx0 - S2 / 2, b.y + b.h - 10));
    const half = sideW / 2;
    const dx = sx0 + half / 2;
    const dial = this.add.graphics();
    // B11 (Jay OK Dec 13): the Blender sundial, with the classes so far as a gold ring round it (code).
    const dialArt = addPackIcon(this, ICONS_B4_PACK, 'sundial', dx, ly, r * 2.3);
    if (dialArt) {
      dial.lineStyle(3, 0x2a2536, 0.9).strokeCircle(dx, ly, r + 3);
      if (g.sundial > 0) dial.lineStyle(3, 0xffd166, 1).beginPath().arc(dx, ly, r + 3, -Math.PI / 2, -Math.PI / 2 + g.sundial * Math.PI * 2).strokePath();
    } else {
      dial.fillStyle(0x2a2536).fillCircle(dx, ly, r);
      if (g.sundial > 0) dial.fillStyle(0xffd166, 0.9).slice(dx, ly, r, -Math.PI / 2, -Math.PI / 2 + g.sundial * Math.PI * 2).fillPath();
      dial.lineStyle(2, 0x6b6478).strokeCircle(dx, ly, r);
    }
    this.ui.add(dial);
    if (dialArt) this.ui.add(dialArt);
    const classes = fill(PW.classes, { n: Math.min(g.classesInRank, g.classesBeforeTest), m: g.classesBeforeTest });
    const classesT = this.text(dx, labelY, classes, PATH_LABEL.size, '#b9ad99', false, FONT, half - 2).setOrigin(0.5, 0).setAlign('center').setMaxLines(PATH_LABEL.lines);
    // Playtest Nov 22: on a small phone "Classes 1 of 24" wrapped onto two lines. A size or two smaller keeps it on
    // one line when that fits; if it still wraps, it keeps its normal size (two lines are allowed, like Test day).
    for (let size = PATH_LABEL.size - 1; classesT.getWrappedText().length > 1 && size >= PATH_LABEL.size - 2; size--) classesT.setFontSize(size);
    if (classesT.getWrappedText().length > 1) classesT.setFontSize(PATH_LABEL.size);
    const kx = sx0 + half * 1.5;
    const seal = this.add.container(kx, ly);
    if (g.sealLit) seal.add(this.add.circle(0, 0, r + 4, 0xffd166, 0.35));
    // B11 (Jay OK Dec 13): the modelled stamp (lit or not yet); the code disc and 師 are the fallback.
    const stamp = addPackIcon(this, ICONS_B4_PACK, g.sealLit ? 'seal-lit' : 'seal-dim', 0, 0, r * 2.5);
    if (stamp) seal.add(stamp);
    else {
      seal.add(this.add.circle(0, 0, r, g.sealLit ? 0xe0533d : 0x2a2536).setStrokeStyle(2, g.sealLit ? 0xffd166 : 0x6b6478));
      seal.add(this.add.text(0, 0, '師', { fontFamily: FONT, fontSize: `${Math.round(r)}px`, color: g.sealLit ? '#ffffff' : '#6b6478', fontStyle: 'bold' }).setResolution(crisp()).setOrigin(0.5));
    }
    this.ui.add(seal);
    // First time this Seal is seen lit: one pop (skipped in reduced motion) and one soft bell.
    const migrating = this.profile.sealsSeen === null;
    const ring = sealBell(this.profile, g.toBelt.id, g.sealLit);
    if (ring || migrating) writeSave(this.profile);
    if (ring) {
      sfx.seal();
      if (!reducedMotion()) {
        seal.setScale(0.9);
        this.tweens.add({ targets: seal, scale: 1, duration: MOTION.pop.ms, ease: MOTION.pop.ease });
      }
    }
    // Never shows or guesses a reason when the Seal isn't lit.
    const sealText = g.sealLit ? (g.testDate ? fill(PW.testDay, { date: shortDate(g.testDate) }) : PW.sealLit) : PW.seal;
    this.text(kx, labelY, sealText, PATH_LABEL.size, g.sealLit ? '#ffd166' : '#b9ad99', g.sealLit, FONT, half - 2).setOrigin(0.5, 0).setAlign('center').setMaxLines(PATH_LABEL.lines);
  }

  /** LP-B1: the biggest card, the next real step (core-design section 9: always visible). */
  private renderClassStep(b: Box, step: RequirementStatus | null): void {
    const card = this.add.graphics();
    card.fillStyle(0x221d2e).fillRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    card.lineStyle(3, 0xffd166, 0.7).strokeRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    this.ui.add(card);
    const x = b.x + S3;
    const w = b.w - 2 * S3;
    this.text(x, b.y + 12, PW.classLabel, TYPE.label, '#ffd166', true);
    const p = this.training.path;
    const bits: string[] = [];
    if (p.nextClassDay) bits.push(fill(PW.nextClass, { day: p.nextClassDay }));
    if (p.testDate) bits.push(fill(PW.testDay, { date: shortDate(p.testDate) }));
    const footH = bits.length ? TYPE.body + 12 : 0;
    const midY = (b.y + 12 + TYPE.label + b.y + b.h - footH) / 2;
    if (!step) {
      this.text(x, midY, PW.allDone, TYPE.title, '#5cd65c', true, FONT, w).setOrigin(0, 0.5);
    } else {
      const ir = 20;
      const ix = x + ir;
      this.ui.add(this.add.circle(ix, midY, ir + 4, 0xffd166, 0.25));
      this.ui.add(this.add.circle(ix, midY, ir, 0xf2e9d8).setStrokeStyle(3, 0xffd166));
      this.lockIcon(ix, midY, ir, 'next', () => this.text(ix, midY, '🔒', ir * 0.8, '#8a6a20').setOrigin(0.5));
      const tx = x + 2 * ir + S3;
      const tw = w - 2 * ir - S3;
      this.oneLine(this.text(tx, midY - 2, step.name, 22, '#ffffff', true).setOrigin(0, 0.5), tw, TYPE.body);
      this.oneLine(this.text(tx, midY - 16, PW.classTop, TYPE.body, '#b9ad99').setOrigin(0, 1), tw, TYPE.label);
      const under = step.catchUp ? fill(PW.catchUp, { belt: step.beltName }) : PW.classBottom;
      this.oneLine(this.text(tx, midY + 12, under, TYPE.body, step.catchUp ? '#ffd166' : '#b9ad99'), tw, TYPE.label);
    }
    if (bits.length) this.oneLine(this.text(x, b.y + b.h - 12 - TYPE.body, bits.join('   ·   '), TYPE.body, '#5cd65c', true), w, TYPE.label);
  }

  /** LP-B1: the smaller card, the next game step, the level bar and Enter the Tower. */
  private renderGameStep(b: Box, game: ReturnType<typeof pathView>['game'], level: number): void {
    const card = this.add.graphics();
    card.fillStyle(0x221d2e, 0.8).fillRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    card.lineStyle(2, 0x3a3150).strokeRoundedRect(b.x, b.y, b.w, b.h, RADIUS.panel);
    this.ui.add(card);
    const x = b.x + 12;
    const w = b.w - 24;
    let y = b.y + 12;
    this.text(x, y, PW.gameLabel, TYPE.label, '#b9ad99', true);
    y += TYPE.label + 8;
    // A small Tower picture first, then the words (LP-L1: a picture before text).
    // Art audit B3: the small Blender Tower; the three drawn roofs if its art isn't loaded.
    const towerIcon = pathTowerIcon(this, x + 16, y + 17, 40);
    if (towerIcon) this.ui.add(towerIcon);
    else {
      const icon = this.add.graphics();
      for (const [k, c] of [[0, 0xd5713a], [1, 0xf2e9d8], [2, 0xd5713a]] as const) icon.fillStyle(c).fillTriangle(x + 4 + k * 2, y + 30 - k * 10, x + 28 - k * 2, y + 30 - k * 10, x + 16, y + 22 - k * 10);
      this.ui.add(icon);
    }
    const line = game.kind === 'level' ? fill(PW.gameLevel, { n: game.level }) : game.kind === 'combo' ? fill(PW.gameCombo, { n: game.best }) : PW.gameFirstCombo;
    const words = this.text(x + 36, y, line, TYPE.body, '#f2e9d8', true, FONT, w - 36).setMaxLines(2);
    y += Math.max(36, words.height) + 6;
    const atCap = game.kind !== 'level';
    const share = atCap ? 1 : Math.min(1, this.profile.xp / xpToNext(level, this.training.belts));
    const lv = this.text(x, y, fill(PW.level, { n: level }), TYPE.label, '#f2e9d8', true);
    this.xpBar(x + lv.width + S2, y + 2, w - lv.width - S2, share, level, atCap);
    this.button(x, b.y + b.h - 12 - MIN_TAP, w, MIN_TAP, PW.enter, 0xd5713a, TYPE.body + 1, () => this.enterTower());
  }

  /** P-MENU-b: the frame (background, left column, panel box). Not the tabs or the panel contents. */
  private renderShell(): void {
    this.shell.removeAll(true);
    this.ui = this.shell;
    const { width, height } = view(this);
    // P-MENU2-SPACE: a short screen (iPhone Safari landscape with its bars, ~320 tall) can't hold
    // the full left column, so it goes compact: 8 pt edges, the level line beside the avatar, a 44 pt ENTER.
    const short = height < LEFT_FULL_H;
    const pad = short ? S2 : 16;
    const leftW = Math.min(300, width * 0.38);
    const t = this.training;

    // Nov 18 overhaul: the Equipment screen's violet night instead of the plank floor placeholder.
    this.ui.add(boardBackdrop(this, width, height));
    // The left column sits on one glass card (drawn once its height is known, behind everything in it).
    const cardAt = this.ui.length;

    // ---- left (P-MENU-c §3a): header row, character block, level + bar, buttons, the Path card
    // Header: the title and ◀ Dojo on one 44 pt row.
    const title = this.text(pad, pad + 22, 'Training Board', TYPE.heading, '#f2e9d8', true, 'Georgia, serif').setOrigin(0, 0.5);
    title.setInteractive().on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => this.tapTitle());
    title.setShadow(0, 2, '#000000', 4, true, true);
    // Nov 17: the board is a station in the Dojo, so its way back is the Dojo.
    this.button(pad + leftW - 96, pad, 96, 44, PW.back, 0x3a3150, TYPE.body, () => this.backToDojo());

    // Character block: a 64 pt row; name and belt stacked 4 pt apart, centred on the avatar.
    const rowTop = pad + 44 + S2;
    const level = effectiveLevel(this.profile, t);
    const atCap = level >= t.levelCap;
    // Q-PREMIUM-2 L3: "Level 5 of 40", not "cap 40" (a game word a child does not know).
    const levelLine = atCap ? `Level ${level}  ·  ${PW.levelTop}` : `Level ${level} of ${t.levelCap}`;
    // Compact: the stack gains the level line (and keeps the Blessing line), so the row grows to fit it.
    const blessRuns = this.profile.blessing.runs;
    const stackH = TYPE.title + S1 + TYPE.body + (blessRuns > 0 ? S1 + TYPE.label : 0) + (short ? S1 + TYPE.label + 2 : 0);
    const rowH = short ? Math.max(56, stackH + S1) : 64;
    const cy = rowTop + rowH / 2;
    // The hero stands on a lit pedestal (blue light while a Blessing is on), a little bigger than the old avatar.
    const heroR = short ? 18 : 22;
    const heroFoot = cy + heroR * 1.25;
    if (blessRuns > 0) {
      // Full fill, so the object's alpha is the alpha you see (0.25 to 0.15).
      const glow = this.add.circle(pad + 30, cy - 2, 34, 0x6fb7ff, 1).setAlpha(MOTION.breath.from);
      this.ui.add(glow);
      // P-MENU-a: a slow breath (alpha only, no scale); still with Reduced motion on.
      if (!reducedMotion()) this.tweens.add({ targets: glow, alpha: MOTION.breath.to, duration: MOTION.breath.ms, ease: 'Sine.InOut', yoyo: true, repeat: -1 });
    }
    this.ui.add(heroPedestal(this, pad + 30, heroFoot, heroR, blessRuns > 0 ? 0x9ad1ff : 0xb9a6ff));
    this.ui.add(makeStandingCharacter(this, pad + 30, heroFoot - heroR * 0.98, heroR, t.belt, t.stripesThisBelt, loadLook()).container);
    const textX = pad + 70;
    const textW = leftW - 70;
    // With a Blessing, a third 12 pt line joins the stack (keeps the column short enough for 375 pt).
    let sy = cy - stackH / 2 - 2;
    this.oneLine(this.text(textX, sy, t.displayName, TYPE.title, '#f2e9d8', true), textW, TYPE.label);
    sy += TYPE.title + S1;
    const stripeText = t.stripesThisBelt ? `  ·  ${t.stripesThisBelt} stripe${t.stripesThisBelt > 1 ? 's' : ''}` : '';
    this.oneLine(this.text(textX, sy, `${t.belt.name}${stripeText}`, TYPE.body, beltTextColor(t.belt.color), true), textW, TYPE.label);
    if (blessRuns > 0) {
      // OV-B5: counted in runs, never hours.
      const line = blessRuns === 1 ? BLESS.homeOne : blessRuns >= BLESSING.maxRuns ? BLESS.full : BLESS.home.replace('{n}', `${blessRuns}`);
      this.oneLine(this.text(textX, sy + TYPE.body + S1 + 2, `✦ ${line}`, TYPE.label, '#9ad1ff', true), textW, 10);
      sy += S1 + TYPE.label + 2;
    }
    if (short) this.oneLine(this.text(textX, sy + TYPE.body + S1 + 2, levelLine, TYPE.label, atCap ? '#ffd166' : '#b9ad99', true), textW, TYPE.label);

    // Level and experience (capped by the real belt): label and cap on one line, a 10 pt bar 8 below.
    let y = rowTop + rowH + S2;
    if (!short) {
      // A gold level medal, then "Level 5" and "of 10" beside it.
      this.ui.add(levelBadge(this, pad + 13, y + 8, 13, level, FONT));
      this.text(pad + 32, y, `Level ${level}`, TYPE.body, '#f6efe2', true);
      this.oneLine(this.text(pad + leftW, y + 1, atCap ? PW.levelTop : `of ${t.levelCap}`, TYPE.label, atCap ? '#ffd166' : GLASS.soft).setOrigin(1, 0), leftW - 100, 10);
      y += TYPE.body + 4 + S2;
    }
    const share = atCap ? 1 : Math.min(1, this.profile.xp / xpToNext(level, t.belts));
    this.xpBar(pad, y, leftW, share, level, atCap);
    y += 10 + S2;

    // Buttons: ENTER 52 tall (44 when short), Practice room 44, 8 apart.
    const enterH = short ? MIN_TAP : 52;
    // The big call to action breathes a warm glow (still with Reduced motion on).
    const enterGlow = this.add.graphics();
    enterGlow.fillStyle(0xff9a4a, 0.22).fillRoundedRect(pad - 5, y - 4, leftW + 10, enterH + 12, 16);
    this.ui.add(enterGlow);
    if (!reducedMotion()) this.tweens.add({ targets: enterGlow, alpha: 0.35, duration: 1100, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    this.button(pad, y, leftW, enterH, 'ENTER THE TOWER', 0xd5713a, 19, () => this.enterTower());
    y += enterH + S2;
    // Staff fixture list, beside Practice room so the next-step card keeps its height on a 375 pt phone.
    // One ordinary click. A beta build does not draw it (B-SAFE) and Practice room keeps the full row.
    const testW = BETA ? 0 : 96;
    this.button(pad, y, leftW - (testW && testW + S2), 44, 'Practice room', 0x3a3a4a, TYPE.body, () => this.goTo('Game', {}));
    if (!BETA) this.button(pad + leftW - testW, y, testW, MIN_TAP, 'Testing', 0x4a3f63, TYPE.body, () => this.openTesting());
    // The left column's glass card, behind the hero, level and buttons.
    const cardTop = rowTop - S1 - 4;
    this.ui.addAt(glassPanel(this, pad - S1 - 2, cardTop, leftW + 2 * S1 + 4, y + MIN_TAP + S1 + 2 - cardTop, { radius: 14 }), cardAt);

    // ---- right: tabs
    const rx = pad * 2 + leftW;
    const rw = width - rx - pad;
    const top = pad + 46;
    const panelH = height - top - pad;
    // Nov 18 overhaul: a glass panel with a gold edge instead of the wood frame.
    this.codeFrame = glassPanel(this, rx, top, rw, panelH, { gold: true, radius: 16 });
    this.ui.add(this.codeFrame);
    this.panelBox = { rx, top, rw, panelH };
    this.tabBox = { rx, y: pad, tabW: (rw - 6 * 2) / 3, h: 34 };
  }

  /** P-MENU-b: the tab buttons, and the underline slides to the picked tab (jumps with Reduced motion). */
  private renderTabs(slide: boolean): void {
    this.tabBar.removeAll(true);
    this.ui = this.tabBar;
    const { rx, y: pad, h: th } = this.tabBox;
    const tabs: Array<[Tab, string]> = this.view === 'book'
      ? BOOK_TABS.map((tab): [Tab, string] => [tab, BOOK_WORDS.tabs[tab]])
      : [
          ['run', LASTRUN_WORDS.title],
          ['gear', `Gear (${this.profile.inventory.length})`],
          ['style', TROPHY_WORDS.style],
        ];
    const tabW = this.tabBox.tabW;
    tabs.forEach(([tab, label], i) => {
      const on = this.tab === tab;
      // Nov 18 overhaul: the board's tabs are the Equipment screen's violet chips (the Book keeps its wood tabs).
      const b = button(this, { x: rx + i * (tabW + 6), y: pad, w: tabW, h: th, label, color: this.view === 'book' ? (on ? 0x4a3f63 : 0x2a2536) : on ? GLASS.violet : GLASS.violetDim, size: 14, selected: on && this.view !== 'book', labelColor: on || this.view === 'book' ? '#ffffff' : GLASS.soft, onTap: () => this.setTab(tab) }, this.ui);
      if (this.view === 'book') woodSkin(this, b, tabW, th, { dim: !on });
    });
    const i = tabs.findIndex(([tab]) => tab === this.tab);
    const ux = rx + i * (tabW + 6) + 8;
    const uy = pad + th + 3;
    this.children.bringToTop(this.underline);
    this.tweens.killTweensOf(this.underline);
    this.underline.setVisible(true).setSize(tabW - 16, 3);
    if (slide && !reducedMotion()) this.tweens.add({ targets: this.underline, x: ux, y: uy, duration: MOTION.swap.ms, ease: MOTION.swap.ease });
    else this.underline.setPosition(ux, uy);
  }

  /**
   * P-MENU-b: only the panel contents, in their own container. The old panel goes first (its
   * tweens killed), so a quick double tap can never leave two panels.
   */
  private renderPanel(change: PanelChange): void {
    if (this.panel) {
      this.tweens.killTweensOf(this.panel);
      this.panel.destroy(true);
      this.cubbySheet = null;
    }
    const panel = this.add.container(0, 0);
    this.panel = panel;
    this.ui = panel;
    const { rx, top, rw, panelH } = this.panelBox;
    this.panelFrameArt(rx, top, rw, panelH);
    // P-MENU2-SPACE: the contents get at least their minimum height; anything taller than the
    // panel scrolls inside it (sheets still go on `panel`, so they stay put).
    const content = this.add.container(0, 0);
    panel.add(content);
    this.panelContent = content;
    this.ui = content;
    const inner = panelH - 20;
    const h = Math.max(inner, this.panelMinH());
    this.runFooter = 0;
    const area = { x: rx + 10, y: top + 10, w: rw - 20, h };
    if (this.tab === 'run') this.renderRun(rx + 12, top + 10, rw - 24, h, inner);
    else if (this.tab === 'gear') this.renderGear(area.x, area.y, area.w, h);
    else if (this.tab === 'style') this.renderFightingStyle(area.x, area.y, area.w, h);
    else if (this.tab === 'moves' || this.tab === 'trophies') this.renderTrophyCase(area.x, area.y, area.w, h, this.tab);
    else if (this.tab === 'monsters') this.renderMonsters(area);
    else drawFaithPage(this, (o) => this.ui.add(o), area, this.training, this.faithPage, (p) => {
      const change = p > this.faithPage ? 'pageNext' : 'pagePrev';
      this.faithPage = p;
      this.renderPanel(change);
    });
    // Q-PREM-F6: a pinned footer (Last run's Again!) keeps the scroll window clear above it.
    this.panelScroll = this.makePanelScroll(content, h > inner ? h - inner + this.runFooter : 0, this.runFooter);
    const swap = panelSwap(change, reducedMotion());
    if (swap) {
      panel.setPosition(swap.dx, 0).setAlpha(swap.fromAlpha);
      this.tweens.add({ targets: panel, x: 0, alpha: 1, duration: swap.ms, ease: swap.ease });
    }
    this.renderBagLayer();
  }

  /**
   * P-MENU2-SPACE: the least height the tab's contents need. Only real content counts: the empty
   * Last run, Gear and the Trophy Case fit any panel.
   */
  /**
   * Grok playtest Nov 25 (B2): the last climb, unless it was played at a lower belt than the
   * student has now (a new belt starts a fresh scroll instead of showing an old climb).
   */
  private shownLastRun(): Profile['lastRun'] {
    const last = this.profile.lastRun;
    if (!last || last.summary.tutorial) return last;
    return last.summary.tier < this.training.belt.tier ? null : last;
  }

  private panelMinH(): number {
    if (this.tab === 'run') return this.shownLastRun() ? PANEL_FULL_H : 0;
    if (this.tab === 'style') return PANEL_FULL_H;
    return 0;
  }

  /**
   * P-MENU2-SPACE: lets the panel contents scroll up by `max` (masked to the panel, a thin gold
   * thumb on the right). Taps on parts scrolled out of view are switched off.
   */
  private makePanelScroll(content: Phaser.GameObjects.Container, max: number, footer = 0): { max: number; y: number; to: (y: number) => void } | null {
    const key = this.tab;
    if (key !== this.scrollKey) this.scrollY = 0;
    this.scrollKey = key;
    if (max <= 0) {
      this.scrollY = 0;
      return null;
    }
    const { rx, top, rw, panelH } = this.panelBox;
    const win = { top: top + 4, bottom: top + panelH - 4 - footer };
    const shape = this.make.graphics({}, false).fillStyle(0xffffff).fillRect(rx + 2, win.top, rw - 4, win.bottom - win.top);
    content.setMask(shape.createGeometryMask());
    content.once(Phaser.GameObjects.Events.DESTROY, () => shape.destroy());
    // The cue: a soft dark fade and a small gold chevron on a dark pill at each edge that has more beyond it,
    // and a 6 pt thumb on a faint track.
    const trackH = panelH - 24;
    const thumbH = Math.max(24, (trackH * (panelH - 20)) / (panelH - 20 + max));
    const track = this.add.rectangle(rx + rw - 8, top + 12, 6, trackH, 0x000000, 0.18).setOrigin(0.5, 0);
    const thumb = this.add.rectangle(rx + rw - 8, 0, 6, thumbH, 0xc08a2e, 0.95).setOrigin(0.5, 0);
    const cue = this.add.graphics();
    this.panel?.add([cue, track, thumb]);
    const FADE = 20;
    const drawCue = (y: number) => {
      cue.clear();
      const fx = rx + 4;
      const fw = rw - 8;
      const cx = rx + rw / 2;
      if (y > 0) {
        cue.fillGradientStyle(0x14121c, 0x14121c, 0x14121c, 0x14121c, 0.5, 0.5, 0, 0).fillRect(fx, win.top, fw, FADE);
        cue.fillStyle(0x14121c, 0.8).fillRoundedRect(cx - 14, win.top + 1, 28, 14, 7);
        cue.fillStyle(0xffd166, 0.95).lineStyle(1.5, 0x3a2618, 0.9);
        cue.fillTriangle(cx - 7, win.top + 11, cx + 7, win.top + 11, cx, win.top + 4).strokeTriangle(cx - 7, win.top + 11, cx + 7, win.top + 11, cx, win.top + 4);
      }
      if (y < max) {
        cue.fillGradientStyle(0x14121c, 0x14121c, 0x14121c, 0x14121c, 0, 0, 0.5, 0.5).fillRect(fx, win.bottom - FADE, fw, FADE);
        cue.fillStyle(0x14121c, 0.8).fillRoundedRect(cx - 14, win.bottom - 15, 28, 14, 7);
        cue.fillStyle(0xffd166, 0.95).lineStyle(1.5, 0x3a2618, 0.9);
        cue.fillTriangle(cx - 7, win.bottom - 11, cx + 7, win.bottom - 11, cx, win.bottom - 4).strokeTriangle(cx - 7, win.bottom - 11, cx + 7, win.bottom - 11, cx, win.bottom - 4);
      }
    };
    const taps: Phaser.GameObjects.GameObject[] = [];
    const walk = (list: Phaser.GameObjects.GameObject[]) => list.forEach((o) => (o instanceof Phaser.GameObjects.Container ? walk(o.list) : o.input && taps.push(o)));
    walk(content.list);
    const state = {
      max,
      y: 0,
      to: (y: number) => {
        state.y = Math.max(0, Math.min(max, y));
        this.scrollY = state.y;
        content.y = -state.y;
        thumb.y = top + 12 + ((trackH - thumbH) * state.y) / max;
        drawCue(state.y);
        // Each tap area is clipped to the visible window: a partly hidden button answers only
        // where it shows, and a touch outside the window never reaches it.
        for (const o of taps) {
          const input = o.input;
          if (!input || !(input.hitArea instanceof Phaser.Geom.Rectangle)) continue;
          const full = (o.getData('fullHit') as Phaser.Geom.Rectangle | undefined) ?? Phaser.Geom.Rectangle.Clone(input.hitArea);
          o.setData('fullHit', full);
          const b = (o as Phaser.GameObjects.Zone).getBounds();
          const visTop = Math.max(b.top, win.top);
          const visBottom = Math.min(b.bottom, win.bottom);
          const k = full.height / b.height;
          input.enabled = visBottom > visTop;
          input.hitArea.setTo(full.x, full.y + (visTop - b.top) * k, full.width, Math.max(0, visBottom - visTop) * k);
        }
      },
    };
    state.to(this.scrollY);
    return state;
  }

  /** P-MENU2-SPACE: drag (or wheel) inside the panel scrolls it; a drag of more than 8 pt cancels the press it began on. */
  private listenPanelScroll(): void {
    const inside = (p: Phaser.Input.Pointer): boolean => {
      const { rx, top, rw, panelH } = this.panelBox;
      return p.worldX >= rx && p.worldX <= rx + rw && p.worldY >= top && p.worldY <= top + panelH;
    };
    this.input.on(Phaser.Input.Events.POINTER_DOWN, (p: Phaser.Input.Pointer) => {
      this.drag = this.panelScroll && inside(p) ? { startY: p.worldY, from: this.panelScroll.y, moved: false } : null;
    });
    this.input.on(Phaser.Input.Events.POINTER_MOVE, (p: Phaser.Input.Pointer) => {
      const d = this.drag;
      if (!d || !p.isDown || !this.panelScroll || !this.panelContent) return;
      const dy = p.worldY - d.startY;
      if (!d.moved && Math.abs(dy) <= S2) return;
      if (!d.moved) {
        d.moved = true;
        // The button under the finger lets go without acting (as if the finger slid off it).
        for (const o of this.input.hitTestPointer(p)) o.emit(Phaser.Input.Events.GAMEOBJECT_POINTER_OUT, p);
      }
      this.panelScroll.to(d.from - dy);
    });
    this.input.on(Phaser.Input.Events.POINTER_UP, () => (this.drag = null));
    this.input.on(Phaser.Input.Events.POINTER_WHEEL, (p: Phaser.Input.Pointer, _o: unknown, _dx: number, dy: number) => {
      if (this.panelScroll && inside(p)) this.panelScroll.to(this.panelScroll.y + dy);
    });
  }

  /**
   * P-MENU-c: the XP bar, 10 tall, radius 5. After a run it fills from what it last showed to
   * the new value over 400 ms (Cubic.Out); with Reduced motion on it is drawn full-size at once.
   */
  private xpBar(x: number, y: number, w: number, share: number, level: number, atCap: boolean): void {
    const bg = this.add.graphics();
    bg.fillStyle(0x000000, 0.5).fillRoundedRect(x, y, w, 10, 5);
    bg.lineStyle(1, GLASS.tileLine, 0.9).strokeRoundedRect(x, y, w, 10, 5);
    const fill = this.add.graphics();
    this.ui.add([bg, fill]);
    // Nov 18 overhaul: a gold bar with a shine along its top.
    const draw = (s: number) => {
      fill.clear();
      if (s <= 0) return;
      const fw = Math.max(10, w * s);
      fill.fillStyle(atCap ? 0xffd166 : GLASS.gold).fillRoundedRect(x, y, fw, 10, 5);
      fill.fillStyle(0xffffff, 0.4).fillRoundedRect(x + 2, y + 1, Math.max(0, fw - 4), 3, 1.5);
    };
    const key = 'dojo.xpBarShown';
    let prev: { level: number; share: number } | null = null;
    try {
      prev = JSON.parse(localStorage.getItem(key) ?? 'null');
    } catch {
      prev = null;
    }
    const from = this.fromRun ? xpFillFrom(prev, { level, share }) : null;
    try {
      localStorage.setItem(key, JSON.stringify({ level, share }));
    } catch {
      /* private mode: the bar just doesn't animate */
    }
    if (from === null || reducedMotion()) {
      draw(share);
      return;
    }
    draw(from);
    const v = { s: from };
    this.tweens.add({ targets: v, s: share, duration: XP_FILL.ms, ease: XP_FILL.ease, onUpdate: () => draw(v.s) });
  }


  /**
   * P-MENU2-g: the Last run "Scroll of the Climb". A paper scroll (rolled wood ends drawn in
   * code): a banner in kind words with Bests, room chips, stat tiles that count up once per run,
   * an XP fill, the Found strip (every tile opens its sheet), "New for you"
   * (only when there is one) and a big Again! button. Positions come from lastRunLayout().
   */
  private renderRun(x: number, y: number, w: number, h: number, visibleH = h): void {
    // Nov 18 overhaul: the climb's summary sits straight on the board's glass (no paper scroll).
    const g = this.add.graphics();
    g.fillStyle(GLASS.tileDark, 0.35).fillRoundedRect(x - 4, y + 2, w + 8, h - 4, RADIUS.panel);
    this.ui.add(g);
    const last = this.shownLastRun();
    const cx0 = x + S2;
    const cy0 = y + 6 + S1;
    const cw = w - 2 * S2;
    const ch = h - 2 * (6 + S1);
    if (!last) {
      const line = this.profile.lastRun ? LASTRUN_WORDS.newBelt.replace('{belt}', this.training.belt.name) : LASTRUN_WORDS.none;
      this.text(cx0, cy0 + S2, line, TYPE.body, GLASS.ink, true, FONT, cw - 96 - S2);
      button(this, { x: cx0 + cw - 96, y: cy0, w: 96, h: MIN_TAP, label: LASTRUN_WORDS.bests, color: GLASS.tile, size: TYPE.body, onTap: () => this.openBests() }, this.ui);
      return;
    }
    const m = buildLastRun(last, playTimeText.homeHeadline);
    const L = lastRunLayout(cw, ch, m.chips.length, m.stats.length, m.found.length, visibleH - 2 * (6 + S1));
    const X = (v: number) => cx0 + v;
    const Y = (v: number) => cy0 + v;
    const count = takeCountUp(safeStore(), runId(this.profile), reducedMotion());
    this.lastRunCounted = count;
    // R-PREMIUM-b3: the level-up sound plays once per run, the moment the XP bar lands on the new level (below: the fill
    // tween's onComplete; at once with Reduced motion or when the count-up already ran for this run).
    const levelUpId = runId(this.profile);
    const levelUpSound = () => {
      if (takeLevelUpSound(safeStore(), levelUpId, m.levelsGained)) sfx.levelUp();
    };

    // Banner: the result in kind words, gold for a clear.
    const head = this.text(X(0), Y(L.banner.h / 2), m.headline, TYPE.heading, m.cleared ? '#ffd166' : GLASS.ink, true, 'Georgia, serif').setOrigin(0, 0.5);
    head.setShadow(0, 2, '#000000', 4, true, true);
    this.oneLine(head, L.banner.w, TYPE.body);
    // A short gold rule under the headline, fading out to the right.
    const rule = this.add.graphics();
    const ruleW = Math.min(L.banner.w, head.width + 30);
    for (let i = 0; i < 6; i++) rule.fillStyle(GLASS.gold, 0.8 - i * 0.13).fillRect(X(0) + (ruleW / 6) * i, Y(L.banner.h / 2) + head.height / 2 + 1, ruleW / 6, 2);
    this.ui.add(rule);
    button(this, { ...L.bests, x: X(L.bests.x), y: Y(L.bests.y), label: LASTRUN_WORDS.bests, color: GLASS.tile, size: TYPE.body, onTap: () => this.openBests() }, this.ui);

    // Room chips: grade, a drawn chest for treasure, or a mark.
    m.chips.forEach((r, i) => {
      const s = L.chip;
      const px = X(i * L.chipStep);
      const py = Y(L.chipsY);
      const color = r.grade ? GRADE_COLOR[r.grade] : '#7a5a3a';
      const chip = this.add.graphics();
      chip.fillStyle(GLASS.tileDark).fillRoundedRect(px, py, s, s, 6);
      chip.lineStyle(2, r.kind === 'treasure' && !r.grade ? 0xffd166 : Phaser.Display.Color.HexStringToColor(color).color).strokeRoundedRect(px, py, s, s, 6);
      this.ui.add(chip);
      if (r.kind === 'treasure' && !r.grade) this.ui.add(chestIcon(this, px + s / 2, py + s / 2, 0xffd166));
      else this.text(px + s / 2, py + s / 2, r.grade ?? KIND_MARK[r.kind] ?? '·', s >= 30 ? TYPE.title : TYPE.body, r.grade ? GRADE_COLOR[r.grade] : '#f2e3c4', true).setOrigin(0.5);
      if (count) {
        chip.setAlpha(0);
        this.tweens.add({ targets: chip, alpha: 1, delay: i * LASTRUN_MOTION.chipStepMs, duration: MOTION.reducedFade.ms });
      }
    });

    // Stat tiles: a big number over a 12 pt label; they count up once per run.
    const countDelay = m.chips.length * LASTRUN_MOTION.chipStepMs;
    L.tiles.forEach((b, i) => {
      const st = m.stats[i];
      // P-MENU2-i: the A-MENU2 stat tile (9-slice 16) with its icon at x 12; code tile if missing.
      // QA: short (44) tiles draw the rim at half size (k 0.25) so the label keeps 8 px inside it.
      const rim = b.h < 56 ? STAT_RIM / 2 : STAT_RIM;
      // Nov 18 overhaul: glass stat tiles drawn in code, each number in its own bright colour.
      const tileArt = null as ReturnType<typeof menu2Slice>;
      const ink = { num: STAT_INK[st.key] ?? '#fff6e6', label: GLASS.soft };
      const tg = this.add.graphics();
      tg.fillStyle(0x000000, 0.3).fillRoundedRect(X(b.x) + 1, Y(b.y) + 3, b.w, b.h, RADIUS.button);
      tg.fillStyle(GLASS.tile).fillRoundedRect(X(b.x), Y(b.y), b.w, b.h, RADIUS.button);
      tg.fillStyle(0xffffff, 0.06).fillRoundedRect(X(b.x) + 2, Y(b.y) + 2, b.w - 4, b.h * 0.42, { tl: RADIUS.button - 2, tr: RADIUS.button - 2, bl: 0, br: 0 });
      tg.lineStyle(1.5, GLASS.tileLine).strokeRoundedRect(X(b.x), Y(b.y), b.w, b.h, RADIUS.button);
      this.ui.add(tg);
      // QA: on the short art tile the number steps down to 14 so it clears the padded label.
      const big = b.h >= 56 ? TYPE.heading : tileArt ? TYPE.body : TYPE.title;
      const num = this.text(X(b.x + b.w / 2), Y(b.y + S1), st.format(count ? 0 : st.value), big, ink.num, true).setOrigin(0.5, 0);
      num.setData('stat', st.key);
      // P-MENU2-SPACE: the icon keeps 8 pt from the final number: the number slides right if the
      // tile has room (its right edge stays 8 pt inside the rim), otherwise the icon is left out.
      const iconArt = STAT_ICON[st.key];
      const is = Math.min(20, b.h / 3);
      if (iconArt && b.w >= 88) {
        const numW = num.setText(st.format(st.value)).width;
        num.setText(st.format(count ? 0 : st.value));
        const iconR = b.x + S1 + 4 + is;
        const need = iconR + S2 - (b.x + b.w / 2 - numW / 2);
        const room = b.x + b.w - rim - STAT_PAD - (b.x + b.w / 2 + numW / 2);
        if (need <= room) {
          if (need > 0) num.x += need;
          const ic = menu2Image(this, iconArt, X(b.x + S1 + 4 + is / 2), Y(b.y + S1 + TYPE.heading / 2 + 2), is, is);
          if (ic) this.ui.add(ic.setData('statIcon', st.key));
        }
      }
      // QA: on the art the label keeps 8 px inside the painted rim (bottom and sides).
      const inset = tileArt ? rim + STAT_PAD : S1 + 2;
      const lab = this.text(X(b.x + b.w / 2), Y(b.y + b.h - inset), st.label, TYPE.label, ink.label, true).setOrigin(0.5, 1);
      this.oneLine(lab, b.w - 2 * (tileArt ? rim + STAT_PAD : S2), TYPE.label);
      // Q-PREM-F10: a short tile (47 at 667x320 / 667x375) can't keep 8 px under the label and still
      // part it from the number; centre the two inside the rim, 4 px apart (number to 12 if needed).
      if (b.h < 56) {
        const r = tileArt ? rim : 2;
        let st2 = statStack(b.h, r, num.height, lab.height);
        if (!st2) { num.setFontSize(TYPE.label); st2 = statStack(b.h, r, num.height, lab.height); }
        if (st2) { num.y = Y(b.y + st2.numY); lab.setOrigin(0.5, 0); lab.y = Y(b.y + st2.labY); }
        this.ui.list.filter((o) => o.getData?.('statIcon') === st.key).forEach((o) => ((o as Phaser.GameObjects.Image).y = num.y + num.height / 2));
      }
      if (tileArt) {
        lab.setData('statLabel', st.key);
        tileArt.setData('statTile', st.key).setData('rim', rim);
      }
      if (count) {
        const v = { t: 0 };
        this.tweens.add({ targets: v, t: 1, delay: countDelay, duration: LASTRUN_MOTION.countMs, onUpdate: () => num.setText(st.format(countAt(st.value, v.t))), onComplete: () => num.setText(st.format(st.value)) });
      }
    });

    // XP fill toward the next level.
    const t = this.training;
    const level = effectiveLevel(this.profile, t);
    const atCap = level >= t.levelCap;
    const next = xpToNext(level, t.belts);
    const share = atCap ? 1 : Math.min(1, this.profile.xp / next);
    const from = m.levelsGained > 0 ? 0 : Math.max(0, share - (last.xp?.gained ?? 0) / next);
    const bar = this.add.graphics();
    this.ui.add(bar);
    // P-MENU2-i: the A-MENU2 bar (3-slice frame, fill tinted #f2c14e, gloss on top); code bar if missing.
    // QA: the rail is only 1 px taller than the bar each way, so it stays clear of the tiles above and Found / dots / New for you below.
    // QA round 2: the rail bottom stays at least 8 px above Found / dots / New for you (drawn thinner when tight).
    const railY = Y(L.bar.y) - 1;
    const railLimit = Math.min(Y(L.foundLabelY), Y(L.newLabelY)) - 8;
    const railH = Math.max(6, Math.min(L.bar.h + 2, railLimit - railY));
    // Nov 18 overhaul: the code bar (gold with a shine) on the glass, not the wood rail art.
    const frameArt = null as ReturnType<typeof menu2Slice>;
    frameArt?.setData('xpRail', true);
    const inset = (railH * 4) / 20;
    const fillH = (railH * 11) / 20;
    const fillArt = frameArt ? menu2Slice(this, 'xp-bar-fill', X(inset), railY + inset, cw - 2 * inset, fillH) : null;
    const glossArt = fillArt ? menu2Slice(this, 'xp-bar-gloss', X(inset), railY + inset, cw - 2 * inset, fillH) : null;
    if (frameArt && fillArt) {
      fillArt.setTint(atCap ? 0xffd166 : 0xf2c14e);
      this.ui.add([frameArt, fillArt, ...(glossArt ? [glossArt] : [])]);
    } else frameArt?.destroy();
    const drawBar = (s: number) => {
      if (frameArt?.active && fillArt) {
        const fw = Math.max(12, (cw - 2 * inset) * s);
        fillArt.setVisible(s > 0).setSize(fw * 2, fillArt.height);
        glossArt?.setVisible(s > 0).setSize(fw * 2, glossArt.height);
        return;
      }
      bar.clear();
      bar.fillStyle(0x000000, 0.45).fillRoundedRect(X(0), Y(L.bar.y), cw, L.bar.h, L.bar.h / 2);
      bar.lineStyle(1, GLASS.tileLine, 0.8).strokeRoundedRect(X(0), Y(L.bar.y), cw, L.bar.h, L.bar.h / 2);
      if (s > 0) {
        const fw = Math.max(L.bar.h, cw * s);
        bar.fillStyle(atCap ? 0xffd166 : GLASS.gold).fillRoundedRect(X(0), Y(L.bar.y), fw, L.bar.h, L.bar.h / 2);
        bar.fillStyle(0xffffff, 0.35).fillRoundedRect(X(0) + 2, Y(L.bar.y) + 1, Math.max(0, fw - 4), L.bar.h * 0.35, L.bar.h * 0.2);
      }
    };
    if (count) {
      drawBar(from);
      const v = { s: from };
      this.tweens.add({ targets: v, s: share, delay: countDelay + LASTRUN_MOTION.countMs, duration: LASTRUN_MOTION.fillMs, ease: XP_FILL.ease, onUpdate: () => drawBar(v.s), onComplete: levelUpSound });
    } else {
      drawBar(share);
      levelUpSound();
    }

    // Found: every item and dojo piece from this run, each a 44+ tile that opens its sheet.
    this.text(X(0), Y(L.foundLabelY), LASTRUN_WORDS.found, TYPE.label, GLASS.ink, true);
    if (!m.found.length) this.text(X(0), Y(L.found.y + S1), LASTRUN_WORDS.foundNone, TYPE.label, GLASS.soft, false, FONT, L.found.w);
    const fp = foundPage(m.found, L.foundPerPage, this.foundPageNo);
    this.foundPageNo = fp.page;
    if (L.arrows) {
      button(this, { x: X(L.found.x + L.found.w + S1), y: Y(L.found.y), w: MIN_TAP, h: MIN_TAP, label: '▶', color: GLASS.tile, size: TYPE.body, onTap: () => this.turnFound(1) }, this.ui);
      const d = pageDots(fp.pages, L.found.w + MIN_TAP - 64);
      if (d) for (let i = 0; i < fp.pages; i++) this.ui.add(this.add.circle(X(L.found.x + 64 + d.x0 + i * d.step), Y(L.foundLabelY + TYPE.label / 2 + 1), GEAR.dot / 2, i === fp.page ? GLASS.gold : GLASS.tileLine, i === fp.page ? 1 : 0.6).setData('foundDot', i));
    }
    fp.tiles.forEach((f, i) => {
      const s = L.foundTile;
      const fx = X(L.found.x + i * (s + S1));
      const fy = Y(L.found.y);
      const stroke = f.kind === 'item' ? RARITY_COLOR[f.item.rarity] : 0xffd166;
      const b = button(this, { x: fx, y: fy, w: s, h: s, label: '', color: GLASS.tileDark, size: TYPE.label, stroke, onTap: () => this.openFound(f) }, this.ui);
      b.visual.setData('found', f.kind === 'item' ? f.item.uid : f.id);
      // P-MENU2-i: the rarity found tile (52 tile in a 60 file); dojo pieces use the Rare (gold) frame.
      const foundArt = `found-tile-${f.kind === 'item' ? artRarity(f.item.rarity) : 'rare'}`;
      const fSkin = menu2Image(this, foundArt, 0, 0, (s * 60) / 52, (s * 60) / 52);
      if (fSkin) skinButton(this, b, fSkin, foundArt);
      if (f.kind === 'item') {
        const icon = addGearIcon(this, f.item, 0, 0, s - 12);
        if (icon) b.visual.add(icon);
        else b.visual.add(this.add.circle(0, 0, (s - 12) / 2, stroke, 0.8));
      } else b.visual.add(houseIcon(this, 0, 0, s - 16));
    });

    // Your Strike: the Strike in the Strike slot (shown, not picked; PB-05 adds the slots).
    if (L.perAlways > 0) {
      this.text(X(0), Y(L.alwaysLabelY), LASTRUN_WORDS.always, TYPE.label, GLASS.ink, true);
      if (!this.styleModel().always.length) this.text(X(0), Y(L.alwaysY), LASTRUN_WORDS.alwaysEmpty, TYPE.label, GLASS.soft);
      this.styleModel().always.slice(0, L.perAlways).forEach((a, i) => {
        const s = L.alwaysIcon;
        const ax = X(i * (s + S1));
        const ay = Y(L.alwaysY);
        const ag = this.add.graphics();
        ag.fillStyle(GLASS.tile, 1).fillRoundedRect(ax, ay, s, s, RADIUS.button);
        ag.lineStyle(2, 0xa8703f, 0.9).strokeRoundedRect(ax, ay, s, s, RADIUS.button);
        this.ui.add(ag);
        const icon = addIcon(this, a.id, ax + s / 2, ay + s / 2, s - 8);
        if (icon) this.ui.add(icon);
        else this.ui.add(this.add.star(ax + s / 2, ay + s / 2, 5, (s - 8) / 5, (s - 8) / 2.4, 0xffd166).setStrokeStyle(2, 0xa8703f));
      });
    }

    // New for you: the newest trophy not yet looked at, with a sparkle. Only when there is one.
    const fresh = newForYou(this.trophyCubbies(), this.profile.trophiesSeen);
    if (fresh) {
      const nc = L.newCard;
      const head = this.text(X(nc.x), Y(L.newLabelY), LASTRUN_WORDS.newForYou, TYPE.label, '#ffd166', true).setData('newLabel', true);
      const b = button(this, { x: X(nc.x), y: Y(nc.y), w: nc.w, h: nc.h, label: '', color: GLASS.violet, size: TYPE.label, stroke: 0xffd166, onTap: () => this.openNewForYou() }, this.ui);
      b.visual.setData('newForYou', fresh.id);
      const tall = nc.h >= 80;
      const is = tall ? Math.min(40, nc.h - 2 * S2 - TYPE.label - S1) : Math.min(32, nc.h - 2 * S1);
      const ix = tall ? 0 : -nc.w / 2 + S2 + is / 2;
      const iy = tall ? -nc.h / 2 + S2 + is / 2 : 0;
      const icon = fresh.icon ? addIcon(this, fresh.icon, ix, iy, is) : null;
      b.visual.add(icon ?? placeholderIcon(this, ix, iy, is, true));
      const tw = tall ? nc.w - 2 * S2 : nc.w - 3 * S2 - is;
      const label = this.add.text(tall ? 0 : ix + is / 2 + S2, tall ? iy + is / 2 + S1 : 0, fresh.short ?? fresh.name, { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#fff6e6', fontStyle: 'bold', align: tall ? 'center' : 'left', wordWrap: { width: tw } }).setResolution(crisp()).setOrigin(tall ? 0.5 : 0, tall ? 0 : 0.5);
      b.visual.add(wrapLikeCubby(label, fresh.short ?? fresh.name, tw));
      // The sparkle: three small code-drawn stars that twinkle (still with Reduced motion).
      // Q-PREM-F10: the short card has no room beside its label (and the card is flush with the
      // content's right edge), so its sparkle sits just before the heading, in the gap after Found.
      const sx0 = head.x - S1 - SPARKLE_W;
      const stars = tall ? sparkleStars(nc.w, nc.h) : headingSparkle(sx0, head.y + head.height / 2);
      stars.forEach(([sx, sy, r], i) => {
        const star = this.add.star(sx, sy, 4, r / 2.5, r, tall ? 0xfff3b0 : 0xe0a020);
        (tall ? b.visual : this.ui).add(star.setData('sparkle', true));
        if (!reducedMotion()) this.tweens.add({ targets: star, alpha: 0.25, scale: 0.7, yoyo: true, repeat: -1, duration: 700, delay: i * 230, ease: 'Sine.InOut' });
      });
    }

    // Again!: start another climb. Q-PREM-F6: pinned to the bottom of the visible panel (on the
    // panel, not the scrolling contents), so it is never cut off on a short phone.
    // The visible contents end 6 + S1 above the scroll's bottom (rod and pad, both ends), and the
    // scroll window's bottom is 4 above the panel's: so the window ends 2 * (6 + S1) - 4 below them.
    const pin = pinnedAgain(L.again, ch, visibleH - 2 * (6 + S1), 2 * (6 + S1) - 4);
    this.runFooter = pin.footer;
    const again = pin.again;
    button(this, { ...again, x: X(again.x), y: Y(again.y), label: LASTRUN_WORDS.again, color: 0xd5713a, size: TYPE.title, onTap: () => this.enterTower() }, this.panel ?? this.ui);
  }

  private turnFound(by: number): void {
    this.foundPageNo += by;
    this.renderPanel('none');
  }

  /** A found tile: an item still in the bag opens its Gear sheet; anything else opens a small sheet here. */
  openFound(f: FoundTile): void {
    if (f.kind === 'item' && this.profile.inventory.some((it) => it.uid === f.item.uid)) {
      // Nov 17: items open the Equipment screen, with this item's card up.
      this.openEquipment(f.item.uid);
      return;
    }
    if (f.kind === 'item') this.openRunSheet(f.item.name, [[`${rarityName(f.item.rarity)} ${SLOT_NAME[f.item.slot]}`, css(RARITY_COLOR[f.item.rarity]), true], [describeItem(f.item), '#5a3e28', false], [LASTRUN_WORDS.notInBag, '#7a5a3a', false]]);
    else this.openRunSheet(decorationDef(CONTENT.dojo, f.id).name, [[LASTRUN_WORDS.forDojo, '#a0522d', true]]);
  }

  /** "New for you": opens the Book where the trophy sits; its unlock moment plays there and it is marked seen. */
  private openNewForYou(): void {
    const fresh = newForYou(this.trophyCubbies(), this.profile.trophiesSeen);
    this.openBook(fresh?.shelf === 'stripes' ? 'trophies' : 'moves');
  }

  /** The Bests sheet: the student's own bests only (no comparing, no streaks). */
  private openBests(): void {
    const rows = lastRunBests(this.profile.bests, this.profile.lastRun?.newBests ?? [], showGrades(activeDifficulty(this.profile, this.training.belt.tier)));
    this.openRunSheet(LASTRUN_WORDS.bestsTitle, [[LASTRUN_WORDS.bestsLine, '#7a5a3a', false], ...rows.map((r): [string, string, boolean] => [`${r.name}: ${r.value}${r.isNew ? `   ${LASTRUN_WORDS.bestNew}` : ''}`, r.isNew ? '#a0522d' : WOOD.ink, r.isNew])]);
  }

  /** A paper sheet over the panel (like the cubby sheet): a title, lines, and Close. */
  private openRunSheet(title: string, lines: Array<[string, string, boolean]>): void {
    this.closeCubby(true);
    const { rx, top, rw, panelH } = this.panelBox;
    const f = BOARD.frame;
    const sheet = this.add.container(0, 0);
    this.cubbySheet = sheet;
    const prevUi = this.ui;
    const dim = this.add.rectangle(rx + f, top + f, rw - 2 * f, panelH - 2 * f, 0x000000, 0.45).setOrigin(0).setInteractive();
    dim.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => this.closeCubby());
    sheet.add(dim);
    const pad = S3;
    const sw = rw - 2 * f;
    const sx = rx + f;
    const sh = Math.min(panelH - 2 * f, pad + TYPE.title + S2 + lines.length * (TYPE.body + 6) + S2 + MIN_TAP + pad);
    const sy = top + panelH - f - sh;
    const body = this.add.container(0, 0);
    sheet.add(body);
    this.ui = body;
    const bg = this.add.graphics();
    bg.fillStyle(WOOD.paper).fillRoundedRect(sx, sy, sw, sh, RADIUS.panel);
    bg.lineStyle(3, 0xffd166).strokeRoundedRect(sx, sy, sw, sh, RADIUS.panel);
    bg.setInteractive(new Phaser.Geom.Rectangle(sx, sy, sw, sh), Phaser.Geom.Rectangle.Contains);
    body.add(bg);
    let ty = sy + pad;
    this.oneLine(this.text(sx + pad, ty, title, TYPE.title, WOOD.ink, true), sw - 2 * pad, TYPE.body);
    ty += TYPE.title + S2;
    for (const [str, color, bold] of lines) {
      this.oneLine(this.text(sx + pad, ty, str, TYPE.body, color, bold), sw - 2 * pad, TYPE.label);
      ty += TYPE.body + 6;
    }
    woodSkin(this, button(this, { x: sx + sw - pad - 96, y: sy + sh - pad - MIN_TAP, w: 96, h: MIN_TAP, label: LASTRUN_WORDS.close, color: WOOD.switchOn, size: TYPE.body, onTap: () => this.closeCubby() }, body), 96, MIN_TAP);
    this.ui = prevUi;
    this.panel?.add(sheet);
    if (reducedMotion()) {
      sheet.setAlpha(0);
      this.tweens.add({ targets: sheet, alpha: 1, duration: MOTION.reducedFade.ms });
    } else {
      body.setY(sh);
      dim.setAlpha(0);
      this.tweens.add({ targets: body, y: 0, duration: MOTION.sheet.ms, ease: MOTION.sheet.ease });
      this.tweens.add({ targets: dim, alpha: 1, duration: MOTION.sheet.ms });
    }
  }

  /** L10-B: the Book's Monsters tab: the Monster Journal, once Sensei has shown it (Welcome Week). */
  private renderMonsters(area: { x: number; y: number; w: number; h: number }): void {
    if (!this.journalOpen()) {
      this.text(area.x + area.w / 2, area.y + S3, BOOK_WORDS.monstersLater, TYPE.body, '#f2e3c4', false, FONT, area.w - 2 * S3).setOrigin(0.5, 0).setAlign('center');
      return;
    }
    drawMonsterJournal(this, this.ui, area, this.profile.monsterJournal, this.profile.decorEarning.given);
  }

  private journalOpen(): boolean {
    return this.training.tier >= CONTENT.named.rules.minBeltTier && isOpen(this.profile, this.training, 'journal');
  }

  /**
   * PB-05: Fighting Style. Five slot kinds (Stance, Virtue, Strike, Kata, Self-defense), one card
   * each, then a tray. Tap a card, then a pick. Trophy Case cubbies are not drawn here.
   */
  private renderFightingStyle(x: number, y: number, w: number, h: number): void {
    if (this.profile.styleSeen === null) {
      const probe = buildStyle(this.training, CONTENT.abilities, this.profile.loadout, this.profile.grandfatheredStances);
      const ids = (['stance', 'virtue', 'strike', 'kata', 'defense'] as const).flatMap((s) => probe.trays[s].filter((p) => p.earned).map((p) => p.id));
      this.profile.styleSeen = [...new Set(ids)];
      writeSave(this.profile);
    }
    const m = this.styleModel();
    // Help waits while the slot note is up, so it is not marked seen unseen.
    if (m.help && !this.styleHelpUsed && !m.note) {
      this.styleHelpUsed = true;
      if (!m.help.yielded) {
        this.styleHelpLine = m.help.line;
        this.profile.styleHelpSeen = [...this.profile.styleHelpSeen, m.help.id];
        writeSave(this.profile);
      }
    }
    const wordsOf = (['stance', 'virtue', 'strike', 'kata', 'defense'] as const).flatMap((s) => m.trays[s].map((p) => p.name));
    const widest = Math.max(MIN_TAP, ...wordsOf.flatMap((name) => name.split(/\s+|(?<=-)/)).map((word) => {
      const probe = this.add.text(0, 0, word, { fontFamily: FONT, fontSize: `${TYPE.label}px`, fontStyle: 'bold' });
      const wd = probe.width; probe.destroy(); return wd;
    }));
    const tileMin = Math.ceil(widest) + 2 * TROPHY_UI.cubbyPadX + TROPHY_UI.stroke;
    const L = styleScreenLayout(w, h, m.cards.map((c) => ({ slot: c.slot, index: c.index, locked: c.locked !== null })), m.note !== null);
    const ink = WOOD.ink;
    const open = this.styleSlot === null ? null : m.cards.find((c) => c.slot === this.styleSlot) ?? null;

    const showTray = open !== null && open.locked === null && this.styleSlot !== null;
    if (showTray && this.styleSlot) {
      const picks = m.trays[this.styleSlot];
      // Page by how many tiles fit the full row. Arrows sit on the line above, so a tile is not squeezed under 44.
      const fit = trayPaging(L.tray.w, tileMin, 0);
      const pages = Math.max(1, Math.ceil(picks.length / fit.perPage));
      const tp = { ...fit, pages, arrows: pages > 1, tilesX: 0 };
      this.trayPageNo = Math.max(0, Math.min(tp.pages - 1, this.trayPageNo));
      const tray = trayPage(picks, tp, this.trayPageNo);
      const ty = y + L.tray.y;
      for (const d of trayDots(tp.pages, this.trayPageNo, L.leftW)) this.ui.add(this.add.circle(x + L.preview.x + d.x, y + L.preview.y + L.preview.h + S2 / 2, 3, d.on ? 0xffd166 : GLASS.tileLine, d.on ? 1 : 0.35).setData('trayDot', d.on));
      if (tp.arrows) {
        button(this, { x: x + L.preview.x, y: y + L.preview.y, w: MIN_TAP, h: L.preview.h, label: '◀', color: GLASS.violetDim, size: 15, disabled: this.trayPageNo === 0, onTap: () => this.turnTray(-1) }, this.ui).visual.setData('trayArrow', 'back');
        button(this, { x: x + L.preview.x + MIN_TAP + S2, y: y + L.preview.y, w: MIN_TAP, h: L.preview.h, label: '▶', color: GLASS.violetDim, size: 15, disabled: this.trayPageNo >= tp.pages - 1, onTap: () => this.turnTray(1) }, this.ui).visual.setData('trayArrow', 'next');
      }
      const room = L.tray.w;
      const tx0 = x + L.tray.x + (room - (tray.length * tp.tileW + (tray.length - 1) * S2)) / 2;
      const equipped = new Set(open.pick ? [open.pick.id] : []);
      tray.forEach((p, i) => {
        const btn = button(this, {
          x: tx0 + i * (tp.tileW + S2), y: ty, w: tp.tileW, h: L.tray.h,
          label: p.name, labelWrap: cubbyTextW(tp.tileW), size: TYPE.label,
          color: p.earned && !p.comingLater ? GLASS.violet : GLASS.tileDark, labelColor: p.earned && !p.comingLater ? '#fff6e6' : GLASS.soft,
          stroke: GLASS.tileLine, selected: equipped.has(p.id),
          onTap: () => (p.earned && !p.comingLater ? this.equipStyle(p) : this.commitStyle(applyStyleTap(this.styleSession(), { kind: 'pick', id: p.id }, this.training, CONTENT.abilities, this.profile.grandfatheredStances))),
        }, this.ui);
        btn.visual.setData('stylePick', p.id);
        const tile = btn.visual.list[2] as Phaser.GameObjects.Text;
        wrapLikeCubby(tile, p.name, cubbyTextW(tp.tileW));
      });
    }

    m.cards.forEach((card, i) => {
      const box = L.cards[i];
      if (!box) return;
      const on = open?.slot === card.slot && open.index === card.index;
      const b = button(this, {
        x: x + box.x, y: y + box.y, w: box.w, h: box.h, label: '',
        color: GLASS.tile, size: TYPE.label, selected: on, stroke: GLASS.tileLine,
        onTap: () => this.pickSlot(card.slot, card.index),
      }, this.ui);
      const v = b.visual.setData('styleKey', `${card.slot}:${card.index}`).setData('styleSlot', card.slot);
      const top = -box.h / 2;
      const icon = Math.max(24, Math.min(L.icon, box.h - TYPE.label * 2 - 14));
      const iy = top + 4 + icon / 2;
      // Three Powers: the self-defense card shows its power's B11 picture (Jay OK Dec 13) with the level pips.
      const iconId = card.locked ? 'lock' : card.slot === 'defense' ? '' : card.slot === 'kata' ? 'kata' : card.pick?.id ?? '';
      // B15 (Jay OK Dec 13): the Stance and Virtue cards' modelled pictures replace the 👣 and ✦ glyphs.
      const styleArt = card.slot === 'stance' || card.slot === 'virtue' ? `style-${card.slot}` : '';
      const picId = styleArt && !card.locked ? styleArt : iconId;
      const img = picId ? addSlotIcon(this, picId, 0, iy, icon) : card.slot === 'defense' ? addPackIcon(this, ICONS_B4_PACK, DEFENSE_ICON[card.pick?.id ?? ''] ?? 'defense', 0, iy, icon) : null;
      if (img) v.add(img);
      else if (card.slot === 'stance' || card.slot === 'virtue') {
        const glyphR = Math.min(16, icon / 2);
        v.add(this.add.circle(0, iy, glyphR, BOARD_PAPER, 0.95).setStrokeStyle(3, 0xffd166, on ? 1 : 0.7));
        v.add(this.add.text(0, iy, STYLE_WORDS.glyphs[card.slot], { fontFamily: FONT, fontSize: `${Math.round(glyphR)}px`, color: ink }).setOrigin(0.5).setResolution(crisp()));
      } else {
        const g = this.add.graphics();
        g.fillStyle(BOARD_PAPER, 1).fillCircle(0, iy, icon / 2 - 3);
        g.lineStyle(3, 0xa8703f, 1).strokeCircle(0, iy, icon / 2 - 3);
        v.add(g);
      }
      // Three Powers: five small pips for the self-defense power's level (placeholder look).
      const level = card.slot === 'defense' && !card.locked ? card.pick?.level ?? 0 : 0;
      if (level > 0) {
        const pips = this.add.graphics().setData('levelPips', level);
        drawLevelPips(pips, 0, iy, icon / 2 - 3, level);
        v.add(pips);
      }
      // The slot word is always there. The pick's name is added only when it fits on one line,
      // so a long name is not cut in half. The full line stays on the right when the card is open.
      const under = iy + icon / 2 + 2;
      const slotLabel = this.add.text(0, under, card.label.toUpperCase(), { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#f2e3c4', fontStyle: 'bold', align: 'center' }).setOrigin(0.5, 0).setResolution(crisp());
      v.add(slotLabel);
      const name = card.locked ?? card.pick?.name ?? '';
      if (name) {
        const probe = this.add.text(0, 0, name, { fontFamily: FONT, fontSize: `${TYPE.label}px`, fontStyle: 'bold' });
        const fits = probe.width <= box.w - 2 * S2 && slotLabel.y + slotLabel.height + TYPE.label <= box.h / 2 - 2;
        probe.destroy();
        if (fits) v.add(this.add.text(0, slotLabel.y + slotLabel.height, name, { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#fff6e6', fontStyle: 'bold', align: 'center' }).setOrigin(0.5, 0).setResolution(crisp()));
      }
      if (card.newDot) {
        const dot = this.add.circle(box.w / 2 - 8, top + 8, 5, 0xffd166).setData('newDot', true);
        v.add(dot);
        if (!reducedMotion()) this.tweens.add({ targets: dot, alpha: 0.35, yoyo: true, repeat: -1, duration: 700 });
      }
    });

    const paging = showTray && this.styleSlot ? m.trays[this.styleSlot].length > trayPaging(L.tray.w, tileMin, 0).perPage : false;
    const arrowW = paging ? MIN_TAP + S2 + MIN_TAP + S2 : 0;
    // The one-time note uses this row while no card is open. An extra row of its own fell past the wood.
    const noteUp = !!(L.note && m.note) && open === null;
    // OV-B1: the Sensei's Pick switch shares the row when nothing is open. Hidden on Guided (OV-L1 section 4).
    const pickW = 150;
    const pickSwitch = !noteUp && open === null && activeDifficulty(this.profile, this.training.belt.tier) !== 'guided';
    const previewX = L.preview.x + arrowW;
    const previewW = L.preview.w - arrowW - (pickSwitch ? pickW + S2 : 0) - S2;
    let preview = this.styleHelpLine && !this.styleFocus ? this.styleHelpLine : STYLE_WORDS.hint;
    if (this.styleFocus && this.styleSlot) {
      const picked = m.trays[this.styleSlot].find((p) => p.id === this.styleFocus);
      if (picked) preview = picked.line;
    } else if (open?.locked) preview = open.locked;
    else if (open?.pick) preview = open.pick.line;
    else if (open?.slot === 'kata') preview = STYLE_WORDS.emptyKata;
    else if (open?.slot === 'defense') preview = STYLE_WORDS.emptyDefense;
    if (!noteUp) {
      const pt = this.text(x + previewX, y + L.preview.y + S1, preview, TYPE.label, '#f2e3c4', false, FONT, Math.max(MIN_TAP, previewW)).setData('styleLine', preview);
      balanceWrap(pt, Math.max(MIN_TAP, previewW));
      if (this.styleHelpLine && preview === this.styleHelpLine) pt.setData('styleHelp', true);
    }
    if (pickSwitch) {
      const on = this.profile.senseiPick;
      const sw = button(this, { x: x + L.preview.x + L.preview.w - pickW, y: y + L.preview.y, w: pickW, h: Math.max(MIN_TAP, L.preview.h), label: on ? STYLE_WORDS.senseiPick.on : STYLE_WORDS.senseiPick.off, color: on ? GLASS.violet : GLASS.violetDim, size: TYPE.label, selected: on, onTap: () => {
        this.profile.senseiPick = !on;
        writeSave(this.profile);
        this.renderPanel('none');
      } }, this.ui);
      sw.visual.setData('senseiPick', on);
    }
    if (noteUp && L.note && m.note) {
      this.text(x + L.note.x, y + L.note.y + S1, m.note, TYPE.label, '#f2e3c4', false, FONT, L.note.w - 88).setData('slotNote', true);
      // Same white-on-gold pair as the switch (4.15:1). The frame brown is the fill; the label stays white.
      button(this, { x: x + L.note.x + L.note.w - 80, y: y + L.note.y, w: 72, h: MIN_TAP, label: STYLE_WORDS.gotIt, color: GLASS.violet, size: TYPE.label, onTap: () => { dismissSlotNote(this.profile); writeSave(this.profile); this.renderPanel('none'); } }, this.ui);
    }
  }

  private styleSession(): StyleSession {
    return { loadout: this.profile.loadout, open: this.styleSlot ? { slot: this.styleSlot, index: this.styleSealIndex } : null, swap: null, focus: this.styleFocus };
  }

  private styleModel(): StyleModel {
    return buildStyle(this.training, CONTENT.abilities, this.profile.loadout, this.profile.grandfatheredStances, {
      seen: this.profile.styleSeen, showNote: this.profile.showSlotNote, helpSeen: this.profile.styleHelpSeen,
      helpUsed: this.styleHelpUsed, triggers: this.tab === 'style' && !this.styleHelpUsed ? this.styleTriggers : [],
    });
  }

  /** Apply one Fighting Style tap and save when the loadout changed. */
  private commitStyle(r: ReturnType<typeof applyStyleTap>): void {
    const prev = `${this.styleSlot ?? ''}:${this.styleSealIndex}`;
    this.styleSlot = r.session.open?.slot ?? null;
    this.styleSealIndex = r.session.open?.index ?? 0;
    if (`${this.styleSlot ?? ''}:${this.styleSealIndex}` !== prev) this.trayPageNo = 0;
    this.styleFocus = r.session.focus;
    if (r.save) {
      const next = r.session.loadout;
      if (next !== this.profile.loadout) {
        this.profile.loadout = next;
        writeSave(this.profile);
      }
    }
    if (r.seenIds.length && this.profile.styleSeen) {
      const add = r.seenIds.filter((id) => !this.profile.styleSeen!.includes(id));
      if (add.length) { this.profile.styleSeen = [...this.profile.styleSeen, ...add]; writeSave(this.profile); }
    }
    if (!this.styleHelpUsed && r.triggers.length) this.styleTriggers = r.triggers;
    this.renderPanel('none');
    if (r.sheet) this.openStylePick(r.sheet);
    if (!r.save || reducedMotion()) return;
    const key = this.styleSlot ? `${this.styleSlot}:${this.styleSealIndex}` : '';
    const card = this.panelContent?.list.find((c) => c instanceof Phaser.GameObjects.Container && (c as Phaser.GameObjects.Container).getData?.('styleKey') === key);
    if (card) this.tweens.add({ targets: card, scale: 1.06, duration: MOTION.pop.ms / 2, yoyo: true, ease: 'Sine.Out' });
  }

  /** Tap 1: choose the slot. */
  pickSlot(slot: StyleSlot, index = 0): void {
    this.commitStyle(applyStyleTap(this.styleSession(), { kind: 'card', slot, index }, this.training, CONTENT.abilities, this.profile.grandfatheredStances));
  }

  /** Tap 2: put an earned pick in the chosen slot. Saved at once, so it survives a restart. */
  equipStyle(p: StylePick): void {
    if (p.slot !== 'stance' && p.slot !== 'virtue') {
      this.commitStyle(applyStyleTap(this.styleSession(), { kind: 'pick', id: p.id }, this.training, CONTENT.abilities, this.profile.grandfatheredStances));
      return;
    }
    if (!this.styleSlot) return;
    const next = equipPick(this.profile.loadout, this.styleSlot, p);
    if (next === this.profile.loadout) return;
    this.profile.loadout = next;
    writeSave(this.profile);
    this.renderPanel('none');
    // The slot card pops 1 -> 1.06 -> 1 (Reduced motion: no scale).
    if (reducedMotion()) return;
    const card = this.panelContent?.list.find((c) => c instanceof Phaser.GameObjects.Container && (c as Phaser.GameObjects.Container).getData?.('styleSlot') === this.styleSlot);
    if (card) this.tweens.add({ targets: card, scale: 1.06, duration: MOTION.pop.ms / 2, yoyo: true, ease: 'Sine.Out' });
  }

  /** A not-yet pick: its sheet says "Ask Sensei about this one" (D3). Lock stays on the card. */
  private openStylePick(p: StylePick): void {
    if (p.comingLater) return;
    const fromCase = p.requirementId ? this.trophyCubbies().find((c) => c.id === p.requirementId) : undefined;
    // R-STANCE-d2: the stance's icon if the set has one; otherwise no empty circle (no new art).
    this.openCubby(fromCase ?? { id: p.id, shelf: 'stripes', name: p.name, earned: false, icon: p.id, hideBlankIcon: true, effect: p.line, status: STYLE_WORDS.askSensei });
  }

  /** Screenshot/test hook: tap tray item i in the chosen slot. */
  /** B-POLISH-2: page the tray. */
  turnTray(by: number): void {
    this.trayPageNo += by;
    this.renderPanel('none');
  }

  tapStyleTile(i: number): void {
    if (!this.styleSlot) return;
    const p = this.styleModel().trays[this.styleSlot][i];
    if (p) (p.earned && !p.comingLater ? this.equipStyle(p) : this.openStylePick(p));
  }


  /**
   * P-MENU2-b: the Trophy Case. A belt ribbon, then shelves of cubbies (earned: wood card and
   * Sensei's seal; not yet: paper card, lantern and "Learn this at the dojo"), pages as dots.
   * No locks, no counts. Tapping a cubby opens its detail sheet.
   */
  private renderTrophyCase(x: number, y: number, w: number, h: number, tab: 'moves' | 'trophies'): void {
    const L = trophyLayout(w, h);
    this.beltRibbon(x, y, w, L.ribbonH);
    const cubbies = tabCubbies(this.bookCubbies(), tab);
    const pages = trophyPages(shelfRows(cubbies, L.perRow), L.rowsPerPage);
    this.trophyPages = pages.length;
    this.page = Math.min(this.page, pages.length - 1);
    const top = y + L.ribbonH + (L.sideArrows ? S1 : S2);
    // Centre the grid (full rows) so the shelves sit square in the frame.
    const sx = x + L.shelfX + Math.max(0, Math.floor((L.shelfW - (L.perRow * (L.cubby + BOARD.cubby.gap) - BOARD.cubby.gap)) / 2));
    // P-MENU2-c: cubbies on this page earned since the last look play their unlock moment once.
    const shown = pages[this.page].flatMap((r) => r.segments.flatMap((sg) => sg.cubbies)).filter((c) => c.earned).map((c) => c.id);
    const migrating = this.profile.trophiesSeen === null;
    // Lessons and monster trophies have no unlock moment (they were never Trophy Case cubbies).
    const moments = new Set(this.trophyCubbies().map((c) => c.id));
    const fresh = newTrophies(this.profile, cubbies.filter((c) => c.earned && moments.has(c.id)).map((c) => c.id), shown.filter((id) => moments.has(id)));
    if (fresh.length || migrating) writeSave(this.profile);
    if (fresh.length) sfx.seal();
    const nextId = cubbies.find((c) => !c.earned)?.id;
    let ry = top;
    if (cubbies.length === 0) this.text(x + w / 2, ry + S3, TROPHY_WORDS.empty, TYPE.body, '#f2e3c4', false, FONT, w).setOrigin(0.5, 0).setAlign('center');
    for (const [ri, row] of pages[this.page].entries()) {
      const cy = ry + TYPE.label + 4;
      const step = L.cubby + BOARD.cubby.gap;
      let slot = 0;
      for (const seg of row.segments) {
        if (!seg.cont || ri === 0) this.oneLine(this.text(sx + slot * step, ry, seg.title, TYPE.label, '#e8c48a', true), seg.cubbies.length * step - BOARD.cubby.gap, 10);
        slot += seg.cubbies.length;
      }
      const rowCubbies = row.segments.flatMap((seg) => seg.cubbies);
      // P-MENU2-i: the shelf plank the cubbies stand on (their bottoms sit 4 px down into it). Art only.
      const plank = menu2Slice(this, 'shelf-plank', sx - S1, cy + L.cubby - 4, rowCubbies.length * step - BOARD.cubby.gap + 2 * S1, 20);
      if (plank) this.ui.add(plank);
      rowCubbies.forEach((c, i) => this.cubby(sx + i * step, cy, L.cubby, c, fresh.includes(c.id), c.id === nextId));
      ry += L.rowH;
    }
    if (pages.length <= 1) return;
    if (!L.sideArrows) {
      this.trophyPager(x, y + h - L.pagerH, w, pages.length);
      return;
    }
    // 2-row pages: ◀ ▶ centred on the shelves, dots in the slim strip below.
    const midY = top + (L.rowsPerPage * L.rowH) / 2 - MIN_TAP / 2;
    woodSkin(this, this.button(x, midY, MIN_TAP, MIN_TAP, '◀', WOOD.switchOff, 15, () => this.turn(-1)), MIN_TAP, MIN_TAP);
    woodSkin(this, this.button(x + w - MIN_TAP, midY, MIN_TAP, MIN_TAP, '▶', WOOD.switchOff, 15, () => this.turn(1)), MIN_TAP, MIN_TAP);
    this.pageDotsRow(x + L.shelfX, y + h - L.pagerH / 2, L.shelfW, pages.length);
  }

  /** L10-B: every cubby on the Book's shelves (the Trophy Case's, the lessons seen, the monster trophies). */
  private bookCubbies(): Cubby[] {
    const p = this.profile;
    return bookCubbies({
      cubbies: this.trophyCubbies(),
      lessons: scrollLessons(LESSONS, p.lessons),
      scrollOpen: isOpen(p, this.training, 'scroll'),
      lessonTitle,
      kinds: journalKinds(CONTENT, p.decorEarning.given),
      journalOpen: this.journalOpen(),
      monsterName: (k) => CONTENT.enemies[k.monster]?.shortName ?? k.trophy.name,
      unknown: CONTENT.named.journalUnknown,
    });
  }

  /** P-MENU2-b: the Trophy Case cubbies for this student. */
  private trophyCubbies(): Cubby[] {
    const t = this.training;
    return buildCubbies({
      abilities: t.abilities,
      virtues: t.virtues,
      beltName: (id) => t.belts.find((b) => b.id === id)?.name ?? id,
      virtueName: (v) => virtueTitle(v),
      virtueEffect: (v) => describeVirtue(virtueSetupFor(v), v.def.text),
      kataLine: (id) => {
        const k = KATAS.get(id);
        return k ? kataArrows(k) : undefined;
      },
      // Three Powers: each self-defense trophy names the power its family gives (Seal stages are no longer shown).
      sealStage: (n: number) => {
        const power = CONTENT.abilities.defensePowers.find((d) => d.techniques.includes(n));
        return power ? fill(STYLE_WORDS.trophyPower, { name: power.name }) : undefined;
      },
    });
  }

  /** P-MENU2-b: one knot per belt. Earned in full colour, the current one glows with its stripes, future ones are a paper outline. */
  private beltRibbon(x: number, y: number, w: number, rh: number): void {
    const t = this.training;
    const n = t.belts.length;
    const cur = t.belts.findIndex((b) => b.id === t.belt.id);
    const g = this.add.graphics();
    g.fillStyle(WOOD.frameDark, 0.6).fillRoundedRect(x, y, w, rh, RADIUS.button);
    const slot = (w - S2) / Math.max(1, n);
    const kw = Math.min(40, slot - 4);
    const kh = 16;
    const ky = y + (rh - kh) / 2;
    this.ui.add(g);
    // P-MENU2-i: the belt cord and layered knots (README order); code-drawn knots if the art is missing.
    const ks = Math.min(40, slot, rh + 8);
    if (hasMenu2(this, 'belt-knot-band') && hasMenu2(this, 'belt-knot-rim')) {
      const cord = menu2Slice(this, 'belt-cord', x + S1, y + rh / 2 - 10, w - S2, 20);
      if (cord) this.ui.add(cord);
      t.belts.forEach((b, i) => {
        const kx = x + S1 + i * slot + slot / 2;
        const ky2 = y + rh / 2;
        const future = i > cur;
        const knot = this.add.container(kx, ky2).setAlpha(future ? 0.4 : 1);
        if (i === cur) knot.add(this.add.circle(0, 0, ks / 2, 0xffd166, 0.3));
        const layer = (name: string, tint?: number, alpha = 1) => {
          const im = menu2Image(this, name, 0, 0, ks, ks);
          if (!im) return;
          if (tint !== undefined) im.setTint(tint);
          knot.add(im.setAlpha(alpha));
        };
        layer('belt-knot-shadow');
        layer('belt-knot-band', future ? WOOD.paper : hex(b.color));
        if (!future && b.color2) layer('belt-knot-center', hex(b.color2));
        layer('belt-knot-sheen', undefined, !future && !b.color2 && isBlack(hex(b.color)) ? 1 : 0.25);
        layer('belt-knot-rim');
        if (i === cur) for (let s = 0; s < t.stripesThisBelt; s++) knot.add(this.add.rectangle(ks / 2 - 6 - s * 5, 0, 3, kh - 4, 0x222222));
        this.ui.add(knot);
      });
      return;
    }
    t.belts.forEach((b, i) => {
      const kx = x + S1 + i * slot + (slot - kw) / 2;
      if (i > cur) {
        g.lineStyle(1.5, WOOD.paper, 0.45).strokeRoundedRect(kx, ky, kw, kh, 4);
        return;
      }
      if (i === cur) g.fillStyle(0xffd166, 0.3).fillRoundedRect(kx - 3, ky - 3, kw + 6, kh + 6, 6);
      g.fillStyle(hex(b.color)).fillRoundedRect(kx, ky, kw, kh, 4);
      if (b.color2) g.fillStyle(hex(b.color2)).fillRect(kx, ky + kh / 2 - 2, kw, 4);
      g.lineStyle(1, 0x000000, 0.35).strokeRoundedRect(kx, ky, kw, kh, 4);
      if (i === cur) for (let s = 0; s < t.stripesThisBelt; s++) g.fillStyle(0x222222).fillRect(kx + kw - 6 - s * 5, ky + 2, 3, kh - 4);
    });
  }

  /** B-POLISH-2: a cubby's label, wrapped to the padded inner width (after its 2 px stroke). */
  private cubbyLabel(c: Cubby, size: number): Phaser.GameObjects.Text {
    const tw = cubbyTextW(size);
    const label = c.earned ? (c.short ?? c.name) : (c.notYet ?? TROPHY_WORDS.notYet);
    const txt = this.add
      .text(0, 0, label, { fontFamily: FONT, fontSize: `${c.earned ? (size >= 112 ? TYPE.body : TYPE.label) : TYPE.label}px`, color: c.earned ? '#fff6e6' : WOOD.ink, fontStyle: c.earned ? 'bold' : 'normal', align: 'center', wordWrap: { width: tw } })
      .setResolution(crisp())
      .setOrigin(0.5, 0)
    return wrapLikeCubby(txt, label, tw);
  }

  /** P-MENU2-b: one cubby, drawn in code on a button() so it presses like every other button. */
  private cubby(x: number, y: number, size: number, c: Cubby, unlock = false, next = false): void {
    let shine: (() => void) | null = null;
    const btn = button(this, { x, y, w: size, h: size, label: '', color: c.earned ? 0xa8703f : WOOD.paper, size: TYPE.label, selected: false, stroke: c.earned ? 0xffd166 : WOOD.grain, onTap: () => { shine?.(); this.openCubby(c); } }, this.ui);
    const v = btn.visual;
    const half = size / 2;
    // P-MENU2-i: the A-MENU2 cubby (9-slice; the -96 cut for small cubbies), its pressed twin on press.
    const cut = size < 104 ? '-96' : '';
    const base = c.earned ? 'cubby-earned' : 'cubby-notyet';
    const skin = menu2Slice(this, base + cut, -half, -half, size, size);
    if (skin) skinButton(this, btn, skin, base + cut, `${base}-pressed${cut}`);
    if (skin && next) {
      const glow = menu2Image(this, 'cubby-next-glow' + cut, 0, 0, size, size);
      if (glow) v.addAt(glow, 2);
    }
    // B-POLISH-2: every icon is full size; 3-line labels fit by tight top/gap/bottom space.
    const iconS = cubbyIconSize(size);
    const txt = this.cubbyLabel(c, size);
    const iy = -half + TROPHY_UI.stroke / 2 + TROPHY_UI.cubbyTop + iconS / 2;
    txt.setY(iy + iconS / 2 + TROPHY_UI.cubbyGap);
    // QA: the cream names sit over the yellow icon disc and the honey wood; a dark ink outline keeps them 4.5:1+.
    if (skin && c.earned) txt.setStroke(WOOD.ink, 4).setData('cubbyName', true);
    const icon = c.art ? this.cubbyArt(c, 0, iy, iconS) : c.icon ? addIcon(this, c.icon, 0, iy, iconS) : null;
    if (icon) v.add(icon.setAlpha(c.earned || c.art ? 1 : 0.3));
    else v.add(placeholderIcon(this, 0, iy, iconS, c.earned));
    v.add(txt);
    const seal = c.earned && skin ? menu2Image(this, 'cubby-seal', half - 12, -half + 12, 24, 24) : null;
    const lantern = !c.earned && skin ? (next ? menu2Image(this, 'cubby-lantern-0', half - 14, -half + 16, 18, 24) : undefined) : null;
    if (seal) v.add(seal);
    else if (lantern !== null) {
      // A-MENU2: the lantern hangs on the next cubby only, flickering (still with Reduced motion).
      if (lantern) {
        v.add(lantern);
        const fr = menu2Frames(this, ['cubby-lantern-0', 'cubby-lantern-1']);
        if (fr && fr.length === 2 && !reducedMotion()) this.time.addEvent({ delay: 333, loop: true, callback: () => lantern.active && lantern.setTexture(...fr[lantern.frame.name === fr[0][1] ? 1 : 0]).setDisplaySize(18, 24) });
      }
    } else if (c.earned) {
      // Sensei's seal: a small red stamp in the corner (placeholder, no text).
      v.add(this.add.circle(half - 12, -half + 12, 8, 0xc0392b).setStrokeStyle(2, 0xffe2b0, 0.9));
    } else {
      // A little paper lantern: something to look forward to.
      const lg = this.add.graphics();
      lg.fillStyle(0xffb347, 0.35).fillCircle(half - 13, -half + 15, 9);
      lg.fillStyle(0xe8743b).fillRoundedRect(half - 18, -half + 8, 10, 14, 4);
      lg.lineStyle(1, WOOD.ink === '#3a2618' ? 0x3a2618 : 0x000000, 0.8).lineBetween(half - 13, -half + 4, half - 13, -half + 8);
      v.add(lg);
    }
    if (c.earned && skin) shine = () => this.playOver(v, 'cubby-earned-shine', 6, size);
    if (unlock) this.unlockMoment(v, size, !!skin);
  }

  /** L10-B: a monster trophy (or its silhouette) fitted into an s x s square, centred on x, y. */
  private cubbyArt(c: Cubby, x: number, y: number, s: number): Phaser.GameObjects.Container | null {
    const b = c.art && staticBounds(this, c.art.pack, c.art.id);
    if (!c.art || !b) return null;
    const st = staticArt(this, c.art.pack, c.art.id)!;
    // Fit the painted part (not the whole frame, which has empty room above) into the square, centred on x, y.
    const k = Math.min(s / b.w, s / b.h);
    const ax = (st.anchor[0] - (b.x + b.w / 2)) * k;
    const ay = (st.anchor[1] - (b.y + b.h / 2)) * k;
    return this.add.container(x, y, addStatic(this, c.art.pack, c.art.id, ax, ay).map((p) => p.setScale(k)));
  }

  /** P-MENU2-i: plays an A-MENU2 overlay once (16 fps) over a cubby, centred. Skipped under Reduced motion. */
  private playOver(v: Phaser.GameObjects.Container, stem: string, n: number, size: number, canvas = 112): void {
    if (reducedMotion() || !v.active) return;
    const fr = menu2Frames(this, Array.from({ length: n }, (_, i) => `${stem}-${i}`));
    if (!fr) return;
    const d = (size * canvas) / 112;
    const im = this.add.image(0, 0, ...fr[0]).setDisplaySize(d, d);
    v.add(im);
    let i = 0;
    this.time.addEvent({
      delay: 1000 / 16,
      repeat: fr.length - 1,
      callback: () => {
        if (!im.active) return;
        if (++i >= fr.length) im.destroy();
        else im.setTexture(...fr[i]).setDisplaySize(d, d);
      },
    });
  }

  /**
   * P-MENU2-c: a just-earned cubby's unlock moment: a paper cover sweeps off the wood left to
   * right, then a small pop. Reduced motion: a plain fade in. (The bell rings once per view.)
   */
  private unlockMoment(v: Phaser.GameObjects.Container, size: number, art = false): void {
    if (reducedMotion()) {
      v.setAlpha(0);
      this.tweens.add({ targets: v, alpha: 1, duration: MOTION.reducedFade.ms * 3 });
      return;
    }
    const half = size / 2;
    const cover = this.add.rectangle(half, 0, size, size, WOOD.paper).setOrigin(1, 0.5);
    v.add(cover);
    this.tweens.add({
      targets: cover,
      scaleX: 0,
      duration: MOTION.unlockSweep.ms,
      ease: MOTION.unlockSweep.ease,
      onComplete: () => {
        cover.destroy();
        if (art) this.playOver(v, 'unlock-sweep', 8, size, 128);
        const [, peak, rest] = unlockPopScales();
        this.tweens.add({
          targets: v,
          scale: peak,
          duration: MOTION.pop.ms / 2,
          ease: 'Sine.Out',
          onComplete: () => this.tweens.add({ targets: v, scale: rest, duration: MOTION.pop.ms / 2, ease: 'Sine.InOut' }),
        });
      },
    });
  }

  /** P-MENU2-b: ◀ dots ▶ (44 tall). Dots only, never "n / m". */
  private trophyPager(x: number, y: number, w: number, pages: number, dotsCy: number = y + 22, page: number = this.page): void {
    woodSkin(this, this.button(x, y, GEAR.arrowW, 44, '◀', WOOD.switchOff, 15, () => this.turn(-1)), GEAR.arrowW, 44);
    woodSkin(this, this.button(x + w - GEAR.arrowW, y, GEAR.arrowW, 44, '▶', WOOD.switchOff, 15, () => this.turn(1)), GEAR.arrowW, 44);
    this.pageDotsRow(x + GEAR.arrowW, dotsCy, w - 2 * GEAR.arrowW, pages, page);
  }

  /** Page dots centred in a strip (never "n / m"). */
  private pageDotsRow(x: number, cy: number, w: number, pages: number, page: number = this.page): void {
    const d = pageDots(pages, w);
    if (!d) return;
    for (let i = 0; i < pages; i++) this.ui.add(this.add.circle(x + d.x0 + i * d.step, cy, GEAR.dot / 2, i === page ? 0xffd166 : WOOD.paper, i === page ? 1 : 0.35));
  }

  /** P-MENU2-b: the detail sheet: icon, real name, one line of what it does, the status line and kata arrows. */
  private openCubby(c: Cubby): void {
    this.closeCubby(true);
    const { rx, top, rw, panelH } = this.panelBox;
    const f = BOARD.frame;
    const sheet = this.add.container(0, 0);
    this.cubbySheet = sheet;
    const prevUi = this.ui;
    this.ui = sheet;
    const dim = this.add.rectangle(rx + f, top + f, rw - 2 * f, panelH - 2 * f, 0x000000, 0.45).setOrigin(0).setInteractive();
    dim.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => this.closeCubby());
    sheet.add(dim);
    const pad = S3;
    const sw = rw - 2 * f;
    const sx = rx + f;
    const tw = sw - 2 * pad - 56 - S2;
    // L-PREMIUM-a2: a not-yet cubby says how to earn it, under its status line.
    const hintH = c.hint ? 2 * (TYPE.body + 4) + 4 : 0;
    const kataH = c.kata ? TYPE.label + 4 + kataLines(c.kata, sw - 2 * pad) * KATA_LINE : 0;
    const sh = Math.min(panelH - 2 * f, Math.max((panelH - 2 * f) / 2, pad + TYPE.title + 4 + TYPE.body * TROPHY_UI.effectLines + 8 + TYPE.body + 8 + hintH + kataH + 44 + pad));
    const sy = top + panelH - f - sh;
    const body = this.add.container(0, 0);
    sheet.add(body);
    this.ui = body;
    const bg = this.add.graphics();
    bg.fillStyle(WOOD.paper).fillRoundedRect(sx, sy, sw, sh, RADIUS.panel);
    bg.lineStyle(3, c.earned ? 0xffd166 : WOOD.grain).strokeRoundedRect(sx, sy, sw, sh, RADIUS.panel);
    bg.setInteractive(new Phaser.Geom.Rectangle(sx, sy, sw, sh), Phaser.Geom.Rectangle.Contains);
    body.add(bg);
    const icon = c.art ? this.cubbyArt(c, sx + pad + 28, sy + pad + 28, 56) : c.icon ? addIcon(this, c.icon, sx + pad + 28, sy + pad + 28, 56) : null;
    if (icon) body.add(icon.setAlpha(c.earned || c.art ? 1 : 0.4));
    else if (!c.hideBlankIcon) body.add(this.add.circle(sx + pad + 28, sy + pad + 28, 26, c.earned ? 0xffd166 : WOOD.grain, c.earned ? 0.9 : 0.35));
    // R-STANCE-READY-NUM: no icon and no circle, so the text starts at the left edge (no blank gap).
    const iconW = icon || !c.hideBlankIcon ? 56 + S2 : 0;
    const tx = sx + pad + iconW;
    const textW = tw + 56 + S2 - iconW;
    let ty = sy + pad;
    this.oneLine(this.text(tx, ty, c.name, TYPE.title, WOOD.ink, true), textW, TYPE.body);
    ty += TYPE.title + 4;
    const eff = this.text(tx, ty, c.effect, TYPE.body, '#5a3e28', false, FONT, textW).setMaxLines(TROPHY_UI.effectLines);
    ty += eff.height + 6;
    this.text(tx, ty, c.status, TYPE.body, c.earned ? '#8b4513' : '#7a5a3a', true, FONT, textW);
    if (c.hint) {
      ty += TYPE.body + 6;
      const hint = this.text(tx, ty, c.hint, TYPE.body, '#5a3e28', false, FONT, textW).setMaxLines(2);
      hint.setData('lockedHint', true);
      ty += hint.height - TYPE.body - 6;
    }
    ty = Math.max(ty + TYPE.body + 8, sy + pad + 56 + S2);
    if (c.kata) {
      this.text(sx + pad, ty, TROPHY_WORDS.kataSteps, TYPE.label, '#7a5a3a', true);
      ty += TYPE.label + 4;
      this.kataSteps(sx + pad, ty, c.kata, sw - 2 * pad, { num: WOOD.ink, arrow: KATA_INK.onPaper.arrow });
    }
    button(this, { x: sx + sw - pad - 96, y: sy + sh - pad - 44 + 8, w: 96, h: 44, label: TROPHY_WORDS.close, color: WOOD.switchOn, size: TYPE.body, onTap: () => this.closeCubby() }, body);
    if (c.action === 'replayTutorial') button(this, { x: sx + sw - pad - 2 * 96 - S2, y: sy + sh - pad - 44 + 8, w: 96, h: 44, label: BOOK_WORDS.replayTutorial, color: 0x3a6ea5, size: TYPE.body, onTap: () => this.replayTutorial() }, body);
    this.ui = prevUi;
    this.panel?.add(sheet);
    if (reducedMotion()) {
      sheet.setAlpha(0);
      this.tweens.add({ targets: sheet, alpha: 1, duration: MOTION.reducedFade.ms });
    } else {
      body.setY(sh);
      dim.setAlpha(0);
      this.tweens.add({ targets: body, y: 0, duration: MOTION.sheet.ms, ease: MOTION.sheet.ease });
      this.tweens.add({ targets: dim, alpha: 1, duration: MOTION.sheet.ms });
    }
  }

  /** Screenshot/test hooks: open cubby i (in shelf order), and the index of the first not-yet cubby. */
  openCubbyAt(i: number): void {
    const c = this.trophyCubbies()[i];
    if (c) this.openCubby(c);
  }

  firstNotYet(): number {
    return this.trophyCubbies().findIndex((c) => !c.earned);
  }

  private closeCubby(instant = false): void {
    const s = this.cubbySheet;
    if (!s) return;
    this.cubbySheet = null;
    this.tweens.killTweensOf(s);
    if (instant || reducedMotion() || !s.active) s.destroy(true);
    else this.tweens.add({ targets: s, alpha: 0, duration: MOTION.sheet.outMs, onComplete: () => s.destroy(true) });
  }

  /**
   * P-MENU2-f: Gear. A paper doll on the left with one ring per slot (what's worn); tapping a ring
   * filters the bag to that slot, tapping it again shows everything. The bag is a tile grid that
   * uses as many columns as fit (at least 3) and pages with ◀ ▶ like the Trophy Case. The grid
   * never moves when you pick, wear or filter. Placeholder art drawn in code (no #265 art).
   */
  private renderGear(x: number, y: number, w: number, h: number): void {
    // The widest rarity word (Legendary) sets the tiles' minimum width, so every word fits at 12 px
    // with 8 px padding inside the border. It depends on content only, never the bag.
    const probe = this.add.text(0, 0, '', { fontFamily: FONT, fontSize: `${GEAR_BOARD.labelSize}px`, fontStyle: 'bold' });
    const widest = Math.max(...RARITIES.map((r) => probe.setText(rarityName(r)).width));
    probe.destroy();
    // A-LEGENDARY-wire: the gold rim sits LEGEND_RIM.side in from the tile edge (the code border is 2 px), so
    // tiles grow to keep the word 8 px clear of it at the sides.
    const legendGrow = hasMenu2(this, 'bag-tile-legendary-9slice') ? 2 * (LEGEND_RIM.side + LEGEND_CLEAR) - 2 * (TROPHY_UI.cubbyPadX + TROPHY_UI.stroke) : 0;
    const L = gearBoardLayout(w, h, tileWForLabel(widest) + legendGrow);
    const W = GEAR_WORDS;
    const R = GEAR_BOARD.ring;
    this.gearRings = {};
    this.gearTiles = {};
    // The paper doll: the student, with a ring per slot.
    const t = this.training;
    // P-MENU2-i: the doll's paper backing (A-MENU2), behind the student. Art only.
    const backW = Math.min(L.figureR * 4, 2 * (L.figureX - GEAR_BOARD.ring - S1));
    const backing = menu2Image(this, 'doll-backing', x + L.figureX, y + L.figureY + L.figureR * 0.75, backW, (backW * 128) / 96);
    if (backing) this.ui.add(backing);
    const glow = this.add.ellipse(x + L.figureX, y + L.figureY + L.figureR * 0.9, L.figureR * 2.6, L.figureR * 3.4, 0xffd166, 0);
    this.ui.add(glow);
    this.gearDollGlow = glow;
    this.ui.add(makeStandingCharacter(this, x + L.figureX, y + L.figureY, L.figureR, t.belt, t.stripesThisBelt, loadLook()).container);
    GEAR_SLOTS.forEach((slot, i) => {
      const item = wornItem(this.profile, slot);
      const on = this.gearFilter === slot;
      const cx = x + L.ringX;
      const cy = y + L.ringYs[i];
      const b = button(this, { x: cx - R / 2, y: cy - R / 2, w: R, h: R, label: '', color: on ? WOOD.switchOn : WOOD.frameDark, size: TYPE.label, selected: on, stroke: WOOD.grain, onTap: () => this.filterGear(slot) }, this.ui);
      const v = b.visual.setData('gearRing', slot);
      // P-MENU2-i: the rarity ring (glow while it filters), 56 art for a 48 ring; code ring if missing.
      const ringArt = `gear-ring-${artRarity(item?.rarity ?? 'common')}`;
      const ring = menu2Image(this, ringArt + (on ? '-glow' : ''), 0, 0, (R * 56) / 48, (R * 56) / 48);
      if (ring) skinButton(this, b, ring, ringArt + (on ? '-glow' : ''), `${ringArt}-pressed`);
      else v.add(this.add.circle(0, 0, R / 2 - 5, BOARD_PAPER, item ? 0.95 : 0.4).setStrokeStyle(3, item ? RARITY_COLOR[item.rarity] : WOOD.grain, 1));
      if (ring && !item) ring.setAlpha(0.6);
      const icon = item ? addGearIcon(this, item, 0, 0, R - 18) : null;
      if (icon) v.add(icon);
      else v.add(slotGlyph(this, slot, 0, 0, R - 22, item ? 0x3a2618 : 0x6b5440));
      this.gearRings[slot] = { visual: v, x: cx, y: cy, icon };
    });
    // "Your Strike": the Strike in the Strike slot is shown here too (PB-05 adds the slot picks).
    const ay = y + L.alwaysY;
    if (L.alwaysRows > 0) {
      const always = this.styleModel().always;
      this.oneLine(this.text(x, ay, W.always, TYPE.label, '#f2e3c4', true), L.dollW, TYPE.label);
      const iy = ay + TYPE.label + S1;
      const n = L.alwaysIcon;
      if (!always.length) this.twoLines(this.text(x, iy, W.alwaysEmpty, TYPE.label, '#d9c6a3', false, FONT, L.dollW), L.dollW, TYPE.label);
      always.slice(0, L.perAlwaysRow * L.alwaysRows).forEach((a, i) => {
        const ix = x + (i % L.perAlwaysRow) * (n + S1);
        const iyy = iy + Math.floor(i / L.perAlwaysRow) * (n + S1);
        const g = this.add.graphics();
        g.fillStyle(0xffd166, 0.25).fillRoundedRect(ix, iyy, n, n, RADIUS.button);
        g.lineStyle(2, 0xffd166, 0.8).strokeRoundedRect(ix, iyy, n, n, RADIUS.button);
        this.ui.add(g);
        const ic = addIcon(this, a.id, ix + n / 2, iyy + n / 2, n - 8);
        if (ic) this.ui.add(ic);
        else this.text(ix + n / 2, iyy + n / 2, a.name.charAt(0), TYPE.title, '#fff6e6', true).setOrigin(0.5);
      });
    }

    // The filter row: one 44 button per slot (same as the rings), plus the filter's name.
    const gx = x + L.gridX;
    GEAR_SLOTS.forEach((slot, i) => {
      const on = this.gearFilter === slot;
      const b = button(this, { x: gx + i * (MIN_TAP + S1), y: y + L.filterY, w: MIN_TAP, h: GEAR_BOARD.filterH, label: '', color: on ? WOOD.switchOn : WOOD.frameDark, size: TYPE.label, selected: on, stroke: WOOD.grain, onTap: () => this.filterGear(slot) }, this.ui);
      b.visual.setData('gearFilter', slot).add(slotGlyph(this, slot, 0, 0, 22, on ? 0xfff6e6 : 0xd9c6a3));
    });
    // MENU-BAG-01: "Bag" opens the full-screen bag (6 x 4 a page). It sits at the end of the filter row when
    // the row has room, otherwise in the middle of the pager row (the page dots move up a little).
    const bagBtnW = 56;
    const filtersW = 3 * MIN_TAP + 2 * S1;
    const roomy = L.gridW >= filtersW + S1 + bagBtnW;
    const bagX = roomy ? gx + L.gridW - bagBtnW : gx + Math.floor((L.gridW - bagBtnW) / 2);
    const bagY = roomy ? y + L.filterY : y + L.pagerY;
    const bagBtn = button(this, { x: bagX, y: bagY, w: bagBtnW, h: GEAR_BOARD.filterH, label: W.openBag, color: WOOD.switchOff, size: TYPE.label, stroke: WOOD.grain, onTap: () => this.openBag() }, this.ui);
    bagBtn.visual.setData('openBag', true);
    const fx = gx + 3 * (MIN_TAP + S1) + S1;
    if (roomy && this.gearFilter && bagX - S1 - fx >= 44) this.oneLine(this.text(fx, y + L.filterY + GEAR_BOARD.filterH / 2, W.slots[this.gearFilter], TYPE.body, '#f2e3c4', true).setOrigin(0, 0.5), bagX - S1 - fx, TYPE.label);

    // The bag grid. Order ignores what's worn, so wearing never moves a tile; worn ones get a gold ✓.
    const bag = filterBag(this.profile.inventory, this.gearFilter);
    const pages = Math.max(1, Math.ceil(bag.length / L.perPage));
    this.page = Math.min(this.page, pages - 1);
    const grid = this.add.container(0, 0);
    this.ui.add(grid);
    if (!bag.length) {
      const msg = this.gearFilter ? slotEmptyLine(this.gearFilter) : W.bagEmpty;
      const midY = y + L.gridY + (L.pagerY - L.gridY) / 2;
      if (!this.gearFilter) this.ui.add(bagIcon(this, gx + L.gridW / 2, midY - 26));
      this.twoLines(this.text(gx + L.gridW / 2, midY + 8, msg, TYPE.body, '#d9c6a3', false, FONT, L.gridW - 2 * GEAR_BOARD.labelPad).setOrigin(0.5, 0).setAlign('center'), L.gridW - 2 * GEAR_BOARD.labelPad, TYPE.label);
    }
    let pickedBottom = 0;
    bag.slice(this.page * L.perPage, (this.page + 1) * L.perPage).forEach((it, i) => {
      const box = tileBox(L, i);
      if (this.selected === it.uid) pickedBottom = y + box.y + box.h;
      this.gearTile(it, x + box.x, y + box.y, box, grid);
    });
    // ◀ dots ▶ always has its row reserved, so the grid never shifts when pages appear.
    if (pages > 1) this.trophyPager(gx, y + L.pagerY, L.gridW, pages, roomy ? y + L.pagerY + 22 : y + L.pagerY - S1 - 3);

    const picked = this.pickedItem();
    const sb = gearSheetBox(L, w, h); // G2B12-FIXES: keeps the "Your Strike" row showing
    if (picked) this.renderSheet(picked, x + sb.x, y, sb.w, y + h, pickedBottom, sb.lift);
  }

  /** One bag tile at (tx, ty), bw x bh: rarity frame, icon, rarity word, worn / compare badge. Shared by the Gear tab and the Bag screen. */
  private gearTile(it: GearItem, tx: number, ty: number, box: { w: number; h: number }, grid: Phaser.GameObjects.Container): void {
    const worn = wornItem(this.profile, it.slot);
    const cmp = compareWith(it, worn);
    const sel = this.selected === it.uid;
    const b = button(this, { x: tx, y: ty, w: box.w, h: box.h, label: '', color: sel ? WOOD.switchOn : WOOD.frameDark, size: TYPE.label, selected: sel, stroke: RARITY_COLOR[it.rarity], onTap: () => this.pick(it.uid) }, grid);
    const v = b.visual.setData('gearTile', it.uid);
    if (this.bagOpen) this.bagTileViews[it.uid] = v;
    // P-MENU2-i: the rarity frame (72 x 88 tile in an 84 x 100 file); Selected art while picked.
    const tileArt = sel ? 'bag-tile-selected' : `bag-tile-${artRarity(it.rarity)}`;
    // QA: one uniform scale (fit to the width, the plain middle cropped out), never stretched.
    // A-LEGENDARY-wire: Legendary is a 9-slice (true-size corners at any tile size) with the gem crest on the top rail, unstretched.
    const legend = it.rarity === 'legendary' ? menu2Slice(this, 'bag-tile-legendary-9slice', -box.w / 2 - 6, -box.h / 2 - 6, box.w + 12, box.h + 12) : null;
    const halves = legend ? null : menu2Fit(this, tileArt, box.w, box.h, 6);
    const tileSkin = legend ?? halves?.[0] ?? null;
    if (legend) {
      skinButton(this, b, legend, 'bag-tile-legendary-9slice');
      const crest = menu2Image(this, 'bag-tile-legendary-crest', 0, -box.h / 2 - 6, 84, 100);
      if (crest) v.addAt(crest.setOrigin(0.5, 0).setData('legendCrest', true), 2);
      v.setData('legendFrame', true);
      // Manager's call: a picked Legendary keeps its frame and crest; the selected highlight is drawn on top (cream ring just inside the gold rim, honey glow outside it).
      if (sel) {
        const hl = this.add.graphics().setData('legendSelected', true);
        hl.lineStyle(3, 0xffd166, 0.9).strokeRoundedRect(-box.w / 2 - 3, -box.h / 2 - 3, box.w + 6, box.h + 6, 10);
        hl.lineStyle(2, 0xfff6d8, 1).strokeRoundedRect(-box.w / 2 + LEGEND_RIM.side + 1, -box.h / 2 + LEGEND_RIM.side + 1, box.w - 2 * LEGEND_RIM.side - 2, box.h - 2 * LEGEND_RIM.side - 2, 6);
        v.add(hl);
      }
      b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => legend.setTint(0xd8c8b0));
      const up = () => legend.active && legend.clearTint();
      b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, up);
      b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_OUT, up);
    } else if (halves) {
      skinButton(this, b, halves[0], tileArt, 'bag-tile-pressed');
      halves.slice(1).forEach((hb) => {
        v.addAt(hb, 2);
        b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_DOWN, () => setMenu2(this, hb, 'bag-tile-pressed'));
        const up = () => hb.active && setMenu2(this, hb, tileArt);
        b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, up);
        b.hit.on(Phaser.Input.Events.GAMEOBJECT_POINTER_OUT, up);
      });
      v.setData('tileFit', halves.map((im) => [im.scaleX, im.scaleY]));
    }
    // Icon above, the small rarity word under it (12 px, ≥8 px side padding, B-POLISH-2 wrap rules).
    const lh = GEAR_BOARD.labelH;
    // A-LEGENDARY-wire: on the Legendary frame the word sits 8 px above the gold rim (descenders included), so the icon gives up the height.
    const wordBottom = legend ? box.h / 2 - LEGEND_RIM.bottom - LEGEND_CLEAR : box.h / 2 - S1 - 1;
    const iconS = legend ? Math.min(GEAR_BOARD.iconMax, wordBottom - lh - S1 - (-box.h / 2 + S1 + 2)) : Math.min(GEAR_BOARD.iconMax, box.h - lh - 3 * S1 - 4);
    const iy = -box.h / 2 + S1 + 2 + iconS / 2;
    const icon = addGearIcon(this, it, 0, iy, iconS);
    if (icon) v.add(icon);
    else v.add(slotGlyph(this, it.slot, 0, iy, iconS - 8, RARITY_COLOR[it.rarity]));
    const tw = cubbyTextW(box.w);
    const word = rarityName(it.rarity);
    const lab = this.add.text(0, wordBottom, word, { fontFamily: FONT, fontSize: `${GEAR_BOARD.labelSize}px`, fontStyle: 'bold', color: tileSkin ? RARITY_INK[it.rarity] : css(RARITY_COLOR[it.rarity]), align: 'center', wordWrap: { width: tw } }).setOrigin(0.5, 1).setResolution(crisp()).setData('rarityWord', true);
    v.add(wrapLikeCubby(lab, word, tw).setMaxLines(1));
    if (cmp.overall === 'worn') {
      v.add(this.add.circle(-box.w / 2 + 9, -box.h / 2 + 9, 7, 0xffd166));
      v.add(this.add.text(-box.w / 2 + 9, -box.h / 2 + 9, '✓', { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#3a2618', fontStyle: 'bold' }).setOrigin(0.5).setResolution(crisp()));
    } else if (cmp.overall === 'up' || cmp.overall === 'down') {
      v.add(this.add.circle(box.w / 2 - 9, -box.h / 2 + 9, 7, COMPARE_COLOR[cmp.overall]));
      v.add(this.add.text(box.w / 2 - 9, -box.h / 2 + 9, ARROW[cmp.overall], { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#1e1a2b', fontStyle: 'bold' }).setOrigin(0.5).setResolution(crisp()));
    }
    this.gearTiles[it.uid] = { x: tx + box.w / 2, y: ty + box.h / 2 };
  }

  /** P-MENU2-f: the sheet: the item and what's worn, ↑ / ↓ in calm colours with plain words, numbers behind Details. */
  private renderSheet(item: GearItem, x: number, top: number, w: number, bottom: number, pickedBottom: number, lift = 0, tileH = 0): void {
    const W = GEAR_WORDS;
    const sh = GEAR_BOARD.sheetH;
    const atTop = sheetAtTop(top, bottom, lift, pickedBottom, tileH);
    const sy = atTop ? top - lift : bottom - sh;
    const closer = this.add.zone(x - 8, top - 8, w + 16, bottom - top + 16).setOrigin(0).setInteractive();
    closer.on(Phaser.Input.Events.GAMEOBJECT_POINTER_UP, () => this.closeSheet());
    this.ui.add(closer);
    const sheet = this.add.container(0, 0);
    this.ui.add(sheet);
    this.sheet = sheet;
    const bg = this.add.graphics();
    bg.fillStyle(0x2a2340, 0.98).fillRoundedRect(x, sy, w, sh, RADIUS.panel);
    bg.lineStyle(2, RARITY_COLOR[item.rarity], 0.9).strokeRoundedRect(x, sy, w, sh, RADIUS.panel);
    const block = this.add.zone(x, sy, w, sh).setOrigin(0).setInteractive();
    sheet.add([bg, block]);
    const pad = 12;
    const half = (w - 3 * pad) / 2;
    const now = wornItem(this.profile, item.slot);
    // Row 1: the item and "Now wearing", side by side; a long name wraps to a second line.
    const mini = (mx: number, it: GearItem | null, head: string): number => {
      const ic = it ? addGearIcon(this, it, mx + 16, sy + pad + 16, 32) : null;
      if (ic) sheet.add(ic);
      const tx = ic ? mx + 38 : mx;
      const tw = half - (tx - mx);
      const t1 = this.oneLine(this.add.text(tx, sy + pad, head, { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#b9ad99' }).setResolution(crisp()), tw, TYPE.label);
      const t2 = this.twoLines(this.add.text(tx, sy + pad + 15, it ? it.name : W.nothing, { fontFamily: FONT, fontSize: `${TYPE.body}px`, fontStyle: 'bold', color: it ? css(RARITY_COLOR[it.rarity]) : '#8a8296', wordWrap: { width: tw } }).setLineSpacing(-3).setResolution(crisp()), tw, TYPE.label);
      sheet.add([t1, t2]);
      return Math.max(t2.y + t2.height, sy + pad + 32);
    };
    const row1 = Math.max(mini(x + pad, item, `${rarityName(item.rarity)} ${W.slots[item.slot]}`), mini(x + 2 * pad + half, now, W.nowWearing));

    // Row 2: ↑ / ↓ per stat (no numbers) and the plain-words line; Details shows the numbers (D6).
    const cmp = compareWith(item, now);
    const ry = row1 + 6;
    const textW = w - 2 * pad;
    if (this.gearDetails) {
      const nums = `${describeItem(item)}`;
      const was = now && now.uid !== item.uid ? `${W.nowWearing}: ${describeItem(now)}` : '';
      sheet.add(this.twoLines(this.add.text(x + pad, ry, was ? `${nums}\n${was}` : nums, { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#f2e9d8', wordWrap: { width: textW } }).setResolution(crisp()), textW, TYPE.label));
    } else {
      let ax = x + pad;
      for (const s of cmp.stats) {
        const a = this.add.text(ax, ry, `${ARROW[s.dir]} ${W.stats[s.stat]}`, { fontFamily: FONT, fontSize: `${TYPE.body}px`, fontStyle: 'bold', color: COMPARE_CSS[s.dir] }).setResolution(crisp());
        if (ax + a.width > x + pad + textW) { a.destroy(); break; }
        sheet.add(a);
        ax += a.width + S3;
      }
      const ly = cmp.stats.length ? ry + 19 : ry + 6;
      sheet.add(this.twoLines(this.add.text(x + pad, ly, cmp.line, { fontFamily: FONT, fontSize: `${TYPE.label}px`, color: '#f2e9d8', wordWrap: { width: textW } }).setLineSpacing(-3).setResolution(crisp()), textW, TYPE.label));
    }

    // Row 3: Wear (green, widest, 52 tall), Let go (quieter; it asks again here) and Details, 8 px apart.
    const bh = GEAR_BOARD.wearH;
    const by = sy + sh - pad - bh;
    if (!this.confirmLetGo) {
      const detailsW = 76;
      const wearW = Math.round((textW - detailsW - 2 * S2) * 0.6);
      const letGoW = textW - detailsW - 2 * S2 - wearW;
      if (now?.uid === item.uid) button(this, { x: x + pad, y: by, w: wearW, h: bh, label: W.takeOff, color: 0x3a5f8a, size: 16, onTap: () => this.takeOff(item) }, sheet);
      else button(this, { x: x + pad, y: by, w: wearW, h: bh, label: W.wear, color: GREEN, size: 16, onTap: () => this.wear(item) }, sheet);
      button(this, { x: x + pad + wearW + S2, y: by, w: letGoW, h: bh, label: W.letGo, color: 0x3a3448, size: TYPE.body, labelColor: '#e8d4b4', onTap: () => this.letGo(item) }, sheet);
      button(this, { x: x + w - pad - detailsW, y: by, w: detailsW, h: bh, label: this.gearDetails ? W.hideDetails : W.details, color: 0x3a3448, size: TYPE.label, labelColor: '#d9c6a3', onTap: () => { this.gearDetails = !this.gearDetails; this.renderPanel('none'); } }, sheet);
    } else {
      const bw = Math.min(100, (w - 4 * pad) / 3);
      sheet.add(this.add.text(x + pad, by + bh / 2, W.letGoAsk, { fontFamily: FONT, fontSize: `${TYPE.body}px`, fontStyle: 'bold', color: '#ffd166' }).setOrigin(0, 0.5).setResolution(crisp()));
      button(this, { x: x + w - pad - 2 * bw - 8, y: by, w: bw, h: bh, label: W.yes, color: 0x5e4a6e, size: 15, onTap: () => this.letGo(item) }, sheet);
      button(this, { x: x + w - pad - bw, y: by, w: bw, h: bh, label: W.keep, color: GREEN, size: 15, onTap: () => { this.confirmLetGo = false; this.renderPanel('none'); } }, sheet);
    }
    if (this.sheetOpening) {
      this.sheetOpening = false;
      const rm = reducedMotion();
      sheet.setAlpha(rm ? 0 : 1).setY(rm ? 0 : atTop ? -12 : sh);
      this.tweens.add({ targets: sheet, y: 0, alpha: 1, duration: rm ? MOTION.reducedFade.ms : MOTION.sheet.ms, ease: rm ? 'Linear' : MOTION.sheet.ease });
    }
  }

  /** P-MENU2-f: tap a ring or filter button: show that slot; tap it again: show everything. */
  private filterGear(slot: GearSlot): void {
    this.gearFilter = toggleFilter(this.gearFilter, slot);
    this.page = 0;
    this.bagPage = 0;
    this.selected = null;
    this.confirmLetGo = false;
    this.renderPanel('none');
  }

  private pickedItem(): GearItem | null {
    return this.profile.inventory.find((it) => it.uid === this.selected) ?? null;
  }

  private pick(uid: string): void {
    if (this.selected === uid) return this.closeSheet();
    this.sheetOpening = this.selected === null;
    this.selected = uid;
    this.gearDetails = false;
    this.confirmLetGo = false;
    this.renderPanel('none'); // the grid itself never moves
  }

  private closeSheet(): void {
    const sheet = this.sheet;
    this.selected = null;
    this.confirmLetGo = false;
    if (!sheet || !sheet.active || reducedMotion()) return this.renderPanel('none');
    this.input.enabled = false;
    this.tweens.add({ targets: sheet, alpha: 0, y: 24, duration: MOTION.sheet.outMs, ease: MOTION.sheet.outEase, onComplete: () => {
      this.input.enabled = true;
      this.renderPanel('none');
    } });
  }

  // ---------------------------------------------------------------- MENU-BAG-01: the Bag screen

  private openBag(): void {
    this.bagOpen = true;
    this.bagPage = 0;
    this.page = 0;
    this.selected = null;
    this.confirmLetGo = false;
    this.renderPanel('none');
  }

  private closeBag(): void {
    this.bagOpen = false;
    this.bagPage = 0;
    this.page = 0;
    this.selected = null;
    this.confirmLetGo = false;
    this.renderPanel('none');
  }

  /** After Wear on the Bag screen: the tile gives one small pop (reduced motion: none; the gold check says it all). */
  private popBagTile(uid: string): void {
    const v = this.bagTileViews[uid];
    if (!v?.active || reducedMotion()) return;
    this.tweens.add({ targets: v, scale: 1.08, duration: MOTION.pop.ms / 2, yoyo: true, ease: 'Sine.Out' });
  }

  /**
   * The whole-view bag: Back, title, the three slot filters and the pager in one 44 row, then 6 x 4 slots
   * (a page is 24; empty slots show as faint outlines). Tap a tile to pick it, then Wear in the sheet.
   * Rebuilt by renderPanel, like every other screen, so wear / take off / let go all just re-render.
   */
  private renderBagLayer(): void {
    this.bagLayer?.destroy(true);
    this.bagLayer = null;
    this.bagTileViews = {};
    if (!this.bagOpen) return;
    const { width: W0, height: H0 } = view(this);
    const W = GEAR_WORDS;
    const L = bagScreenLayout(W0, H0);
    const layer = this.add.container(0, 0).setDepth(40);
    this.bagLayer = layer;
    this.ui = layer;
    const backdrop = this.add.rectangle(0, 0, W0, H0, 0x1b1626, 1).setOrigin(0).setInteractive();
    layer.add(backdrop);
    const bag = filterBag(this.profile.inventory, this.gearFilter);
    const pages = bagPageCount(bag.length);
    this.bagPage = Math.min(this.bagPage, pages - 1);

    // Header row (all 44 tall).
    woodSkin(this, this.button(L.backX, L.headY, BAG_SCREEN.backW, BAG_SCREEN.headH, W.back, WOOD.switchOff, 15, () => this.closeBag()), BAG_SCREEN.backW, BAG_SCREEN.headH);
    const title = `${this.gearFilter ? W.slots[this.gearFilter] : W.bag} (${bag.length})`;
    this.oneLine(this.text(L.titleX, L.headY + BAG_SCREEN.headH / 2, title, TYPE.title, '#f2e3c4', true).setOrigin(0, 0.5), L.filterX - BAG_SCREEN.gap - L.titleX, TYPE.label);
    GEAR_SLOTS.forEach((slot, i) => {
      const on = this.gearFilter === slot;
      const b = button(this, { x: L.filterX + i * (MIN_TAP + S1), y: L.headY, w: MIN_TAP, h: BAG_SCREEN.headH, label: '', color: on ? WOOD.switchOn : WOOD.frameDark, size: TYPE.label, selected: on, stroke: WOOD.grain, onTap: () => this.filterGear(slot) }, this.ui);
      b.visual.setData('gearFilter', slot).add(slotGlyph(this, slot, 0, 0, 22, on ? 0xfff6e6 : 0xd9c6a3));
    });
    if (pages > 1) this.trophyPager(L.pagerX, L.headY, L.pagerW, pages, L.headY + 22, this.bagPage);

    // The 24 slots: items first, then faint empty outlines.
    const grid = this.add.container(0, 0);
    layer.add(grid);
    const onPage = bag.slice(this.bagPage * L.perPage, (this.bagPage + 1) * L.perPage);
    const slots = this.add.graphics();
    grid.add(slots);
    for (let i = onPage.length; i < L.perPage; i++) {
      const e = bagTileBox(L, i);
      slots.fillStyle(0x000000, 0.2).fillRoundedRect(e.x, e.y, e.w, e.h, RADIUS.button);
      slots.lineStyle(2, 0xd9c6a3, 0.18).strokeRoundedRect(e.x, e.y, e.w, e.h, RADIUS.button);
    }
    let pickedBottom = 0;
    onPage.forEach((it, i) => {
      const box = bagTileBox(L, i);
      if (this.selected === it.uid) pickedBottom = box.y + box.h;
      this.gearTile(it, box.x, box.y, box, grid);
    });
    if (!bag.length) {
      const msg = this.gearFilter ? slotEmptyLine(this.gearFilter) : W.bagEmpty;
      const mw = Math.min(L.gridW - 2 * S3, 480);
      const cy = L.gridY + (L.rows * L.tileH + (L.rows - 1) * BAG_SCREEN.gap) / 2;
      const t = this.twoLines(this.text(W0 / 2, cy, msg, TYPE.body, '#f2e3c4', false, FONT, mw - 2 * S2).setOrigin(0.5).setAlign('center'), mw - 2 * S2, TYPE.label);
      layer.add(this.add.rectangle(W0 / 2, cy, mw, t.height + 2 * S3, 0x1b1626, 0.92).setStrokeStyle(2, 0xd9c6a3, 0.5));
      layer.bringToTop(t);
    }
    const picked = this.pickedItem();
    if (picked) this.renderSheet(picked, BAG_SCREEN.pad, 0, W0 - 2 * BAG_SCREEN.pad, H0, pickedBottom, 0, L.tileH);
  }

  // ---------------------------------------------------------------- actions

  /** The tutorial floor again, from the Book's Moves tab. */
  private replayTutorial(): void {
    if (isPlayTimeUp(this.profile)) return this.goTo('Dojo', { resting: true });
    this.goTo('Game', { run: startTowerRun(this.profile, this.training, { replayTutorial: true }) });
  }

  private enterTower(): void {
    // Today's play time is used up: back to the dojo, whose door says it's resting (M7-P9).
    if (isPlayTimeUp(this.profile)) return this.goTo('Dojo', { resting: true });
    this.goTo('Game', { run: startTowerRun(this.profile, this.training) });
  }

  private backToDojo(): void {
    if (this.celebrating) return;
    sfx.unlock();
    this.input.enabled = false;
    this.cameras.main.fadeOut(300, 10, 8, 16);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start('Dojo'));
  }

  // ---------------------------------------------------------------- hidden testing screen

  private tapTitle(): void {
    if (BETA) return; // B-SAFE: no hidden testing screen in beta builds.
    if (this.celebrating) return;
    const now = this.time.now;
    this.titleTaps = [...this.titleTaps.filter((t) => now - t < 2500), now];
    if (this.titleTaps.length >= 5) {
      this.titleTaps = [];
      this.openTesting();
    }
  }

  private openTesting(): void {
    if (BETA) return; // B-SAFE: the fixture screen stays closed in a beta build, whatever called this.
    this.testing?.destroy();
    this.testing = new TestingPanel(this, this.profile, this.training, {
      pickProfile: (key) => {
        selectProfile(key);
        // G2B12-FIXES: the fake student brings its level and gear with it (never lowers, never overwrites gear).
        if (seedFakeStudent(this.profile, currentTraining(), CONTENT.loot)) writeSave(this.profile);
        this.closeTesting();
        this.page = 0;
        this.refresh();
      },
      forgetSeen: () => {
        this.profile.seen = null;
        writeSave(this.profile);
        this.closeTesting();
        this.refresh();
      },
      addLevel: () => {
        this.profile.level = Math.min(this.profile.level + 1, this.training.levelCap);
        this.profile.xp = 0;
        writeSave(this.profile);
        this.render();
        this.openTesting();
      },
      resetLevel: () => {
        this.profile.level = 1;
        this.profile.xp = 0;
        writeSave(this.profile);
        this.render();
        this.openTesting();
      },
      // Turns this save back into one from before Seal slots and runs the real one-time seed,
      // so the slot note, Got it and the waiting help can be checked on a deployed build.
      oldSave: () => {
        Object.assign(this.profile, { loadoutV2: false, strikeSeeded: false, showSlotNote: false, styleSeen: null, styleHelpSeen: [] });
        writeSave(this.profile);
        seedLoadout();
        this.profile = loadSave();
        this.closeTesting();
        this.refresh();
      },
      close: () => this.closeTesting(),
    });
  }

  private closeTesting(): void {
    this.testing?.destroy();
    this.testing = null;
  }

  private goTo(scene: string, data: GameSceneData | { resting?: boolean }): void {
    sfx.unlock();
    this.input.enabled = false;
    this.cameras.main.fadeOut(300, 10, 8, 16);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(scene, data));
  }

  private setTab(tab: Tab): void {
    // Nov 17: Gear opens the full-screen Equipment view (ui/equipment.ts) over the board.
    trackView(`board-${tab}`);
    if (tab === 'gear') return this.openEquipment();
    this.tab = tab;
    this.selected = null;
    this.page = 0;
    if (tab === 'style') {
      this.styleHelpUsed = false;
      this.styleHelpLine = null;
      this.styleTriggers = ['open'];
    }
    this.renderTabs(true);
    this.renderPanel('tab');
  }

  /** Nov 17: the full-screen Equipment view. `uid` opens that item's card straight away. */
  private openEquipment(uid?: string): void {
    if (this.celebrating || this.equipment) return;
    sfx.unlock();
    this.equipment = new EquipmentScreen(this, {
      profile: this.profile,
      training: this.training,
      onClose: () => {
        this.equipment = null;
        this.renderTabs(false); // the Gear (n) count may have changed
        this.renderPanel('none');
      },
    });
    const item = uid ? this.profile.inventory.find((it) => it.uid === uid) : undefined;
    if (item) this.equipment.showItem(item);
  }

  private turn(by: number): void {
    // The Bag sits above the Gear tab and has its own page; the tab's pager is behind its backdrop.
    if (this.bagOpen) this.bagPage = turnBagPage(this.bagPage, by, filterBag(this.profile.inventory, this.gearFilter).length);
    else this.page = Math.max(0, this.page + by);
    this.selected = null;
    this.renderPanel(by > 0 ? 'pageNext' : 'pagePrev');
  }

  private wear(item: GearItem): void {
    const from = this.gearTiles[item.uid];
    equip(this.profile, item.uid);
    writeSave(this.profile);
    sfx.insight();
    this.selected = null;
    this.confirmLetGo = false;
    this.renderPanel('none');
    // P-MENU2-f: the tile's icon flies to its ring, then the ring pops and the doll glows.
    // Reduced motion: a plain swap (the ring just shows the new item). The grid never moves.
    const ring = this.gearRings[item.slot];
    if (this.bagOpen) return this.popBagTile(item.uid);
    if (!ring || !from || reducedMotion()) return;
    const fly = addGearIcon(this, item, from.x, from.y, 36);
    if (ring.icon) ring.icon.setAlpha(0);
    const land = () => {
      if (ring.icon?.active) ring.icon.setAlpha(1);
      this.tweens.add({ targets: ring.visual, scale: 1.06, duration: MOTION.pop.ms / 2, yoyo: true, ease: 'Sine.Out' });
      const glow = this.gearDollGlow;
      if (glow?.active) {
        glow.setFillStyle(0xffd166, 0.35);
        this.tweens.add({ targets: glow, fillAlpha: 0, duration: 360 });
      }
    };
    if (!fly) return land();
    this.ui.add(fly);
    this.tweens.add({ targets: fly, x: ring.x, y: ring.y, scale: fly.scale * 0.8, duration: GEAR_BOARD.flyMs, ease: 'Cubic.In', onComplete: () => { fly.destroy(); land(); } });
  }

  /** B-GEAR-BUG: take worn gear off; it goes back into the bag. */
  private takeOff(item: GearItem): void {
    unequip(this.profile, item.slot);
    writeSave(this.profile);
    this.selected = null;
    this.confirmLetGo = false;
    this.renderPanel('none');
  }

  private letGo(item: GearItem): void {
    if (!this.confirmLetGo) {
      this.confirmLetGo = true;
      this.renderPanel('none');
      return;
    }
    letGo(this.profile, item.uid);
    writeSave(this.profile);
    this.selected = null;
    this.confirmLetGo = false;
    this.renderTabs(false); // the Gear (n) count changed
    this.renderPanel('none');
  }

  // ---------------------------------------------------------------- helpers

  /**
   * S3-P1b: a kata's steps, each the step number (bold 13px) followed by its arrow(s) drawn as
   * thick shapes as tall as the number, so they never shrink to dots. Wraps by step.
   */
  private kataSteps(x: number, y: number, line: string, width: number, ink: KataInk = KATA_INK.onDark): void {
    const g = this.add.graphics();
    this.ui.add(g);
    for (const c of kataLayout(line, width)) {
      this.text(x + c.x, y + c.y + 2, c.n, 13, ink.num, true);
      c.arrows.forEach((d, k) => drawArrow(g, x + c.x + numW(c.n) + k * KATA_ARROW_W + KATA_ARROW_W / 2, y + c.y + 11, d, ink.arrow));
    }
  }

  /** Art audit B1: the Blender padlock inside a lock disc (open = signed off; later = dimmed). Falls back to the emoji. */
  private lockIcon(x: number, y: number, r: number, kind: 'open' | 'next' | 'later', fallback: () => void): void {
    const img = addUiIcon(this, kind === 'open' ? 'padlock-open' : 'padlock-locked', x, y, r * 2.1);
    if (!img) return fallback();
    if (kind === 'later') img.setAlpha(0.5).setTint(0xa49cb4);
    this.ui.add(img);
  }

  private text(x: number, y: number, str: string, size: number, color: string, bold = false, family = FONT, wrap?: number): Phaser.GameObjects.Text {
    const t = this.add
      .text(x, y, str, { fontFamily: family, fontSize: `${size}px`, color, fontStyle: bold ? 'bold' : 'normal', wordWrap: wrap ? { width: wrap } : undefined })
      .setResolution(crisp());
    this.ui.add(t);
    return t;
  }

  /**
   * Keeps a text on one line inside maxW: shrinks the font (not below minSize), then
   * cuts the end with "…". Narrow phones (667 wide) would otherwise wrap names onto the line below.
   */
  /** K32: a wrapped text shrinks (down to minSize) until it fits in two lines and no word runs past maxW. */
  private twoLines(t: Phaser.GameObjects.Text, maxW: number, minSize: number): Phaser.GameObjects.Text {
    let size = parseInt(String(t.style.fontSize), 10);
    const fits = () => t.width <= maxW + 0.5 && t.getWrappedText().length <= 2;
    while (!fits() && size > minSize) t.setFontSize(--size);
    // Still more than two lines at the smallest size: keep two lines and end with "…".
    if (t.getWrappedText().length > 2) {
      const words = t.text.split(' ');
      while (words.length > 1 && t.getWrappedText().length > 2) { words.pop(); t.setText(words.join(' ') + '…'); }
    }
    return t;
  }

  private oneLine(t: Phaser.GameObjects.Text, maxW: number, minSize: number): Phaser.GameObjects.Text {
    let size = parseInt(String(t.style.fontSize), 10);
    while (t.width > maxW && size > minSize) t.setFontSize(--size);
    if (t.width > maxW) {
      const full = t.text;
      let n = full.length;
      while (n > 1 && t.width > maxW) t.setText(full.slice(0, --n).trimEnd() + '…');
    }
    return t;
  }

  private button(x: number, y: number, w: number, h: number, label: string, color: number, size: number, onTap: () => void): ReturnType<typeof button> {
    return button(this, { x, y, w, h, label, color, size, onTap }, this.ui);
  }

  /**
   * P-MENU2-i: the panel-frame art on Last run, Gear and the Trophy Case (not My Style, not Gate).
   * Drawn at 0.25 so its rail (16 px at 1x -> 8 px) sits inside the code frame's margin; the
   * Gear and Trophy panels keep their dark well on top of the paper centre so their light words
   * still read. Missing art: the code frame stays.
   */
  private panelFrameArt(rx: number, top: number, rw: number, panelH: number): void {
    // Nov 18 overhaul: the Training Board's tabs sit on its glass panel; only the Book keeps the wood frame art.
    if (this.view === 'board') {
      this.codeFrame?.setVisible(true);
      return;
    }
    const on = this.tab === 'run' || this.tab === 'gear' || this.tab === 'moves' || this.tab === 'trophies';
    const sh = 6 * 2 * 0.25;
    const art = on ? menu2Slice(this, 'panel-frame', rx - sh, top - sh, rw + 2 * sh, panelH + 2 * sh, 0.25) : null;
    this.codeFrame?.setVisible(!art);
    if (!art) return;
    this.ui.add(art);
    if (this.tab !== 'run') {
      const f = 8;
      this.ui.add(this.add.graphics().fillStyle(WOOD.inner, 0.92).fillRoundedRect(rx + f, top + f, rw - 2 * f, panelH - 2 * f, RADIUS.panel - 4));
    }
  }
}

/**
 * P-MENU2-a: the mood-A panel frame drawn in code (no art file): a warm wood border with a
 * little grain, a dark inner board and a thin paper line inside.
 */
function woodFrame(scene: Phaser.Scene, x: number, y: number, w: number, h: number): Phaser.GameObjects.Graphics {
  const f = BOARD.frame;
  const g = scene.add.graphics();
  g.fillStyle(WOOD.frameDark).fillRoundedRect(x - 1, y - 1, w + 2, h + 2, RADIUS.panel + 1);
  g.fillStyle(WOOD.frame).fillRoundedRect(x, y, w, h, RADIUS.panel);
  g.lineStyle(1, WOOD.grain, 0.5);
  for (let gy = y + 2; gy < y + h - 2; gy += 9) {
    g.lineBetween(x + 2, gy, x + f - 1, gy + 3);
    g.lineBetween(x + w - f + 1, gy + 4, x + w - 2, gy + 1);
  }
  for (let gx = x + 12; gx < x + w - 12; gx += 23) {
    g.lineBetween(gx, y + 2, gx + 14, y + f - 2);
    g.lineBetween(gx + 6, y + h - f + 2, gx + 20, y + h - 2);
  }
  g.fillStyle(WOOD.inner, 0.92).fillRoundedRect(x + f, y + f, w - 2 * f, h - 2 * f, RADIUS.panel - 4);
  g.lineStyle(1, WOOD.paper, 0.3).strokeRoundedRect(x + f + 2, y + f + 2, w - 2 * f - 4, h - 2 * f - 4, RADIUS.panel - 5);
  return g;
}

/** P-MENU-d: a faint bag drawn in code (no art file): body, flap and drawstring. */
function bagIcon(scene: Phaser.Scene, x: number, y: number): Phaser.GameObjects.GameObject {
  // Art audit B1: the Blender bag, faint like the drawing it replaces.
  const art = addUiIcon(scene, 'bag', x, y - 4, 64);
  if (art) return art.setAlpha(0.5);
  const g = scene.add.graphics({ x, y }).setAlpha(0.35);
  g.fillStyle(0x8a7a5c).fillRoundedRect(-18, -10, 36, 30, 10);
  g.fillStyle(0x6b5d45).fillRoundedRect(-12, -18, 24, 12, 5);
  g.lineStyle(2, 0xd8c8a0).lineBetween(-12, -8, 12, -8);
  g.lineStyle(2, 0xd8c8a0).strokeCircle(0, -22, 4);
  return g;
}

/** P-MENU2-g: localStorage, or null in private mode. */
function safeStore(): KeyStore | null {
  try {
    return window.localStorage;
  } catch {
    return null;
  }
}

/** P-MENU2-g: a small house drawn in code (a dojo piece in the Found strip). */
function houseIcon(scene: Phaser.Scene, x: number, y: number, size: number): Phaser.GameObjects.GameObject {
  // Art audit B1: the Blender house.
  const art = addUiIcon(scene, 'house', x, y, size * 1.15);
  if (art) return art;
  const g = scene.add.graphics({ x, y });
  const h = size / 2;
  g.fillStyle(0xc0392b).fillTriangle(-h, -h * 0.1, h, -h * 0.1, 0, -h);
  g.fillStyle(0xffd166).fillRect(-h * 0.7, -h * 0.1, h * 1.4, h * 1.1);
  g.fillStyle(0x3a2618).fillRect(-h * 0.2, h * 0.35, h * 0.4, h * 0.65);
  return g;
}

function RARITY_ORDER(item: GearItem): number {
  return ['common', 'uncommon', 'rare', 'epic', 'legendary'].indexOf(item.rarity);
}

/** "Signed off by Sensei Jay · Sat, Nov 2", or "Passed at White Belt" for the legacy grant. */
/** A short label for a Gate lock: "Basic Form 1", "Defense 6", "Kick 2". */
function shortName(r: RequirementStatus): string {
  return r.name.replace('Self-Defense ', 'Defense ').replace('Kick Combo ', 'Kick ');
}

/** Belt name color that stays readable on the dark floor (black belt text is lightened). */
function beltTextColor(color: string): string {
  const c = Phaser.Display.Color.HexStringToColor(color);
  return c.red + c.green + c.blue < 120 ? '#b9ad99' : color;
}

/** S3-P1b kata step layout, in screen points. */
/** Room for the step number: about 8 points a digit plus a gap. */
const numW = (n: string): number => 10 + 8 * n.length;
const KATA_ARROW_W = 16;
const KATA_GAP = 10;
const KATA_LINE = 22;
const GLYPH_DIR: Record<string, 'up' | 'down' | 'left' | 'right'> = { '↑': 'up', '↓': 'down', '←': 'left', '→': 'right' };
interface KataCell {
  n: string;
  arrows: Array<'up' | 'down' | 'left' | 'right'>;
  x: number;
  y: number;
}
/** Lays out kataArrows' text ("1 ←   2 →") step by step, wrapping at width. */
function kataLayout(line: string, width: number): KataCell[] {
  let x = 0;
  let y = 0;
  return line.split(/\s{3}/).filter(Boolean).map((c) => {
    const [n, a = ''] = c.trim().split(/\s+/);
    const arrows = [...a].map((ch) => GLYPH_DIR[ch]).filter(Boolean);
    const w = numW(n) + arrows.length * KATA_ARROW_W;
    if (x > 0 && x + w > width) {
      x = 0;
      y += KATA_LINE;
    }
    const cell = { n, arrows, x, y };
    x += w + KATA_GAP;
    return cell;
  });
}
function kataLines(line: string, width: number): number {
  const cells = kataLayout(line, width);
  return cells.length ? cells[cells.length - 1].y / KATA_LINE + 1 : 1;
}
/** A thick arrow about 14 points long centred on (cx, cy). */
function drawArrow(g: Phaser.GameObjects.Graphics, cx: number, cy: number, d: 'up' | 'down' | 'left' | 'right', color: number = KATA_INK.onDark.arrow): void {
  const r = 7;
  const [dx, dy] = d === 'up' ? [0, -1] : d === 'down' ? [0, 1] : d === 'left' ? [-1, 0] : [1, 0];
  const [px, py] = [-dy, dx];
  g.lineStyle(3, color, 1).lineBetween(cx - dx * r, cy - dy * r, cx + dx * (r - 4), cy + dy * (r - 4));
  g.fillStyle(color, 1).fillTriangle(cx + dx * r, cy + dy * r, cx + dx * (r - 6) + px * 5, cy + dy * (r - 6) + py * 5, cx + dx * (r - 6) - px * 5, cy + dy * (r - 6) - py * 5);
}

/** B11 (Jay OK Dec 13): each self-defense power's picture in the B4 icon pack. */
const DEFENSE_ICON: Record<string, string> = { 'lightning-slip': 'defense-slip', 'iron-grip': 'defense-grip', 'thunder-throw': 'defense-throw' };

/**
 * A gear slot's shape: the B11 Blender picture (wrapped fist, gi collar, jade charm; Jay OK Dec 13), dimmed when
 * `color` is one of the quiet browns. P-MENU2-f's code shape (a fist, a gi collar or a charm) is the fallback.
 */
function slotGlyph(scene: Phaser.Scene, slot: GearSlot, x: number, y: number, size: number, color: number): Phaser.GameObjects.GameObject {
  const art = addPackIcon(scene, ICONS_B4_PACK, `slot-${slot}`, x, y, size * 1.25);
  if (art) return art.setAlpha(color === 0x6b5440 || color === 0xd9c6a3 ? 0.6 : 1);
  const g = scene.add.graphics({ x, y });
  const s = size / 2;
  g.fillStyle(color, 1);
  if (slot === 'hands') {
    g.fillRoundedRect(-s * 0.8, -s * 0.5, s * 1.6, s * 1.2, s * 0.35);
    g.fillRoundedRect(-s * 0.8, -s * 0.9, s * 1.6, s * 0.5, s * 0.2);
  } else if (slot === 'gi') {
    g.fillTriangle(-s, -s * 0.7, -s * 0.15, -s * 0.7, -s * 0.15, s);
    g.fillTriangle(s, -s * 0.7, s * 0.15, -s * 0.7, s * 0.15, s);
    g.fillRect(-s, -s * 0.7, s * 0.35, s * 1.7);
    g.fillRect(s * 0.65, -s * 0.7, s * 0.35, s * 1.7);
  } else {
    g.fillTriangle(0, -s, s * 0.7, 0, -s * 0.7, 0);
    g.fillTriangle(0, s, s * 0.7, 0, -s * 0.7, 0);
    g.lineStyle(2, color, 1).lineBetween(0, -s, 0, -s * 1.15);
  }
  return g;
}

/**
 * Q-PREMIUM-2 M6: a trophy with no icon art yet (the katas) gets a code-drawn placeholder, a gold disc with an ink
 * star, never an empty circle. Same size as a real icon; art lands later.
 */
function placeholderIcon(scene: Phaser.Scene, x: number, y: number, size: number, earned: boolean): Phaser.GameObjects.GameObject {
  // B11 (Jay OK Dec 13): the Blender kata trophy (gold, or grey not yet); the disc and star are the fallback.
  const art = addPackIcon(scene, ICONS_B4_PACK, earned ? 'kata-trophy' : 'kata-trophy-grey', x, y, size * 1.1);
  if (art) return art;
  const r = size / 2;
  return scene.add.container(x, y, [
    scene.add.circle(0, 0, r, earned ? 0xffd166 : WOOD.grain, earned ? 0.9 : 0.3),
    scene.add.star(0, 0, 5, r / 3.2, r / 1.5, earned ? 0x7a4a22 : 0x6b5440, earned ? 1 : 0.5).setStrokeStyle(1.5, 0x3a2618, earned ? 0.8 : 0.4),
  ]);
}

/** B-POLISH-2: the cubby wrap rules: 3 lines max, tight line gap, and a hyphenated word too wide
 * for the padded width breaks after its hyphen ("Self-" / "Defense #1"). */
function wrapLikeCubby(txt: Phaser.GameObjects.Text, label: string, tw: number): Phaser.GameObjects.Text {
  txt.setLineSpacing(TROPHY_UI.cubbyLineGap).setMaxLines(TROPHY_UI.cubbyLines);
  if (txt.width > tw) txt.setText(label.replace(/-(?=\S)/g, '-\n'));
  return txt;
}

/**
 * R-STANCE-d1 QA: wrap a centred text to the narrowest width that keeps the same number of lines,
 * so the lines come out even and one word ("pick.") is never left alone on the last line.
 */
function balanceWrap(t: Phaser.GameObjects.Text, maxW: number): void {
  t.setWordWrapWidth(maxW);
  const lines = t.getWrappedText().length;
  if (lines < 2) return;
  let lo = 1, hi = Math.ceil(maxW);
  while (lo < hi) {
    const mid = Math.floor((lo + hi) / 2);
    t.setWordWrapWidth(mid);
    if (t.getWrappedText().length <= lines) hi = mid; else lo = mid + 1;
  }
  t.setWordWrapWidth(hi);
}
