# Art audit batch B13: town life (Claude Code, Dec 12, 2026) — waiting for Jay's OK

Blender versions of the little sparrows and butterflies the Town draws in code, and a real Sensei portrait for the
Sensei Calls badge. **Not in the game yet.** Jay approves first; then they go through `tools/art-import/` and the
code drawings are swapped out.

## Birds and butterflies (game camera: orthographic, 35 degrees, 80 px per tile)

`sprites/` is the game's standard 80 px per tile; `sprites-2x/` is the same art at 160 px per tile for sharp
phones (use one or the other, the anchors scale with it).

| Sprite | Size (1x) | Frames | fps | Loop | Anchor (1x) | Replaces |
|---|---|---|---|---|---|---|
| `bird` (`bird_bird-hop.png`) | 51 x 63 | 1 | - | - | 25.6, 53.6 | `fx/townLife.ts:170-180` (body, belly, head, beak, eye ellipses) |
| `bird-hop` | 51 x 63 per frame | 8 | 12 | yes | 25.6, 53.6 | the ground bird: crouch, hop, land, peck |
| `bird-fly` | 51 x 63 per frame | 6 | 16 | yes | 25.6, 53.6 | the flying bird (code: two wing ellipses tweened in `flap()`) |
| `butterfly-fly` | 35 x 32 per frame | 6 | 16 | yes | 17.6, 19.2 | `fx/townLife.ts:247-257` (two triangles squashed by a tween) |

- **Bird**: a brown sparrow with a cream belly, facing **right**. The game flips it with `setScale(-1, 1)` as it does now.
  The anchor is the ground under its feet in both loops, so switching hop <-> fly keeps it in place; the shadow ellipse
  stays code. `bird-fly`'s body sits 0.12 tile above the anchor.
- **Butterfly**: seen from above with its back to the camera. **Two layers**, stacked in this order:
  `butterfly-fly_butterfly-wings.png` (white wings: tint them in the game, Phaser tint = wing colour) and
  `butterfly-fly_butterfly-body.png` on top (body, antennae, dark wing tips and spots, never tinted).
  Suggested tints (preview): yellow `0xffd84a`, sky `0x7ab8ff`, pink `0xff9ccf`, or none for a cabbage white.
  The game's current pale colours (`0xfff0a8, 0xffffff, 0xffc2dc`) also work. Anchor = the butterfly's centre.

**How the game would use them:** `makeBirds()` builds a sprite instead of the container of ellipses; on the ground it
plays `bird-hop` (or holds `bird` and plays one hop when `nextHop` fires), and `land()`/`flee()` play `bird-fly`
instead of `flap()`. `butterflies()` builds the two butterfly layers in a container, plays `butterfly-fly` on both,
and keeps the wander tween; the `scaleX` flap tween goes away.

## Sensei portrait badge (128 x 128, anchor = centre) — `sprites/sensei-badge*.png` (256 x 256 in `sprites-2x/`)

| Sprite | Frames | fps | Loop | Replaces |
|---|---|---|---|---|
| `sensei-badge` | 1 | - | - | `ui/senseiCalls.ts:127-140` `senseiBadge()` (code-drawn face, "placeholder") |
| `sensei-badge-idle` | 12 | 6 | yes | same; the Sensei breathes gently (the model's own 2-second idle) |

Head and shoulders of **the Sensei the game already uses**: Jay's staff model (`incoming-art/claude-staff/source/staff_jay.blend`,
pack `staff-jay`, see `StreetSmartsScene.ts:55`), rendered straight on, on a sky-blue medallion with a gold rim. The
model file is only read, never changed. The game draws it at about 52 px (the old badge was 48 px across) and keeps the
"Sensei" text label under it.

## Files

- `source/build_b13.py` (birds and butterflies, builds `source/b13.blend`), `source/iconkit.py` (helpers copied from B1)
- `source/render_badge.py` (runs on `staff_jay.blend`: renders the medallion back, the portrait frames and the rim into
  `source/parts/`), `source/make_badge.py` (stacks them, cuts the portrait to a circle, writes the badge sprites and their
  `static.json` entries)
- `source/make_preview.py`, `source/render.sh` (does everything)
- `sprites/`, `sprites-2x/` with `static.json`
- `preview/b13-town-life-grass.png`, `-dark.png`, `-light.png` (every frame at 2x zoom, the first frames at true size,
  the butterfly in four tints, the badge at 256 / 128 / 52 px), `preview/b13-bird-hop.gif`, `preview/b13-bird-fly.gif`,
  `preview/b13-butterflies.gif`, `preview/b13-sensei-badge-idle.gif`

## Rebuild

```bash
bash incoming-art/claude-townlife-b13/source/render.sh
```

or step by step (absolute `--out` paths: Blender 5.3 on Windows saves a relative path under `C:\`):

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H="$(pwd -W)/incoming-art/claude-townlife-b13"
"$B" -b -P "$H/source/build_b13.py" -- --out "$H/source/b13.blend"
"$B" -b "$H/source/b13.blend" -P incoming-art/tools/render_static.py -- --out "$H/sprites" --samples 32
"$B" -b "$H/source/b13.blend" -P incoming-art/tools/render_static.py -- --out "$H/sprites-2x" --ppt 160 --samples 32
"$B" -b "$(pwd -W)/incoming-art/claude-staff/source/staff_jay.blend" -P "$H/source/render_badge.py" -- --out "$H/source/parts"
python "$H/source/make_badge.py"; python "$H/source/make_preview.py"
```
