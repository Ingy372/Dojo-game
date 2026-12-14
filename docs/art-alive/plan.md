# Plan: bring the flat art to life (Dec 3, 2026)

Goal (Jay, Dec 3): one detailed, consistent, moving look everywhere, good enough to market against premium apps.
The list of what is flat is in `audit.md`.

## One look for everything

**Everything is a Blender model in the house look**: friendly low-poly 3D shapes, flat cel shading with the light
from the upper left, and the soft dark outline (`docs/style-guide.md`, made with `incoming-art/tools/toon_kit.py`).
That is how the hero, monsters, town and sakura trees are already made, so new pieces match them by construction.
Nothing new is drawn as flat shapes in code any more. Code is only used for *light and motion on top of rendered
art*: glow, sparkle, sway, drift, the same way the sakura trees sway today.

Two rules make it feel alive, taken from the sakura trees:

1. **Depth.** Every scene is built in layers (far, middle, near, foreground) that move at different speeds, with
   soft light and shadow between them.
2. **Nothing is ever fully still**, and each moving thing keeps its own slow rhythm: things sway, flicker, drift or
   breathe. With "reduce motion" switched on, everything stands still and looks just as good as a picture.

## How each kind of thing is redone

| Kind of thing | How |
| --- | --- |
| Big scenes (title, card backgrounds) | Rendered in Blender as 4-6 layers, moved apart in the game for depth (parallax), with code light on top. |
| Things that move by themselves (flags, flames, water, birds, chests opening) | A short loop of rendered frames (8-16 pictures), like the hero's animations. |
| Things that sway or breathe (trees, lanterns, plants, banners on poles) | One rendered picture, moved gently in code (as the sakura trees are now). |
| Rooms (Tower floors, Home Dojo, Street House) | Re-rendered at full detail with things standing in them (pillars, torches, beams, shelves), plus a few looping pieces. |
| Menus and buttons | Stay drawn in code so they stay sharp and readable; only frames and pedestals get rendered pieces. |

## Order

| Step | Piece | Download | Phone memory while shown | Touches another session's files? |
| --- | --- | --- | --- | --- |
| 1 | **Title screen and the Tower** (built now, test link `?art=alive`) | about 0.9 MB | about 30 MB, freed when the title closes | No (`TitleScene.ts`, new `fx/titleAlive.ts`) |
| 2 | The same Tower in the town and the intro, with its light glowing | about 0.3 MB | about 6 MB | No (`build_town.py`, town pack, small hook in `TownScene.ts`) |
| 3 | Town details: real water loop, rendered birds and butterflies, flags that wave, lanterns that flicker | about 0.6 MB | about 10 MB | No (`townLife.ts`) |
| 4 | Pedestals for the character maker and shop | about 0.1 MB | about 2 MB | No |
| 5 | Home Dojo room at full detail (beams, paper windows, a small shrine, plants) | about 0.6 MB | about 12 MB | No (`DojoScene.ts`, dojo pack) |
| 6 | Reward card pieces: a chest that opens, a scroll that unrolls, a medal | about 0.4 MB | about 8 MB | `ui/Celebrations.ts` only |
| 7 | Tower floors dressed per belt (torches, pillars, banners, cracks, lit doorways) | about 1 MB per belt | about 15 MB | **Yes: `GameScene.ts` (Three Powers session).** Wait until it lands. |
| 8 | Action Zone inside: window light, swaying banners | about 0.3 MB | about 6 MB | **Yes: `InsideScene.ts` (Action Zone sessions).** Wait. |
| 9 | Street Smarts House and scenes | about 1 MB | about 10 MB | No, but scenes need Jay's script approval first. |

**Budget:** about 6 MB more download in all (the whole game's art is about 400 MB in the project today; one
player downloads far less, because art loads per belt). Memory: only one screen's new art is loaded at a time, and
no screen adds more than about 30 MB.

## Rules kept

- Everything new stays behind the test link `?art=alive` until Jay approves it on his phone.
- Warning circles and enemy wind-ups stay easy to see; nothing new covers them.
- No new libraries. Blender is already installed; renders use the existing scripts and toon kit.
- Reduce motion: every moving part stops, the picture stays.
- New art is shown to Jay before it goes into the game for real.

## Piece 1 result (Dec 3): title screen and Tower, test link `?art=alive`

| Before | After |
| --- | --- |
| <img src="title-before.jpg" width="360"> | <img src="title-after.jpg" width="360"> |
| <img src="tower-old-in-town.jpg" width="360"> | <img src="tower-new.jpg" width="180"> |

- **The Tower** is now one shared Blender model (`incoming-art/tools/tower_model.py`), so the town and intro can
  use the same one next (step 2).
- **What moves:** the layers drift apart slowly (real depth), and settle in when the title opens; the Tower's light
  breathes with slow rays and a beam into the sky; windows, lanterns and village windows glow on their own clocks;
  the two sakura trees sway; petals blow past, near and far; specks of light rise; birds cross now and then.
- **Cost:** 0.2 MB download, about 23 MB phone memory while the title shows, freed when it closes.
- Reduce motion: the same picture, standing still. Without the test link the old title shows, unchanged.
- Checked in the browser at 844 x 390. Not yet checked on a real phone (frame rate, how it feels in the hand).
