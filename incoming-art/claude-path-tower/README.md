# Art audit batch B3: the Path Tower (Claude Code, Dec 12, 2026) — waiting for Jay

Blender version of the Tower the Path screen draws in code (`HomeScene.renderTower`) and the small Tower picture on
the "Next in the game" card. Same look as the shared Tower model (`incoming-art/tools/tower_model.py`, the title's
Tower): lavender stone, corner pillars, gold eaves with upturned tips and bells, arched warm windows.

Rendered at 120 px per tile (`sprites/`). Previews: `preview/b3-path-tower.png` (tiers stacked as the Path shows
them), `preview/b3-pieces.png` (each piece).

| Sprite | Layers | Use |
|---|---|---|
| `path-tier` | `stone`, `tint`, `glow` | One belt's tier. `tint` (roof + sash round the foot) is multiplied by the belt colour; `glow` (windows) is lit for cleared and current tiers and tinted dark otherwise. Draw higher tiers first: each roof overhangs the tier above. |
| `path-tier-first` | same | The bottom (White Belt) tier, with the big door, banners and stone lanterns. |
| `path-spire` | `stone`, `glow` | The top: the light in its gold cage (the game pulses `glow`). |
| `path-mist` | `cloud` | Mist the game drifts slowly across the next tier. |
| `path-tower-icon` | `icon` | The whole Tower, small (Next in the game card). |

Moves (in code, on the rendered pieces): window and spire light breathe, mist drifts, the current tier glows.

## Rebuild

```bash
blender -b -P incoming-art/claude-path-tower/source/build_path_tower.py -- --out <abs>/incoming-art/claude-path-tower/source/path_tower.blend
blender -b <abs>/.../path_tower.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-path-tower/sprites --ppt 120
python incoming-art/claude-path-tower/source/make_preview.py
```
