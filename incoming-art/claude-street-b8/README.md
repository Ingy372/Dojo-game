# Art audit batch B8: Street Smarts props and badges (Claude Code, Dec 12, 2026) — waiting for Jay's OK

Blender pictures for things the Street Smarts lessons and the Street House draw in code today. Friendly toys and
sweets, never scary. Same toon look and 128 x 128 icon size as batch B1 (`incoming-art/claude-icons-b1/`).

These are props only: they change no lesson script. **Not in the game yet.** Jay approves first; then they go through
`tools/art-import/` and the code drawings are swapped out.

## Stills (128 x 128, anchor = centre) — `sprites/<name>_<name>.png`

| Sprite | Shows | Replaces |
|---|---|---|
| `ball` | bouncy red ball, white stripe, little yellow star | `scenes/StreetSmartsScene.ts:571-578` `ballIcon` (drawn at 26 px) |
| `candy` | wrapped yellow sweet with red bands and pink twists | `StreetSmartsScene.ts:580-588` `candyIcon` |
| `toy-robot` | small smiling toy robot, red body, antenna | `StreetSmartsScene.ts:590-598` `toyIcon` (also inside the 'toy' speech bubble, line 521) |
| `heart` | puffy pink heart | the `♥` text emote, `StreetSmartsScene.ts:525` (the game floats three up) |
| `music-note` | gold music note | the `♪` text emote, `StreetSmartsScene.ts:561` (the doorbell 'sound' cue) |
| `badge-none` | dim purple medal with a "?" | badge not earned yet: `scenes/StreetHouseScene.ts:272-277` (disc + `?`) |
| `badge-earned` | bronze medal with a white star | badge earned (some stars), same lines |
| `badge-gold` | gold medal, cream star, a twinkle | badge gold (every star), same lines; also fits the lesson end screen `StreetSmartsScene.ts:840` and the badge row `StreetHouseScene.ts:213` |

## Loops (frames left to right, 128 px each, anchor = centre of each frame)

| Sprite | Frames | fps | Loop | Moves |
|---|---|---|---|---|
| `ball-bounce` | 8 | 12 | yes | bounces in place, squashes on landing. **Two layers:** draw `ball-bounce_ball-bounce-shadow.png` first at about 25% alpha (a black ellipse that shrinks as the ball rises), then `ball-bounce_ball-bounce.png` |
| `heart-beat` | 8 | 12 | yes | beats twice, rests |
| `music-note-bob` | 8 | 12 | yes | bobs and rocks |
| `badge-gold-shine` | 12 | 12 | yes | two twinkles flash on the gold medal |

**How the game would use them:** each cue's `this.add.graphics()` / text becomes an image of the same size
(ball and candy about 30-44 px, robot about 30 px, hearts about 26 px, note about 28 px); the existing pop-in tweens
stay. The badge wall shows `badge-none` / `badge-earned` / `badge-gold` at 64 px instead of the disc and `?`/star;
`badge-gold-shine` can play when a badge first turns gold. The label under each badge stays text.

## Files

- `source/build_b8.py` (builds `source/b8.blend`), `source/iconkit.py` (helpers copied from B1), `source/make_preview.py`, `source/render.sh`
- `sprites/` + `sprites/static.json`
- `preview/b8-props-dark.png`, `preview/b8-props-light.png` (each at 128, 64 and 32 px), `preview/b8-badge-wall.png`
  (the three badge states at 64 px as on the Street House wall), `preview/b8-animations.gif`, `preview/b8-animation-frames.png`

## Rebuild

```bash
bash incoming-art/claude-street-b8/source/render.sh
```

or step by step (absolute `--out` paths):

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H="$(pwd -W)/incoming-art/claude-street-b8"
"$B" -b -P "$H/source/build_b8.py" -- --out "$H/source/b8.blend"
"$B" -b "$H/source/b8.blend" -P incoming-art/tools/render_static.py -- --out "$H/sprites"
python "$H/source/make_preview.py"
```
