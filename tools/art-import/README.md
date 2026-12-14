# Art import step

Turns approved renders from the Art Director bot (`incoming-art/`) into packed art the game loads (`assets/art/`).

## Run it

From the repository root (needs Python 3 and Pillow: `pip install pillow`):

```bash
python3 tools/art-import/import_art.py            # every pack
python3 tools/art-import/import_art.py dojo       # just one pack
```

## Add newly approved art

1. Jay approves the art (never before).
2. Add it to `approved.json`, in an existing pack or a new one. A **character** source points at the bot's character JSON (`<name>.json`, 8 directions, layers, animations). A **static** source points at a `static.json` (rooms, props, doors).
   - Extra animations for a rig that's already imported (e.g. the A2 Form stances) go in the character source's `mergeAnimations` list: JSONs with the same frame size and anchor whose animations are added to the main JSON's. A clash stops the import.
     - An overlay (e.g. the Hearth Cook's `lid/p2` sheets) may reuse an animation name the rig already has: it then only adds new layers to that animation, with the same frame count. New layers are added to the rig's layer list. Anything else that clashes still stops the import.
   - A static source with no `static.json` can list its sprites inline (`"sprites": {...}`, the same shape as in a static.json); its `json` is then the folder holding the PNGs.
   - A pack may set `"extrude": true` (the Tower floors v2): each frame's edge pixels are copied one pixel into the gap around it, so seamless ground tiles show no thin line between them on a phone.
   - A static source may list `onlyLayers` to keep just some layers of each sprite (A4-DOJO-ii: the Action Zone outside keeps its day layers and leaves the dusk ones out).
3. Run the script and commit `assets/art/`.

## What it does

- Cuts each sheet into frames and shrinks them by `scale` (0.6: the renders are 80 px per tile and the game draws 48 px per tile, so sprites are drawn at scale 1).
- Trims empty borders and drops empty and repeated frames. The red warning glow (`telegraph` layer) is kept only in wind-ups and attacks, the only times it's shown.
- Packs the frames into 2048 × 2048 lossless WebP pages (exact pixels, every current phone supports them).
- Writes `assets/art/<pack>.json`: where each frame is (`[page, x, y, w, h, trimX, trimY, fullW, fullH]`) and, for each character or sprite, its frame size, feet point (`anchor`), frame rates, loops, key frames and layer tints, copied from the bot's JSON. Frame ids of `-1` mean "nothing to draw in this frame".

The game reads these files in `apps/client/src/art/`. It never changes `incoming-art/`.
