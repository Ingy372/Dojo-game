// The player's character from the art: the layered sprite, dressed in the real belt.

import Phaser from 'phaser';
import { MOVEMENT, type BeltInfo } from '@dojo/sim';
import { DEFAULT_LOOK, FACES, HAIRS, bigLookPack, drillPacks, mappedKataPacks, sharpPacks, stagePack, stageSkinPack, kataPacks, lookPacks, skinLayers, type PlayerLook } from '../game/look';
import { drawBelt, makeCharacter } from '../ui/belt';
import { type CharacterArt, addAnimations, characterArt, characterTop, combineArt, loadArt } from './art';
import { LayeredSprite } from './LayeredSprite';

function rgb(color: string): number {
  return Phaser.Display.Color.HexStringToColor(color).color;
}

/** Brightness 0-255 (0.3 R + 0.59 G + 0.11 B), the rule the art's belt styles use. */
function luminance(color: string): number {
  const c = Phaser.Display.Color.HexStringToColor(color);
  return c.red * 0.3 + c.green * 0.59 + c.blue * 0.11;
}

/**
 * Colours the belt layers from the real belt (style guide "option C"), worked out from the
 * belt's colours so any school's belt list works:
 * - the belt in its colour (a black belt becomes charcoal with a light top sheen);
 * - two-colour belts get the centre stripe (black drawn as deep black);
 * - a dark rim around every belt, or a light rim on a black belt;
 * - up to 2 rank stripes: white tape on dark belts, black tape on light ones.
 */
export function dressBelt(sprite: LayeredSprite, belt: BeltInfo, stripes: number): void {
  const black = luminance(belt.color) < 40;
  sprite.setLayerTint('belt', black ? 0x26272f : rgb(belt.color));
  sprite.setLayer('belt-sheen', black).setLayerTint('belt-sheen', 0xa2a6b6);
  sprite.setLayer('belt-center', !!belt.color2);
  if (belt.color2) sprite.setLayerTint('belt-center', luminance(belt.color2) < 40 ? 0x111116 : rgb(belt.color2));
  sprite.setLayer('belt-center-edge', false);
  sprite.setLayerTint('belt-rim', black ? 0xc9ccd6 : 0x2e2a3a);
  const tape = luminance(belt.color) < 90 ? 0xf4f1ea : 0x1a1a1a;
  for (const n of [1, 2]) {
    sprite.setLayer(`belt-tape${n}`, stripes >= n).setLayerTint(`belt-tape${n}`, tape);
    sprite.setLayer(`belt-tape${n}-edge`, stripes >= n);
  }
}

/**
 * Applies the student's look: only the chosen face and hair are drawn, and the skin, hair
 * and gi layers get the chosen swatches from the art's palettes.
 */
export function dressLook(sprite: LayeredSprite, look: PlayerLook): void {
  const pal = sprite.art.palettes ?? {};
  const swatch = (name: string, i: number, fallback: string) => rgb(pal[name]?.[i] ?? pal[name]?.[0] ?? fallback);
  for (const f of FACES) sprite.setLayer(f, f === look.face);
  for (const h of HAIRS) {
    sprite.setLayer(h, h === look.hair);
    sprite.setLayerTint(h, look.dye?.hair ? rgb(look.dye.hair) : swatch('hair', look.hairColor, '#3a2519'));
  }
  // Skins (Nov 22): only the worn outfit, hat and back piece show; a hood or helmet hides the hair under it.
  const worn = new Set(skinLayers(look));
  for (const name of sprite.images.keys()) if (/^(outfit|hat|back)-/.test(name)) sprite.setLayer(name, worn.has(name));
  if (look.wear?.hidesHair && look.wear.hat && sprite.images.has(look.wear.hat)) for (const h of HAIRS) sprite.setLayer(h, false);
  sprite.setLayerTint('skin', swatch('skin', look.skin, '#efc3a4'));
  sprite.setLayerTint('gi', look.dye?.gi ? rgb(look.dye.gi) : swatch('gi', look.gi, '#f2f2f2'));
}

/** LP-B4: the student's own gi or hair colour (from the art's swatches), shown on the shop's "My color" tile. */
export function ownColor(scene: Phaser.Scene, look: PlayerLook, slot: 'gi' | 'hair'): number {
  const pal = characterArt(scene, bigLookPack(look), 'player')?.palettes ?? characterArt(scene, lookPacks(look)[0], 'player')?.palettes ?? {};
  return rgb(pal[slot]?.[slot === 'gi' ? look.gi : look.hairColor] ?? (slot === 'gi' ? '#f2f2f2' : '#3a2519'));
}

/** The character for walking around rooms, put together from its packs, or null if one isn't loaded. */
function roomArt(scene: Phaser.Scene, look: PlayerLook): CharacterArt | null {
  // The base, faces and hair must be there; a skin pack that is missing or failed is just left off (Nov 22).
  const packs = lookPacks(look);
  const parts = packs.map((pack) => characterArt(scene, pack, 'player'));
  if (!parts.slice(0, 3).every((p) => !!p)) return null;
  return combineArt(parts.filter((p): p is CharacterArt => !!p));
}

/** A soft round shadow under a character's feet (the art has no cast shadows). */
export function addShadow(scene: Phaser.Scene, widthPx: number): Phaser.GameObjects.Ellipse {
  return scene.add.ellipse(0, 0, widthPx, widthPx * 0.5, 0x000000, 0.22);
}

/**
 * The player's character, or null if the art isn't loaded. The container holds the
 * shadow and the layers; its position is the character's feet.
 */
export function makePlayerSprite(scene: Phaser.Scene, belt: BeltInfo, stripes: number, look: PlayerLook = DEFAULT_LOOK): LayeredSprite | null {
  const art = roomArt(scene, look);
  if (!art) return null;
  const sprite = new LayeredSprite(scene, art);
  sprite.container.addAt(addShadow(scene, 40), 0);
  dressLook(sprite, look);
  dressBelt(sprite, belt, stripes);
  sprite.update();
  return sprite;
}

/** Adds the kata moves (from `kataPacks`, already loaded) to the hero. False if a pack isn't loaded yet. */
export function addKataMoves(scene: Phaser.Scene, sprite: LayeredSprite, look: PlayerLook): boolean {
  const parts = kataPacks(look).map((pack) => characterArt(scene, pack, 'player'));
  if (!parts.every((p): p is CharacterArt => !!p)) return false;
  addAnimations(sprite.art, parts);
  // Skins have no kata art: kata practice is done in the plain gi, so the hair under a hood shows again.
  if (look.wear?.hidesHair) sprite.setLayer(look.hair, true);
  return true;
}

/** Dec 16: adds one kata's mapped clips (from `mappedKataPacks`) to the hero. False if a pack isn't loaded yet. */
export function addMappedKata(scene: Phaser.Scene, sprite: LayeredSprite, look: PlayerLook, kataId: string): boolean {
  const parts = mappedKataPacks(look, kataId).map((pack) => characterArt(scene, pack, 'player'));
  if (!parts.every((p): p is CharacterArt => !!p)) return false;
  addAnimations(sprite.art, parts);
  return true;
}

/**
 * Dec 3: adds the drill moves (from `drillPacks`) to the hero, like addKataMoves. False if a pack isn't loaded yet.
 * With no drill packs (the art isn't imported yet) there is nothing to add: drills play their stand-in kata motions.
 */
export function addDrillMoves(scene: Phaser.Scene, sprite: LayeredSprite, look: PlayerLook, belts: readonly string[]): boolean {
  const packs = drillPacks(look, belts);
  if (packs.length === 0) return true;
  const parts = packs.map((pack) => characterArt(scene, pack, 'player'));
  if (!parts.every((p): p is CharacterArt => !!p)) return false;
  addAnimations(sprite.art, parts);
  return true;
}

/** The idle for a Stance: the art's animation tagged with that Stance's id, else the plain guard idle. */
export function idleFor(sprite: LayeredSprite, stanceId?: string): string {
  if (!stanceId) return 'idle';
  const found = Object.entries(sprite.art.animations).find(([, a]) => a.stance === stanceId);
  return found ? found[0] : 'idle';
}

/** Walk while moving (the jog's speed matched to how fast the character goes), else the Stance's idle. */
export function playLocomotion(sprite: LayeredSprite, tilesPerSecond: number, stanceId?: string): void {
  if (tilesPerSecond > 0.2) sprite.play('walk', { speed: Phaser.Math.Clamp(tilesPerSecond / MOVEMENT.speedTilesPerSecond, 0.4, 1.6) });
  else sprite.play(idleFor(sprite, stanceId));
}

/** The sharp hero (look.ts sharpPacks), or null until every one of its packs is loaded. */
function sharpArt(scene: Phaser.Scene, look: PlayerLook, kind: 'big' | 'turn'): CharacterArt | null {
  const parts = sharpPacks(look, kind).map((pack) => characterArt(scene, pack, 'player'));
  return parts.every((p): p is CharacterArt => !!p) ? combineArt(parts) : null;
}

/** Sharp packs already asked for in this game: one that is missing or failed is never fetched again. */
const SHARP_TRIED = new Set<string>();

/**
 * Dec 13: fetches the sharp hero in the background. True if it's already here; otherwise `onReady` runs once it has
 * loaded (not if a pack fails: the normal hero simply stays). Redraw the character in `onReady`.
 */
export function loadSharpHero(scene: Phaser.Scene, look: PlayerLook, kind: 'big' | 'turn', onReady: () => void): boolean {
  if (sharpArt(scene, look, kind)) return true;
  const missing = sharpPacks(look, kind).filter((p) => !SHARP_TRIED.has(p));
  if (missing.length === 0) return false;
  for (const p of missing) SHARP_TRIED.add(p);
  loadArt(scene, missing);
  scene.load.once(Phaser.Loader.Events.COMPLETE, () => {
    if (scene.sys.isActive() && sharpArt(scene, look, kind)) onReady();
  });
  scene.load.start();
  return false;
}

/** A character shown standing in a menu or celebration (not walking around a room). */
export interface StandingCharacter {
  container: Phaser.GameObjects.Container;
  /** The art, or null if it isn't loaded (then a simple placeholder is drawn). */
  sprite: LayeredSprite | null;
  /** Ties a different belt (the promotion ceremony). */
  retie(belt: BeltInfo, stripes: number): void;
}

/**
 * A standing character centred on (x, y), about as big as a circle of radius r
 * (the old placeholder's size). Uses the full-detail art when it's loaded.
 */
export function makeStandingCharacter(
  scene: Phaser.Scene,
  x: number,
  y: number,
  r: number,
  belt: BeltInfo,
  stripes: number,
  look: PlayerLook = DEFAULT_LOOK,
  /** The shop's preview: the sharp idle-only art when the shop has loaded it (it has no other animations). */
  stage = false,
  /** Nov 23: draw from this pack instead (the character screen's turn-around art, all 8 directions). */
  pack?: string,
  /** Dec 13: the sharp hero ('big' or 'turn') when it's loaded (loadSharpHero); else as before. */
  sharpKind?: 'big' | 'turn',
): StandingCharacter {
  // The shop's stage uses its own sharp art (Nov 22, Jay: the preview looked pixelated). Elsewhere: the full-detail
  // pack, which has no skins, so a hero wearing one is drawn from the room packs (which carry every skin).
  const worn = skinLayers(look).length > 0;
  const sharp = stage ? characterArt(scene, stagePack(look.body), 'player') : null;
  const sharpSkins = stage && worn ? characterArt(scene, stageSkinPack(look.body), 'player') : null;
  const staged = sharp && (!worn || sharpSkins) ? (sharpSkins ? combineArt([sharp, sharpSkins]) : sharp) : null;
  const chosen = (sharpKind ? sharpArt(scene, look, sharpKind) : null) ?? (pack ? characterArt(scene, pack, 'player') : null);
  const art = chosen ?? staged ?? (worn ? roomArt(scene, look) : null) ?? characterArt(scene, bigLookPack(look), 'player') ?? roomArt(scene, look);
  if (!art) {
    const ch = makeCharacter(scene, x, y, r, belt, stripes);
    return { container: ch.container, sprite: null, retie: (b, n) => drawBelt(ch.belt, 0, r * 0.15, r * 1.9, r * 0.3, b, n) };
  }
  const sprite = new LayeredSprite(scene, art).setDirection(4);
  // Make the character about 2.6 r tall (measured from its feet to the top of its picture).
  const scale = (2.6 * r) / characterTop(scene, art, ['body']);
  sprite.container.setScale(scale).setPosition(x, y + r * 1.25);
  sprite.container.addAt(addShadow(scene, art.frameWidth * 0.45), 0);
  dressLook(sprite, look);
  dressBelt(sprite, belt, stripes);
  sprite.autoUpdate();
  sprite.update();
  return { container: sprite.container, sprite, retie: (b, n) => dressBelt(sprite, b, n) };
}
