// Art audit B15 (Jay OK Dec 13: "all good, put them in"; rings bronze, the default as delivered): the Seal medallion's
// ring stages and shine sweep, and the gold star that circles a dizzy enemy, modelled in Blender
// (incoming-art/claude-fx-b15). Helpers return null when the pack isn't loaded, so the code drawing stays.

import Phaser from 'phaser';
import { addPackIcon, playPackIcon } from './uiIcons';

export const FX_ICONS_PACK = 'fx-b15-icons';

/** The medallion's disc radius in its 256 px frame. */
const DISC_R = 88;

/** The Seal medallion for a stage (1-4: the disc, then one to three bronze rings), disc radius r, centred on (x, y). */
export function addMedallion(scene: Phaser.Scene, stage: number, x: number, y: number, r: number): Phaser.GameObjects.Image | null {
  const n = Phaser.Math.Clamp(Math.round(stage), 1, 4);
  return addPackIcon(scene, FX_ICONS_PACK, `seal-medallion-${n}`, x, y, (256 * r) / DISC_R);
}

/** Plays the medallion's rim glint and the shine band over the face (both 16 frames, together). Shine on top. */
export function addMedallionShine(scene: Phaser.Scene, medal: Phaser.GameObjects.Image, stage: number, r: number): Phaser.GameObjects.Image | null {
  const n = Phaser.Math.Clamp(Math.round(stage), 1, 4);
  playPackIcon(scene, medal, FX_ICONS_PACK, `seal-medallion-${n}`);
  const shine = addPackIcon(scene, FX_ICONS_PACK, 'seal-medallion-shine', medal.x, medal.y, (256 * r) / DISC_R);
  if (shine) playPackIcon(scene, shine, FX_ICONS_PACK, 'seal-medallion-shine');
  return shine;
}

/** The gold star (about `size` px) that circles a dizzy enemy, in place of a gold dot. */
export function addDizzyStar(scene: Phaser.Scene, size: number): Phaser.GameObjects.Image | null {
  return addPackIcon(scene, FX_ICONS_PACK, 'elite-star', 0, 0, size);
}
