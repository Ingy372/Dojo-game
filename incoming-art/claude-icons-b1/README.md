# Art audit batches B1 + B2 (Claude Code, Dec 12, 2026) — waiting for Jay

Blender versions of pictures the game used to draw in code (list: `docs/art-audit-2026-12-12.md`).
Same toon look, light and thick icon outline as the existing menu icons (`incoming-art/icons/`).

**Not in the game yet.** Jay approves first; then they go through `tools/art-import/` and the code drawings are swapped out.

## B1: shared icons (128 x 128, anchor = centre) — `sprites/`

| Sprite | Replaces | Moves? |
|---|---|---|
| `padlock-locked`, `padlock-open`, `padlock-unlock` (12 frames, once) | 🔒/✓ on the Path Gate, shop padlock, practice "Make it real" lock | shakes twice, shackle pops up and swings open |
| `coin`, `coin-spin` (8 frames, loop) | Shop coin | spins |
| `star`, `star-grey` | best-time star, Mastered star, trophies with no icon | still |
| `stopwatch`, `stopwatch-tick` (12 frames, loop) | Time Trial stopwatch | hand sweeps round |
| `door`, `door-open` (10 frames, once) | "Head home" door on the knock-out card | swings open onto warm light |
| `bag` | empty Gear/Bag panel | still |
| `house` | dojo-piece icon (and Town "home") | still |
| `dice` | 🎲 in "Surprise me" | still |

The small Class Chest picture needs no new art: the Blender chest (`incoming-art/claude-chest/`) can be shown instead.

## B2: shared stage pedestal — `sprites-stage/`

`stage-pedestal`: one round stage for the hero on Create, Shop, Board and Equipment (dark wood, gold band, cream top).
Rendered at 120 px per tile, the same sharpness as the hero (hero packs are `res 1.5`). The spotlight stays code.

## Rebuild

```bash
blender -b -P incoming-art/claude-icons-b1/source/build_b1.py -- --out <abs>/incoming-art/claude-icons-b1/source/b1.blend
blender -b <abs>/.../b1.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-icons-b1/sprites --only icons
blender -b <abs>/.../b1.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-icons-b1/sprites-stage --only stage --ppt 120
python incoming-art/claude-icons-b1/source/make_preview.py
```

Use absolute `--out` paths: Blender 5.3 on Windows saves a relative path under `C:\`.
