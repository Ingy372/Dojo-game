# Action Zone practice drills: hero and partner animations (Claude, Dec 3 2026). NOT in the game yet

Part A of `docs/superpowers/plans/2026-12-03-action-zone-practice.md`. Jay asked (Dec 3) for this to start while he
was away, so every call below is Claude's and **waits on Jay's OK**. Nothing here is imported into `assets/`.

**Start here: `preview/index.html`** (open it in a browser). It shows every move by name beside Jay's own words, and
each technique (#1-#15 and kick combos 1-3) played as Make it real with the partner. `preview/all-final-poses.png` is
the one-picture contact sheet.

## Fixes from Jay's review (Dec 9 2026)

Jay reviewed the drills on Dec 9. What changed (all re-rendered for both bodies; the review page and Make-it-real GIFs
are rebuilt):

| Technique | Jay's note | What the art does now | Keys |
| --- | --- | --- | --- |
| Self-defense #1 (#2 mirrored) | The parry goes ACROSS the body, pushing the attacker's arm to the attacker's outside | The partner jabs with its left fist, so the hero's **left (lead) open hand** sweeps the jab across the body to the hero's right side. (#15 uses the same parry.) | `drill_parry` (changed) |
| Self-defense #1 | The double punch goes to the side (kidneys and ribs), not the front | A new move: hips drop a little, both punches go in low and angled to the right, at the attacker's side (left to the ribs, right to the kidneys). #15 keeps the punches to the head. | `drill_double_punch_side` (new) |
| Self-defense #3 | The inside block is with the RIGHT hand, across the body; then the spin completes; the back fist is the LEFT hand | Three new moves in a chain: the right forearm swings across the body to the left cheek as the right foot steps across the centre line, which starts the turn; the spin then turns **to the left** (the way the block started it) and ends with the left fist cocked; the left back fist whips out | `drill_inside_block_right`, `drill_spin_left`, `drill_back_fist_left` (new) |
| Kick combo 1 (and 2, 3) | The second front kick is on the LEFT leg | Uses the approved kata art `kata_rear_leg_front_kick_left` (the first front kick lands right foot forward, the left leg kicks next and lands left foot forward again) | no new art |
| Kick combo 1 (and 2, 3) | After the kick before the spin kick (the outside kick), the leg retracts behind to the rear-left diagonal; once it plants, the spin kick | The outside kick now ends with the right foot planted behind the hero on the rear-left diagonal, hips turned; a new spin kick starts from that plant and turns to the right as before | `drill_outside_kick` (changed), `drill_spin_kick_planted` (new) |
| Kick combo 3 | After the round kick snaps it lands across the centre line on the left; rotate the OPPOSITE way from the spin kicks, chamber the left knee at the opponent, jump, inside kick with the right leg | The round kick now lands across the centre line, front-left. The butterfly kick starts there: a full turn **to the left**, the left knee chambers pointing at the partner, a jump off the right foot and a right-leg inside (crescent) kick at head height in the air, landing in the guard | `drill_round_kick`, `drill_butterfly_kick` (changed) |

**Still waiting on Jay's videos (not changed):** the footwork of #1 (the side step), all of #6, and all of #12.

**For the game session:** the drill sequences change to: #1 `parry, outside-block, side-step, double-punch-side`;
#3 `inside-block-right, spin-left, back-fist-left`; kick combo 1 `front-kick, front-kick-left, inside-kick,
outside-kick, spin-kick-planted` (combos 2 and 3 start the same). `drill_spin_kick` stays for #14 (from the guard).
`drill_outside_kick` and `drill_round_kick` no longer end in the guard (they end planted, ready for the next kick).

**New questions for Jay:**
- **#5** is "like #3". Should #5 also block with the right hand, turn to the left and finish with the left back fist? (It
  is unchanged for now: left inside block, right-turning spin elbow, right back fist.)
- **#3 footwork:** Claude drew "step across the center line" as the right foot stepping across with the block. Right?
- **Kick combo 1:** are the inside and outside kicks on the right leg? (Unchanged: right leg.)

## What's here

| Folder | What |
| --- | --- |
| `sprites/body-a/`, `sprites/body-b/` | The game renders: `player-<body>.json` plus one PNG sheet per layer per animation, the same layers, size and camera as the Hero v3 kata sheets |
| `preview/` | `index.html` (the review page), `all-final-poses.png`, `moves/<anim>.gif` (every animation, front / corner / side), `real/<drill>.gif` (each technique with the partner, side view) |
| `source/` | The scripts (below). `build/` (not committed) holds the built `.blend` files and render parts |
| `approved-snippet.json` | The packs to add to `tools/art-import/approved.json` once Jay approves |

## Keys delivered

Every key in the plan's contract table that is not marked "exists" (the front kick and inside block are the approved
kata art: `kata_rear_leg_front_kick`, `kata_inside_block`). All are one-shots at 20 fps that hold their last frame
(`holdLastFrame`) unless marked; every one has all 8 facings (rows N, NE, E, SE, S, SW, W, NW).

34 hero moves and 10 partner moves, for both bodies (A and B):

| Key | Frames | Length | Impact frame | Notes |
| --- | --- | --- | --- | --- |
| `drill_arm_wrap` | 12 | 0.60 s | 10 | starts from the end of drill_outside_block |
| `drill_back_fist` | 10 | 0.50 s | 6 |  |
| `drill_back_fist_left` | 8 | 0.40 s | 4 | starts from the end of drill_spin_left (#3, Dec 9) |
| `drill_block_strike_high` | 9 | 0.45 s | 6 | travel +0.04; sideways -0.12 |
| `drill_block_strike_low` | 9 | 0.45 s | 6 | travel +0.04; sideways -0.12 |
| `drill_butterfly_kick` | 20 | 1.00 s | 14 | turns to the left; starts from the end of drill_round_kick (Dec 9) |
| `drill_chin_strike` | 9 | 0.45 s | 6 | starts from the end of drill_arm_wrap |
| `drill_double_punch` | 11 | 0.55 s | 7 |  |
| `drill_double_punch_low` | 11 | 0.55 s | 7 |  |
| `drill_double_punch_side` | 11 | 0.55 s | 7 | to the attacker's side, ribs and kidneys (#1, Dec 9) |
| `drill_elbow` | 9 | 0.45 s | 6 | starts from the end of drill_hook_punch |
| `drill_fighting_stance` | 13 | 0.65 s | 10 | travel -0.22 |
| `drill_grab` | 10 | 0.50 s | 7 | starts from the end of drill_knifehand_block |
| `drill_hook_punch` | 9 | 0.45 s | 6 | starts from the end of drill_arm_wrap |
| `drill_inside_block_right` | 9 | 0.45 s | 6 | right hand, steps across the centre line (#3, Dec 9) |
| `drill_inside_kick` | 15 | 0.75 s | 8 |  |
| `drill_jump_spin_kick` | 18 | 0.90 s | 12 |  |
| `drill_knifehand_block` | 9 | 0.45 s | 6 |  |
| `drill_osotogari` | 16 | 0.80 s | 11 | starts from the end of drill_outside_block |
| `drill_outside_block` | 9 | 0.45 s | 6 |  |
| `drill_outside_kick` | 15 | 0.75 s | 8 | ends planted behind on the rear-left diagonal (Dec 9) |
| `drill_palm_heel` | 9 | 0.45 s | 6 | starts from the end of drill_arm_wrap |
| `drill_parry` | 9 | 0.45 s | 6 |  |
| `drill_punch_high` | 10 | 0.50 s | 7 | travel +0.18 |
| `drill_rib_punch` | 11 | 0.55 s | 8 | starts from the end of drill_osotogari |
| `drill_round_kick` | 15 | 0.75 s | 8 | ends planted across the centre line, front-left (Dec 9) |
| `drill_side_kick` | 15 | 0.75 s | 8 |  |
| `drill_side_step` | 10 | 0.50 s | 8 | travel +0.04; sideways -0.32 |
| `drill_spin` | 12 | 0.60 s | 10 |  |
| `drill_spin_kick_planted` | 18 | 0.90 s | 12 | starts from the end of drill_outside_kick (Dec 9) |
| `drill_spin_left` | 14 | 0.70 s | 12 | turns to the left; starts from the end of drill_inside_block_right (#3, Dec 9) |
| `drill_spin_elbow` | 13 | 0.65 s | 10 |  |
| `drill_spin_kick` | 18 | 0.90 s | 12 |  |
| `drill_stomp` | 12 | 0.60 s | 9 | starts from the end of drill_rib_punch |
| `partner_fall` | 22 | 1.10 s | 18 | ends lying |
| `partner_flinch` | 12 | 0.60 s | 3 |  |
| `partner_get_up` | 24 | 1.20 s | 24 | starts from the end of partner_fall |
| `partner_hook_punch` | 24 | 1.20 s | 19 |  |
| `partner_jab` | 20 | 1.00 s | 16 |  |
| `partner_low_kick` | 19 | 0.95 s | 15 |  |
| `partner_overhead` | 22 | 1.10 s | 18 |  |
| `partner_reach` | 21 | 1.05 s | 17 |  |
| `partner_stagger` | 18 | 0.90 s | 4 |  |
| `partner_stick_swing` | 27 | 1.35 s | 18 | props: prop-stick |

**Frame size and layers:** 192 x 240 px per frame (1.5x, the Hero v3 size; the game draws it at 1/1.5 with
`"res": 1.5`), feet at (96, 205.44), 120 px per tile, the house camera (orthographic, 35 degrees down). Layers: body,
skin, gi, belt (+ sheen, centre, rim, tape overlays), prop-broom and prop-rag (empty, as in the kata sheets),
face-01..06, hair-01..18, and on the partner sheets **prop-stick** (the padded training stick, untinted, order 38,
drawn only in `partner_stick_swing`, listed in its `props`).

## How the art works (for the game)

- **Left foot forward, mirror for the right side**, as with the kata moves. Self-defense #2 is #1 mirrored.
- **Every hero move starts from the drill guard** (a left-foot-forward fighting stance, both fists up) and ends on its
  finished pose. Moves that continue a previous step say so in the JSON (`startsFrom`): arm wrap starts from the
  outside block; chin strike, hook punch and palm heel from the arm wrap; elbow from the hook punch; grab from the
  knifehand block; osotogari from the outside block; rib punch from osotogari; stomp from the rib punch; spin to the left from the
  right inside block, and the left back fist from the spin to the left; the planted spin kick from the outside kick;
  the butterfly kick from the round kick.
- **Spins never change facing:** every spin turns a full turn and ends facing the way it started, so it stays in one
  direction row. The spin, spin elbow and the spin kicks turn to the right; `drill_spin_left` (#3) and the butterfly
  kick turn to the left (Jay, Dec 9).
- **Moving moves** carry the kata `travel` field the game already reads (`tiles`, `startOffset`, `endOffset`: the
  picture starts on the hero's spot and ends that far ahead): punch high +0.18, jump to a fighting stance -0.22 (a hop
  back), side step and block-and-strike +0.04. Sideways steps add `sideways.right` (tiles; negative = left): side step
  -0.32, block-and-strike -0.12.
- **The partner** is the same model with a partner look (the previews use a blue gi, yellow belt, another face and
  hair; the game chooses). It stands **0.9 tiles** in front of the hero, facing the hero (`partner.distance` in the JSON).
  Its attacks are slow (a clear wind-up, then a slow reach), stop short of the hero, and hold the reached pose so the
  game can wait for the taps. Reactions: `partner_flinch` and `partner_stagger` end back in the guard on the same
  spot; `partner_fall` is a soft backward breakfall that ends lying on the back with the feet 0.55 tiles towards the
  hero (`lying` in the JSON); `partner_get_up` returns it to the guard on its spot (then the existing bow).
- **Floor moves** (rib punch, stomp): place the hero so the lying partner's ribs are **0.52 tiles** ahead of the
  hero's spot (`partner.ribsAhead`). From the standing distance that is a slide of about 0.58 tiles towards the
  partner after the fall.
- Nothing is graphic: strikes stop just short, the throw is a breakfall, the weapon is a blue foam stick.

## Rebuild

From the repository root, with Blender 5.3 (`source/env.sh` holds the paths):

```bash
. incoming-art/claude-drill-moves/source/env.sh
# 1. build the two blends (the Hero v3 kata model + every drill and partner action + the padded stick)
for X in a b; do "$B" -b incoming-art/claude-hero-v2/source/player_hero2_kata_$X.blend -P $D/source/make_drill_moves.py -- --stick --save "$W/$D/build/hero_drill_$X.blend"; done
# 2. render (8 Blender copies at once per body, about 75 min per body for the hero moves, 45 for the partner) and merge
bash $D/source/render_drills.sh "a b" hero
bash $D/source/render_drills.sh "a b" partner
#    one move again: bash $D/source/render_drills.sh "a b" hero drill_osotogari
# 3. previews (game look) and the review page
python $D/source/make_drill_previews.py --sheets $D/sprites/body-a --out $D/preview
# quick pose checks while animating (not game quality; shows the stick too):
"$B" -b $D/build/hero_drill_a.blend -P $D/source/quick_stills.py -- --out <dir> --anims drill_parry --frames all --dirs S,SE,E
python incoming-art/claude-kata-moves/source/make_sheet.py <dir> <out.png>
python $D/source/pair_check.py <dir> <out.png> drill_parry:6:partner_jab:20     # hero (E) and partner (W) together
```

`make_drill_moves.py` loads the pose helpers from `claude-kata-moves/source/make_kata_moves.py` (read only) and adds a
reach limit so a kicking foot never leaves the leg. `refresh_info.py` rewrites the JSON notes and timing fields from
the blend without re-rendering.

## Import (only after Jay approves)

1. Copy the 40 packs in `approved-snippet.json` into the `packs` of `tools/art-import/approved.json`, and put the
   approval date in their notes.
2. Run:

```bash
python3 tools/art-import/import_art.py player-a-drill player-a-drill-faces player-a-drill-hair-01 player-a-drill-hair-02 \
  player-a-drill-hair-03 player-a-drill-hair-04 player-a-drill-hair-05 player-a-drill-hair-06 \
  player-a-drill-hair-07 player-a-drill-hair-08 player-a-drill-hair-09 player-a-drill-hair-10 \
  player-a-drill-hair-11 player-a-drill-hair-12 player-a-drill-hair-13 player-a-drill-hair-14 \
  player-a-drill-hair-15 player-a-drill-hair-16 player-a-drill-hair-17 player-a-drill-hair-18 \
  player-b-drill player-b-drill-faces player-b-drill-hair-01 player-b-drill-hair-02 \
  player-b-drill-hair-03 player-b-drill-hair-04 player-b-drill-hair-05 player-b-drill-hair-06 \
  player-b-drill-hair-07 player-b-drill-hair-08 player-b-drill-hair-09 player-b-drill-hair-10 \
  player-b-drill-hair-11 player-b-drill-hair-12 player-b-drill-hair-13 player-b-drill-hair-14 \
  player-b-drill-hair-15 player-b-drill-hair-16 player-b-drill-hair-17 player-b-drill-hair-18
```

3. Commit `assets/art/`. The game loads them like the kata packs (`player-<body>-drill`, `-drill-faces`,
   `-drill-<hair>`), only in the Action Zone.

**Added download size:** (measured Dec 3 with 29 hero moves; the 5 moves added Dec 9 should add roughly 12%, so about 36 MB per player: re-measure before importing) **about 32 MB per player** (one body pack 21 MB + faces 8.4 MB + one hair 3.1 MB), about 3x the kata
packs (11 MB). All 40 packs together are **264 MB** (132 MB per body). That is too big to put inside the app, so the
game should download only the player's own body, faces and hair when the Action Zone first opens (and the partner's,
if the partner uses the other body or hair). **Question for Jay / the game session:** if that is still too big, the
cheapest cuts are fewer facings (the drills mostly face E/W) or a smaller frame size. (Measured with `python incoming-art/claude-drill-moves/source/import_plan.py measure <scratch dir>`,
which packs them the same way into a scratch folder).

## Calls Claude made, and questions for Jay

Jay's notes were silent or open on these, so Claude made the standard martial-arts version. Each is quick to change.

**Kicks**
1. **Kick drills use the right (rear) leg** (Jay, Dec 9: the second front kick is the left leg, done). The outside
   kick and the round kick now end planted for the next kick; the others land back in the guard.
2. **Spin kick** is drawn as a straight-leg spinning outside crescent. Did you mean a spinning hook or back kick?
3. **Butterfly kick** (Jay, Dec 9): turn to the left from the round kick's landing, left knee chamber, jump, right-leg
   inside kick in the air. Done.
4. **Spins turn to the right, a full turn**, and end facing the partner again (except #3's spin and the butterfly
   kick, which turn to the left).

**Self-defense**
5. **#1's block** (footwork waits on Jay's video) is drawn as an outside block (inside to outside), with the rear fist kept at the chin.
6. **Parry** uses the lead (left) open hand, across the body (Jay, Dec 9).
7. **Side step** goes to the left (off the attacking line), about a third of a tile.
8. **Back fist** in #5 and #10 is the right hand; in #3 it is the left hand (Jay, Dec 9).
9. "Step across the center line" is not a separate move; the side step covers it. Does it need its own picture?
10. **Elbow strikes** are drawn at chest height with a strong hip turn, because on the big-headed game body a
    face-height elbow hides behind the head.
11. **Arm wrap** wraps the partner's arm from the outside, over and under.
12. **Knifehand block** is an open-hand outside block with the other hand at the chest.
13. **Osotogari** ends with the partner falling back into a soft breakfall (no slam); the hero stays standing.
14. **Rib punch** after the throw is from one knee beside the partner. **Stomp** goes to the ribs, as you wrote, and stops
    just above them (no contact shown).
15. **Jump to a fighting stance** is a small hop back into the guard.

**Partner**
16. The partner is the same model in a blue gi with a yellow belt in the previews (the game can choose any look).
    It stands 0.9 tiles away (closer and the big heads touch).
17. The weapon is a **blue padded foam stick** with a black grip.
18. Partner attacks are slow, have a clear wind-up, and stop short of the hero. Is the speed right for 6 to 9 year olds?
