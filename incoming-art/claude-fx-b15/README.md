# Art audit batch B15: auras, effect shapes, Seal medallion, slot pictures, style cards, elite star (Claude Code, Dec 12, 2026)

**Waiting for Jay's OK. Not in the game yet.** Nothing in `apps/`, `assets/`, `content/` or `tools/art-import/approved.json` was changed.
After Jay approves, these go through `tools/art-import/` and the code drawings listed below are swapped out.

These are modelled and animated in Blender versions of things the game still draws in code. They use the same toon kit as every other Blender sprite (`incoming-art/tools/toon_kit.py`): flat cel shading, one fixed light and an inverted-hull outline. Glows are see-through emission. All sizes and timings are in `sprites/static.json`.

## 1. Hero shop auras: `sprites/auras/<id>_back.png` + `_front.png`

There is one looping aura for each aura item in `content/shop/catalog.json`, using the same recipe colours, mote count and size as the code.

| Sprite id | Shop name | Look |
|---|---|---|
| `aura-ember-ring` | Ember Ring | orange ring, flame teardrops rising (cream cores) |
| `aura-frost-mist` | Frost Mist | ice-blue ring, 4-point frost sparkles orbiting |
| `aura-leaf-dance` | Leaf Dance | green ring, leaves orbiting and fluttering |
| `aura-thunder-spark` | Thunder Spark | yellow ring, little lightning bolts that flicker as they rise |
| `aura-shadow-smoke` | Shadow Smoke | purple ring, soft see-through smoke puffs rising slowly |
| `aura-golden-ki` | Golden Ki | gold ring, glowing orbs with white cores rising high |
| `aura-sakura-swirl` | Sakura Swirl | pink ring, notched cherry petals tumbling round |
| `aura-rainbow-halo` | Rainbow Halo | 15 coloured arcs turning on the floor, rainbow stars orbiting |
| `aura-koi-ripple` | Koi Ripple | teal ring, ripples spreading out, 6 little koi swimming round |
| `aura-starfall` | Starfall | gold ring, gold / lilac / white stars orbiting |

- **Frames:** 20 frames in one row, **10 fps**, seamless loop (2 s), the same fps as the elite auras.
- **Size / anchor:** **256 x 256** per frame, feet at **(128, 216)**, 120 px per tile, the hero's scale. The frame is wider than the hero's own 192 x 240, so rings and motes keep at least a 7 px margin on every side in every frame. To use it, put the aura's feet point on the hero's feet and scale it the way the hero is scaled.
- **Draw order:** `back` (floor glow, rings, ripples, and motes behind the hero), then the hero, then `front` (motes in front of the hero). This is the same back/front format as `auras-t1`.
- **Replaces:** `apps/client/src/fx/aura.ts` lines 52-123 (`AuraFx.draw`), used in world scenes (`game/companion.ts:65`) and the shop preview (`ui/shop.ts:322`).
- **How the game would use it:** a looping 2-layer sprite at the feet, like `addStatic(..., 'auras-t1', ...)`. With reduced motion, show frame 0 only (today the code shows a still ring).

## 2. Shop effect shapes: `sprites/fx-shapes.png`

The 16 particle shapes, with the same ids as `FX_SHAPES`: petal, leaf, ink, star, bubble, confetti, dot, sparkle, ribbon, heart, puff, blob, ring, spark, lantern, firework.

- **One sheet:** 512 x 1024. Each row is one shape (in `FX_SHAPES` order, see `rows` in static.json) and each column is one frame. Frames are **64 x 64**, anchor = centre.
- **Frames:** 8 frames at **12 fps**, looping: a small flutter, tumble or twinkle (petals and leaves flutter, confetti flips, the ribbon waves, the lantern sways, the bubble wobbles, the firework pulses). Frame 0 alone works as a still.
- **Tint-ready:** each shape is **white with a 45% grey edge**. `setTint(recipe colour)` turns the body into that colour and the edge into 45% of it, which is exactly the code's `edgeOf()` rule.
- **Scale:** the shape's radius is about 26 px, so scale = (recipe size x tile) / 26, the same as `drawShape`'s `r`.
- **Replaces:** `drawShape()` in `apps/client/src/fx/shopFx.ts` lines 23-95, used for trails, puffs, hits and wins. The tweens (move, turn, shrink, fade) stay as they are, and `aura.ts` uses these too for its motes today.

## 3. Seal evolved medallion: `sprites/seal-medallion-1..4.png` + `seal-medallion-shine.png`

| Sprite | What it is |
|---|---|
| `seal-medallion-1` | the dark medallion disc (#2a2238) with its lilac rim (#6a5a80) |
| `seal-medallion-2` | + 1 bronze ring |
| `seal-medallion-3` | + 2 bronze rings |
| `seal-medallion-4` | + 3 bronze rings and 8 pearls |
| `seal-medallion-shine` | a soft white band that sweeps over the face, drawn **over** the family picture |

- **Size:** 128 x 128 (`@2x` is 256), anchor = centre. The disc radius is **44 px at 1x**, so scale = r / 44 (the code's r is up to 44).
- **Frames:** 16 frames at **12 fps**, looping. A shine crosses the rim and rings in frames 1-7, then the medallion rests. The shine sprite uses the same timing, so play both together.
- **Draw order:** `seal-medallion-N`, then the family picture (as now, at 1.6 x r), then `seal-medallion-shine`.
- **Replaces:** the `circle` + `drawStageRings()` in `apps/client/src/ui/Celebrations.ts` lines 325-340 and `apps/client/src/art/stageRings.ts` (the "placeholder rings, L8-SPEC section 4"). The code's turn (scaleX) and pop-in tweens stay.
- The ring colour is the code's placeholder bronze `#c07a2c`. The draft `lock-stages-l8` rings are pearl silver because of Jay's "no yellow next to the !" note. That note was about fights; this is a menu celebration. Jay picks.

## 4. Missing Seal slot pictures: `sprites/slot-escape.png`, `slot-throw.png`, `slot-advancing.png`

- These use the slot medallion kit of `incoming-art/icons-slots`, modelled: paper outer ring, coloured ring, cream face, warm ink outline (#3a2822), and the same chibi student (white gi, navy belt and shoes).
  - **Escape:** the student slips off the line as a lilac shadow paw punches past, with a blue arrow showing the step. The rim is green-teal (36,172,140), the drawn set's Escape colour.
  - **Throw:** the student tumbles an upside-down shadow creature over, with an arc arrow and a gold landing burst. The rim is rose pink (224,112,172), the drawn set's Throw colour.
  - **Advancing:** the student steps in with a two-hand push, with an arrow and speed lines behind and a burst at the palms. The rim is cyan (48,188,212), which is a **placeholder**: the drawn set has no Advancing colour, so Jay picks.
- **Size:** 128 x 128 + `@2x` 256, anchor = centre, the same size and outer ring as `counter.png` and the rest of the set. These are stills.
- **Replaces:** the plain disc for Escape, Throw and Advancing (`apps/client/src/art/slotIcons.ts` lines 2 and 32). They would join `FILES` as `escape`, `throw` and `advancing`.

## 5. Elite rank star: `sprites/elite-star.png` (12 x 12) + `elite-star@2x.png` (24 x 24)

- A gold star with a dark outline, anchor = centre. It is rendered at 96 px and shrunk, so it stays crisp.
- **Replaces:** the 4 px gold circles over an elite's health bar (`apps/client/src/scenes/GameScene.ts` ~1659, `this.add.circle(0, 0, 4, COLORS.gold)`). Use one star per elite rank in the same spots.

## 6. Fighting Style card pictures: `sprites/style-stance.png`, `style-virtue.png`

- These are in the same slot medallion kit, with a gold ring (the card's `0xffd166` stroke).
  - **Stance:** two blue footprints, the 👣 glyph modelled.
  - **Virtue:** a gold four-point star with sparkles, the ✦ glyph modelled.
- **Size:** 128 x 128 + `@2x`, anchor = centre. These are stills.
- **Replaces:** the paper circle + emoji glyph in `apps/client/src/scenes/HomeScene.ts` ~1606 (glyphs from `content/abilities/fighting-style.json`). They would be drawn with `addSlotIcon` like the Strike and Kata cards.

## Previews (`preview/`)

- `auras-dark.png`, `auras-light.png`: all 10 auras with the hero, at 1:1 and phone size. `auras-dark.gif` and `auras-light.gif` show the loops.
- `fx-shapes-dark.png`, `fx-shapes-light.png`: the shapes as delivered (white), tinted with a real shop recipe, and at game size. `fx-shapes.gif` shows the loops.
- `icons-dark.png`, `icons-light.png`: the new slot and style pictures beside the drawn set (128 and 48 px), the 4 medallion stages with a family picture and the shine, and the elite star over a health bar.
- `seal-medallion.gif`: the 4 stages with the shine sweep.

## Rebuild

Use absolute `--out` paths (Blender 5.3 on Windows saves relative paths under `C:\`). `RAW` is any scratch folder.

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; S=$(pwd -W)/incoming-art/claude-fx-b15/source; RAW=<abs scratch dir>
"$B" -b -P incoming-art/claude-fx-b15/source/build_auras.py -- --out $S/auras.blend
"$B" -b -P incoming-art/claude-fx-b15/source/build_fx.py    -- --out $S/fx.blend
"$B" -b -P incoming-art/claude-fx-b15/source/build_icons.py -- --out $S/icons.blend
"$B" -b $S/auras.blend -P incoming-art/tools/render_static.py -- --out $RAW/raw-auras --ppt 120 --samples 12
"$B" -b $S/fx.blend    -P incoming-art/tools/render_static.py -- --out $RAW/raw-fx    --ppt 80  --samples 16
"$B" -b $S/icons.blend -P incoming-art/tools/render_static.py -- --out $RAW/raw-icons --ppt 160 --samples 24
cd incoming-art/claude-fx-b15/source
python finish.py --auras $RAW/raw-auras --fx $RAW/raw-fx --icons $RAW/raw-icons   # sprites/ + static.json
python make_preview.py                                                              # preview/
```

`kit_b15.py` holds the shared helpers. Mesh helpers are copied from `claude-icons-b1/source/build_b1.py`, and the kit adds see-through glows, the back/front "cut" for aura motes and the shine material. The renderer is the shared `incoming-art/tools/render_static.py`, unchanged. Each layer that needs its own picture (aura back/front, medallion shine) is its own render target, and `finish.py` joins them. All art is my own work, with no outside assets.

## Open questions for Jay

1. Advancing ring colour (cyan is a placeholder).
2. Medallion rings: bronze (as the code) or the silver of the `lock-stages-l8` draft?
3. Auras are 20-frame strips (5120 x 256). That is wider than the 4096 phone texture limit, so the import step should pack them into 2 rows of 10 (2560 x 512). Only the worn aura needs loading.
