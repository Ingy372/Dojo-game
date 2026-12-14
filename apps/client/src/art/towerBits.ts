// Art audit B10 (Jay OK Dec 13): the Tower's small pieces rendered in Blender (incoming-art/claude-tower-b10):
// the loot pouch, the bow mat, the bronze hold ring, the Loom Keeper's spool, the twist icons, and the promotion Gate.
// Every caller keeps its old code drawing as the fallback when the art isn't loaded. Warning shapes stay in code.

import Phaser from 'phaser';
import { addStatic, loadArt, setStaticFrame, staticArt } from './art';
import { reducedMotion } from '../game/motion';

export const TOWER_BITS_PACK = 'tower-bits';
export const GATE_PACK = 'gate';

/**
 * The world pieces (pouch, mat, ring, spool) are rendered at 160 px per tile and packed at 96 (the pack's 0.6):
 * drawn at half size they match the game's 48 px tile.
 */
export const WORLD_BIT_SCALE = 0.5;

/** Images of a Tower piece (bottom layer first), drawn at `scale`, or [] when the art isn't loaded. */
export function towerBit(scene: Phaser.Scene, id: string, x: number, y: number, scale = WORLD_BIT_SCALE, pack: string = TOWER_BITS_PACK): Phaser.GameObjects.Image[] {
  if (!staticArt(scene, pack, id)) return [];
  return addStatic(scene, pack, id, x, y).map((im) => im.setScale(scale));
}

/**
 * Steps a static animation on `images` with a timer (a loop, or once and then `done`). With reduced motion a loop
 * holds its first frame. Stops by itself when the images are destroyed.
 */
export function playBit(
  scene: Phaser.Scene,
  id: string,
  images: Phaser.GameObjects.Image[],
  opts: { pack?: string; start?: number; done?: () => void } = {},
): void {
  const pack = opts.pack ?? TOWER_BITS_PACK;
  const art = staticArt(scene, pack, id);
  if (!art || !images.length || art.frames < 2) {
    opts.done?.();
    return;
  }
  if (art.loop && reducedMotion()) return;
  let f = opts.start ?? 0;
  setStaticFrame(scene, pack, id, images, f % art.frames);
  const timer = scene.time.addEvent({
    delay: 1000 / (art.fps ?? 12),
    loop: true,
    callback: () => {
      if (!images[0]?.active) {
        timer.remove();
        return;
      }
      f++;
      if (!art.loop && f >= art.frames) {
        timer.remove();
        opts.done?.();
        return;
      }
      setStaticFrame(scene, pack, id, images, f % art.frames);
    },
  });
  images[0].once(Phaser.GameObjects.Events.DESTROY, () => timer.remove());
}

/** From a running scene: fetch the Gate's art in the background (a promotion is about to be celebrated). */
export function prefetchGate(scene: Phaser.Scene): void {
  loadArt(scene, [GATE_PACK]);
  if (scene.load.list.size > 0 && !scene.load.isLoading()) scene.load.start();
}
