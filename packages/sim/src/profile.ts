// The player's saved progress from play: gear, personal bests, and bad-luck
// protection. Plain data (the game stores it on the phone for now; on the server later).

import { noteClimb, readStory, type StorySave } from './story';
import { readKataBests, type KataBest } from './kataPractice';
import { readBeltEntry, type BeltEntry } from './beltEntry';
import { readNameEntry, type NameEntry } from './nameEntry';
import { newBlessing, readBlessing, type Blessing } from './blessing';
import { newDecorEarning, readDecorEarning, type DecorEarning } from './earning';
import { isPlayLimit, type PlayLimit } from './playTime';
import { COMBAT, CHALLENGE_FROM_TIER, DIFFICULTY, LOOT, SELL_PRICE, type Difficulty, type Rarity } from './config';
import type { Effect } from './effects';
import { GEAR_SLOTS, rarityRank, type GearItem, type GearSlot } from './loot';
import type { DojoState } from './dojo';
import type { XpGain } from './progression';
import type { ProgressSnapshot } from './rewards';
import type { RunSummary } from './run';
import { GUIDE_DONE } from './world';
import { newShopSave, readCoins, readShopSave, runCoins, type ShopSave } from './shop';
import { newCoinDay, readCoinDay, runCoinsToday, type CoinDay } from './economy';
import { readJournal, type JournalEntry, type NamedContent } from './named';
import { newLessonLog, readLessonLog, type LessonLog } from './lessons';
import { newWelcomeWeekLog, readWelcomeWeekLog, type WelcomeWeekLog } from './unlocks';

/** Home Tour stops (Jay, Nov 18): the dojo, the town, then back to the dojo's training station. */
export type HomeTourStop = 'dojo' | 'town' | 'board';
export const isHomeTourStop = (v: unknown): v is HomeTourStop => v === 'dojo' || v === 'town' || v === 'board';

export interface PersonalBests {
  /** Fastest full floor clear, in ticks (null until a floor is cleared). */
  fastestClearTicks: number | null;
  mostPerfects: number;
  longestCombo: number;
  mostSGrades: number;
}

export type BestKey = keyof PersonalBests;

/**
 * How the student's character looks, chosen at character creation and changeable in the
 * Home Dojo. Options are ids from the art (body "a"/"b", "face-01", "hair-02") and positions
 * in the art's colour swatches. The belt is never part of the look: it shows the real rank.
 */
export interface CharacterLook {
  body: string;
  face: string;
  hair: string;
  skin: number;
  hairColor: number;
  gi: number;
}

/** A saved look if it has the right shape, otherwise null (the student picks again). */
export function readLook(data: unknown): CharacterLook | null {
  const l = data as CharacterLook;
  if (!l || typeof l !== 'object') return null;
  const strings = [l.body, l.face, l.hair].every((v) => typeof v === 'string' && v.length > 0);
  const swatches = [l.skin, l.hairColor, l.gi].every((v) => Number.isInteger(v) && v >= 0);
  return strings && swatches ? { body: l.body, face: l.face, hair: l.hair, skin: l.skin, hairColor: l.hairColor, gi: l.gi } : null;
}

export interface Profile {
  version: 1;
  nextItemId: number;
  inventory: GearItem[];
  /** The uid of the item worn in each slot, or null. */
  equipped: Record<GearSlot, string | null>;
  /** Runs in a row without a Rare (bad-luck protection). */
  dryRuns: number;
  bests: PersonalBests;
  runsPlayed: number;
  floorsCleared: number;
  /** Floors played at each belt tier (key: tier), so a tier's first floor can be gentler. */
  floorsByTier: Record<string, number>;
  lastRun: { summary: RunSummary; newBests: BestKey[]; xp?: XpGain; /** One-time dojo pieces it earned (trophies, statues). */ earned?: string[]; /** LP-B4: coins it paid. */ coins?: number } | null;
  /** Experience level (capped by real rank) and experience toward the next level. */
  level: number;
  xp: number;
  /** The real progress the player has already celebrated, so new progress gets a reward moment. */
  seen: ProgressSnapshot | null;
  /** The Home Dojo (created on the first visit). */
  dojo: DojoState | null;
  /** The character's look, or null until the student makes their character. */
  look: CharacterLook | null;
  /** Sensei's guided first Counter: the next step to show (GUIDE_DONE once it's finished). */
  guideStep: number;
  /**
   * The difficulty the player plays on (milestone 7), or null until one is set (then Standard).
   * Every Tower run takes its difficulty from here, so elites and combat always agree.
   */
  difficulty: Difficulty | null;
  /** True once the player picks a difficulty themselves; then it is never changed for them (M7-P1). */
  difficultyChosenByPlayer: boolean;
  /** Parent setting (M7-P9): play-time limit in minutes, 0 = off (the default). */
  playLimitMinutes: PlayLimit;
  /** B-BELT: the belt and stripes a grown-up typed in (only ever raised), or null. */
  beltEntry: BeltEntry | null;
  /** Beta setup: the first name and last initial the player typed, or null (the feed's name shows). */
  nameEntry: NameEntry | null;
  /** Lost runs in a row on one floor (belt tier), for the kind Guided offer (M7-P1). */
  floorLosses: { tier: number; count: number } | null;
  /** The local date (YYYY-MM-DD) Guided was last offered, or null: at most once a day. */
  guidedOfferedOn: string | null;
  /** The one-time "You're on ..." home line has been shown. */
  difficultyLineShown: boolean;
  /** Street Smarts: best stars per scenario, and who the player picked as their grown-up. */
  streetSmarts: StreetSmartsSave;
  /** Monster Journal (M7-N1): named monsters met and beaten. Never counts, only yes/no. */
  monsterJournal: Record<string, JournalEntry>;
  /** Decor earning (S7): class pieces and one-time pieces already given. */
  decorEarning: DecorEarning;
  /** Tower runs started (finished or not); named monsters skip a profile's first few. */
  runsStarted: number;
  /** Sensei's Lessons (M7-P5): lessons seen and the days with a run (sessions). */
  lessons: LessonLog;
  /** Welcome Week (M7-P7): whether it applies, and the systems met so far. */
  welcomeWeek: WelcomeWeekLog;
  /** LP-B1: the "This is your Path" card was seen (new players start true: they never had the old screens). */
  pathIntroSeen: boolean;
  /** LP-B2: Sensei showed the Creed Scroll (once, after the first class check-in). */
  creedSeen: boolean;
  /** Home Tour (Jay, Nov 18): where Sensei's walk-around after the tutorial floor is (null = none, or done). */
  homeTour: HomeTourStop | null;
  /** The Home Tour was started once (a tutorial replay from the Book never starts it again). */
  homeTourDone: boolean;
  /** Story Chapters (Nov 24): chapters finished, climbs since the last one, the open chapter's step. */
  story: StorySave;
  /** Nov 20 (Jay): the best Star Wall score (the throwing star game in the Action Zone). Just for fun: no power, no items. */
  starWallBest: number;
  /** Nov 20 (Jay): kata practice bests per kata id (fastest time trial, fewest wrong moves). */
  kataBests: Record<string, KataBest>;
  /**
   * Dec 3 (Action Zone practice): clean practice runs (no mistakes, no hint) per item, keys "kata:<kataId>",
   * "defense:<number>", "kick:<number>". Feeds the Polished and Mastered looks; never lost.
   */
  practiceClean: Record<string, number>;
  /** Dec 3: the most clean techniques in one Sensei Calls round. */
  senseiCallsBest: number;
  /** LP-B3: the best weekly class streak ever (weeks); the aura reads it, so it never shrinks. */
  bestStreakWeeks: number;
  /** LP-B4: coins from runs and Class Chests, spent only in the looks shop (never below 0). */
  coins: number;
  /** Nov 23 (economy): today's counts for the "full pay for the first few" rule. */
  coinDay: CoinDay;
  /** Nov 23: one-time coin bonuses already paid (e.g. "kata:keon", the first clean run). */
  coinOnce: string[];
  /** Nov 23: real achievements already paid in coins (null until the game first looks: then only noted). */
  realPaid: string[] | null;
  /** LP-B4: looks bought in the shop and the ones worn. */
  shop: ShopSave;
  /**
   * P-MENU-f: the belt ids whose Sensei's Seal the player has already seen lit (each rings its
   * bell once). null = an old save from before this field; the first Gate view fills it in
   * with the Seal that is already lit, silently (see sealBell).
   */
  sealsSeen: string[] | null;
  /**
   * P-MENU2-c: the Trophy Case cubby ids whose unlock moment has played (each plays once).
   * null = an old save from before this field; the first Trophy Case view fills it in with
   * every cubby already earned, silently (see newTrophies).
   */
  trophiesSeen: string[] | null;
  /**
   * Q-PREM-BOSSWIN: the one-time 'Floor Keeper defeated!' moment has played. An old save from
   * before this field counts as celebrated when it has already cleared a floor (no late replay).
   */
  keeperCelebrated: boolean;
  /**
   * R-CHALLENGE P4: Challenge pattern attacks (`enemyId:attackName`) whose first-sight Sensei line
   * has played. An old save starts empty, so each line plays once for everyone.
   */
  patternsSeen: string[];
  /**
   * P-MENU2-d: the Fighting Style the student picked (starting Stance and Virtue), or null for
   * today's default (Beginner's Stance first, strongest Virtue). The Strike and Seals come from the other loadout slots.
   */
  loadout: Loadout | null;
  /**
   * R-PROGRESSION-BETA (PB-01): true once the slot seed (`seedLoadoutV2`) has run. New profiles, and
   * old saves that never played and picked nothing, start true; an older save starts false.
   */
  loadoutV2: boolean;
  /**
   * PB-03: true once the Strike slot has been filled (`seedStrikeSlot`, or `seedLoadoutV2` which
   * fills it too). PB-02 saves seeded before any Strike could be earned start false so it runs once.
   */
  strikeSeeded: boolean;
  /** PB-01: true while the one-time "Your Seals now go in slots" note has not been dismissed. */
  showSlotNote: boolean;
  /**
   * PB-05: Fighting Style pick ids already opened. null means the screen has not been opened
   * yet, so the first visit marks what they already earned (no dots) and a later unlock gets a New dot.
   */
  styleSeen: string[] | null;
  /** PB-05: first-use help line ids already shown. Missing on an old save means none. */
  styleHelpSeen: string[];
  /** OV-B1: Sensei's Pick. On (the default) puts each new Kick and Defense in its slot after a sign-off. */
  senseiPick: boolean;
  /**
   * OV-B1: Strike and Seal family ids Sensei's Pick already knows about. null until the first
   * check, which only records what is earned, so older moves are never moved.
   */
  picksKnown: string[] | null;
  /**
   * Three Powers: true once `seedDefenseSlot` has put the newest earned self-defense power in the
   * slot of a save from before the slot. New profiles start true; an older save that has played starts false.
   */
  defenseSeeded: boolean;
  /** OV-B5: the Dojo Blessing, counted in Tower runs. */
  blessing: Blessing;
  /**
   * R-STANCE-g: Stance ids this student keeps without a teacher's sign-off. Students who played
   * before Open Leg (Ready) needed a sign-off keep it (Manager Q5 (b)).
   */
  grandfatheredStances: string[];
  /** R-STANCE-g: true once the Open Leg grandfathering check has run (new profiles start true), so it runs once. */
  stanceMigrated: boolean;
}

/**
 * P-MENU2-d: the Fighting Style picks. R-PROGRESSION-BETA (PB-01) grows it from two picks to five
 * slots. Each single pick is an id, or null for the default; unearned picks are ignored. A save
 * with only `{ stance, virtue }` still loads (the new fields read as null, null and []).
 */
export interface Loadout {
  stance: string | null;
  virtue: string | null;
  /** A Strike id. null = Spin Kick (the default). */
  strike: string | null;
  /** A kata power id. null = no kata power this run. */
  kata: string | null;
  /** Seal family ids, at most `sealSlots(tier)`, no repeats. Seals are hidden from players; kept so old saves load unchanged. */
  seals: string[];
  /** Three Powers: the self-defense power id on its button. null = Sensei's Pick (newest earned) or none. */
  defense: string | null;
}

/** An empty loadout: every slot at its default. */
export function emptyLoadout(): Loadout {
  return { stance: null, virtue: null, strike: null, kata: null, seals: [], defense: null };
}

const LOADOUT_ID = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

/**
 * Retired Stance ids. R-STANCE-a renamed Forms to Stances; R-STANCE-d1 replaced Rooted and
 * Flowing with Cat, Front, Fighting and Horse. A pick of any of these goes back to Ready (null,
 * the default), per the Manager's call. Only the save migration reads these.
 */
const OLD_STANCE_IDS: Readonly<Record<string, null>> = { 'rooted-form': null, 'flowing-form': null, 'rooted-stance': null, 'flowing-stance': null };

/**
 * R-STANCE-a save migration: saves from before the rename keep the pick under `form`, with the
 * old ids. Retired ids become null (Ready). `stance` wins when both keys are there; `form` is dropped either way. Running it on
 * its own output changes nothing.
 */
export function migrateLoadout(data: unknown): unknown {
  if (!data || typeof data !== 'object' || Array.isArray(data)) return data;
  const { form, ...rest } = data as Record<string, unknown>;
  const stance = 'stance' in rest ? rest.stance : form;
  return { ...rest, stance: typeof stance === 'string' && Object.prototype.hasOwnProperty.call(OLD_STANCE_IDS, stance) ? OLD_STANCE_IDS[stance] : stance };
}

/** A saved loadout if it has the right shape, otherwise null (today's default). */
export function readLoadout(data: unknown): Loadout | null {
  const l = migrateLoadout(data) as Loadout;
  if (!l || typeof l !== 'object') return null;
  // Ability ids are lowercase words joined by hyphens ("rooted-stance"). Anything else, or a
  // name every object has built in ("constructor", "toString", "__proto__"), is dropped.
  const id = (v: unknown) => (typeof v === 'string' && LOADOUT_ID.test(v) && !(v in Object.prototype) ? v : null);
  const seals = Array.isArray(l.seals) ? l.seals.map(id).filter((v, i, all): v is string => v !== null && all.indexOf(v) === i) : [];
  // Three Powers: an old save's Tool Belt pockets (`tools`) are dropped quietly.
  const out: Loadout = { stance: id(l.stance), virtue: id(l.virtue), strike: id(l.strike), kata: id(l.kata), seals, defense: id(l.defense) };
  // R-STANCE-d1 (Manager): an old Form save keeps its migrated stance even with no virtue, so
  // { form: 'rooted-form' } becomes { stance: null (Ready), virtue: null (default) }, not null.
  const raw = data as Record<string, unknown>;
  const hadStance = 'form' in raw || raw.stance === null || (typeof raw.stance === 'string' && Object.prototype.hasOwnProperty.call(OLD_STANCE_IDS, raw.stance));
  return out.stance || out.virtue || out.strike || out.kata || out.defense || out.seals.length > 0 || hadStance ? out : null;
}

export interface StreetSmartsSave {
  best: Record<string, number>;
  grownup: 'Mom' | 'Dad' | null;
}

/** Reads the saved clean-run counts, dropping anything malformed. */
export function readPracticeClean(raw: unknown): Record<string, number> {
  const out: Record<string, number> = {};
  if (!raw || typeof raw !== 'object') return out;
  for (const [k, n] of Object.entries(raw as Record<string, unknown>)) if (typeof n === 'number' && Number.isFinite(n) && n >= 1 && !(k in Object.prototype)) out[k] = Math.floor(n);
  return out;
}

/** One more clean practice run of this item (Dec 3). */
export function recordPracticeClean(profile: Profile, key: string): void {
  profile.practiceClean[key] = (profile.practiceClean[key] ?? 0) + 1;
}

export function newProfile(): Profile {
  return {
    version: 1,
    nextItemId: 1,
    inventory: [],
    equipped: { hands: null, gi: null, charm: null },
    dryRuns: 0,
    bests: { fastestClearTicks: null, mostPerfects: 0, longestCombo: 0, mostSGrades: 0 },
    runsPlayed: 0,
    floorsCleared: 0,
    floorsByTier: {},
    lastRun: null,
    level: 1,
    xp: 0,
    seen: null,
    dojo: null,
    look: null,
    guideStep: 0,
    streetSmarts: { best: {}, grownup: null },
    difficulty: null,
    difficultyChosenByPlayer: false,
    playLimitMinutes: 0,
    beltEntry: null,
    nameEntry: null,
    floorLosses: null,
    guidedOfferedOn: null,
    difficultyLineShown: false,
    monsterJournal: {},
    decorEarning: newDecorEarning(),
    runsStarted: 0,
    lessons: newLessonLog(),
    welcomeWeek: newWelcomeWeekLog(),
    pathIntroSeen: true,
    creedSeen: false,
    homeTour: null,
    homeTourDone: false,
    story: readStory(undefined, false),
    starWallBest: 0,
    kataBests: {},
    practiceClean: {},
    senseiCallsBest: 0,
    bestStreakWeeks: 0,
    coins: 0,
    coinDay: newCoinDay(),
    coinOnce: [],
    realPaid: null,
    shop: newShopSave(),
    sealsSeen: [],
    trophiesSeen: [],
    keeperCelebrated: false,
    patternsSeen: [],
    loadout: null,
    loadoutV2: true,
    showSlotNote: false,
    styleSeen: null,
    styleHelpSeen: [],
    senseiPick: true,
    picksKnown: null,
    defenseSeeded: true,
    blessing: newBlessing(),
    strikeSeeded: true,
    grandfatheredStances: [],
    stanceMigrated: true,
  };
}

/** R-STANCE-g: the Open Leg (Ready) Stance's id. Before R-STANCE-g it was the default every student had. */
export const READY_STANCE_ID = 'ready-stance';

/**
 * R-STANCE-g save migration (Manager Q5 (b)), run once per save. A save from before R-STANCE-g that
 * has played a run, or has a Stance pick at all (d1 already moved Rooted and Flowing picks to
 * null, which then meant Ready), keeps Open Leg without a sign-off. If its pick was the old default
 * (null, or the old 'beginners-stance' that played as Ready) it starts in Open Leg. New profiles are
 * marked done, so this never makes a new player Ready, and running it again changes nothing.
 */
export function migrateReadyStance(raw: { runsPlayed?: unknown; stanceMigrated?: unknown; grandfatheredStances?: unknown }, loadout: Loadout | null): Pick<Profile, 'loadout' | 'grandfatheredStances' | 'stanceMigrated'> {
  const kept = Array.isArray(raw.grandfatheredStances) ? raw.grandfatheredStances.filter((v): v is string => typeof v === 'string') : [];
  if (raw.stanceMigrated === true) return { loadout, grandfatheredStances: kept, stanceMigrated: true };
  const played = typeof raw.runsPlayed === 'number' && raw.runsPlayed > 0;
  if (!played && !loadout) return { loadout, grandfatheredStances: kept, stanceMigrated: true };
  const grandfatheredStances = kept.includes(READY_STANCE_ID) ? kept : [...kept, READY_STANCE_ID];
  const wasDefault = !loadout || loadout.stance === null || loadout.stance === 'beginners-stance';
  return { loadout: wasDefault ? { ...(loadout ?? emptyLoadout()), stance: READY_STANCE_ID } : loadout, grandfatheredStances, stanceMigrated: true };
}

/**
 * PB-01: the two slot-seed flags of a saved profile. An old save that has played, or has any
 * pick, starts with `loadoutV2` false so `seedLoadoutV2` runs once; one that never played and
 * picked nothing is already in the new shape. A missing `showSlotNote` is false. PB-03:
 * `strikeSeeded` is read the same way: a save from before it that has played or has a pick starts
 * false (so `seedStrikeSlot` or `seedLoadoutV2` runs once); one that never played is already seeded.
 */
function readLoadoutV2Flags(p: { loadoutV2?: unknown; showSlotNote?: unknown; strikeSeeded?: unknown; runsPlayed?: unknown; loadout?: unknown }): Pick<Profile, 'loadoutV2' | 'showSlotNote' | 'strikeSeeded'> {
  const fresh = !(typeof p.runsPlayed === 'number' && p.runsPlayed > 0) && readLoadout(p.loadout) === null;
  return { loadoutV2: typeof p.loadoutV2 === 'boolean' ? p.loadoutV2 : fresh, showSlotNote: p.showSlotNote === true, strikeSeeded: typeof p.strikeSeeded === 'boolean' ? p.strikeSeeded : fresh };
}

/** Reads a saved profile, falling back to a fresh one if it's missing or damaged. */
function readFloorLosses(v: unknown): Profile['floorLosses'] {
  const o = v as { tier?: unknown; count?: unknown } | null;
  return o && typeof o.tier === 'number' && typeof o.count === 'number' ? { tier: o.tier, count: o.count } : null;
}

export function loadProfile(data: unknown): Profile {
  const p = data as Profile;
  if (!p || typeof p !== 'object' || p.version !== 1 || !Array.isArray(p.inventory) || !p.equipped || !p.bests) {
    return newProfile();
  }
  const fresh = newProfile();
  const out: Profile = { ...fresh, ...p, equipped: { ...fresh.equipped, ...p.equipped }, bests: { ...fresh.bests, ...p.bests }, floorsByTier: p.floorsByTier && typeof p.floorsByTier === 'object' ? { ...p.floorsByTier } : {}, look: readLook(p.look), guideStep: typeof p.guideStep === 'number' ? p.guideStep : p.runsPlayed > 0 ? GUIDE_DONE : 0, streetSmarts: readStreetSmarts(p.streetSmarts), difficulty: isDifficulty(p.difficulty) ? p.difficulty : null, difficultyChosenByPlayer: p.difficultyChosenByPlayer === true, floorLosses: readFloorLosses(p.floorLosses), guidedOfferedOn: typeof p.guidedOfferedOn === 'string' ? p.guidedOfferedOn : null, difficultyLineShown: p.difficultyLineShown === true, playLimitMinutes: isPlayLimit(p.playLimitMinutes) ? p.playLimitMinutes : 0, beltEntry: readBeltEntry(p.beltEntry), nameEntry: readNameEntry(p.nameEntry), monsterJournal: readJournal(p.monsterJournal), decorEarning: readDecorEarning(p.decorEarning), runsStarted: typeof p.runsStarted === 'number' && p.runsStarted >= 0 ? p.runsStarted : p.runsPlayed ?? 0, lessons: readLessonLog(p.lessons), welcomeWeek: p.welcomeWeek ? readWelcomeWeekLog(p.welcomeWeek) : { existing: (p.runsPlayed ?? 0) > 0 ? false : null, introduced: [] }, pathIntroSeen: typeof p.pathIntroSeen === 'boolean' ? p.pathIntroSeen : !((p.runsPlayed ?? 0) > 0), creedSeen: p.creedSeen === true, homeTour: isHomeTourStop(p.homeTour) ? p.homeTour : null, homeTourDone: typeof p.homeTourDone === 'boolean' ? p.homeTourDone : (p.runsPlayed ?? 0) > 0, story: readStory(p.story, (p.runsPlayed ?? 0) > 0 || p.homeTourDone === true), starWallBest: typeof p.starWallBest === 'number' && p.starWallBest > 0 ? Math.floor(p.starWallBest) : 0, kataBests: readKataBests(p.kataBests), practiceClean: readPracticeClean(p.practiceClean), senseiCallsBest: typeof p.senseiCallsBest === 'number' && p.senseiCallsBest > 0 ? Math.floor(p.senseiCallsBest) : 0, bestStreakWeeks: typeof p.bestStreakWeeks === 'number' && p.bestStreakWeeks > 0 ? Math.floor(p.bestStreakWeeks) : 0, coins: readCoins(p.coins), coinDay: readCoinDay(p.coinDay), coinOnce: Array.isArray(p.coinOnce) ? p.coinOnce.filter((v) => typeof v === 'string') : [], realPaid: Array.isArray(p.realPaid) ? p.realPaid.filter((v) => typeof v === 'string') : null, shop: readShopSave(p.shop), sealsSeen: Array.isArray(p.sealsSeen) ? p.sealsSeen.filter((v) => typeof v === 'string') : null, trophiesSeen: Array.isArray(p.trophiesSeen) ? p.trophiesSeen.filter((v) => typeof v === 'string') : null, keeperCelebrated: typeof p.keeperCelebrated === 'boolean' ? p.keeperCelebrated : oldKeeperWin(p.lastRun), patternsSeen: Array.isArray(p.patternsSeen) ? p.patternsSeen.filter((v) => typeof v === 'string') : [], styleSeen: Array.isArray(p.styleSeen) ? p.styleSeen.filter((v) => typeof v === 'string') : null, styleHelpSeen: Array.isArray(p.styleHelpSeen) ? p.styleHelpSeen.filter((v) => typeof v === 'string') : [], senseiPick: p.senseiPick !== false, picksKnown: Array.isArray(p.picksKnown) ? p.picksKnown.filter((v) => typeof v === 'string') : null, defenseSeeded: typeof p.defenseSeeded === 'boolean' ? p.defenseSeeded : !((p.runsPlayed ?? 0) > 0) && readLoadout(p.loadout) === null, blessing: readBlessing(p.blessing), ...migrateReadyStance(p, readLoadout(p.loadout)), ...readLoadoutV2Flags(p) };
  // Three Powers: the Tool Belt's one-time flag is gone; an old save's copy is dropped.
  delete (out as Profile & { toolBeltSeeded?: unknown }).toolBeltSeeded;
  return out;
}

function readStreetSmarts(v: unknown): StreetSmartsSave {
  const s = v as Partial<StreetSmartsSave> | undefined;
  const best: Record<string, number> = {};
  if (s?.best && typeof s.best === 'object') for (const [k, n] of Object.entries(s.best)) if (typeof n === 'number') best[k] = n;
  return { best, grownup: s?.grownup === 'Mom' || s?.grownup === 'Dad' ? s.grownup : null };
}

/** Marks a named monster as met in the Monster Journal. Returns true the first time. */
export function meetNamed(profile: Profile, run: { test: boolean }, id: string): boolean {
  // Test-link runs (?named=, ?room=, ...) never write the journal (K10).
  if (run.test) return false;
  const e = profile.monsterJournal[id];
  if (e?.met) return false;
  profile.monsterJournal[id] = { met: true, beaten: e?.beaten ?? false };
  return true;
}

/**
 * Marks a named monster as beaten. The first win only returns its sticker (a Home Dojo
 * decoration id) to give; later wins and test-link runs return null and give nothing.
 */
export function beatNamed(profile: Profile, run: { test: boolean }, named: NamedContent, id: string): string | null {
  // Test-link runs never stamp the journal or give the sticker (K10).
  if (run.test) return null;
  const e = profile.monsterJournal[id];
  if (e?.beaten) return null;
  profile.monsterJournal[id] = { met: true, beaten: true };
  return named.monsters.find((m) => m.id === id)?.sticker ?? null;
}

/** Keeps the best star count for a finished scenario. Returns true if it's a new best. */
export function recordScenario(profile: Profile, id: string, stars: number): boolean {
  const old = profile.streetSmarts.best[id] ?? -1;
  if (stars <= old) return false;
  profile.streetSmarts.best[id] = stars;
  return true;
}

export function wornItem(profile: Profile, slot: GearSlot): GearItem | null {
  const uid = profile.equipped[slot];
  return uid ? profile.inventory.find((i) => i.uid === uid) ?? null : null;
}

/** The player's stats with worn gear, plus worn charm effects. */
export function playerStats(profile: Profile): { maxHealth: number; power: number; guard: number; effects: Effect[] } {
  const out = { maxHealth: COMBAT.player.maxHealth, power: COMBAT.player.power, guard: COMBAT.player.guard, effects: [] as Effect[] };
  for (const slot of GEAR_SLOTS) {
    const item = wornItem(profile, slot);
    if (!item) continue;
    out.maxHealth += item.stats.maxHealth;
    out.power += item.stats.power;
    out.guard += item.stats.guard;
    if (item.effect) out.effects.push(item.effect);
  }
  return out;
}

/** Wear an item (replacing whatever was in that slot). */
export function equip(profile: Profile, uid: string): boolean {
  const item = profile.inventory.find((i) => i.uid === uid);
  if (!item) return false;
  profile.equipped[item.slot] = uid;
  return true;
}

export function unequip(profile: Profile, slot: GearSlot): void {
  profile.equipped[slot] = null;
}

/** Removes an item from the bag (and takes it off if worn). */
export function letGo(profile: Profile, uid: string): void {
  for (const slot of GEAR_SLOTS) if (profile.equipped[slot] === uid) profile.equipped[slot] = null;
  profile.inventory = profile.inventory.filter((i) => i.uid !== uid);
}

/** What Hannah pays for a piece of gear at the pro shop (Nov 23). */
export function sellValue(item: GearItem): number {
  return SELL_PRICE[item.rarity];
}

/** Gear that can be sold: everything in the bag that isn't being worn. */
export function sellable(profile: Profile): GearItem[] {
  const worn = new Set(GEAR_SLOTS.map((s) => profile.equipped[s]).filter(Boolean));
  return profile.inventory.filter((i) => !worn.has(i.uid));
}

/**
 * Sells pieces of gear to Hannah: each leaves the bag and its price is added to the coins. Worn gear and unknown
 * ids are skipped. Returns the coins paid (0 if nothing was sold).
 */
export function sellGear(profile: Profile, uids: readonly string[]): number {
  const ok = new Set(sellable(profile).map((i) => i.uid));
  let paid = 0;
  for (const uid of new Set(uids)) {
    if (!ok.has(uid)) continue;
    const item = profile.inventory.find((i) => i.uid === uid)!;
    paid += sellValue(item);
    profile.inventory = profile.inventory.filter((i) => i.uid !== uid);
  }
  profile.coins += paid;
  return paid;
}

/**
 * Brings a finished run home: items go into the bag (empty slots are filled
 * automatically), bad-luck protection updates, and personal bests are checked.
 * Returns which personal bests were beaten.
 */
export function finishRun(profile: Profile, summary: RunSummary, day?: string): BestKey[] {
  const items = summary.items.map((item) => ({ ...item, uid: `i${profile.nextItemId++}` }));
  profile.inventory.push(...items);
  for (const item of items) {
    if (!profile.equipped[item.slot]) profile.equipped[item.slot] = item.uid;
  }
  const best: Rarity = 'rare';
  const foundRare = items.some((i) => rarityRank(i.rarity) >= rarityRank(best));
  profile.dryRuns = foundRare ? 0 : Math.min(profile.dryRuns + 1, LOOT.guaranteedRareOnRun - 1);
  profile.runsPlayed++;
  noteClimb(profile.story, summary);
  // Nov 23: with the day given, the daily rule applies (full pay for the first few runs of the day, then half).
  const coins = day === undefined ? runCoins(summary) : runCoinsToday(profile, runCoins(summary), day);
  profile.coins += coins;

  const newBests: BestKey[] = [];
  const b = profile.bests;
  if (summary.test) {
    profile.lastRun = { summary: { ...summary, items }, newBests, coins };
    return newBests;
  }
  const tier = String(summary.tier ?? 1);
  profile.floorsByTier[tier] = (profile.floorsByTier[tier] ?? 0) + 1;
  if (summary.result === 'cleared') {
    profile.floorsCleared++;
    if (b.fastestClearTicks === null || summary.ticks < b.fastestClearTicks) {
      b.fastestClearTicks = summary.ticks;
      newBests.push('fastestClearTicks');
    }
  }
  if (summary.perfects > b.mostPerfects) {
    b.mostPerfects = summary.perfects;
    newBests.push('mostPerfects');
  }
  if (summary.bestCombo > b.longestCombo) {
    b.longestCombo = summary.bestCombo;
    newBests.push('longestCombo');
  }
  if (summary.sGrades > b.mostSGrades) {
    b.mostSGrades = summary.sGrades;
    newBests.push('mostSGrades');
  }
  profile.lastRun = { summary: { ...summary, items }, newBests, coins };
  return newBests;
}

/** True when the student hasn't played a (real) floor at this belt tier yet. */
export function firstFloorOfTier(profile: Profile, tier: number): boolean {
  return (profile.floorsByTier[String(tier)] ?? 0) === 0;
}

function isDifficulty(v: unknown): v is Difficulty {
  return typeof v === 'string' && v in DIFFICULTY;
}

/**
 * The difficulty a Tower run is played on: a ?difficulty= test link wins, then the player's
 * setting, then Standard. The run passes it to both the elite rules and the room's combat.
 */
export function runDifficulty(profile: Profile, testLink: string | null = null, tier?: number): Difficulty {
  if (isDifficulty(testLink)) return testLink;
  return activeDifficulty(profile, tier);
}

/** R-CHALLENGE P6 (core-design §13): Challenge unlocks at the 4th belt. */
export function challengeUnlocked(tier: number): boolean {
  return tier >= CHALLENGE_FROM_TIER;
}

/**
 * The difficulty the player is really on: their setting, else Standard. A Challenge pick below
 * the 4th belt plays (and shows in Settings) as Standard, but the stored choice is kept, so it
 * comes back at the 4th belt. With no tier given, nothing is locked.
 */
export function activeDifficulty(profile: Profile, tier?: number): Difficulty {
  const d = profile.difficulty ?? COMBAT.defaultDifficulty;
  return d === 'challenge' && tier !== undefined && !challengeUnlocked(tier) ? 'standard' : d;
}

/**
 * OV-B3 (Jay, Nov 14): the youngest age bands (content/settings/difficulty.json) start on Guided;
 * everyone else starts on the default (Standard, "Steady" for kids).
 */
export function startingDifficulty(ageBand: string, guidedAgeBands: readonly string[]): Difficulty {
  return guidedAgeBands.includes(ageBand) ? 'guided' : COMBAT.defaultDifficulty;
}

/**
 * Gives the profile a real difficulty the first time it's needed. A difficulty already set or
 * chosen is never changed, so an existing save keeps its setting. Returns true if it set one.
 */
export function settleDifficulty(profile: Profile, start: Difficulty = COMBAT.defaultDifficulty): boolean {
  if (profile.difficultyChosenByPlayer || profile.difficulty !== null) return false;
  profile.difficulty = start;
  return true;
}

/** When Guided is offered after losses (content/settings/difficulty.json). */
export interface GuidedOfferRules {
  /** Lost runs in a row on the same floor (belt tier) before Guided is offered. */
  offerAfterLosses: number;
}

/** Counts lost runs in a row on one floor (belt tier). A cleared floor resets it; a rest doesn't count. */
export function recordFloorResult(profile: Profile, tier: number, result: 'cleared' | 'lost' | 'rested'): void {
  if (result === 'cleared') profile.floorLosses = null;
  else if (result === 'lost')
    profile.floorLosses = profile.floorLosses?.tier === tier ? { tier, count: profile.floorLosses.count + 1 } : { tier, count: 1 };
}

/**
 * True when Guided should be kindly offered: enough lost runs in a row on this floor, not on
 * Guided already, and not offered yet today (`today` is the local date, YYYY-MM-DD).
 * Only an offer: the difficulty never changes unless the player picks it.
 */
export function shouldOfferGuided(profile: Profile, tier: number, rules: GuidedOfferRules, today: string): boolean {
  const losses = profile.floorLosses;
  return profile.difficulty !== 'guided' && profile.guidedOfferedOn !== today && losses?.tier === tier && losses.count >= rules.offerAfterLosses;
}

/** The offer was shown (whatever the answer): not again today. */
export function markGuidedOffered(profile: Profile, today: string): void {
  profile.guidedOfferedOn = today;
}

/** The player picks a difficulty in Settings; from now on it's theirs. */
export function chooseDifficulty(profile: Profile, difficulty: Difficulty): void {
  profile.difficulty = difficulty;
  profile.difficultyChosenByPlayer = true;
}

/**
 * Only a brand-new profile plays the tutorial floor (M7-P2, Manager call): no run started
 * or finished yet. Saves from before runsStarted count their finished runs instead.
 */
export function getsTutorialFloor(profile: Pick<Profile, 'runsStarted' | 'runsPlayed'>): boolean {
  return profile.runsStarted === 0 && profile.runsPlayed === 0;
}

/**
 * P-MENU-f: should this Gate view ring the Seal's bell (and pop it)? Rings only the first time
 * the Seal for `beltId` is seen lit. An old save (sealsSeen null) is migrated silently: a Seal
 * that is already lit counts as seen, so returning players get no bell. Only ever adds ids.
 */
/** R-CHALLENGE P4: true the first time this save sees the pattern `key` (and marks it seen). */
export function firstPatternSight(profile: Profile, key: string): boolean {
  if (profile.patternsSeen.includes(key)) return false;
  profile.patternsSeen = [...profile.patternsSeen, key];
  return true;
}

/**
 * P-MENU2-c: which of the cubbies on screen (`shown`, earned ids) should play their unlock
 * moment now. Each plays once and is saved as seen. An old save (trophiesSeen null) is migrated
 * silently: everything in `earned` counts as seen, so returning players get no replays.
 */
export function newTrophies(profile: Profile, earned: readonly string[], shown: readonly string[]): string[] {
  if (profile.trophiesSeen === null) {
    profile.trophiesSeen = [...earned];
    return [];
  }
  const seen = profile.trophiesSeen;
  const fresh = shown.filter((id, i) => !seen.includes(id) && shown.indexOf(id) === i);
  seen.push(...fresh);
  return fresh;
}

/** Q-PREM-BOSSWIN: the only boss whose first clear gets the big moment (not the Hearth Cook). */
/**
 * Old saves (no keeperCelebrated): the only proof of a real Floor Keeper win in the save is the
 * last run's summary (a cleared, non-tutorial, non-test floor that beat the floor-keeper).
 * floorsCleared, floorsByTier and the keeper trophy all count the tutorial keep too, so they
 * can't tell. No proof means not celebrated, so the moment still plays.
 */
function oldKeeperWin(last: unknown): boolean {
  const s = (last as { summary?: Partial<RunSummary> } | null | undefined)?.summary;
  return !!s && s.result === 'cleared' && s.tutorial !== true && s.test !== true && Array.isArray(s.defeated) && s.defeated.includes(FLOOR_KEEPER_ID);
}

export const FLOOR_KEEPER_ID = 'floor-keeper';

/**
 * Q-PREM-BOSSWIN: should this finished floor play the one-time 'Floor Keeper defeated!' moment?
 * Only a cleared real floor whose boss is the Floor Keeper counts: not the tutorial keep, not a
 * test link, not the Hearth Cook. Plays once per save: a yes also marks it as celebrated.
 */
export function keeperWin(
  profile: Profile,
  run: { tutorial: boolean; test: boolean },
  result: 'cleared' | 'lost' | 'rested',
  bossId: string | undefined,
): boolean {
  if (profile.keeperCelebrated || result !== 'cleared' || run.tutorial || run.test || bossId !== FLOOR_KEEPER_ID) return false;
  profile.keeperCelebrated = true;
  return true;
}

export function sealBell(profile: Profile, beltId: string, lit: boolean): boolean {
  const old = profile.sealsSeen === null;
  const seen = profile.sealsSeen ?? [];
  profile.sealsSeen = seen;
  if (!lit || seen.includes(beltId)) return false;
  seen.push(beltId);
  return !old;
}

