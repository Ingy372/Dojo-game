# Art audit batches B4, B9, B11, B14 (Claude Code, Dec 12, 2026): waiting for Jay's OK

These are Blender versions of small pictures the game still draws in code or shows as emoji (the list is in `docs/art-audit-2026-12-12.md`).
They use the same toon look, light from the upper left and thick icon outline (0.024) as batch B1 (`incoming-art/claude-icons-b1/`).
Every sprite is 128 x 128 px (1.6 tiles at 80 px per tile), with the anchor in the centre.
Animated sprites are horizontal strips of 12 frames (12 fps, looping). Each one also has a still version, which uses the resting pose (frame 13 of the scene).

**Not in the game yet.** Jay approves them first. After that they go through `tools/art-import/` and the code drawings get swapped out.
Line numbers are for `apps/client/src/` on this branch.

## B4: Town place icons: `ui/townMap.ts:21-57` (`drawPlaceIcon`, used by the mini map, legend and door signs)

| Sprite | Replaces | Moves? |
|---|---|---|
| `place-home`, `place-home-anim` | home house, `townMap.ts:27-31` | smoke puffs drift up from the chimney |
| `place-dojo`, `place-dojo-anim` | Action Zone belt knot, `townMap.ts:32-37` (red belt with gold tips, the same idea as today) | the belt tails sway |
| `place-street`, `place-street-anim` | Street Smarts shield, `townMap.ts:38-47` (green shield, gold rim, cream star in place of the plus) | a sparkle glints on the corner |
| `place-tower`, `place-tower-anim` | Tower pagoda, `townMap.ts:48-56` (violet roofs, gold light on top) | the gold light pulses and turns |

The colours match `PLACE_COLOR` (gold home roof, red-orange belt, green shield, violet pagoda), so the coloured disc behind each icon can stay or go.

## B11: Home screens

| Sprite | Replaces | Moves? |
|---|---|---|
| `sundial`, `sundial-anim` | classes sundial pie, `scenes/HomeScene.ts:738-742` (the gold progress pie can stay as code on top) | the shadow goes round |
| `seal-lit`, `seal-dim` | Sensei's Seal, `HomeScene.ts:750-753`: a modelled stamp (wooden knob, red face, gold rim) with a raised 師 made from the Yu Gothic Bold font; the grey version is the not-yet-lit Seal | still (the pop and bell on first light stay as code) |
| `defense` | self-defense card with no picture, `HomeScene.ts:1599-1611` (open "stop" hand on a blue badge) | still |
| `defense-slip`, `defense-grip`, `defense-throw` | the same card, one per power in `content/abilities/self-defense-powers.json`: Lightning Slip (bolt), Iron Grip (steel fist), Thunder Throw (throw arrow and ground burst). The level pips stay as code | still |
| `kata-trophy`, `kata-trophy-grey` | kata trophy placeholder (gold disc with a star), `HomeScene.ts:2927-2933` | still |
| `slot-hands`, `slot-gi`, `slot-charm` | gear slot shapes, `HomeScene.ts:2903-2921` (`slotGlyph`): wrapped fist, gi collar, jade charm | still |

## B9: Creator tabs: `scenes/CreateScene.ts:44-51` (the `TABS` emoji)

| Sprite | Replaces |
|---|---|
| `tab-body` | 🧒 Body |
| `tab-eyes` | 👀 Eyes |
| `tab-hair` | 💇 Hairstyle |
| `tab-skin` | ✋ Skin |
| `tab-haircolor` | 🎨 Hair color |
| `tab-gi` | 🥋 Gi (a gi jacket on a hanger, so it doesn't look like the gear-slot collar) |

All are still.

## B14: Small extras

| Sprite | Replaces | Moves? |
|---|---|---|
| `book` | "📖" in `content/settings/book.json` (`button`) | still |
| `wish-star-empty`, `wish-star` | "☆ Wish" / "★ My Wish" in `content/shop/catalog.json:1517-1518` | still |
| `chapter-badge`, `chapter-badge-anim` | gold "!" circle on the chapter card, `ui/chapterCard.ts:31-32` | a small wiggle, then a rest |
| `cross` | the two small gold crosses beside the prayer-menu title, `ui/prayerMenu.ts:85-91` (simple gold cross with a lighter inlay) | still |

## Files

- `source/build_b4.py`: builds `source/b4.blend`. The B1 helpers are copied in; the toon kit comes from `incoming-art/tools/toon_kit.py`.
- `source/make_preview.py`: makes the preview sheets and the GIF.
- `sprites/`: 33 PNGs plus `static.json` (from `incoming-art/tools/render_static.py`).
- `preview/b4-icons-dark.png` and `preview/b4-icons-light.png`: every still at full size, 48 px and 32 px.
- `preview/b4-animations.gif` and `preview/b4-animation-frames.png`: the 6 animations.

## Rebuild

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; R=$(pwd -W)    # from the repo root
"$B" -b -P incoming-art/claude-icons-b4/source/build_b4.py -- --out "$R/incoming-art/claude-icons-b4/source/b4.blend"
"$B" -b "$R/incoming-art/claude-icons-b4/source/b4.blend" -P incoming-art/tools/render_static.py -- --out "$R/incoming-art/claude-icons-b4/sprites"
python incoming-art/claude-icons-b4/source/make_preview.py
```

Use absolute `--out` paths. Blender 5.3 on Windows saves a relative path under `C:\`.
The Seal's 師 needs `C:/Windows/Fonts/YuGothB.ttc`; if that font is missing, the script falls back to `msgothic.ttc`.

## Status

**Waiting for Jay's OK.** Nothing is wired into the game, `assets/` or `tools/art-import/approved.json`.
