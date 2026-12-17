// The player's look (body, face, hair, colours), chosen from the art's options at character
// creation and changeable in the Home Dojo. It's saved with the student's progress.
// The belt is never part of the look: it always shows the real rank.

import { wornColors, wornSkins, type CharacterLook } from '@dojo/sim';
import type { PackName } from '../art/art';
import { loadSave, writeSave } from './save';
import { SHOP } from './shop';

export type Body = 'a' | 'b';

export interface PlayerLook {
  body: Body;
  /** e.g. "face-01" (6 faces). */
  face: string;
  /** e.g. "hair-02" (18 hair styles; 13-18 added Nov 23 for balance). */
  hair: string;
  /** Positions in the art's palettes (10 swatches each). */
  skin: number;
  hairColor: number;
  gi: number;
  /** LP-B4: shop dyes worn over the gi and hair colours ("#rrggbb"), never saved in the look. */
  dye?: { gi: string | null; hair: string | null };
  /** Visual overhaul (Nov 22): shop skins worn (art layer ids), never saved in the look. */
  wear?: { outfit: string | null; hat: string | null; back: string | null; hidesHair: boolean };
}

export const FACES = ['face-01', 'face-02', 'face-03', 'face-04', 'face-05', 'face-06'];
export const HAIRS = Array.from({ length: 18 }, (_, i) => `hair-${String(i + 1).padStart(2, '0')}`);
export const SWATCHES = 10;

/** The approved Batch 1 look: face 1, the short hair, warm skin, dark brown hair, white gi. */
export const DEFAULT_LOOK: PlayerLook = { body: 'a', face: 'face-01', hair: 'hair-02', skin: 1, hairColor: 1, gi: 0 };

/** Where the testing screen kept a look before character creation existed (read once as a starting point). */
const OLD_TEST_KEY = 'dojo-ascent-look';

/** A look that matches the art's options, or null. */
function valid(l: Partial<CharacterLook> | null | undefined): PlayerLook | null {
  if (!l) return null;
  const look = { ...DEFAULT_LOOK, ...l } as PlayerLook;
  const swatch = (n: number) => Number.isInteger(n) && n >= 0 && n < SWATCHES;
  const ok =
    (look.body === 'a' || look.body === 'b') &&
    FACES.includes(look.face) &&
    HAIRS.includes(look.hair) &&
    swatch(look.skin) &&
    swatch(look.hairColor) &&
    swatch(look.gi);
  return ok ? look : null;
}

/** True once the student has made their character. */
export function hasLook(): boolean {
  return valid(loadSave().look) !== null;
}

/** The student's look (or the default look before they've made their character). */
export function loadLook(): PlayerLook {
  const profile = loadSave();
  const saved = valid(profile.look);
  if (saved) return { ...saved, dye: wornColors(profile, SHOP), wear: wornSkins(profile, SHOP) };
  try {
    const old = localStorage.getItem(OLD_TEST_KEY);
    if (old) return valid(JSON.parse(old) as Partial<CharacterLook>) ?? { ...DEFAULT_LOOK };
  } catch {
    // Nothing usable stored: the default look.
  }
  return { ...DEFAULT_LOOK };
}

export function saveLook(look: PlayerLook): void {
  const profile = loadSave();
  const { dye: _dye, wear: _wear, ...own } = look;
  profile.look = own;
  writeSave(profile);
}

/** The worn skin layers (outfit, hat, back), in that order. */
export function skinLayers(look: PlayerLook): string[] {
  const w = look.wear;
  return w ? [w.outfit, w.hat, w.back].filter((x): x is string => !!x) : [];
}

/** One skin's pack (only the worn ones are loaded). */
export function skinPack(body: Body, layer: string): PackName {
  return `player-${body}-${layer}`;
}

/** The packs the character needs in rooms (base body, faces, the one chosen hair style, the worn skins). */
export function lookPacks(look: PlayerLook): PackName[] {
  return [`player-${look.body}`, `player-${look.body}-faces`, `player-${look.body}-${look.hair}`, ...skinLayers(look).map((l) => skinPack(look.body, l))];
}

/** The kata practice moves for a look (body, faces, the chosen hair), loaded only when kata practice starts. */
export function kataPacks(look: PlayerLook): PackName[] {
  return [`player-${look.body}-kata`, `player-${look.body}-kata-faces`, `player-${look.body}-kata-${look.hair}`];
}

/**
 * Dec 16 (Jay: "it increased quality of kata tremendously"): katas mapped from Jay's own videos, cut into one clip
 * per tap (`<prefix>_s<beat number>`). The link flag ?kata=posed plays the posed moves instead, to compare.
 */
export const MAPPED_KATAS: Record<string, string> = {
  'basic-form-1': 'mapped_bf1',
  'basic-form-2': 'mapped_bf2',
  keon: 'mapped_keon',
  'david-and-goliath': 'mapped_dg',
  // Dec 17: one clip per tap as cut by the kata file's `motion` lists (make_kata_clips.py --game).
  'pinon-1': 'mapped_pinon1',
  'pinon-2': 'mapped_pinon2',
  'pinon-3': 'mapped_pinon3',
  nahanchi: 'mapped_nahanchi',
};
/** One kata's mapped clips (body, faces, the pinned hair), loaded when that kata starts. Empty if it has none. */
export function mappedKataPacks(look: PlayerLook, kataId: string): PackName[] {
  if (!MAPPED_KATAS[kataId]) return [];
  return [`player-${look.body}-mapped-${kataId}`, `player-${look.body}-mapped-${kataId}-faces`, `player-hairpin-${look.hair}`];
}

/**
 * Dec 3 (Action Zone practice): the drill moves for a look, loaded when drill practice opens. Empty until the art
 * session's drill animations are approved by Jay and imported (incoming-art/claude-drill-moves); until then the kata
 * motions stand in. When they are imported, list the packs here, like kataPacks.
 */
export function drillPacks(look: PlayerLook, belts: readonly string[]): PackName[] {
  // Dec 13-14: the self-defense techniques cut from Jay's own videos, one pack per belt (five techniques each), so a
  // student only loads the belts they have reached. `belts` = the belts whose filmed techniques this student can play.
  // Pinned hair (Jay, Dec 14: "the hair is smooth now"): the hair is drawn once per head angle (`-hairpin-`) and put
  // on the head by the game, so no technique carries hair pictures of its own.
  if (belts.length === 0) return [];
  return [...belts.flatMap((b) => [`player-${look.body}-defense-${b}`, `player-${look.body}-defense-${b}-faces`]), `player-hairpin-${look.hair}`];
}

/** The shop's big preview (Nov 22): the idle facing the camera at twice the game's resolution, and its skins. */
export function stagePack(body: PlayerLook['body']): PackName {
  return `player-${body}-stage`;
}
export function stageSkinPack(body: PlayerLook['body']): PackName {
  return `player-${body}-stage-skins`;
}

/** The full-detail pack for big moments (the promotion ceremony, welcome screens). */
export function bigLookPack(look: PlayerLook): PackName {
  return `player-${look.body}-big`;
}

/**
 * Dec 13 (Jay OK): the sharp hero, twice the resolution, for the creator ('turn': the idle in 8 directions) and the
 * promotion ceremony and Equipment ('big': idle, bow and celebrate facing the camera). Split like the room packs so
 * only about 1.5-3 MB loads: the core (body, gi, belt, faces), the chosen hair, and each worn skin (big only).
 * Loaded on demand (art/player.ts loadSharpHero); the normal hero is drawn until they arrive.
 */
export function sharpPacks(look: PlayerLook, kind: 'big' | 'turn'): PackName[] {
  const core = `player-${look.body}-sharp-${kind}`;
  return [core, `${core}-${look.hair}`, ...(kind === 'big' ? skinLayers(look).map((l) => `${core}-${l}`) : [])];
}

/** Every pack the player's character needs, in rooms and in big moments. */
export function playerPacks(look: PlayerLook = loadLook()): PackName[] {
  return [...lookPacks(look), bigLookPack(look)];
}
