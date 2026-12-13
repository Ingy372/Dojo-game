// Art audit B3 (Jay OK Dec 12): the Path screen's Tower, rendered in Blender (incoming-art/claude-path-tower).
// One tier per belt: stone, a roof and foot sash multiplied by the belt colour, windows lit for cleared tiers.
// The next tier waits in drifting mist; tiers further up are grey; the light on the spire breathes.

import Phaser from 'phaser';
import type { TowerTier } from '@dojo/sim';
import { frameOf, staticArt } from './art';
import { hex } from '../ui/belt';
import { reducedMotion } from '../game/motion';

export const PATH_TOWER_PACK = 'path-tower';

const GREY_ROOF = 0x9a94a8;
const GREY_STONE = 0x8c8a9c;
const UNLIT = 0x4a4258;

function layerImages(scene: Phaser.Scene, id: string, x: number, y: number, scale: number): Phaser.GameObjects.Image[] | null {
  const s = staticArt(scene, PATH_TOWER_PACK, id);
  if (!s) return null;
  const out: Phaser.GameObjects.Image[] = [];
  for (const ids of Object.values(s.layers)) {
    const f = frameOf(scene, PATH_TOWER_PACK, ids[0]);
    if (!f) return null;
    out.push(scene.add.image(x, y, f[0], f[1]).setOrigin(s.anchor[0] / s.frameWidth, s.anchor[1] / s.frameHeight).setScale(scale));
  }
  return out;
}

/**
 * Draws the visible tiers inside `inner` (bottom tier at the bottom), clipped to it. Returns the objects (bottom of
 * the draw order first) and the drawn tier width, or null if the art isn't loaded (the caller draws the old Tower).
 */
export function drawPathTower(
  scene: Phaser.Scene,
  inner: { x: number; y: number; w: number; h: number },
  tierH: number,
  tiers: readonly TowerTier[],
  start: number,
  visible: number,
): { objects: Phaser.GameObjects.GameObject[]; tierW: number } | null {
  const tier = staticArt(scene, PATH_TOWER_PACK, 'path-tier');
  if (!tier || !frameOf(scene, PATH_TOWER_PACK, Object.values(tier.layers)[0][0])) return null;
  const cx = inner.x + inner.w / 2;
  // A tier's drawn width: the column, but never so wide that tiers look squashed (about 3 x the step).
  const tierW = Math.min(inner.w * 1.02, tierH * 3.1);
  const k = tierW / tier.frameWidth;
  const still = reducedMotion();
  const objects: Phaser.GameObjects.GameObject[] = [];
  const end = Math.min(tiers.length, start + visible + 1); // one more above, so its foot shows under the top roof
  const footOf = (i: number) => inner.y + inner.h - (i - start) * tierH - 6;

  // The light on the spire, above the last tier.
  if (end === tiers.length) {
    const spire = layerImages(scene, 'path-spire', cx, footOf(tiers.length) + tierH * 0.12, k * 1.05);
    if (spire) {
      objects.push(...spire);
      const glow = spire[spire.length - 1];
      if (!still) scene.tweens.add({ targets: glow, alpha: 0.55, duration: 1400, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    }
  }
  // Higher tiers first: each roof overhangs the tier above it.
  for (let i = end - 1; i >= start; i--) {
    const tr = tiers[i];
    const images = layerImages(scene, i === 0 ? 'path-tier-first' : 'path-tier', cx, footOf(i), k);
    if (!images) continue;
    const [stone, tint, glow] = images;
    const lit = tr.state === 'cleared' || tr.state === 'current';
    if (tr.state === 'ahead') {
      stone.setTint(GREY_STONE);
      tint.setTint(GREY_ROOF);
      glow.setTint(UNLIT);
    } else {
      tint.setTint(hex(tr.color));
      if (!lit) glow.setTint(UNLIT);
    }
    if (tr.state === 'next') images.forEach((im) => im.setAlpha(0.6));
    if (tr.state === 'current') {
      const halo = scene.add.ellipse(cx, footOf(i) - tierH * 0.35, tierW * 1.05, tierH * 1.3, 0xffd166, 0.22);
      objects.push(halo);
      if (!still) scene.tweens.add({ targets: halo, alpha: 0.1, duration: 1600, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
    }
    objects.push(...images);
    if (lit && !still) scene.tweens.add({ targets: glow, alpha: 0.7, duration: 1800 + (i % 3) * 400, yoyo: true, repeat: -1, ease: 'Sine.InOut', delay: i * 230 });
    if (tr.state === 'next') {
      const mist = layerImages(scene, 'path-mist', cx, footOf(i) - tierH * 0.45, k * 0.95);
      if (mist) {
        const m = mist[0].setAlpha(0.8);
        objects.push(m);
        if (!still) scene.tweens.add({ targets: m, x: cx + tierW * 0.1, alpha: 0.6, duration: 4200, yoyo: true, repeat: -1, ease: 'Sine.InOut' });
      }
    }
  }
  // Keep everything inside the Tower's frame.
  const shape = scene.make.graphics({}, false).fillRect(inner.x, inner.y, inner.w, inner.h);
  const mask = shape.createGeometryMask();
  for (const o of objects) (o as Phaser.GameObjects.Image).setMask(mask);
  objects[0]?.once(Phaser.GameObjects.Events.DESTROY, () => shape.destroy());
  return { objects, tierW };
}

/** The whole Tower, small (the "Next in the game" card), centred on (x, y). */
export function pathTowerIcon(scene: Phaser.Scene, x: number, y: number, size: number): Phaser.GameObjects.Image | null {
  const s = staticArt(scene, PATH_TOWER_PACK, 'path-tower-icon');
  return layerImages(scene, 'path-tower-icon', x, y, s ? size / s.frameWidth : 1)?.[0] ?? null;
}
