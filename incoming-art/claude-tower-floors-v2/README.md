# Tower floors v2: White-belt floor kit and the tutorial grounds, rebuilt in Blender (Dec 12, 2026)

**Status: waiting for Jay's OK.** Nothing here is in the game yet: no game code, `assets/`, `content/` or
`tools/art-import/approved.json` was changed.

Jay's screenshot of the first Tower run (`preview/tutorial-before-in-game.jpg`) showed the problem: the grass is a hard
square grid where every tile repeats, the hedges are one repeated tile, the stone path is a flat even grid, there are no
shadows and nothing moves. This folder is a v2 of the two kits behind those floors:

- the **tutorial grounds** (pack `tutorial-path`: grass, path, path edges, hedges), and
- the **White-belt Tower kit** (pack `tower-t1`: floor, walls, pillar), plus **dressing props** from
  `docs/art-alive/plan.md` step 7 (torches, banners, a lit doorway, cracks, and a stone lantern).

Start with `preview/tutorial-before-after.png` and `preview/t1-before-after.png`.

## What changed

**No more grid.** Every ground tile is a window onto one big modelled ground, so a tile's edge is made from exactly
the same stones, grass and colours as its neighbour's edge. The grid lines are gone, stones run across tile edges,
and the colour patches flow from tile to tile. Variants (several pictures per tile type) all share the same border
and differ only inside, so the game can put **any variant next to any other**, in any order, with no seam.
`preview/seam-test-*.png` show random mixes at 3x with yellow ticks where the tile edges are: there is nothing to see at
the ticks. `source/check_seams.py` also checks this in numbers (the edges of all variants are identical).

**Modelled, with light and shadow** (same house look and 35-degree camera as everything else, plus the "toon + sun"
material of the approved Action Zone entrance, so things cast real shadows):

| Piece | Before | v2 |
| --- | --- | --- |
| Grass | flat green square with a dark border, 2 tiles | soft colour patches that flow across tiles, modelled grass tufts that cast little shadows, a few white, yellow and lilac flowers, daisies, pebbles. **No red or pink anywhere**, so red warning circles stay clear. 5 tiles |
| Stone path | 4 even slabs per tile in straight rows | irregular flagstones with bevelled edges, darker gaps with a little moss, stones of slightly different colours and heights. 3 tiles |
| Path edges | a straight green stripe | a worn, wobbly soil edge, broken stones near the grass, grass tufts hanging over the stones. 2 tiles each side |
| Hedges | 3 round bushes on a tan block, one tile | a clipped hedge of overlapping round leaf puffs: lit tops on the north-west side, dark gaps where puffs meet, a darker shaded front whose puffs make a scalloped top edge, on a pale stone kerb that clearly shows. Cooler, deeper green than the grass so it stands apart. Joins its neighbours in rows and columns. A soft shadow on the grass to the east and a contact shadow along its foot. 3 variants each (plain, white blossoms, a patch of fresh leaves) |
| Tower floor | one big square slab per tile, grid lines | pale flagstones in many shapes and sizes, gently bevelled, low contrast. floor-worn has two pale sunken stones and a little moss. 6 tiles |
| Top wall | flat stripes | stone courses on a plinth under a coping, each block bevelled; 3 variants (plain, a crack and moss at the foot, a weathered streak) |
| Wall blocks | flat lavender squares | cap stones on top, a short stone face with a plinth, a soft shadow on the floor; 3 variants (plain, smaller caps with a crack, moss in the joints) |
| Pillar | grey tube | fluted round column with a moulded base and capital, soft shadow at its foot |

**Dressing props** (new, all modelled; animated ones loop seamlessly; see the GIFs):

| Prop | What | Frames |
| --- | --- | --- |
| `torch` | iron wall sconce with a wooden torch, flickering flame; layer `torch-glow` is a warm halo | 8 @ 12 fps, loop |
| `banner` | white banner, gold side stripes, black hem (the white belt's tip), a plain round emblem (no letters), swaying | 12 @ 10 fps, loop |
| `lantern` | stone lantern (toro) with a flickering warm window; layer `lantern-glow` | 8 @ 8 fps, loop |
| `door-light` | warm light pool on the floor in front of a door (full when open, half when closed) | 1 |
| `crack-a`, `crack-b` | hairline cracks with a few stone chips, decals for any floor tile | 1 |

**Warning circles stay readable.** Floors are calm (low contrast, no red, orange only in the torch flames on the wall).
Every mock-up has red circles drawn the way the game draws them: they read clearly on both kits. No prop stands in open
floor: torches and banners hang on the top wall, the light pool is pale and flat, cracks are faint.

## Compatibility

Same 80 px tile, same ids, same layer names (one layer per piece, `<id>`), same anchor spots, same `static.json` format
(made by the shared `incoming-art/tools/render_static.py`). Ground tiles are exactly 80 x 80 with anchor (0, 0) as before.
What differs, all of it data the game already reads:

| Piece | Old size / anchorPx | v2 size / anchorPx | Why |
| --- | --- | --- | --- |
| `hedge-face`, `hedge-block` | 80 x 128 / (0, 128) | 112 x 124 / (0, 112) | anchor is still the bottom-left of the cell; the picture now also holds the hedge's soft shadow (32 px to the right, 12 px below). The hedge is a little lower than before so the hero's feet stay visible |
| `wall-face` | 80 x 104 / (0, 24) | 80 x 117 / (0, 24) | same anchor; 13 px of contact shadow below |
| `wall-block` | 80 x 114 / (0, 34.4) | 112 x 126 / (0, 34.4) | same anchor; shadow to the right and below |
| `pillar` | 88 x 224 / (44, 220) | 108 x 224 / (44, 220) | same anchor; its shadow reaches a little to the right |

The shadows only go **east and south**. In the game's draw order (left to right, then front to back) the next wall piece
is drawn after, so it covers the shadow where two pieces touch; the shadow only shows on the floor, never on a wall
drawn earlier. On the room's right edge the shadow falls on the dark outside, where it doesn't show.

### Switching the game to v2 with no code change (approved.json only, after Jay's OK)

The base ids alone already remove the grid (`preview/*-after-same-code.png`). In `tools/art-import/approved.json`,
put the v2 source first and leave the replaced ids out of the old source (the same way chest-v2 replaced the old chest):

```json
"tutorial-path": {
  "sources": [
    {"id": "tutorial-v2", "type": "static", "json": "incoming-art/claude-tower-floors-v2/sprites/tutorial/static.json"},
    {"id": "tutorial-path", "type": "static", "json": "incoming-art/tutorial-path/sprites/static.json",
     "except": ["grass", "grass-flowers", "path", "path-edge-w", "path-edge-e", "hedge-face", "hedge-block"]}
  ]
}
```

```json
"tower-t1": {
  "sharp": {"note": "...", "mul": 3.3334, "hires": {
    "tower": {"json": "incoming-art/tower-rooms/sprites-2x/static.json", "k": 2},
    "tower-v2": {"json": "incoming-art/claude-tower-floors-v2/sprites/t1-2x/static.json", "k": 2}}},
  "sources": [
    {"id": "chest-v2", ...as now...},
    {"id": "tower-v2", "type": "static", "json": "incoming-art/claude-tower-floors-v2/sprites/t1/static.json"},
    {"id": "tower", "type": "static", "json": "incoming-art/tower-rooms/sprites/static.json",
     "except": ["chest-closed", "chest-open", "chest-opened", "floor-big", "floor-quad", "floor-worn", "wall-face", "wall-block", "pillar"]},
    {"id": "boss-door", ...as now...}
  ]
}
```

Then `python3 tools/art-import/import_art.py tutorial-path tower-t1`. The extra variants and props get imported too
but are unused until the code below lands. (`sprites/tutorial-2x/` is there too, in case the tutorial pack ever gets a
sharp entry.)

### Optional small code change: use the extra variants (recommended)

Without it, the game keeps showing its 2-3 base tiles (grass is one tile 85 % of the time), so the same tufts and stones
come back often even though there is no grid. With it, each type has 3-6 pictures (`preview/*-with-variants*.png`).
In `apps/client/src/scenes/GameScene.ts` (another session owns this file now; do it there, after Jay's OK):

```ts
// Floor v2: pick one of a tile's variants (id, id-2, id-3 ...) from the same position hash. Packs without variants
// (tower-t2, tower-t3 today) have no "-2" ids, so they keep drawing exactly what they draw now.
private variant(pack: PackName, id: string, h: number): string {
  let n = 1;
  while (staticArt(this, pack, `${id}-${n + 1}`)) n++;
  const i = (h >>> 7) % n;
  return i === 0 ? id : `${id}-${i + 1}`;
}
```

- `drawRoom`: move `const h = ...` above the `if`, then `put(this.variant(this.towerPack, pick < 8 ? 'floor-worn' : pick < 30 ? 'floor-quad' : 'floor-big', h), x, y, 0)`,
  `put(this.variant(this.towerPack, 'wall-face', h), ...)` and `put(this.variant(this.towerPack, 'wall-block', h), ...)`.
- `drawTowerPath`: compute `h` before the wall check; hedges `this.variant(TUTORIAL_PACK, row === 0 ? 'hedge-face' : 'hedge-block', h)`;
  ground `ground === 'grass-flowers' ? ground : this.variant(TUTORIAL_PACK, ground, h)`.

### Placing the props (needs code; the room files have no prop field)

The rule used in the mock-ups, from the wall layout alone (so no room file changes):

- **torch** on every plain top-wall cell exactly 2 cells from a door, anchor `((col + 0.5) * TILE, TILE)`, depth 0.58
  (above the wall, below the doors), each torch starting on a different frame.
- **banner** on the top-wall cell midway between two doors that are 5 or more cells apart, same anchor and depth.
- **door-light** under every door, same anchor as the door, depth 0.45, alpha 0.55 while closed and 1 when it opens.
- **crack-a / crack-b** on about 3 % of floor cells (from the position hash), not in the first two rows, anchor = cell
  centre, depth 0.01.
- **lantern**: only in a corner against a wall or in a wall cell's spot (never open floor).
- Animate with `setStaticFrame` at the fps in `static.json`; with reduce motion, hold frame 0.

## Rebuild

From the repo root in Git Bash (Blender needs absolute paths on Windows, hence `$(pwd -W)`):

```
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-tower-floors-v2
for k in tutorial t1; do
  "$B" -b -P $O/source/build_${k}_v2.py -- --out "$(pwd -W)/$O/source/${k}_v2.blend"
  for d in $k $k-2x; do rm -rf $O/sprites/$d; mkdir -p $O/sprites/$d; done
  "$B" -b $O/source/${k}_v2.blend -P incoming-art/tools/render_static.py -- --out "$(cd $O/sprites/$k && pwd -W)" --samples 48
  "$B" -b $O/source/${k}_v2.blend -P incoming-art/tools/render_static.py -- --out "$(cd $O/sprites/$k-2x && pwd -W)" --samples 48 --ppt 160
done
cd $O/source && python check_seams.py && python make_previews.py && python make_prop_gifs.py
```

About 15 s to build both, under a minute to render at 1x, a few minutes at 2x (6 render threads, so other Blender jobs
keep running). Always render into an empty folder (render_static.py adds to an existing `static.json`).

| File | What |
| --- | --- |
| `source/floors_lib.py` | shared helpers: toon + sun materials, raster-driven "sheets" (ground, wall and hedge faces), periodic noise, Voronoi stones, shared-border logic, soft shadow decals |
| `source/build_tutorial_v2.py` | grass, path, path edges, hedges -> `tutorial_v2.blend` |
| `source/build_t1_v2.py` | floor, walls, pillar, torch, banner, lantern, door light, cracks -> `t1_v2.blend` |
| `source/check_seams.py` | edge check in numbers + `preview/seam-test-*.png` |
| `source/make_previews.py` | before/after mock-ups at 844 x 390, laid out exactly as `GameScene.drawTowerPath` / `drawRoom` do |
| `source/make_prop_gifs.py` | `preview/anim-*.gif`, `preview/pieces-sheet-2x.png` |

## Previews

- `tutorial-before-after.png`: Jay's screenshot, the same view from today's tiles, v2 with no code change, v2 with variants.
- `t1-before-after.png`: the Lantern Room (White belt), same three steps. `t1-door-wall-before-after.png`: the door wall
  with torches, banners and the lit doorway (middle door open). `t1-pillar-court-before-after.png`.
- `seam-test-tutorial-3x.png`, `seam-test-t1-floor-3x.png`: random tile mixes at 3x; ticks mark the tile edges.
- `anim-torch.gif`, `anim-banner.gif`, `anim-lantern.gif`; `pieces-sheet-2x.png`: every new piece.
- `tutorial-full-room-v2.png`: the whole Tower Path room at 80 px per tile.

## Known limits

- With the base ids only, tiles still repeat (no grid, but the same tufts and stones recur). The 3-line variant change fixes most of it.
- Stones and tufts that touch a tile edge are the same in every variant (that is what makes any order seamless), so a
  faint rhythm one tile wide remains if you look for it, mostly along the path.
- A hero standing right against a bottom hedge or wall still has its feet partly behind it (the T1 walls always did this).
- If a thin line ever shows between tiles on the phone at some zooms, that is texture sampling in the packed atlas,
  not the art (the edges match to the pixel); padding the atlas frames would fix it.
- Doors, chest, shrine, the Tower foot, trees and dummies are unchanged (still the earlier art).
