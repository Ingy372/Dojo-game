# Visual polish notes (branch `claude/visual-polish-cbf969`)

Notes for the "make the game look alive" work (Jay, Dec 3, 2026). This session does not write
decisions.md, progress.md or work-board.md; everything goes here until the fight-powers session folds it in.

## Stage 1: what the game looks like today (Dec 3)

Walked through at phone landscape size (844 x 390). Before screenshots are in `docs/visual-polish/before/`.

| Screen | What a player sees today | Picture |
| --- | --- | --- |
| Title | Words on a plain dark screen. Nothing moves. | ![](visual-polish/before/01-title.jpg) |
| Town, day | Nice art, but almost still: a few petals drift, a sign bobs. Trees, pond, lanterns and bushes never move. | ![](visual-polish/before/02-town-day.jpg) ![](visual-polish/before/03-town-plaza.jpg) |
| Town, night | The best-looking screen: warm windows, glowing lanterns, fireflies, stars. | ![](visual-polish/before/04-town-night.jpg) |
| Action Zone inside | Clean but completely still. | ![](visual-polish/before/05-action-zone-inside.jpg) |
| Home Dojo | A flat wooden room. No light, no shadow, nothing moving. | ![](visual-polish/before/06-home-dojo.jpg) |
| Reward cards | Text in a dark box. The Class Chest (a real-life reward) looks the same as any pop-up. | ![](visual-polish/before/07-class-chest-card.jpg) ![](visual-polish/before/08-welcome-card.jpg) |
| Tower room | A bare grey floor. Hits give small round dots, a number and a short shake. | ![](visual-polish/before/09-tower-room.jpg) ![](visual-polish/before/10-tower-hit.jpg) |
| Tower with the hidden switch | The Nov 26-27 motion work (light shafts, drifting specks, mist, livelier enemies and hero) is built but still only shows with `?motion=new`. | ![](visual-polish/before/11-tower-with-hidden-motion-switch.jpg) |

What the code has today: hit-stop (a tiny freeze on impact), screen shake, round-dot sparks, rings, floating
numbers, dash after-images, fade-to-black between screens, glossy buttons, confetti made of small rectangles and
turning rays on a promotion. What it does not have: any particle system, glow, soft shadows from light, screen
flashes with colour, or anything that reacts to the hero in the town or dojo. Reduced motion is respected everywhere.

## Ranked plan (waiting on Jay)

Group A costs no download size (all drawn in code). Ranked by how much it changes the feel for the work.

1. **Switch on the motion work for everyone.** Already built and Jay-tested; needs his OK and a tune.
2. **Fight impact.** Star sparks with glow, a white flash on the enemy that is hit, a slash arc on the hero's
   hits, a bigger Perfect Counter burst, and defeated Shades breaking into light that flies to the hero.
   Warning circles always stay on top.
3. **A living town by day.** Trees and bushes sway (bushes rustle as the hero passes), pond ripples and koi
   shadows, lanterns swing, cloud shadows drift, birds hop and fly off when the hero comes close, butterflies,
   chimney smoke, footstep dust.
4. **A real title screen.** The Tower glowing over the town, petals, the player's own hero standing idle.
5. **Celebration ladder.** Cards pop in, coins count up and fly, a chest that opens, sparkle rain and light rays.
   Real-life rewards (promotion, stripe, sign-off, Class Chest) always get the biggest version.
6. **Home Dojo warmth.** Sunbeam with dust motes, lantern glow, soft shadows, a sparkle when spotless,
   decorations that wobble when placed.
7. **Screen changes and menus.** A themed wipe instead of fade-to-black; menus slide or pop in.
8. **Light and time of day.** Morning gold and sunset orange tints (night exists), soft glow on lit things,
   a gentle dark edge in the Tower.
9. **Action Zone inside.** Banners sway, classmates idle, light from the windows.

Group B needs new art (Blender, same models and scripts), so it costs download size and Jay's art approval.

10. **Tower room dressing** (wall torches, banners, pillars, cracks, per floor theme): about 1-2 MB per belt tier.
11. **Animated town props** (waving banners, real water frames, birds, koi): about 0.2-0.5 MB each, 2-3 MB in all.
12. **Home Dojo room detail** (windows, beams, wall trim): about 0.5 MB.

For scale: all art today is about 382 MB in the project; one player's own hero is about 10 MB.

## Rules this work keeps

- Effects never hide a warning circle or a wind-up. Warnings draw on top of every new effect.
- 60 frames a second on a mid-range phone: effects are pooled and capped, with a low-detail mode that switches
  on by itself if the phone slows down. Reduced motion turns the moving parts off.
- No new libraries. No changes to fight rules, powers, ability buttons or `packages/sim`.
- In `GameScene.ts` only small drawing hooks; the effects themselves live in `apps/client/src/fx/`.
- The look of the three new power buttons belongs to the fight-powers session, not this one.

## How to look at the game locally

`.claude/launch.json` in this worktree starts the game on port 5183 (`client-polish`). Test links:
`?room=town`, `?room=town&night=1`, `?room=dojo`, `?motion=new`.

## Sharpness (Jay, Dec 3: "things look pixelated even on the phone")

Checked in code, not yet proven with a re-render:

- The screen itself is drawn at the phone's full sharpness (text and buttons are crisp).
- The art is not. A floor tile covers about 173 real pixels on a modern phone (390 points tall, 6.75 rows, 3 pixels
  per point). The art import shrinks scenery to 48 pixels per tile (`tools/art-import/approved.json`, `scale: 0.6`),
  so the phone stretches it about 3.6x. The hero (1.5x pack) is stretched about 2.4x.
- Blender renders scenery at 80 pixels per tile, so skipping the shrink is not enough; full sharpness needs
  about 160 pixels per tile, which means re-rendering.
- Proposed first step before any effects: a small sharpness sample (hero, one monster, one piece of town, one
  Tower floor) at full sharpness, shown side by side on Jay's phone, with the real file sizes measured.

### Sharpness sample (Dec 3, Jay: "Yes, sample first")

Pictures in `docs/visual-polish/sharpness/` (built by `compose.py` there; the renders themselves are not in the
repo). Each scene is drawn twice at a real phone's pixels (2532 x 1170): `-today` shrinks every piece to the size
the game stores now and stretches it like the phone does; `-sharp` stores every piece at 160 pixels per tile.
`-split` is left half today, right half sharp; `-closeup` is today above, sharp below. These are stills, not
the running game.

What was rendered: the whole town (ground and 80 pieces) and the Tower kit at 160 px per tile (twice the old
renders), and a hero idle. Rendering is quick: the whole town took under 3 minutes on this PC. The hero and the
White belt monsters were already rendered at 160; only the import shrinks them.

Measured file sizes, same pieces, WebP:

| Art | Today | Sharp, exact pixels | Sharp, near-exact (quality 90) |
| --- | --- | --- | --- |
| Tower kit | 207 KB | 546 KB (2.6x) | 373 KB (1.8x) |
| Hero idle, 2 directions | 131 KB | 190 KB (1.4x) | 157 KB (1.2x) |
| Brute, all animations | 5.2 MB | 5.0 MB (1.0x) | 4.0 MB (0.8x) |
| Town, all pieces | 1.4 MB | 14.9 MB (10.5x) | 1.7 MB (1.2x) |

So sharp art costs little download if big scenery uses the near-exact format. Not yet tested: phone memory. Sharp
pictures use about 11x the memory of today's scenery once loaded (the town ground alone would be about 180 MB if
loaded whole), so big grounds must be cut into pieces loaded near the hero, or stored a step below full sharpness.
The older bot-made art (other belts' monsters, Home Dojo, decorations) was only ever rendered at 80; it needs a
re-render from its Blender files.
