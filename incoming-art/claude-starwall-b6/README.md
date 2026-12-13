# Art audit batch B6: Star Wall (Claude Code, Dec 12, 2026). Waiting for Jay's OK

These are Blender versions of the pictures `ui/starWall.ts:133-187` draws in code: the pine wall, the target (idle, lit, gold, hit) and the throwing star. They use the same toon look and outline as the rest of the art, with light from the upper left.
The targets are friendly wooden practice boards: a painted plywood cut-out on a post, with a bullseye on the chest where the stars land. They have no face and nothing that looks like a person getting hurt. The throwing star is a rounded practice star.
**They are not in the game yet.** Jay approves them first. After that they go through `tools/art-import/` and the code drawings are swapped out.
The lit ring, the timer ring, the sparks and the score pops stay in code.

The Star Wall is an overlay seen straight on, so everything faces the camera. Everything is rendered at **128 px per tile**, and a target is 1 tile tall (128 px = the code's `s`).

## Sprites (`sprites/`, `static.json`)

| Sprite | Size | Frames / fps / loop | Anchor (px) | Replaces | How the game would use it |
|---|---|---|---|---|---|
| `wall` | 1382 x 563 | 1 | centre | `drawWall()` | Pine planks with grain, knots and nails, in a dark wood frame. The pine area inside the frame is `info.innerRectPx` = x 25.6, y 25.6, w 1331.2, h 512. Stretch the image so that rect lands on the code's `x0..x1, y0..y1` (the frame then sits where the code's 10 px border is). |
| `target-idle` | 154 x 154 | 1 | 76.8, 76.8 (= the code's target centre) | `drawTarget(s)` | Draw at scale `s / 128` inside `t.body`, so the pulse and hit tweens keep working. |
| `target-lit` | 154 x 154 | 1 | same | lit state | Brighter paint. Swap the texture in `light()` and back in `unlight()`. The code keeps the glow ring and timer ring. |
| `target-gold` | 154 x 154 | 1 | same | gold lit state | Deep gold paint, gold-and-cream bullseye with a star, sparkle glints. |
| `target-hit` / `target-hit-gold` | 154 x 154 per frame | 10, 24 fps, once | same | hit wobble tween | The board rocks back on its post and springs forward with a wobble. Play it in `landed()` on a hit instead of the angle tween, then go back to `target-idle`. |
| `star` | 128 x 128 | 1 | centre | `drawStar(16)` / `drawStar(12)` | Show at 32 px in flight and 24 px when stuck. Keep the random turn for stuck stars. |
| `star-spin` | 128 x 128 | 6, 24 fps, loop | centre | (flight) | A quarter turn, so it loops. The code still moves it and adds its own rotation. |

## Previews (`preview/`)
- `b6-starwall-mock.png`: the whole game screen on a landscape phone (844 x 390, drawn at 2x), with the wall stretched to the code's rect, 12 targets at size `s` (one lit, one gold, rings drawn as the code does) and stuck stars
- `b6-sprites.png`: the stills at full size and at game size
- `b6-target-hit-frames.png`, `b6-animations.gif`: hit wobble (plain and gold) and the star spin

## Rebuild (Git Bash, from the repo root; always use absolute `--out` paths)
```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H=$(pwd -W)/incoming-art/claude-starwall-b6
"$B" -b -P incoming-art/claude-starwall-b6/source/build_b6.py -- --out $H/source/b6.blend
"$B" -b $H/source/b6.blend -P incoming-art/tools/render_static.py -- --out $H/sprites --ppt 128
python incoming-art/claude-starwall-b6/source/make_preview.py
```
