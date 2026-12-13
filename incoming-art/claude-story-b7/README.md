# B7 story characters (Claude Code, Dec 12 2026)

Art audit batch B7 (`docs/art-audit-2026-12-12.md`): the Blender models that replace the code stand-ins for the
Masked Shade, the three little Home Dojo shades, the piece of light and the Tower's cracked light.

**DRAFT: waiting for Jay's OK.** Nothing here is in the game, `approved.json` or `assets/`.

## Look

House look (style guide): low-poly toon models, emission cel shading with the one fixed light, `#14121c` inverted-hull
outline, the 35-degree house camera, the Shades' colours (indigo bodies, `#8f74ff` glow rim, `#bff6ff` eyes, light
`#fff6c8` / `#ffe48a`). Rendered at **160 px per tile** like the Shades v2 monsters (pack at `scale 0.3` = the game's
48 px per tile, still sharp). Front view only (one row): the story shows these facing the camera.

- **Masked Shade**: a small hooded figure in a purple robe with lighter trim, a cracked white mask, dark eye holes with
  calm glowing lavender eyes (he blinks), sleeves folded like a monk, a floppy hood tip. He floats; the robe ends in five
  soft points that sway. No mouth, no teeth, no claws: mysterious, not scary. The faded white belt (the story hint) is
  its own optional layer.
- **Little shades a / b / c**: round wisp creatures (curl top, two ear tufts, flame tip), big glowing eyes with a
  shine, little cheeks and nub arms. They bob, wave and blink; "poof" squashes, stretches and bursts into cartoon smoke
  with sparkles.
- **Light shard**: a faceted gold crystal with a small chip, a bright streak, a soft halo and glints as it turns.
- **Tower light**: the light in its gold cage from `incoming-art/tools/tower_model.py` (same six ribs, cap and
  proportions, scaled to the intro's radius of 0.62 tiles). Lit, then the crack moment (flicker, crack lines spread,
  burst of sparks, it dims to grey glass), then cracked: the crack lines still glow faintly gold (the light is still
  inside: hopeful, not sad).

## Sprites (`sprites/<name>/`, one PNG per layer per animation, frames left to right, JSON next to them)

| Sprite | Animation | Frames | fps | Loop | Frame size | Anchor (px) | Layers (draw order) | Replaces | How the game would use it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| masked-shade | idle | 16 | 10 | yes | 320 x 320 | 160, 275.2 = ground under him | halo (soft), rim, body, belt (optional), glow | `ui/maskedShade.ts` `addMaskedShade` ("code stand-in until the Blender model"); used in `ui/chapterOneEnd.ts` | Put the anchor where the code puts his feet (0,0). Drop the code's bob tween (the loop floats). Belt layer only where the story hints at Eli. |
| masked-shade | vanish | 16 | 14 | no (removeAfter) | same | same | same | `smokePuff` in `ui/maskedShade.ts` | Dissolves upward into smoke puffs and sparkles; frame 12 on is only clearing smoke. |
| masked-shade | appear | 16 | 14 | no (holdLastFrame, then idle) | same | same | same | the drop-in tween in `chapterOneEnd.ts` | Vanish played backwards. |
| little-shade-a/b/c | idle | 12 | 10 | yes | 160 x 160 | 80, 134.4 = ground point | rim, body, glow | `ui/maskedShade.ts` `addLittleShade`, used by `scenes/DojoScene.ts:900-903` | One variant per shade; start each on a different frame. Keep the code's jumps and run to the door. |
| little-shade-a/b/c | poof | 11 | 16 | no (removeAfter) | same | same | same | (new) | When they slip out of the door instead of just fading; burst on frame 3. |
| light-shard | spin | 20 | 10 | yes | 128 x 128 | 64, 64 = centre | halo (soft), shard, glint | `ui/chapterOneEnd.ts:49` `lightShard` (also `ui/introCutscene.ts:329-337`) | Same container: keep the code's bob and halo pulse (on the halo layer). Shown at x1.4 in chapter 1's end. |
| tower-light | lit | 16 | 10 | yes | 384 x 416 | 192, 234.2 = centre of the light | halo (soft), orb, cage (optional), glow | `ui/introCutscene.ts:84-85` (glow circles while whole) | On LIGHT, until the light breaks. |
| tower-light | crack | 16 | 16 | no (holdLastFrame, then cracked) | same | same | same | `ui/introCutscene.ts:148-156` (cracked orb) and the spark burst at 160-165 | At the 7300 ms beat: flicker 0-3, cracks spread 4-8, burst 9, dims 10-15. |
| tower-light | cracked | 16 | 8 | yes | same | same | same | same | After the crack. Skip the cage layer if the town picture's own cage shows under it. |

Glows are separate layers so the code can pulse them: **halo** layers are soft (semi-transparent, bright centre;
draw first, ADD blend looks good), **glow** layers hold the eyes, crack light and sparkles, **rim** is the Shades'
purple glow rim. Stacking all layers in `order` with normal alpha rebuilds the picture. The JSONs have the
render_sprites.py shape with one direction (`"directions": ["S"]`), which `tools/art-import` already handles
(one-row animations). Suggested pack `scale`: **0.3**.

## Preview (`preview/`)

- `contact-sheet.png`: every frame of every animation (masked-shade also with the belt).
- `<sprite>_<anim>.gif`: each animation at its own fps (15 GIFs).
- `phone-size.png`: everything at the size the game draws it, on the Tier 1 floor and the intro's dusk.

## Files and rebuild

- `source/b7_kit.py`: materials with per-object fade / dissolve / lit, halo material, mesh helpers, the
  front-view renderer (house camera, render_sprites.py-style layers and JSON). Uses `incoming-art/tools/toon_kit.py`.
- `source/build_b7.py`: builds, saves the `.blend` files (`masked_shade`, `little_shade_a/b/c`, `light_shard`,
  `tower_light`) and renders. Animation is posed per frame by Python (so the .blend files hold the rest pose).
- `source/make_previews.py`: contact sheet, GIFs, phone-size sheet (Python 3, Pillow, numpy).

```bash
cd incoming-art/claude-story-b7
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P source/build_b7.py -- --root "$(pwd -W)" [--what shade,little,shard,orb] [--samples 24]
python source/make_previews.py
```

About 3 minutes for everything on the CPU.

## Notes

- Partly see-through smoke rendered grainy, so the smoke puffs pop and shrink instead of fading (a cartoon look that
  matches the outlines). Only the soft halos are partly see-through.
- The game code still needs a small change to use these (load the pack, swap the stand-ins). That's not done here.
