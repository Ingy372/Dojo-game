# Art audit: what looks flat or lifeless (Dec 3, 2026)

Jay, Dec 3: "the visual for the title screen and the image for the spire itself needs to be redone ... anything in
the game that is flat and lifeless to be redone. Our sakura trees at home are a good example." Checked in the
browser at phone landscape size (844 x 390).

## The bar: the town's sakura trees

The sakura trees are Blender models in the house look (soft pink puffs of blossom, cel shading, a dark outline;
`incoming-art/claude-town/source/build_town.py`, `sakura_geo`). In the game each tree leans gently one way and the
other on its own clock, and petals drift down from it (`apps/client/src/fx/townLife.ts`). So "alive" means:
**a real 3D-looking model, plus calm, natural motion that never stops, each thing on its own rhythm.**

## Why things look mismatched

The approved look (`docs/style-guide.md`) is *low-poly 3D models, flat cel shading, a soft dark outline, rendered in
Blender*. The hero, monsters, town buildings and trees follow it. Three other kinds of art sit beside it and break
the match:

1. **Drawn in code** (flat shapes with no outline or shading): the title screen, pedestals, birds, butterflies,
   petals, the pond rings, card backgrounds and every menu panel.
2. **Old bot art rendered at low detail** (80 px per tile, few shapes): the Home Dojo room, Street Smarts rooms,
   older decorations. It is the right look but thin, so next to the newer art it reads as "drawn".
3. **Flat floors and walls**: Tower rooms and the Street House are a flat colour with lines, with nothing standing
   in them, so the 3D characters look pasted on.

## The list, sorted by how much a new player sees it

| # | What | Picture | Where it comes from | What is wrong |
| --- | --- | --- | --- | --- |
| 1 | **Title screen** (every launch) | <img src="shots/01-title-today.jpg" width="260"> | `apps/client/src/fx/titleBackdrop.ts` (all code) | Flat shapes: the Tower is a stack of grey trapezoids that looks like a lighthouse, the hills are single-colour waves, no outline or shading, no depth. Nothing says "martial arts" or "adventure". The first thing anyone sees. |
| 2 | **The Tower (spire) in the town and intro** | <img src="shots/intro-tower.jpg" width="260"> | `build_town.py` (the `tw*` shapes), baked into the town ground picture | A plain lavender cone with gold rings, simpler than any house next to it. It is part of the flat ground picture, so it can never move: its light does not glow or pulse. The intro cutscene ends on it. |
| 3 | **Tower floors** (most play time) | <img src="shots/tower-floor-3.jpg" width="260"> <img src="../visual-polish/before/09-tower-room.jpg" width="260"> | `incoming-art/tower-rooms/` kit, `tower-t1..t3` packs, floors laid in `GameScene.ts` | A flat grey tile floor and a band of wall. No torches, pillars, banners, cracks or light. Every floor looks alike. Motion specks and light shafts help but the room itself is bare. |
| 4 | **Home Dojo room** | <img src="../visual-polish/after/05-home-dojo.jpg" width="260"> | `assets/art/dojo` (bot art from `home-dojo/`, 80 px per tile), `DojoScene.ts` | A plank floor and one blue window: no beams, no wall detail, no shrine. Sunbeams (Dec 3) help, but the room is thin next to the hero. |
| 5 | **Character creator** (first 2 minutes) | <img src="shots/create.jpg" width="260"> | `CreateScene.ts` (pedestal and panels drawn in code) | The hero is great; it stands on a flat gold ring over a plain purple panel. |
| 6 | **Town ground details** | <img src="shots/town-dojo-front.jpg" width="260"> | `build_town.py`, `townLife.ts` | Buildings and trees are good. Still: the pond water is flat blue with code rings, lanterns and flags are rendered but stand still, the paving has no wear or grass. Birds and butterflies are drawn in code (brown ovals) and do not match. |
| 7 | **Reward and story cards** | <img src="../visual-polish/before/07-class-chest-card.jpg" width="260"> <img src="../visual-polish/after/04-promotion-card.jpg" width="260"> | `ui/Celebrations.ts`, `fx/celebrate.ts` | A dark box with a thin gold line. The promotion has glow and sparkles now, but the chest is a tiny icon and there is no rendered scroll, chest or medal. |
| 8 | **Action Zone inside** | <img src="../visual-polish/before/05-action-zone-inside.jpg" width="260"> | `claude-az-inside`, `InsideScene.ts` | Clean but still: no light from the windows, banners stand still. *Another session is rebuilding this screen now.* |
| 9 | **Shop** | <img src="shots/shop.jpg" width="260"> | shop UI in code, outfit renders | Rendered outfits are good; the green pedestal and panels are code shapes. |
| 10 | **Street Smarts House** | <img src="shots/street-house.jpg" width="260"> | `claude-street-house` | Flat wood floor, a flat blue rug, two benches. Very empty. |
| 11 | **Street Smarts scenes** | <img src="shots/street-scene.jpg" width="260"> | `claude-street-places`, `StreetSmartsScene.ts` | The picture behind the question is darkened and blurred; the scene itself is low detail and still. Scripts need Jay's approval, so the art waits too. |
| 12 | **Menus and buttons** (everywhere) | see the top of every shot | `ui/` (drawn in code) | Glossy buttons and dark panels are clean and readable, but plain. Not "flat art" in the same way; lowest priority, and must stay readable. |
| 13 | **Intro cutscene town shots** | <img src="shots/intro-classmates.jpg" width="260"> | `TownScene.ts` intro | Same town art as #6; classmates stand still while the words play. |

Not on the list (already alive enough, keep as is): the hero and outfits, the White belt monsters, the town at
night, the fight effects added on Dec 3.

## What Jay asked about first

Items 1 and 2 are the same object seen twice: the Tower. The plan (`plan.md`) rebuilds it once as a proper model
and uses it on the title screen first, then in the town and the intro.
