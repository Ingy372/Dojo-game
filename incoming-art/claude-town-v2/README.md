# Town v2: the town square, modelled and lit (Dec 12, 2026)

**Status: waiting for Jay's OK.** Nothing here is in the game yet (no game code, `assets/`, `content/` or
`approved.json` changed).

Jay wants the game to feel beautiful, and anything that looks drawn must be modelled. The town still looked flat:
flat grass, an even grid of identical paving squares, flat roof planes, no cast shadows, and the old simple Tower
(a cone with gold rings) that didn't match the shared Tower model. This is the same town, rebuilt the way the
Action Zone entrance was rebuilt tonight (`incoming-art/claude-az-outside`, Jay OK).

## What changed

- **Light and shadow everywhere.** Every material is the entrance's "toon + sun": the house toon colours where the
  sun reaches, a darker step in cast shadow. Shadows fall from the upper-left light (to the right and up the
  screen): the buildings, walls, gate, trees, sakura, lanterns, banners, statue, torii and rocks on the ground; roof
  overhangs, posts and rails on the walls; the back wall and tree line behind the town. Every standing thing also
  keeps a soft contact shadow.
- **Ground.**
  - Paving: rows of stones of different lengths and heights in six or seven tones, each with a darker worn edge and
    rough corners. The joints are sunk, with moss and grout patches, a few moss tufts and a few cracks.
  - Plaza: bigger, lighter slabs; a round centre of curved stones in rings, with a darker band where the
    stage-10 gold ring lies; a kerb of long stones where the plaza meets the street.
  - Lawn: soft colour patches, about 4,600 grass tufts, 330 tiny flowers and clover patches.
  - Zen bed and rock garden: real raked ridges, straight lines plus rings round each rock and moss island, broken
    round the stepping stones. Faceted rocks, stone curbs.
  - Pond: a rim of stones of mixed sizes, a bed that darkens toward the middle, see-through water with light
    streaks, reeds, three lily pads from the start (the stage-3 koi piece adds five more, now notched, with veins
    and flowers).
  - Gravel: 520 pebbles. The Action Zone pad: concrete slabs with joints, like the entrance.
- **Roofs.** Rows of round tiles on all four faces with end tiles at the eave, course lines, hip ridges, a thick
  ridge with end blocks, fascia boards, rafter ends under the front eave and upturned corners (market, Hall, My
  Dojo, gate, taiko pavilion). Garden walls have tiled caps.
- **Walls.** Stone footing blocks, posts and rails that stand out from the plaster (their shadows show), a board
  wainscot on My Dojo, framed shoji. The Hall's windows, door and wainscot sat inside its own wall in the old
  build (invisible, so its night windows never showed); they are in front now and light up at night.
- **The Action Zone** is the entrance's approved building, moved to its town spot: ribbed walls, standing-seam
  roof, gutters, downspouts, raised CMA / MARTIAL ARTS letters, windows with blinds, lamps. The doors are closed,
  with the warm lobby behind the glass. The bench, chairs and flower beds are the entrance's models too.
- **The Tower** is the shared model (`incoming-art/tools/tower_model.py`, the same one as the title and Path
  screens) at the old Tower's place (behind the gate, column 30.3, row 0.4) and size (plinth radius 2.5, light about
  11 high). Its windows, lanterns and light glow at night.
- Trees and sakura keep their shapes; they now throw shadows and shade themselves.
- Small extras: ribbed paper lanterns with tassels, moss on the stone lanterns, a slatted bench, folds in the
  banners, gold tacks on the taiko drum, a ringed wooden dummy, studs and nails on the Tower gate.

## Layout, format and sizes

- **Same layout:** every piece id, anchor tile, sort row, blocked cell, belt stage (`stage` / `until`) and night
  layer is the same, and the walk grid is identical. `build_town.py --mode meta` gives the same `tiles` and
  `pieces` as the old build (checked). The night layers have the same names; only the Hall gains a lit layer it
  never had (`town-hall-lit`).
- **Same format:** `sprites/static.json` (80 px per tile; the Action Zone pieces at twice the detail with
  `drawScale` 0.5, as before) and `sprites-2x/static.json` (160 px per tile, the sharp set).
- **New sprites: `town-<id>-shadow`** (51 of them). Shadows can't all go into the ground picture, because the ground
  is shown at every belt stage. A lantern that only arrives at stage 2 must not leave its shadow on the stage-1
  ground. So:
  - the ground carries the shadows of its own walls, gate, trees and Tower, and of every piece that is there from
    stage 1 to the end (the buildings, plaza sakura, benches, rocks, pines, south wall);
  - every piece that comes or goes with the stages (lanterns, trees that turn into sakura, statue, torii, Hall and
    lot, banners, bamboo...) gets its own flat shadow sprite with the same `stage` / `until`. It is `place: "flat"`,
    `sortRow: -2` (drawn right after the ground, under everything else), black with the shadow's opacity. Where the
    ground already has a shadow it is cut out, so shadows never double. The extra key `shadowOf` names its piece.
  - Why not put each shadow inside its piece's picture: the shadows fall behind the pieces (up the screen), where the
    hero walks behind them. A shadow in the piece's picture would be drawn over the hero.

  TownScene draws any flat sprite of the pack with its stage, so the game needs no code change. These ids are
  simply new; nothing in the walk file refers to them.
- **File sizes:** they grow, mostly because the ground now has real detail (stones, tufts, ridges)
  that compresses less.
  - `sprites/`: 17 MB of PNG (old 8.8 MB). Each ground quarter is about 2.1-2.4 MB (old 1.2-1.4 MB). The 51
    shadow sprites add only 0.35 MB.
  - `sprites-2x/`: 50 MB (old 27 MB); ground quarters about 7.4-8.2 MB, shadows 0.8 MB.
  - What the phone downloads after the importer (scaled to 0.6, WebP q90), measured: about 1.1 MB for the town
    (old about 0.6 MB). Still small, but double.
  - `source/town_v2.blend`: 10.8 MB.

## Rebuild

From the repo root in Git Bash (Blender needs absolute paths on Windows, hence `$(pwd -W)`):

```
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-town-v2/source
mkdir -p /tmp/t80 /tmp/t160
"$B" -b -P $O/build_town.py -- --mode ground,props,lights,shadows --ppt 80  --gpu --out "$(cd /tmp/t80 && pwd -W)"
"$B" -b -P $O/build_town.py -- --mode ground,props,lights,shadows --ppt 160 --gpu --out "$(cd /tmp/t160 && pwd -W)"
mkdir -p /tmp/az160 && cp /tmp/t160/piece_az*.png /tmp/az160/
python $O/pack_town.py --src /tmp/t80  --hires-src /tmp/az160 --sprites incoming-art/claude-town-v2/sprites
python $O/pack_town.py --src /tmp/t160 --sprites incoming-art/claude-town-v2/sprites-2x
python $O/make_previews.py
"$B" -b -P $O/build_town.py -- --mode blend --out "$(cd /tmp/t80 && pwd -W)"      # town_v2.blend
```

Each render run takes about 4 minutes (80 px) and 6.5 minutes (160 px) on the RTX 5070 (24 samples). The modes are `meta`, `ground`, `props`,
`lights` (night layers), `shadows` (the shadow catcher renders) and `blend`. They can be combined with commas;
`--only id,id` limits the piece renders.

## How to switch the game to it (after Jay's OK)

In `tools/art-import/approved.json`, `packs.town`:

- `sources[0].json`: `incoming-art/claude-town/sprites/static.json` to `incoming-art/claude-town-v2/sprites/static.json`
- `sharp.hires.town.json`: `incoming-art/claude-town/sprites-2x/static.json` to `incoming-art/claude-town-v2/sprites-2x/static.json`

Then rebuild the pack (`python tools/art-import/import_art.py town` and `--sharp town`). No game code changes;
`content/dojo/action-zone/town-walk.json` stays as it is (pack_town's `--walk` would write the same tiles and
pieces).

## Previews (`preview/`)

- `before-after-day.png`, `before-after-night.png`: the whole town at stage 5, old left, new right.
- `crop-cma.png`, `crop-statue.png` (+ `-night`): 844 x 390 at the game's 48 px per tile, old above, new below;
  `crop-*-after.png` are the new crops alone.
- `stages/town-v2-stage-{1,5,10}[-night].png`: the new town at three belts.

## Files

- `source/build_town.py`: the Blender scene (based on `claude-town/source/build_town.py`; the Action Zone block is
  from `claude-az-outside/source/build_az_outside.py`).
- `source/pack_town.py`: crops and writes the sprites, `static.json` and the shadow sprites.
- `source/make_previews.py`: the before/after previews.
- `source/town_v2.blend`: the scene, saved.
- `sprites/`, `sprites-2x/`: the packs.
