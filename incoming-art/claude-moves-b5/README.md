# Art audit batch B5: practice move icons (Claude Code, Dec 12, 2026) — waiting for Jay's OK

Blender pictures for the kata and drill step cards. Today the game draws about 37 little placeholder pictures in code
(`apps/client/src/ui/practicePad.ts:383-545`, `drawMoveIcon`). This batch replaces them with **12 base icons** plus
**7 small direction tags**, in the same toon look as the B1 icons (`incoming-art/claude-icons-b1/`).
The outline is a little thicker than B1, because the step cards show these at about 36 px.

**Not in the game yet.** Jay approves first; then they go through `tools/art-import/` and `drawMoveIcon` is swapped out.

## Base icons (128 x 128, anchor = centre) — `sprites/<name>_<name>.png`

| Sprite | Shows | Used for |
|---|---|---|
| `fist` | fist with a white gi sleeve, knuckles forward | punches, back fists |
| `foot` | bare foot, toes pulled back, gi trouser, spark at the ball of the foot | kicks |
| `forearm` | forearm and fist raised, spark on the forearm's edge | blocks |
| `knife-hand` | open hand, fingers together | knife-hand blocks, spear hand, palm and chin strikes, parry |
| `elbow` | bent arm in a gi sleeve, spark on the elbow | elbow strikes, spin elbow |
| `knee` | raised knee in gi trousers, spark on the knee | knee strikes (no step uses it yet) |
| `stance` | two footprints on a tatami mat | stances, steps |
| `turn` | one footprint inside a round gold arrow | turns, spin steps |
| `escape` | fist pulling up out of a broken purple ring | escapes and releases from holds and grabs |
| `bow` | a student in a white gi bowing on the mat | bows (no step uses it yet) |
| `kiai` | shout burst with a red "!" | kiai (no step uses it yet) |
| `breath` | three air swirls | breathing, calm (no step uses it yet) |

## Direction tags (128 x 128, anchor = centre) — `sprites/tag-*.png`

A small gold-rimmed disc in the **bottom-right corner**, drawn on top of a base icon (same size, same anchor):
`tag-up`, `tag-down`, `tag-forward` (right), `tag-back` (left), `tag-arc` (curved: hooks, round kicks), `tag-spin` (full turn), `tag-double` (two chevrons).

## Every practicePad icon id — `source/icon_map.json`, ready-made pictures in `sprites/by-id/<id>.png`

The game can keep the ids it already has in `content/dojo/kata-moves.json` and `drill-moves.json` and load `by-id/<id>.png`
(base icon with its tag already stacked). An unknown id falls back to its family's base icon (`family` in the JSON).

| id | base + tag | id | base + tag |
|---|---|---|---|
| block-low | forearm + down | kick | foot + up |
| block-high | forearm + up | kick-inside | foot + back |
| block-inside | forearm + back | kick-outside | foot + forward |
| block-outside | forearm + forward | kick-round | foot + arc |
| block-reverse-inside | forearm + arc | kick-side | foot + forward |
| block-knife | knife-hand | kick-spin | foot + spin |
| block-parry | knife-hand + back | kick-jump-spin | foot + spin |
| block-strike-low | forearm + down | kick-butterfly | foot + spin |
| block-strike-high | forearm + up | kick-stomp | foot + down |
| punch | fist | spear-hand | knife-hand + forward |
| punch-reverse | fist + arc | spear-chin | knife-hand + up |
| punch-double | fist + double | spear-palm | knife-hand + forward |
| punch-double-low | fist + down | step-side | stance + forward |
| punch-high | fist + up | step-spin | turn |
| punch-low | fist + down | step-stance | stance |
| punch-hook | fist + arc | break-hold | escape |
| backfist | fist + back | break-wrap | escape |
| backfist-elbow | elbow | break-grab | escape |
| | | break-throw | escape + down |

A few ids share a picture (for example kick-side and kick-outside); the move's name on the card tells them apart.

## Motion loops (frames left to right, 128 px each, anchor = centre of each frame)

| Sprite | Frames | fps | Loop | Moves |
|---|---|---|---|---|
| `fist-anim` | 8 | 12 | yes | the fist pulls back, thrusts forward with gold speed lines, returns |
| `foot-anim` | 8 | 12 | yes | the foot swings up from the hip, a spark at the top, swings back |
| `kiai-anim` | 6 | 12 | yes | the shout burst pops and wobbles |
| `breath-anim` | 12 | 12 | yes | the swirls swell and settle (one slow breath a second) |

**How the game would use them:** the still `by-id` picture on every step card (sized to `iconSize`, as now); the
matching loop on the step that is lit up / expected next, or in the Sensei's demo, then back to the still.

## Notes for Jay

- Hands and feet use one warm skin tone. If you'd like the icons to match each player's skin tone, the hands can be
  rendered on their own layer and tinted in the game like the gi (small change, ask).
- The bowing student wears a dark belt; it is a symbol, not the player's rank.

## Files

- `source/build_b5.py` (builds `source/b5.blend`), `source/iconkit.py` (helpers copied from B1), `source/icon_map.json`,
  `source/make_preview.py` (previews and `sprites/by-id/`), `source/render.sh` (does everything)
- `sprites/` + `sprites/static.json`, `sprites/by-id/` (37 pictures)
- `preview/b5-icons-dark.png`, `preview/b5-icons-light.png` (each icon at 128, 48 and 36 px), `preview/b5-step-cards.png`
  (every id on its family-coloured step card), `preview/b5-animations.gif`, `preview/b5-animation-frames.png`

## Rebuild

```bash
bash incoming-art/claude-moves-b5/source/render.sh
```

or step by step (absolute `--out` paths: Blender 5.3 on Windows saves a relative path under `C:\`):

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H="$(pwd -W)/incoming-art/claude-moves-b5"
"$B" -b -P "$H/source/build_b5.py" -- --out "$H/source/b5.blend"
"$B" -b "$H/source/b5.blend" -P incoming-art/tools/render_static.py -- --out "$H/sprites"
python "$H/source/make_preview.py"
```
