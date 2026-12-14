# Overnight visual polish (Dec 12–13, 2026): review for Jay

Jay, Dec 12: "do a full search for anything low quality or low res and please give the game a full visual polish ... anything that is drawn needs to be modeled and animated ... be careful not to interfere with [the other branch] ... I will review everything in the morning."

**Where it is:** branch `claude/art-polish`, in its own folder (`Desktop/Dojo-game-artpolish`). Nothing here touches game code, the live link or `main`: every piece is new art in its own `incoming-art/claude-*` folder, with before/after pictures, waiting for Jay's OK. Approved pieces get imported and wired in the morning, as with the icons and the Action Zone front.

## What the review found

Two kinds of problem:

1. **Pictures that are drawn, not modelled** (flat shapes, emoji, flat ground). Listed in `docs/art-audit-2026-12-12.md`, plus what the screen-by-screen sweep added tonight: the town square, the Home Dojo room and the Tower floors all still look flat.
2. **Art that is blown up on a phone** (soft or pixelated). Most world art is packed at 48 px per tile and drawn about 3.6 device pixels per picture pixel on a phone; the hero is sharper (2.4x), so people, pets and staff look softer next to him. Worst cases:

| Where | How blown up | Fix |
|---|---|---|
| Character creator hero (and with a skin worn) | 3.5x (5.3x) | Hero re-rendered at 2x with skins (tonight) |
| Promotion ceremony hero | 2.6x (4x with a skin) | same |
| Stand under the hero on the creator | 3x | Re-rendered at 720 px (done: `incoming-art/claude-sharp/stage-3x/`) |
| Guardians in boss rooms (Hearth Cook, Loom Keeper, Floor Keeper) | 4–4.9x | Re-pack at 96 px per tile (renders exist) — morning |
| Street Smarts places and people | ~4x | Re-render at 2x, or zoom less — morning decision |
| Sensei's portrait in Street Smarts | 4.35x | Real Sensei portrait (tonight) |
| Shop decoration preview, Trophy Case | 3.9–6x, 4.2x | Sharp decoration pack and 128 px trophy icons — morning |
| New-gear card (96 pt gear icon) | 2.25x | Gear icons at 256 px — later |
| Path Tower | 2.1x | Import at full size (one setting) — morning |

**Your decision needed — the "sharp test" (Dec 3).** You asked for sharper art ("things look pixelated even on the phone") and a test was built (`?sharp=1`: town, Tower floor 1, hero). It never went live: it needs a check on your phone for memory and load time (the town goes from 39 MB to 169 MB of phone memory). If it runs smoothly on your phone, the same treatment can go to everything else.

Also found (smaller): the hero's shop auras and the 16 shop effect shapes are still drawn in code; the Seal medallion uses placeholder rings; Fighting Style cards use 👣 and ✦; three Seal slots (Escape, Throw, Advancing) have no picture; elite rank "stars" are dots; drill practice still uses kata moves as stand-ins (the drill art exists, waiting to be imported); practice-partner reactions are code wobbles.

## Made tonight (each waiting for your OK)

_Filled in as each batch finishes._

### 1. Icons: town map, home screens, character creator, extras — `incoming-art/claude-icons-b4/`
27 icons + 6 small animations, same look as the approved B1 icons. Preview: `preview/b4-icons-dark.png`, `preview/b4-animations.gif`.
- **Town map:** home cottage (chimney smoke), dojo belt knot (tails sway), Street Smarts shield (glint), Tower (light pulses). *Note: the little Tower reads as stacked trays; the small Tower already made for the Path screen could be used instead.*
- **Home screens:** sundial (shadow turns), Sensei's seal stamp with a real 師 (lit / not yet), self-defense power icons (Lightning Slip, Iron Grip, Thunder Throw), kata trophy (gold / grey), gear slots (wrapped fist, gi collar, jade charm).
- **Character creator tabs** (replace the emoji): body, eyes, hairstyle, skin, hair colour, gi.
- **Extras:** book, wish star (filled / empty), chapter "!" badge (wiggles), a simple gold cross for the prayer menu.

### 2. Tower pieces and the promotion Gate — `incoming-art/claude-tower-b10/`
- **Promotion Gate** (the biggest real-achievement moment): a red-and-gold gate with a curved blue roof and lanterns; the doors rumble, light breaks through the seam, and they swing open onto belt-coloured light (1.25 s). Preview: `preview/b10-gate-open.gif`, `b10-gate-belts.png`.
- **Loot drop:** a cloth pouch with a gold cord that pops, spins, lands and bounces, in the rarity colour (`b10-loot-rarities.gif`).
- **Twist icons** (lantern sways, ice turns, bell rings), the Loom Keeper's spool (flying tumble + boss-bar icon), the woven bow mat at the Tower door (gold footprints, glowing rim), the bronze hold ring.
- Warning shapes stay code, so every attack is still clearly telegraphed.

### 3. Star Wall — `incoming-art/claude-starwall-b6/`
Pine plank wall with grain, knots and nails; plywood practice targets (idle, lit, gold) that rock back on their post when hit; a rounded practice star that spins. Preview: `preview/b6-starwall-mock.png`, `b6-animations.gif`. *Question: the targets are body-shaped silhouettes with a bullseye (like today's drawing). Keep, or switch to round targets?*

### 4. Home Dojo room — `incoming-art/claude-home-dojo-v3/`
Same room, grid and decoration spots, rebuilt with shadows: a timber back wall with posts, beams and glowing paper windows (leaf shadows sway on them), a framed empty panel with a brass peg for every wall decoration spot, an alcove for the notice board, a polished honey-wood floor with reflections, timber-capped low walls with a wooden porch outside (fills the dark bars at the screen sides), a door sill and stepping stone with sunlight coming in. Preview: `preview/before-after.png`, `after-decorated-backwall.png` (with earned decorations placed), `after-anim.gif`.
- No tatami (you said no on Nov 18) and no plants, lanterns or scrolls: those are earned decorations.
- *The blue square is the starter Training Mat decoration (already a Blender picture, just very plain): worth a richer mat with a stitched rim — a quick follow-up if you want it.*
- Switching needs one import change and two small code lines (wall paint size, the two moving layers).

### 5. Practice move icons — `incoming-art/claude-moves-b5/`
12 move pictures (fist, foot, forearm, knife-hand, elbow, knee, stance, turn, escape, bow, kiai, breath) plus 7 small gold direction tags (up, down, forward, back, arc, spin, double) that sit in the corner, so all 37 practice steps get a picture. Fist, foot, kiai and breath have small loops. Preview: `preview/b5-step-cards.png` (every step on its card), `b5-animations.gif`.

### 6. Street Smarts props and badges — `incoming-art/claude-street-b8/`
Ball (bounces), candy, toy robot, heart (beats), music note (bobs), and the badge wall: not yet / earned (bronze star) / gold (shines). Friendly only. Preview: `preview/b8-props-dark.png`, `b8-badge-wall.png`.

### 7. Town life — `incoming-art/claude-townlife-b13/`
A sparrow that hops and flies, butterflies that flap (tinted yellow, sky, pink, white), and a Sensei badge (head and shoulders from your Sensei model, breathing gently). Preview: `preview/b13-town-life-grass.png`, the GIFs. *To tighten: the badge's beard renders blocky at full size.*

### 8. Story characters — `incoming-art/claude-story-b7/`
- **Masked Shade:** a small floating hooded figure in a purple robe, cracked white mask, calm glowing eyes that blink, sleeves folded like a monk. No mouth, teeth or claws: mysterious, not scary. He vanishes into purple puffs and appears the same way. An optional faded white belt hints at who he was.
- **Little shades:** three cute wisps (curl, ear tufts, flame tip) with big glowing eyes; they bob and poof into sparkles.
- **Light shard:** a gold crystal that turns and glints.
- **Tower light:** the gold cage and glowing orb from the intro; it flickers, cracks and dims, then the cracks keep a faint gold glow.
Preview: `preview/contact-sheet.png`, `phone-size.png`, the GIFs.

### 9. Auras, effects and small badges — `incoming-art/claude-fx-b15/`
- **10 shop auras** for the hero, modelled and looping (ember ring, frost mist, leaf dance, thunder spark, shadow smoke, golden ki, sakura swirl, rainbow halo, koi ripple, starfall), drawn behind and in front of the hero. Preview: `preview/auras-dark.png`, `auras-dark.gif`.
- **16 effect shapes** (petal, leaf, ink, star, heart…) that tumble, used for trails, hits and win effects.
- **Seal medallion** with 4 ring stages and a shine sweep (replaces the placeholder rings).
- **Missing Seal slot pictures:** Escape, Throw, Advancing. *Advancing has no colour in the existing set: cyan used as a placeholder — your pick.*
- **Elite enemy star** (replaces dots) and **Fighting Style icons** (Stance, Virtue; replace 👣 and ✦).
- *Your pick: the medallion rings are bronze (the code's placeholder); an earlier draft used pearl silver.*

### 10. Town square — `incoming-art/claude-town-v2/`
Same layout, same walk paths, every piece in the same place; rebuilt with the Action Zone front's light and shadow. Varied stone paving with moss and a few cracks, a round plaza of curved stones, a lawn with tufts, clover and tiny flowers, real raked sand, a pond with a stone rim, reeds and lily pads, tiled roofs with upturned corners, the approved Action Zone building and the new Tower model. The Hall's windows now light up at night. Preview: `preview/before-after-day.png`, `before-after-night.png`, `crop-cma.png`, `crop-statue.png`.
- Switching is an import change only (no code). The phone download goes from about 0.6 MB to 1.1 MB.
- Also delivered at 2x for the sharp test.

### 11. Tower floors (tutorial and White belt) — `incoming-art/claude-tower-floors-v2/`
The square grid is gone: tiles join seamlessly (checked by script), with modelled grass tufts and a few white/yellow/lilac flowers (no red, so warning circles stay clear), an irregular flagstone path with worn grassy edges, pale White-belt flagstones, stone walls with moss and cracks, and a fluted pillar. New props: flickering torches, swaying banners, stone lanterns, warm light in open doorways, floor cracks. Preview: `preview/tutorial-before-after.png`, `t1-door-wall-before-after.png`, the GIFs.
- The floors and walls switch with an import change only. Extra tile variety (fewer repeats) is a 3-line code change; the torches and banners need a small placement rule in code.
- Hedges reworked overnight into round leafy clumps with sunlit tops and a pale stone kerb, so they read clearly as walls.

### 12. Sharper hero and a Sensei portrait — `incoming-art/claude-sharp-hero/`
- **Hero at double resolution** for the character creator, promotion ceremony and Equipment: same model and poses, all faces, hairs and outfits, feet in exactly the same place. Preview: `preview/hero-a-closeup.png` (old vs new at the same size), `hero-a-old-vs-new.png`, `hero-a-skins.png`.
  - *Catch:* the full set with every outfit is too heavy for a phone (about 130–260 MB of memory). The fix is to load only the outfit/hair the player wears (a small code change), which keeps it to about 1.5–3 MB. The 2x pictures are on this computer (`sprites-*-2x`, not uploaded: 192 MB) and can be rebuilt in about 45 minutes.
- **Sensei portrait** for Street Smarts: your Sensei model as a head-and-shoulders portrait at 384 px, breathing, with a talking loop (mouth opens and closes). Preview: `preview/portrait-old-vs-new.png`, `portrait-talk.gif`. *The goatee is painted in blocks on the model, so it looks a little stepped up close; fixing it means touching the model.*
- The 3x hero stand is in `incoming-art/claude-sharp/stage-3x/`.

## Suggested order for the morning
1. Look at the before/after pictures above; tell me what to tighten.
2. Quick wins with no code: town, Tower floors, Home Dojo room, Path Tower at full size.
3. Then the swaps that need small code changes: icons, story characters, Gate, loot, Star Wall, move icons, street props, auras, effects, sharper hero.
4. Your decision on the sharp test (try `?sharp=1` on your phone).
