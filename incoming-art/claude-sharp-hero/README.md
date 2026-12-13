# Sharp hero for the big screens + Sensei portrait (Claude, Dec 12)

**Waiting for Jay's OK. Nothing here is in the game yet.**

These renders fix the Dec 12 audit finding: the hero looks soft on phones when it's drawn large. That happens in the character creator, the promotion ceremony and Equipment. Street Smarts has a similar problem with Sensei's portrait, which is the small game sprite blown up 1.45x.

## 1. The hero at twice the resolution

These come from the same Blender models (`claude-hero-v2/source/player_hero2_{a,b}.blend` and `player_hero2_skins_{a,b}.blend`, hero v3, unchanged) and the same renderer (`incoming-art/tools/render_sprites.py`). Camera, poses, layers, directions, faces, hairs, skins and samples are all unchanged. Only the frame size doubled.

| Folder | What | Frame | Anchor (feet) |
| --- | --- | --- | --- |
| `sprites-big-2x/body-{a,b}` | idle, bow, celebrate, facing the camera (S); every layer, face and hair | 384 x 480 (was 192 x 240) | 192, 410.88 (was 96, 205.44) |
| `sprites-big-skins-2x/body-{a,b}` | the same, skin layers only (10 outfits, 9 hats, 5 backs) | 384 x 480 | same |
| `sprites-turn-2x/body-{a,b}` | idle in all 8 directions; every layer, face and hair | 384 x 480 | same |
| `sprites-turn-skins-2x/body-{a,b}` | the same, skin layers only | 384 x 480 | same |

The JSON files are the renderer's usual format. Apart from the sizes they match the current ones: same layers, animations, frame counts, directions and tints.

**Checked** (`source/make_hero_preview.py`): for every set, both bodies, all directions, and the first, middle and last frame of each animation, the outline of the opaque pixels is the old outline x2. Body, face and hair are within 1-3 px at the new size. A few skin frames are off by up to 12 px, but only because the finer render picks up hairline cape and collar edges that were under half a pixel before (looked at: the pictures are the same). The feet line sits exactly on the old one in `preview/hero-*-old-vs-new.png`.

### Download and memory cost (measured with a scratch copy of the import step, packed lossless WebP)

| Pack | Today (1x, no skins) | 2x, everything incl. all skins | 2x, no skins | 2x core (body, gi, belt, 6 faces, no hair) | +1 hair | +1 outfit |
| --- | --- | --- | --- | --- | --- | --- |
| big (per body) | 1.4 MB, 2 pages | 13.2 MB, 8 pages | 5.1 MB, 4 pages | 1.4 MB, 2 pages | 0.1 MB | 0.6 MB |
| turn (per body) | 3.2 MB, 3 pages | 27.0 MB, 16 pages | 11.7 MB, 9 pages | 1.9 MB, 3 pages | 0.3 MB | 0.9 MB |

A page is 2048 x 2048, which is about 16 MB of phone memory once loaded. The raw PNGs in this folder add up to 192 MB (big 38, big skins 39, turn 61, turn skins 54). They are only the source and are never downloaded.

**Advice:** don't load the full 2x sets as one pack each. With all skins that's 8 to 16 pages (130 to 260 MB of memory), too much for a mid-range phone. The import step already handles one-hair-per-pack (see `player-a-hair-13`). Split the same way:
- a 2x **core** pack: base layers plus faces.
- one small pack per **hair** and per **skin**, loaded when chosen.
- Then the ceremony and Equipment cost about 1.5-3 MB, and the creator loads core plus each hair as it's tapped.
- If that code change isn't wanted, the next best option is to keep everything in one pack but render at 1.5x instead of 2x (about 56% of the 2x cost). Rerun with `--size 288 --height 360`.

### How to switch the import (after Jay's OK)

In `tools/art-import/approved.json`, for `player-{a,b}-big` and `player-{a,b}-turn`:

1. Point `json` at `incoming-art/claude-sharp-hero/sprites-{big|turn}-2x/body-{a|b}/player-{a|b}.json`.
2. To carry the skins in the same pack, add `"mergeAnimations": ["incoming-art/claude-sharp-hero/sprites-{big|turn}-skins-2x/body-{a|b}/player-{a|b}.json"]`. The import adds overlay layers to animations that already exist.
3. Add `"res": 2` to the pack. The game then draws it at half size (`LayeredSprite` scales by `1/res`), so sizes and anchors stay what the code expects.
4. Run `python3 tools/art-import/import_art.py player-a-big player-b-big player-a-turn player-b-turn`.

Once the big and turn packs carry skins, the fallback to the room pack when an outfit is worn (`art/player.ts`, around line 167) can go. That is a game-code change and not part of this folder.

## 2. Sensei portrait (`portrait-jay/`)

Jay's staff model (`claude-staff/source/staff_jay.blend`, unchanged) is rendered as a head-and-shoulders bust facing the camera. Camera angle (35 degrees), outlines and shading are the same as the game. The frame is 384 x 384 (about 404 px per tile; the game sprite is 80).

- `sensei-jay_staff_npc_idle.png`: 12 frames at 6 fps, the same breathing loop as the game sprite.
- `sensei-jay_staff_portrait_talk.png`: 24 frames at 12 fps. The same breathing at half speed, with the mouth opening and closing like speech. It ends closed so it loops.
- `sensei-jay.json`: layer `staff` (the same id as the staff packs). The anchor is the feet point, far below the frame (y 642), because that's how this camera framing works. The packed pack is 0.9 MB on one page.

**How the talking works** (`source/build_portrait.py`): Jay's open grin gets a "talk" shape key that moves the lower lip down and up. A rig property drives it, so no Python drivers are needed. The upper teeth stay. The result is saved as a new file, `source/staff_jay_portrait.blend`.

**To use it:** add a pack (`"sensei-portrait": {"scale": 1, "sources": [{"id": "staff", "type": "character", "json": "incoming-art/claude-sharp-hero/portrait-jay/sensei-jay.json"}]}`). Then point `StreetSmartsScene.ts` `SENSEI_PACK` at it, play `portrait_talk` while Sensei speaks and `npc_idle` otherwise. Retune the 1.45 scale: the same on-screen size is about 1.45 x 80 / 404 = 0.29. Adding `"res": 4` to the pack would do the same.

**Known look issue:** Jay's goatee and moustache are painted on the head mesh in blocks, so they look a little stepped this big. It's the same model as the game; smoothing it would be a model change.

## Previews (`preview/`)

- `hero-{a,b}-old-vs-new.png`: idle and the celebrate's proud last frame. The old frame is blown up 2x with nearest neighbour next to the new one; the red line is the feet point.
- `hero-{a,b}-closeup.png`: head, hands and belt at phone size (old x4, new x2).
- `hero-{a,b}-turn.png`: the 8 directions, old (top) and new (bottom, shown at half size).
- `hero-{a,b}-skins.png`: four skins, old (top) and new (bottom).
- `portrait-old-vs-new.png`: today's blown-up game sprite next to the new portrait.
- `portrait-sheet.png`, `portrait-idle.gif`, `portrait-talk.gif`.

## Rebuild (from the repository root)

```bash
bash incoming-art/claude-sharp-hero/source/render_sharp_hero.sh        # both bodies in parallel, ~45 min
bash incoming-art/claude-sharp-hero/source/render_portrait.sh          # ~1 min
python incoming-art/claude-sharp-hero/source/make_hero_preview.py      # previews + alignment check
python incoming-art/claude-sharp-hero/source/make_portrait_preview.py
```
