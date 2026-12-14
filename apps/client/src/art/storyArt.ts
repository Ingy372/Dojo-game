// Art audit B7 (Jay OK Dec 13: "all good, put them in"): the story characters modelled in Blender
// (incoming-art/claude-story-b7): the Masked Shade, three little shades, the light shard and the Tower's light.
// Facing the camera only. Each helper returns null when the pack isn't loaded, so the code stand-ins stay as the
// fallback.

import Phaser from 'phaser';
import { characterArt } from './art';
import { LayeredSprite } from './LayeredSprite';

export const STORY_PACK = 'story-b7';

/** The art is packed at 48 px per tile. */
const ART_TILE = 48;

/**
 * A story sprite playing `anim`, scaled to a tile of `T` pixels, its anchor (feet, or centre for the shard and the
 * light) at (0, 0). Soft halo layers are drawn with ADD so they glow. Null when the art isn't loaded.
 */
export function storySprite(s: Phaser.Scene, id: string, anim: string, T: number): LayeredSprite | null {
  const art = characterArt(s, STORY_PACK, id);
  if (!art) return null;
  const sp = new LayeredSprite(s, art).play(anim).autoUpdate();
  sp.images.get('halo')?.setBlendMode(Phaser.BlendModes.ADD);
  sp.container.setScale(T / ART_TILE);
  sp.update();
  return sp;
}

/** The story sprite inside a container made by the story helpers (maskedShade.ts, lightShard), if it has one. */
export function storyOf(c: Phaser.GameObjects.Container): LayeredSprite | null {
  return (c.getData('story') as LayeredSprite | undefined) ?? null;
}

/**
 * Plays a one-shot (vanish, appear, poof, crack), then `next` (a loop) when it ends. Returns false when the
 * container has no story art (the caller does its code version instead).
 */
export function playStory(c: Phaser.GameObjects.Container, anim: string, next?: string): boolean {
  const sp = storyOf(c);
  if (!sp || !sp.has(anim)) return false;
  sp.play(anim, { restart: true });
  const a = sp.art.animations[anim];
  if (next) {
    c.scene.time.delayedCall((a.frames / a.fps) * 1000, () => {
      if (c.active && sp.current === anim) sp.play(next, { restart: true });
    });
  }
  return true;
}
