# Art audit batch B10: Tower bits (Claude Code, Dec 12, 2026). Waiting for Jay's OK

These are Blender versions of the Tower pictures the game still draws in code (see `docs/art-audit-2026-12-12.md`, B10). They use the same toon look, fixed light from the upper left and dark outline as the rest of the art.
**They are not in the game yet.** Jay approves them first. After that they go through `tools/art-import/` and the code drawings are swapped out.
Warning shapes stay in code: the red landing circle, the yellow "!" cues and the boss bar frame. Only the objects become art.

## Sprites

### `sprites/icons/` (icon look of batch B1: 80 px per tile, 128 x 128, anchor = centre)

| Sprite | Frames / fps / loop | Replaces | How the game would use it |
|---|---|---|---|
| `twist-lantern` / `twist-lantern-sway` | 1 / 12 frames, 12 fps, loop | `ui/twist.ts:6-26` lantern | The twist badge keeps its dark disc and cream ring in code. Put the icon on top at about 0.86 x the badge size (34 px and 48 px today). The sway plays while the badge shows. |
| `twist-ice` / `twist-ice-spin` | 1 / 12 frames, 12 fps, loop | `ui/twist.ts` snowflake | Same as the lantern. The snowflake turns slowly; the turn is 60°, so the loop is seamless. |
| `twist-bell` / `twist-bell-ring` | 1 / 12 frames, 12 fps, loop | `ui/twist.ts` bell | Same as the lantern. The bell swings and its clapper trails behind. |
| `spool-icon` | 1 | `scenes/GameScene.ts:3409-3413` gold spool on the boss bar | Shown at 24 px in the dark box at the end of the bar while the spool pegs keep the Loom Keeper safe, like the lid icon (`this.lidIcon`). |

### `sprites/world/` (game camera at 35°, rendered at 160 px per tile, so draw at 48/160 = 0.3 scale)

| Sprite | Size | Frames / fps / loop | Anchor (px) | Replaces | How the game would use it |
|---|---|---|---|---|---|
| `spool-fly` | 160 x 160 | 12, 12 fps, loop | 80, 80 (spool centre) | `GameScene.ts:1418-1430` | Draw it at the spool's point on the arc instead of the rectangles and ellipses. The code keeps the arc, the ground shadow and the red warning circle. The spool still tumbles, so the attack stays telegraphed. |
| `loot-drop` | 176 x 368 | 16, 24 fps, once | 88, 312 (ground under the pouch) | `GameScene.ts:3673` coloured ball | Three layers, bottom to top: `loot-cloth` (near white: `setTint(RARITY_COLOR[rarity])`), `loot` (gold cord and star patch, never tinted), `loot-sparkle` (white glints). The pouch pops out small, spins up, lands with a squash and one little bounce, and a glint winks. The motion is in the frames, so the y tween is not needed. Keep the fade-out and the rarity ring (`this.ring`) for Rare and above. |
| `loot-idle` | 176 x 368 | 12, 12 fps, loop | same | (new) | The pouch resting, with glints winking in turn. Use it if the pouch stays on the floor longer. |
| `bow-mat` | 288 x 216 | 1 | 144, 120 (mat centre on the ground) | `GameScene.ts:3158` glowing ellipse | A woven rush mat with a blue cloth border and two gold footprints (stand here and bow). Layers: `bow-mat-glow` (a gold rim under the mat; pulse its alpha and scale as today) and then `bow-mat` on top. On screen it is 1.5 x 0.8 tiles, about the size of today's ellipse. |
| `hold-ring` | 288 x 307 | 1 | 144, 163 (ring centre on the ground) | `GameScene.ts:260-261, 4254-4260` bronze placeholder | A bronze ring with four clasps lying on the ground. Its middle line is 0.72 tile (115 px) from the centre, so scale = `(r + 8) / (0.72 * 160)` at 1x. The code keeps the gentle breathing (scale) and the Reduced-motion stop. It is never yellow, so it can't be mixed up with a warning. `HOLD_RING_PLACEHOLDER` goes away. |

### `sprites/gate/`: promotion Gate (`ui/Celebrations.ts:212-215`), rendered at 160 px per tile

This is the biggest real-achievement moment, so it is made grand. It is a Chinese-style gateway seen a little from below: stone steps, red pillars with gold bands, two festival lanterns, a beam with a gold-star plaque, a curved blue tiled roof with gold trim and a jewel on the ridge. The two big lacquered doors have gold studs, ring knockers and a gold medallion that splits in half as they open.

| Sprite | Size | Frames / fps / loop | Anchor (px) | Layer order |
|---|---|---|---|---|
| `gate-light` | 656 x 752 | 1 | 328, 680 | Bottom. Cream rays and a white sun; `setTint(belt colour)` (replaces the 0.35-alpha belt rectangle). |
| (code) tier label | | | | `"<Belt>\nTier"` text, as today, on top of the light |
| `gate-doors` | 336 x 440 per frame | 30, 24 fps, once (1.25 s) | 168, 408 | Middle. Closed (frames 1-4), rumble with light at the seam (5-11), swing in to 100° with a small settle (12-30). **Use `gate-doors_grid.png` (6 columns x 5 rows, 2016 x 2200)**. The 10080 px strip is too wide for phones and is kept only for the import tool. |
| `gate-frame` | 656 x 752 | 1 | 328, 680 | Top (over the doors, so the pillars hide the door edges as they swing in) |

All three anchors are the same world point: the middle of the threshold. Line them up by anchor. To fit today's layout, scale so the doorway (2.3 tiles = 368 px at 1x) is about `gh`, or let the whole gate fill about 75% of the screen height. Keep the gong, the burst at 1200 ms and "The Gate opens!". The doors start to swing about 0.5 s in, close to today's 400 ms delay. A small screen shake during the rumble frames would help.

## Previews (`preview/`)
- `b10-icons-dark.png`, `b10-icons-light.png`, `b10-twist-badges.png` (the icons on the real badge at 140, 48 and 34 px), `b10-icons-animations.gif`
- `b10-world-floor.png` and `b10-world-light.png` (full size, plus game size at 48 px per tile), `b10-world-animations.gif`, `b10-loot-drop-frames.png`, `b10-spool-fly-frames.png`
- `b10-loot-rarities.png` and `.gif`: the pouch in the five rarity colours
- `b10-gate-open.gif` (tinted yellow), `b10-gate-frames.png`, `b10-gate-belts.png` (light tinted yellow, orange, green and blue), `b10-gate-closed-full.png`, `b10-gate-open-full.png`

## Notes
- Light from the upper left (toon kit `LIGHT_DIR`). Every outline is the shared inverted hull.
- The ring and the mat lie flat on the ground and are stretched by 1/sin 35° like the game's grid, so the ring shows as a true circle, the same as the code circle.
- With dark belt colours (blue, brown) a straight tint makes the light dim. If that looks too dark, tint it at about 60% (`Phaser.Display.Color.Interpolate`) or add white over it.
- On a Legendary (orange) pouch, the gold cord blends in a little. It still reads at game size.

## Rebuild (Git Bash, from the repo root; always use absolute `--out` paths)
```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H=$(pwd -W)/incoming-art/claude-tower-b10
"$B" -b -P incoming-art/claude-tower-b10/source/build_b10.py -- --out $H/source/b10.blend
"$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites/icons --only icons
"$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites/world --only world --ppt 160
"$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites/gate --only gate --ppt 160
python incoming-art/claude-tower-b10/source/make_preview.py      # previews + the gate door grid
```
`source/kit_b.py` is the small shared build kit (toon kit + a camera-facing pivot); a copy lives in `claude-starwall-b6/source/` too.
