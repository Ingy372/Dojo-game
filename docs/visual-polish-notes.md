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

### Sharp art in the real game, test link `?sharp=1` (Dec 3, Jay: "Yes, build it")

- **How it works:** `python tools/art-import/import_art.py --sharp [packs]` builds a sharp copy of every pack that
  has a `"sharp"` block in `approved.json`, into `assets/art/sharp/`. Ids, sizes and anchors are the same as the
  normal pack; only the pictures are larger, and each frame carries its own "res" (picture pixels per pack pixel).
  The game (`apps/client/src/art/art.ts`, `register`) draws a sharp frame at 1/res, so no screen needed changes.
  `?sharp=1` picks the sharp copies (off in beta builds, like every test link).
- **Sharp renders kept in the repo:** `incoming-art/claude-town/sprites-2x/` (whole town, day and night, 160 px per
  tile) and `incoming-art/tower-rooms/sprites-2x/` (the stone kit). Made with the normal scripts plus `--ppt 160`.
- **Packs with a sharp copy:** `town`, `tower-t1`, `player-a`, `player-a-faces`, `player-a-hair-02` (the default
  hair only). Other hairs, outfits, monsters, Home Dojo, Action Zone and other belts' Towers are unchanged.

| Pack | Phone memory, today to sharp | Download, today to sharp |
| --- | --- | --- |
| town | 39 to 169 MB | 2.7 to 1.5 MB (near-exact WebP, quality 92) |
| tower-t1 | 2 to 7 MB | 0.3 to 0.6 MB |
| player-a | 57 to 93 MB | 6.2 to 9.7 MB |
| player-a-faces | 11 to 17 MB | 2.5 to 3.9 MB |
| player-a-hair-02 | 7 to 12 MB | 1.3 to 2.1 MB |

- **Choices made for memory:** town ground at about 89 px per tile (each quarter must fit a 2048 page), standing
  pieces at 160; hero at 96 (its renders are 120). White belt monsters are untouched: their pack already takes
  145 MB of phone memory at 96 px per tile, so full sharpness for them needs fewer frames or directions, or a
  compressed texture format, before it is safe.
- **Open before this could go live:** test on real phones (memory, load time); the town pack loads every belt
  stage's pieces at once, which could be trimmed to the student's stage; the frame trick relies on Phaser's WebGL
  drawing (`frame.cutWidth` set after the page position is worked out), so the rare canvas fallback would draw
  sharp frames wrong; pick one set of art for `main` rather than shipping both.
- Checked: 1,825 tests and type checks pass; town and Tower floor compared at 2532 x 1170 in the browser
  (`docs/visual-polish/sharpness/in-game-*.jpg`, today above, sharp below). Not checked on a phone.

## Stage 2: effects built (Dec 3, Jay: "all these fixes are fine"; relayed "keep going" while he was away)

After pictures are in `docs/visual-polish/after/`. Everything is code only (no new art, no download size), and
reduced motion switches the moving parts off. Local commits only: the pushed branch still ends at the sharp test.

| Plan item | What was built | Where |
| --- | --- | --- |
| 1 Motion on for everyone | The Nov 26-27 motion work is now the default. `?motion=old` shows the old movement. | `fx/motionTest.ts` |
| 2 Fight impact | Glowing star sparks and a flash where a hit lands, a slash of light across the enemy, a burst of light streaks on a Perfect Counter, a beaten Shade's light flying to the hero. At most 90 pieces alive, reused. | `fx/impact.ts`, four small hooks in `GameScene.ts` |
| 3 Living town | Trees, bamboo and banners sway; bushes and flowers rustle and drop a leaf as the hero passes; pond rings and glints; cloud shadows; sakura petals; birds that hop and fly off when the hero comes close; butterflies; footstep dust. | `fx/townLife.ts`, `TownScene.ts` |
| 4 Title screen | Dawn sky, hills, the Tower with its light, petals, rising specks, the player's own hero. | `fx/titleBackdrop.ts`, `TitleScene.ts` |
| 5 Celebration ladder | Every reward card pops in with light behind it. Promotion: most glow, most sparkles, edge twinkles. Other real achievements and the Class Chest: warm glow and sparkles. Game-only cards: a soft glow. Faith scrolls unchanged. | `fx/celebrate.ts`, `ui/Celebrations.ts`, `DojoScene.ts` (card) |
| 6 Home Dojo warmth | Sunbeams (cool moonlight from 7 pm), pools of light, dust motes, soft shade in corners, a floor twinkle while spotless. | `fx/dojoWarmth.ts`, `DojoScene.ts` |
| 7 Screen changes | An iris that closes and opens with the fades every screen already does. Opens by itself if nothing follows a fade. | `fx/wipe.ts`, `main.ts` |
| 8 Light and time of day | Town: soft gold 6-9 am, sunset orange 5-7 pm. Test link `?light=morning`, `sunset` or `day`. | `TownScene.ts` |

Small choices made without Jay (easy to change):

- The title screen is a dawn scene with the Tower on the right and the words on the left; the white belt bar under
  the title is kept.
- Birds are small brown sparrows drawn from simple shapes. Four by day, none at night.
- Sunset and morning strengths were softened after the first try looked too heavy; the softer numbers were not
  re-checked on screen (the preview pane was hidden).
- The Class Chest card counts as a real achievement (coming to class), so it gets the warm version.

Not built, and why:

- **Menus sliding or popping in** (second half of item 7): there are many separate menus; only the reward cards pop.
- **A gentle dark edge in the Tower** (part of item 8): it needs a screen layer under the fight buttons in
  `GameScene.ts`, which the fight-powers session is editing.
- **9 Action Zone inside**: the Action Zone practice sessions are rebuilding that screen now; adding effects there
  would collide with their work.
- **Group B (10-12, new art)**: needs Jay's art approval.

Corrections to what the stage 1 plan promised:

- "Warning circles always draw on top of every new effect" is not literally true: the warning circles are painted
  on the floor, under the characters, as they always were. The new hit effects are small, see-through and gone in
  under half a second, and none of them is drawn at a warning's place for longer than that.
- "A low-detail mode that switches on by itself" exists only in the town (it sheds clouds, butterflies and half
  the ripples and petals after about 3 slow seconds). The fight effects are capped instead (90 pieces).

Not checked: frame rate on a real phone (the preview pane runs at about 15 frames a second whatever is drawn, so
it cannot measure this), and how the effects look at phone size in the hand.

Checks: type checks and the web build pass; 1,825 tests pass (one long balance test timed out once while
other sessions were running, and passes on its own).
