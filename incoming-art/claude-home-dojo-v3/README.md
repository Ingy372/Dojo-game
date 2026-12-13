# Home Dojo room v3, rebuilt in Blender (Dec 12, 2026)

**Status: waiting for Jay's OK.** Nothing here is in the game yet. No game code, `assets/`, `content/`, `docs/` or
`approved.json` was changed.

The player's own dojo looked flat and empty: a plain plank floor, dark bars for walls, nothing moving. This is the
**room only**, rebuilt as a modelled building in the house look (toon steps, dark outline, the 35-degree game camera),
with real cast shadows ("toon + sun", the same method as the approved Action Zone entrance in `../claude-az-outside`).

## What changed

- **Back wall, now a real timber wall:** posts, a dark baseboard, a board wainscot with a rail, plaster panels, a tie
  beam, **glowing shoji transom windows** with a wooden lattice, a top beam, and rafter ends under a dark ceiling.
  The posts and beams cast small shadows on the wall.
- **Wall slots left empty on purpose:** each wall slot where an earned decoration can hang (columns 2-7 and 9-12,
  counting from 1) is its own framed plaster panel with a small brass peg at the top. Nothing hangs there until the
  player earns it.
- **An alcove (tokonoma) for the notice board** in the middle bay (column 8, where the board has always been):
  recessed, with a natural-wood post, a raised polished floor board, a lintel and a round window above. The board
  itself is modelled (frame, cork, four pinned notes with blank lines, no words).
- **Polished honey-wood floor:** narrower boards (a third of a tile) with colour variation, grain streaks and a
  few knots, soft reflections of the windows and posts near the back wall, a soft contact shade along the walls, and
  a faint warm sheen in the middle.
- **Low side and front walls** (cut away, as before, so the hero is never hidden) with timber caps, posts with
  end grain, a board-clad front face, and a **veranda (engawa) of weathered boards outside them**, which fills the
  dark bars at the sides of the phone screen. The side walls cast short shadows on the floor.
- **Door to town:** sturdier capped posts, a wooden threshold sill and a stepping stone outside. The old blue
  door mat is gone: it sat between the posts and read badly.
- **Moving parts** (separate sprites, 16-frame seamless loops at 8 fps):
  - `dojo3-leaves`: soft leaf shadows from branches outside, swaying on the shoji paper;
  - `dojo3-door-light`: a patch of sunlight coming in through the door, with leaf dapples drifting in it.
  - Light shafts and dust motes stay in code (they already exist: `apps/client/src/fx/dojoWarmth.ts`).

### What was left out, and why

- **No tatami or built-in training-mat area.** The brief asked for one, but Jay turned the tatami floor down on
  Nov 18 ("a no go": the floor stays bare or almost bare and students decorate it; `docs/decisions.md`). The blue
  square in today's screenshot is the **Training Mat decoration** (a starter gift), not the room. Remodelling that
  mat is a separate decoration job (it lives in `../home-dojo`).
- **No plants, lanterns, scrolls or banners in the room:** all of those are earnable decorations.
- **No noren curtain at the door:** it would need a lintel across the doorway, and from the game's camera that
  lintel crosses the hero's chest at the spawn spot (the front wall is drawn over the hero).

## Layout (same as the room in use)

- Same grid as `content/dojo/home-dojo.json`: 15 x 10 tiles, 80 px per tile, walls on the outer ring, door on the
  bottom row at column 8 (1-based), notice board on top-wall column 8. Same walk area, same decoration spots, same
  training-station corner (columns 13-14, rows 2-3; it covers the right end of the wall as before).
- Same three layers in the same order: `floor` (under everything), `notice-board`, `wall-front` (over the hero).
- **One difference: the picture is taller at the top.** It reaches 1.35 tiles above row 0 instead of 0.3, so the
  whole wall (windows included) fills the strip under the title bar that showed dark background before.
  `anchorPx` moved with it, from (0, 24) to (0, 108); the game places pictures by `anchorPx`, so nothing else moves.
  Size 1200 x 908 (was 1200 x 824).

| Sprite | Size (one frame) | Frames | anchorPx | Placed at | Drawn |
| --- | --- | --- | --- | --- | --- |
| `room` (`floor`, `notice-board`, `wall-front`) | 1200 x 908 | 1 | 0, 108 | room tile (0,0) | as today |
| `dojo3-leaves` | 1040 x 44 | 16, 8 fps, loop | -80, 96 | room tile (0,0) | right after the floor layer |
| `dojo3-door-light` | 200 x 176 | 16, 8 fps, loop | -520, -552 | room tile (0,0) | after the floor layer, under mats, mess and the hero (normal or ADD blend) |

Both moving sprites are already see-through (leaf shadow about 50 %, sunlight up to about 40 %).

## How to switch the game (after Jay's OK)

1. **The room (no code change):** in `tools/art-import/approved.json`, pack `"dojo"`, put this source first:
   `{"id": "dojo-room-v3", "type": "static", "json": "incoming-art/claude-home-dojo-v3/sprites/static.json"}`
   and add `"except": ["room"]` to the existing `"dojo"` source (`incoming-art/home-dojo`), so the old room is
   left out and every decoration and mess sprite still comes from there. Then run
   `python tools/art-import/import_art.py dojo`.
2. **Wall paint (one line):** the shop's wall paint in `DojoScene.wallPaint()` multiplies a colour over
   `fillRect(0, -0.3 * TILE, width, 1.3 * TILE)`, which fitted the old short wall. For the new plaster panels use
   `fillRect(0, -0.62 * TILE, width, 1.2 * TILE)` (from the top of the panels to the top of the wainscot).
3. **The moving parts (small code change, `DojoScene.drawRoom`):** add `addStatic(this, 'dojo', 'dojo3-leaves', 0, 0)`
   and `addStatic(this, 'dojo', 'dojo3-door-light', 0, 0)` to `back` right after `floor`, and step their frame with
   `setStaticFrame` every 125 ms (a repeating timer). With reduced motion, show frame 0 still. In the evening
   (the same `night` test `DojoWarmth` uses), hide the door light and the leaves, or tint them blue.

## Rebuild

From the repo root in Git Bash (Blender needs absolute paths on Windows, hence `$(pwd -W)`):

```
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-home-dojo-v3
"$B" -b -P $O/source/build_home_dojo_v3.py -- --out "$(pwd -W)/$O/source/home_dojo_v3.blend"
rm -rf $O/sprites; mkdir -p $O/sprites
"$B" -b $O/source/home_dojo_v3.blend -P incoming-art/tools/render_static.py -- --out "$(cd $O/sprites && pwd -W)" --samples 64
python $O/source/pack_home_dojo_v3.py
```

About 3 s to build, 30 s to render, 30 s to pack and make the previews. Always render into an empty `sprites/`:
the pack step turns the two moving sprites into soft light and shadow, and removes the `dojo3-pmask` helper (the
shoji-paper mask the leaves are clipped to).

## Previews (`preview/`)

- `before-after.png`: today's screen (top) and the new room in the same 844 x 390 framing (bottom). The new one has
  no title bar and none of the code's sunbeams.
- `after.png` (spawn spot by the door), `after-backwall.png` (walked up to the back wall): the game's framing.
- `after-decorated.png`, `after-decorated-backwall.png`, `after-decorated-full.png`: the starter gifts and a few
  earned decorations (scroll, banner, mountain painting, class scroll, folding screen, bonsai, stone lantern, lucky
  cat) and the training station, from today's sprites, placed by the game's anchor rules, to show they still sit
  right.
- `after-full.png`: the whole 1200 x 908 picture. `after-anim.gif`: the whole room at the game's size with the
  leaves and the door light moving. `after-anim-wall-2x.gif`: a close-up of the leaf shadows on the windows.
