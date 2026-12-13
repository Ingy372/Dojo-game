// Art audit B1 + B2 (Jay OK Dec 12): the shared Blender menu icons and the hero's round stage.
// Every helper returns null when the art isn't loaded, so callers keep their old code drawing as a fallback.

import Phaser from 'phaser';
import { frameOf, staticArt } from './art';
import { reducedMotion } from '../game/motion';

/** Padlock, coin, stars, stopwatch, door, bag, house, dice (128 x 128, some animated). */
export const UI_ICON_PACK = 'ui-icons';
/** The round stage the hero stands on. */
export const STAGE_PACK = 'stage';

export type UiIconId =
  | 'padlock-locked'
  | 'padlock-open'
  | 'padlock-unlock'
  | 'coin'
  | 'coin-spin'
  | 'star'
  | 'star-grey'
  | 'stopwatch'
  | 'stopwatch-tick'
  | 'door'
  | 'door-open'
  | 'bag'
  | 'house'
  | 'dice';

function frameIds(scene: Phaser.Scene, id: string): number[] | null {
  const s = staticArt(scene, UI_ICON_PACK, id);
  const ids = s && Object.values(s.layers)[0];
  return ids && ids.length ? ids : null;
}

/** Draws one icon centred on (x, y), `size` pixels wide (first frame of an animated one). */
export function addUiIcon(scene: Phaser.Scene, id: UiIconId, x: number, y: number, size: number): Phaser.GameObjects.Image | null {
  const s = staticArt(scene, UI_ICON_PACK, id);
  const ids = frameIds(scene, id);
  const f = s && ids ? frameOf(scene, UI_ICON_PACK, ids[0]) : null;
  if (!s || !f) return null;
  return scene.add
    .image(x, y, f[0], f[1])
    .setOrigin(s.anchor[0] / s.frameWidth, s.anchor[1] / s.frameHeight)
    .setScale(size / s.frameWidth);
}

/**
 * Plays an animated icon (e.g. coin-spin, padlock-unlock) on an image made by addUiIcon.
 * Loops if the art says so; a one-shot stays on its last frame. With reduced motion it jumps to the last frame
 * of a one-shot and leaves a loop still. Stops by itself when the image is destroyed.
 */
export function playUiIcon(scene: Phaser.Scene, img: Phaser.GameObjects.Image, id: UiIconId, onDone?: () => void): void {
  const s = staticArt(scene, UI_ICON_PACK, id);
  const ids = frameIds(scene, id);
  if (!s || !ids) return;
  const show = (i: number) => {
    const f = frameOf(scene, UI_ICON_PACK, ids[i]);
    if (f && img.active) img.setTexture(f[0], f[1]);
  };
  if (reducedMotion()) {
    if (!s.loop) show(ids.length - 1);
    onDone?.();
    return;
  }
  let i = 0;
  const timer = scene.time.addEvent({
    delay: 1000 / (s.fps ?? 12),
    loop: true,
    callback: () => {
      if (!img.active) return timer.remove();
      i += 1;
      if (i >= ids.length) {
        if (!s.loop) {
          timer.remove();
          onDone?.();
          return;
        }
        i = 0;
      }
      show(i);
    },
  });
  img.once(Phaser.GameObjects.Events.DESTROY, () => timer.remove());
}

/** Where the hero's feet go on the stage picture, as a share of its width and height (centre of the cream top). */
const STAGE_FEET = [0.5, 0.4] as const;

/**
 * Draws the round stage so the centre of its top lands on (x, feetY), `width` pixels across.
 * Returns null if the art isn't loaded.
 */
export function addStage(scene: Phaser.Scene, x: number, feetY: number, width: number): Phaser.GameObjects.Image | null {
  const s = staticArt(scene, STAGE_PACK, 'stage-pedestal');
  const ids = s && Object.values(s.layers)[0];
  const f = ids ? frameOf(scene, STAGE_PACK, ids[0]) : null;
  if (!s || !f) return null;
  return scene.add
    .image(x, feetY, f[0], f[1])
    .setOrigin(STAGE_FEET[0], STAGE_FEET[1])
    .setScale(width / s.frameWidth);
}
