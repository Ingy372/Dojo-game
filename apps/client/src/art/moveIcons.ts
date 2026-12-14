// Art audit B5 (Jay OK Dec 13: "all good, put them in"): the practice pad's step pictures, modelled in Blender
// (incoming-art/claude-moves-b5). Each step id is a base icon plus, for most, a small gold direction tag drawn on top in
// the corner (same size and anchor). Returns null when the pack isn't loaded: the pad keeps its code drawing.

import Phaser from 'phaser';
import { addPackIcon, playPackIcon } from './uiIcons';
import { staticArt } from './art';

export const MOVES_B5_PACK = 'moves-b5';

/** Step icon id -> [base icon, direction tag] (from source/icon_map.json). */
const MOVE_ICON: Record<string, [string, string?]> = {
  'block-low': ['forearm', 'down'],
  'block-high': ['forearm', 'up'],
  'block-inside': ['forearm', 'back'],
  'block-outside': ['forearm', 'forward'],
  'block-reverse-inside': ['forearm', 'arc'],
  'block-knife': ['knife-hand'],
  'block-parry': ['knife-hand', 'back'],
  'block-strike-low': ['forearm', 'down'],
  'block-strike-high': ['forearm', 'up'],
  'punch': ['fist'],
  'punch-reverse': ['fist', 'arc'],
  'punch-double': ['fist', 'double'],
  'punch-double-low': ['fist', 'down'],
  'punch-high': ['fist', 'up'],
  'punch-low': ['fist', 'down'],
  'punch-hook': ['fist', 'arc'],
  'backfist': ['fist', 'back'],
  'backfist-elbow': ['elbow'],
  'kick': ['foot', 'up'],
  'kick-inside': ['foot', 'back'],
  'kick-outside': ['foot', 'forward'],
  'kick-round': ['foot', 'arc'],
  'kick-side': ['foot', 'forward'],
  'kick-spin': ['foot', 'spin'],
  'kick-jump-spin': ['foot', 'spin'],
  'kick-butterfly': ['foot', 'spin'],
  'kick-stomp': ['foot', 'down'],
  'spear-hand': ['knife-hand', 'forward'],
  'spear-chin': ['knife-hand', 'up'],
  'spear-palm': ['knife-hand', 'forward'],
  'step-side': ['stance', 'forward'],
  'step-spin': ['turn'],
  'step-stance': ['stance'],
  'break-hold': ['escape'],
  'break-wrap': ['escape'],
  'break-grab': ['escape'],
  'break-throw': ['escape', 'down'],
};

/** An unknown id falls back to its family's base icon. */
const FAMILY_BASE: Record<string, string> = { block: 'forearm', punch: 'fist', backfist: 'fist', kick: 'foot', spear: 'knife-hand', step: 'stance', break: 'escape' };

/** The base icons that have a small loop (played while the step is lit). */
const LOOPS = new Set(['fist', 'foot', 'kiai', 'breath']);

/** The step picture for `icon`, `size` pixels wide, centred on (0, 0): base, then tag. Null if not loaded. */
export function addMoveIcon(scene: Phaser.Scene, icon: string, size: number): Phaser.GameObjects.Container | null {
  const [base, tag] = MOVE_ICON[icon] ?? [FAMILY_BASE[icon.split('-')[0]] ?? 'fist'];
  const k = 1.2; // the art leaves a margin round each picture
  const img = addPackIcon(scene, MOVES_B5_PACK, base, 0, 0, size * k);
  if (!img) return null;
  const parts: Phaser.GameObjects.GameObject[] = [img];
  const t = tag ? addPackIcon(scene, MOVES_B5_PACK, `tag-${tag}`, 0, 0, size * k) : null;
  if (t) parts.push(t);
  return scene.add.container(0, 0, parts).setData('moveBase', base);
}

/** Plays the base icon's loop while the step is lit, and shows the still again when it isn't. */
export function animateMoveIcon(scene: Phaser.Scene, icon: Phaser.GameObjects.GameObject, on: boolean): void {
  if (!(icon instanceof Phaser.GameObjects.Container)) return;
  const base = icon.getData('moveBase') as string | undefined;
  const img = icon.list[0];
  if (!base || !LOOPS.has(base) || !(img instanceof Phaser.GameObjects.Image) || !staticArt(scene, MOVES_B5_PACK, `${base}-anim`)) return;
  const prev = icon.getData('moveLoop') as Phaser.GameObjects.Image | undefined;
  if (on === !!prev) return;
  if (prev) {
    prev.destroy();
    icon.setData('moveLoop', undefined);
    img.setVisible(true);
    return;
  }
  // A copy plays the loop (so stopping it is just removing the copy); the still waits underneath, hidden.
  const loop = addPackIcon(scene, MOVES_B5_PACK, `${base}-anim`, img.x, img.y, img.displayWidth);
  if (!loop) return;
  icon.addAt(loop, 1);
  img.setVisible(false);
  icon.setData('moveLoop', loop);
  playPackIcon(scene, loop, MOVES_B5_PACK, `${base}-anim`);
}
