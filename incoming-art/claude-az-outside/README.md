# Action Zone entrance, rebuilt in Blender (Dec 12, 2026)

**Status: waiting for Jay's OK.** Nothing here is in the game yet (no game code, `assets/` or `approved.json` changed).

Jay (Dec 12) on the dojo entrance: "this area ... looks very drawn still. it will need to be animated".
The entrance used the small town building blown up on a flat green ground. This is a new scene built for the
entrance itself, in the same house look (toon steps, dark outline, 35-degree game camera), with:

- **Real light and depth:** cast shadows from the upper-left light: the roof overhang on the wall, the raised sign
  letters, window frames, sills and boards on the wall, the benches and chairs on the wall and pad, the building,
  palm and trees on the lawn; soft contact shadows under everything that stands.
- **Modelled surfaces:** ribbed metal walls (each rib has a lit side, a dark side and its own shadow line), a
  standing-seam metal roof with thickness, rake boards, drip edge, gutters, downspouts and a ridge cap; raised
  3D letters; framed windows with recessed two-tone glass, blinds, mullions, glints and deep sills; a door frame
  with depth and a lit lobby behind the doors; box lanterns with lit glass.
- **Ground:** lawn with soft colour patches, 760 grass tufts and small flowers; the pad and walk as concrete slabs
  with joints and tone changes; a door step with an edge and a mat; gravel with pebbles and worn streaks; raised
  wheel stops with yellow bands and steel pins; a concrete edging between lawn and gravel.
- **Moving pieces:** palm fronds sway (16-frame loop), both flower beds bob on different rhythms (12-frame loops),
  the double doors swing open onto warm light (10 frames, once), soft lamp glows for the game to pulse.

The real building stays as it is in life: tan **ribbed metal** walls and a brown **metal** roof (the brief asked for
planks and shingles; the modelled ribs and roof seams give the same lines and shadows while keeping the likeness Jay
approved). Same signs and things as before: red CMA / MARTIAL ARTS letters, brown double glass doors, two white
windows with the blank info boards above, wall lamps, blue signs, dark benches, two red chairs, two round flower
beds, palm right, round trees left, blue bin, dark wheel stops with yellow marks. No other text or logos (the boards,
notices and house plate are blank).

## Rebuild

From the repo root in Git Bash (Blender needs absolute paths on Windows, hence `$(pwd -W)`):

```
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-az-outside
"$B" -b -P $O/source/build_az_outside.py -- --out "$(pwd -W)/$O/source/az_outside.blend"
rm -rf $O/sprites; mkdir -p $O/sprites
"$B" -b $O/source/az_outside.blend -P incoming-art/tools/render_static.py -- --out "$(cd $O/sprites && pwd -W)" --samples 128
python $O/source/pack_az_outside.py
```

About 5 s to build, 40 s to render, 20 s to pack. 128 samples keep the see-through things (glass, light spill, soft
shadows) smooth. `pack_az_outside.py` joins ground + building into `azo-entrance`, trims every other sprite (one box
for all frames of a strip), moves `anchorTile`, `sortRow` and `footprintRect` to the top level of `static.json` (like
the old outside-* sprites) and writes the previews. Always render into an empty `sprites/` (render_static.py adds to
an existing `static.json`, and the pack step renames files).

## Sprites (80 px per tile, like all outside art; the import shrinks to 48)

| Sprite | Size (px, one frame) | Frames | fps | Loop | anchorPx | anchorTile | sortRow | Replaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `azo-entrance` (layers `ground`, `building`) | 1120 x 712 | 1 | | | 0, -8 | (frame at 0,0) | | `outside-entrance-day` and the town building `town-az` |
| `azo-doors` | 168 x 159 | 10 | 12 | no (frame 0 = closed) | 84, 105 | 7.0, 6.0 | 6.0 | the door in the building |
| `azo-palm` | 251 x 243 | 16 | 12 | yes | 95, 220 | 12.4, 6.4 | 6.4 | `town-az-palm` / `outside-palm` |
| `azo-bed-a` | 147 x 108 | 12 | 12 | yes | 73, 99 | 5.7, 7.9 | 7.9 | `outside-bed-a` |
| `azo-bed-b` | 147 x 108 | 12 | 12 | yes (own rhythm) | 73, 99 | 8.3, 7.9 | 7.9 | `outside-bed-b` |
| `azo-bench-a` | 144 x 98 | 1 | | | 68, 74 | 3.95, 6.45 | 6.45 | `town-az-bench-a` / `outside-bench-a` |
| `azo-bench-b` | 89 x 98 | 1 | | | 41, 90 | 8.75, 6.6 | 6.6 | `outside-bench-b` |
| `azo-chairs` | 104 x 108 | 1 | | | 55, 94 | 10.1, 6.5 | 6.5 | `town-az-chairs` / `outside-chair-a`, `-b` |
| `azo-bin` | 52 x 89 | 1 | | | 22, 79 | 11.9, 6.7 | 6.7 | `outside-bin` |
| `azo-tree-1` | 142 x 182 | 1 | | (sway in code) | 69, 153.6 | 1.2, 4.72 | 4.72 (behind the building) | `outside-tree-1` |
| `azo-tree-2` | 147 x 181 | 1 | | (sway in code) | 71, 152.6 | 13.0, 4.52 | 4.52 (behind the building) | `outside-tree-2` |
| `azo-tree-3` | 115 x 149 | 1 | | (sway in code) | 57, 125 | 0.6, 7.0 | 7.0 | `outside-tree-3` |
| `azo-lamp-glow-l` | 98 x 98 | 1 | | (pulse in code) | 49, 148 | 3.5, 6.0 | 6.0 | new |
| `azo-lamp-glow-r` | 98 x 98 | 1 | | (pulse in code) | 49, 148 | 10.5, 6.0 | 6.0 | new |

The little shrub between the beds stays gone (Jay, Nov 19). The house-number and phone overlays are not used (the
town building the game shows today has none either).

**Draw order** (also in `static.json`): `azo-entrance` ground; trees with sortRow < 6; `azo-entrance` building;
`azo-doors` (frame 0, or playing when the hero goes in); the two lamp glows; then the benches, chairs, bin, beds,
palm, tree-3 and the hero sorted by sortRow. A sprite's `anchorPx` sits on its `anchorTile` (tile (c, r) = c*80,
r*80 - 8 px in the frame, as with the old outside sprites). The building layer has the doorway open, so the doors
sprite must always be drawn (frame 0 when closed).

## Layout

Same tiles as `content/dojo/action-zone/outside-room.json`: building front on row 6 from column 3 to 11, door
opening exactly on the door tap rectangle (frame px 500-620 x 367-472), door centre (7, 6), benches, chairs, beds,
palm, bin and trees at the anchors the game uses today (bench-a and the chairs where the town pieces put them).
The building is a little deeper than the old entrance picture (back wall at row 3.9) so the whole roof shows inside
the frame; nothing walkable changes.

## Previews

- `preview/after.png`: the game's framing (844 wide), `preview/after-full.png`: the whole 1120 x 712 frame.
- `preview/before-after.png`: today's screen (the screenshot was taken with a dimmed overlay) next to the new one.
- `preview/after-anim.gif`: palm, beds and lamp glows moving, the doors opening once.

## How the shadows work (for whoever touches this next)

Every toon material here is "toon + sun": its emission is the toon colour's 66 % shadow step, and a diffuse part, lit
by a sun from exactly the toon light direction with its normal pointed at the sun (so it is flat, not shaded), adds
the other 34 % where the sun reaches. Unshadowed colours are exactly the toon_kit colours; in a cast shadow they drop
to the toon shadow step. Bounces are off and every object is invisible to diffuse rays, so nothing glows on anything
else. Sprites rendered on their own still throw their shadows on the ground and the wall through camera-invisible
copies ("shadow proxies") in the ground and building layers. The palm's and beds' shadows on the ground are the still
frame-1 pose (they don't sway with the sprite).
