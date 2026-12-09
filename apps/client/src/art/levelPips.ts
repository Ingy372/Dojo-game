// Three Powers: five small pips for a self-defense power's level (1 to 5), drawn in code.
// Placeholder look until Jay approves the final marks.

import type Phaser from 'phaser';

/** Five pips in a small arc under a disc of radius `r` centred on (x, y); the first `level` are lit. */
export function drawLevelPips(g: Phaser.GameObjects.Graphics, x: number, y: number, r: number, level: number): void {
  const pip = Math.max(2, Math.round(r * 0.16));
  for (let i = 0; i < 5; i++) {
    // Spread from lower left to lower right, just inside the disc's edge.
    const a = Math.PI * (0.85 - i * 0.175);
    const px = x + Math.cos(a) * (r - pip - 1);
    const py = y + Math.sin(a) * (r - pip - 1);
    const lit = i < level;
    g.fillStyle(lit ? 0xffd166 : 0x3a2c1e, lit ? 1 : 0.55).fillCircle(px, py, pip);
    g.lineStyle(1, 0x2a1d12, 0.8).strokeCircle(px, py, pip);
  }
}
