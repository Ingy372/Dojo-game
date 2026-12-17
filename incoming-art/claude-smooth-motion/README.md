# Smooth motion sample (Claude, Dec 10 2026). NOT in the game: waits on Jay

Jay (Dec 10): the hero's kicks, punches and blocks look boxy and jerky; he filmed self-defense #1-15 slowly so the
moves can be mapped from him. He picked "option C": follow his joints in the video, then clean the result up.

**Look at `preview/all-moves.html`**: self-defense #1-15 and kick combos 1-3 in one page (`source/make_viewer.py`; the combos show the drill art only, there is no video of them yet). `preview/index.html` lists the 15 single pages. Each page plays the drill art as it is now beside the version made
from Jay's video, each at its own real speed, with slow motion buttons. (Jay, Dec 10, on the first #1 sample: "so much
smoother"; map all 15.)

## How it works

1. `source/track_video.py` follows Jay's joints in a video with MediaPipe Pose (free, runs on this PC only, installed in
   `C:\Users\Muth3\dojo-mocap-venv`, outside the repository). **Jay's videos are never copied into the repository.**
2. `source/make_from_track.py` (inside Blender) stands the skeleton upright, smooths the jitter, works out the travel
   from the planted foot and stops planted feet sliding, removes the pauses and speeds the rest up evenly, then scales
   it to the hero's short arms and legs and keys every frame on the same rig the kata and drill moves use (30 fps).
   Hands near the head are placed from the head, because the hero's head is much bigger than his arms are long.
3. **Posture and head** (Jay, Dec 10: too much head movement and hunch in the punches): the trunk's lean is slowed,
   halved and softly capped (`--posture`), and the head stays level and keeps looking where Jay looks while the hips
   and shoulders turn under it.
4. **Strike power** (Jay, Dec 10: the strikes look weak; he did not hit hard in his kitchen): each strike is marked by
   hand in `source/techniques.json` (side and the second it lands). The script makes it start slow, arrive at top
   speed in about 60% of the time (`--snap`), stop dead for 3 pictures at full reach (`--stick`), drives the arm right
   out, adds a little shoulder twist, and for punches marked `c` starts the fist from the hip (the camera often cannot
   see the chambered hand). The path stays Jay's. **Jay does not need to re-record at full force.**
5. **Depth and kicks** (Dec 11): arm bones are made whole in depth (`--depth`), so strikes aimed at the camera reach
   fully; kicks marked `LF`/`RF` drive the leg right out (`w` = a swinging kick with no stop, `@0.9` = the height it
   peaks at on the hero); a hand over the head comes out in front of the face.
6. **Jay's notes on all 15** (Dec 11, after watching the viewer):
   - **Planted feet** are found from the picture (a planted foot does not move in a fixed camera's picture), not from
     the tracker's foot height, which reads a foot further from the camera as lifted. This fixed the cross-legged
     stance in #2 and the wrong foot stepping in #8 and #9. `--end-stance` sets how far apart the feet finish (#15).
   - **Straight punches at the camera** (`f` after the time): depth comes from the arm's length, in front of the chest
     (#4). `e` = an elbow, hook or block that snaps but keeps its bend. A strike stays out as long as Jay holds it out.
   - **Pins** (`--pin`): `ear` puts the fist by the ear with the elbow out (#3, #5); `hold` keeps a hand where it is,
     measured from the chest (#6 and #7: the left arm after the wrap). Hands stay outside the head and within reach.
   - **Looks** (`--look`): the head turns to where a hand or foot lands (#10 back fist, #11/#12 the person on the
     ground, #13 the side kick).
   - **Side kick** (`s`, with `>angle`): the knee chambers up, the foot shoots out in a straight line, holds and comes
     back to the chamber (#13). Elbow and knee directions are smoothed.
   - **Kicking legs** (Jay, Dec 11: the legs in #13 and #14 moved awkwardly): a fast foot the tracker loses for a
     few pictures is bridged with a smooth curve. A swinging kick marked `k` has its leg eased straight from about
     0.2 s before the peak to 0.1 s after (the video is blurred there and read as a bent, wobbling knee), its foot
     path and knee direction smoothed a little more while in the air, and its knee turned steadily through the
     straight part. The knee only ever bends across the leg (a direction along the leg made it flop). The side kick
     now measures from the real hip joint, so it ends with a straight leg, and chambers less tightly.
   - **Self-defense #16-30, Dec 13:** first pass from `16-30 SD.mov` (entries 16-30 in `source/techniques.json`, built
     the same way as 1-15). Only plain strikes and kicks are marked; they have no earlier drill art.
   - **Kick combos 1-4, Dec 13:** remade from Jay's dojo videos (side-on, first take of each). `--face 90` turns the
     take so the hero kicks forward; `--unswap 1` puts right the tracker naming the legs the wrong way round. Combo 4's
     side kicks (toward and away from the phone) are drawn by rule. The Dec 12 kitchen notes below are history.
   - **Kick combos 1-3** (Dec 12, from Jay's videos `IMG_1109` and `IMG_1111`; `source/kick_combos.json`, built by
     `source/build_combos.py`): combo 1 is the first five kicks of the combo 2 video, and combo 3 is combo 2 followed
     by the round kick and butterfly kick filmed on their own (`3x`). New for these: front kicks use the side kick's
     chamber-and-thrust (`s`, straight ahead), because a kick at the camera reads as a knee lift; a kick marked `j`
     gets a drawn jump (Jay only hops in his kitchen) and no foot is planted during it; `--tuck` draws a guard held
     at the camera in toward the chest; `--foot-bias` takes out the false height of the foot further from the
     camera and starts and ends the clip with both feet down; `--plant-gate` lets a still back foot count as planted.
     All are off unless asked for, so the 15 self-defense techniques build exactly as before.
7. `source/build_all.py` builds every technique in `techniques.json`, the test pictures and the pages.
8. `source/preview_stills.py` renders quick white test pictures; `source/make_compare_page.py` builds the review page
   (`--video` adds Jay's video as a third column: that page stays in `build/`, which is not committed).

## What the video showed about #1 (differs from the drill art)

Jay parries with the LEFT open hand across to his right while the feet cross, blocks outward with the RIGHT arm (left
fist to the hip), then turns to face his right and punches left, then right. The drill art uses the left hand for
both the parry and the block and never turns.

## Not done yet

Body A only, two test views, plain white test pictures, not split into tap steps, no partner. Open and closed hands and
strike times were marked by eye. The new moves are about three times the pictures of the drill art, so the download
size needs deciding before the real renders.

## Whole katas from video (Dec 15 2026). NOT in the game: waits on Jay

Jay sent six katas filmed on the mat at Action Zone (Basic Form 1 and 2, Keon, David and Goliath, Pinon 1 and 2) and
asked for them to be mapped the same way. **Basic Form 1 is the first one built:
`preview/kata-basic-form-1-normal.mp4` and `-half-speed.mp4`** (the hero doing the whole kata from the front and the
corner, the camera following him over a floor of half-metre squares, with a move counter). Plain videos, because the
review page (`source/make_kata_page.py`) showed blank on Jay's phone. Settings are in `source/katas.json`; the videos
are made by `source/make_kata_video.py` (pictures from `preview_stills.py --follow`).

Three things are new in `make_from_track.py`, all off unless asked for:

- **`--kata content/katas/<id>.json`: the kata's own shape** (Jay, Dec 15, after the first pass: the working hand is
  tracked well, the free hand and the lower body are not; use the kata's description). The video gives the timing, the
  turns, the steps and the working hand. Each marked move is matched, in order, to a written move, and lands in the
  stance art's front stance (`claude-kata-moves`: front foot 0.30 ahead, back foot 0.26 behind, 0.20 apart, back foot
  turned out 35 degrees, hips 0.11 lower and turned as the technique is taught), facing the way the kata says, held
  still until the next move begins. The foot that did not step stays exactly where it was, so the steps add up to
  the kata's floor pattern. Between moves the filmed motion is kept and bent to fit. The tool says so if the video
  disagrees with the written facing or front foot (for Basic Form 1 all 20 agree). Only front stances so far: horse
  and cat stances and kicks need adding for the later katas.
  **Jay, Dec 16** (second pass: "looking a lot better"): the low block must stop in the same place every time, every
  punch goes to the solar plexus, and the arms "break" at times. So the working fist is now drawn onto a set stopping
  place as it lands (the stance art's: low block 0.18 out, 0.31 ahead, 0.45 up; punch on the middle line, 0.69 up),
  following the video on the way there. Elbows only point out to their own side, back or down from the chest, never
  forward, across the body or far up, and are eased over a few pictures so they cannot jump.

- **`--floor 1`: where the hero walks comes from the picture.** A kata walks toward and away from the phone, which the
  tracker cannot follow. The phone is fixed and the floor is flat, so where a planted foot is in the picture says where
  it is on the floor. The phone's height and tilt are worked out from the take (the further away the student stands,
  the smaller he is and the higher up the picture his feet are), and depth is spread so a stance facing the phone is as
  long as one facing sideways. For Basic Form 1 it found the phone 0.97 m up, looking down 16 degrees, and the hero
  walks the kata's I shape and ends where he started.
- **`--hikite 1`: the other fist pulls back to the hip** while one hand blocks or punches, and waits there until its own
  next move. From the front the phone cannot tell a fist at the hip from one held out. With `--kata` the fist sits
  exactly where the stance art puts it, with the elbow straight back.

Known rough spots: the three punches with the student's back to the phone were marked from timing, not seen; the ready stance at the start and end is as filmed; no "now" column beside it yet.

## How to film a move so it tracks cleanly the first time (for Jay)

1. **Phone still, at waist height, upright (tall) picture.** Prop it on a chair or shelf; do not hold it. Waist height
   matters: a phone looking down from above makes the far foot read as lifted.
2. **Whole body in the picture the whole time, with room to spare.** Stand far enough back that there is empty floor
   under your feet and space above your head, even at the top of a kick or jump and at the end of a step. 10 to 12
   feet back is about right.
3. **Move side to side across the picture, not toward or away from the phone.** The tracker sees left, right, up and
   down well, and depth badly. Where a move must go forward, turn so "forward" runs across the picture.
4. **Kick across the picture too.** A kick straight at the phone looks like a knee lift. For front kicks and side
   kicks, stand side-on to the phone.
5. **Clothes that fit and stand out from the wall behind you.** Plain trousers (not a pattern) and bare ankles or
   socks a different colour from the floor help most. A plain wall or door behind you beats a busy room.
6. **Bright, even light, and the phone on 60 pictures a second** (Settings > Camera > Record Video > 1080p at 60),
   so fast kicks blur less.
7. **Start and finish standing still for a full second,** feet flat, hands where the move starts. Do not walk to the
   phone until that second is up.
8. **One move per take, done once, at a steady medium speed.** Power is added afterwards. Pause for a beat between
   the parts of a combination; the pauses are taken out later.
9. **Say or show the number first** ("kata one", or fingers), then step back, so each file is known.
10. **Send the files a second time if one shows as 0 KB;** that is a download that did not finish.

### All the katas (Dec 16 2026)

`source/build_katas.py` builds every kata listed in `source/katas.json` in one step (see the top of the file for the command). A kata with a `kata` entry is cleaned up against its written steps in `content/katas/`; one without is built as filmed (`--floor` only). The `--kata` rules cover low block, punch, reverse punch, inside block, reverse inside block, high block, backfist and spear hand, and park the fists at the hip through a kick (marked `LF`/`RF`). Moves written with no front foot (the break-hold) are left as filmed. Pinon 1, Pinon 2, Pinon 3 (IMG_1127) and Nihanchi (IMG_1128) wait on written steps from Jay.

## Clean-up rules for every kata (Dec 16 2026, Jay's notes)

Jay: "broken arms and legs too wide at certain places... there should never be an arm behind the back (except in
pinon 3). all front stances should be uniform in how wide the legs are." With `--floor 1` (every kata) the builder now:

- **Feet** (`--feet-max`, 0.64 m): never further apart on the floor than a front stance; the moving foot is drawn in.
  A kata with no written steps yet also has every long stance set to the same 0.59 m as the written katas.
- **Hands**: never behind the back; a hand read there is brought round beside the body. `--back-ok 1` turns this off
  (set for Pinon 3 in `katas.json`). The fist at the hip sits beside the belt (0.17 out, 0.03 back) so it shows.
- **Arms**: the fist keeps at least a third of the arm's length from its shoulder, and the elbow rules (out, back or
  down only; eased over a few pictures) now apply to the as-filmed katas too.

## A mapped kata in the game (Dec 16 2026, a test for Jay; Basic Form 1 only)

1. Build at 20 pictures a second: `make_from_track.py ... --fps 20 --name mapped_bf1 --save build/kata/game_bf1_<a|b>.blend --dump build/kata/game_bf1_<a|b>_curves.json` (same options as `katas.json`).
2. `make_kata_clips.py -- --anim mapped_bf1 --curves <curves>`: one action per move, each with its `rootTrack`.
3. Draw: `blender -b game_bf1_a.blend -P kata_follow.py -- <curves> incoming-art/tools/render_sprites.py --out build/kata/game_full/body-a/g0 --name player-a --size 192 --height 240 --ortho 1.6 --anchor-y 0.856 --directions N --anims <some steps> --layers <all but hair>` (several at once, one folder each).
4. `merge_kata_game.py build/kata/game_full/body-a sprites-kata/body-a player-a`, then the hair track: `kata_follow.py -- <curves> hair_pin.py track --anims <all steps> --directions N --json sprites-kata/body-a/player-a.json`.
5. `python tools/art-import/import_art.py player-a-kata-mapped` (and `-faces`, and body b).

## More mapped katas in the game (Dec 16 2026)

`source/build_kata_game.py --tracks build/kata --heroes <folder with hero_drill_a/b.blend> --only basic-form-2,keon`
builds every kata in `katas.json` that has a `"game"` prefix: the motion at 20 pictures a second, one clip per tap
(`make_kata_clips.py --kata`, kicks included), drawn for both bodies into `build/kata/game_full/`. Then, per body:
`merge_kata_game.py`, `hair_pin.py track` through `kata_follow.py`, and `tools/art-import/import_art.py
player-<body>-mapped-<kata id>` (and `-faces`). The raw frames in `sprites-kata/` are only in git for Basic Form 1.

## Written steps for Pinon 1-3 and Nahanchi (Dec 17 2026)

`source/steps/<kata>.json` holds Toni Kennerson's written steps, matched by hand to Jay's videos (NOT game content).
A beat may now carry: `"stance"` (`front`, `cat`, `horse`, `together`, `open`; see `STANCES` in `make_from_track.py`),
a 45-degree `"dir"` (`FL`, `FR`, `BL`, `BR`), `"look"` (where the head turns), `"hands": {"L": [out, ahead, up, open], "R": [...]}`
(where each hand stops, in metres from the hips, relative to the way the body faces), and `"travel": [dir, metres]`
for a stance both feet moved into (Nahanchi's cross steps). The `mark` of each beat is copied into `strikes` in `katas.json`.

### A kata filmed twice, once facing each way (Dec 17 2026)

`"splice": "from:to:turn,..."` in `katas.json` joins parts of the video into one take before the build
(`source/splice_track.py`; turn 180 for the run filmed the other way round). `t0`, `t1` and the marks are then in the
joined take's time; the tool prints the shift for each part. Put the joins at the end of a held position both runs share.
Beats may also carry `"anchor": "L"|"R"` (the foot that stays put), `"twist"` (hip turn, degrees) and three more numbers
on a hand (where its elbow points: out, ahead, up). Stance `cross` is Pinon 1's crossed-leg stance. A kick beat whose move is `crescent-kick` (Pinon 3's step into each wing block) is drawn, not traced: the foot lifts with a bent knee, swings round and comes down on its spot in the next stance, the hips go across with it and the other foot stays put. Such a beat may say how high and wide (`"lift"`, `"arc"`, metres). A hand beat with `"step": <lift>` has its moving foot drawn straight to its new spot the same way (used where the filmed legs crossed).

### Pinon 1-3 and Nahanchi in the game (Dec 17 2026)

Their steps files hold more positions than a student taps, so `katas.json` names the game's kata file too (`"gamekata"`): each tap there lists in `"motion"` the steps it plays, and `make_kata_clips.py --game` cuts one clip per tap from those lists (a clip runs from the hold before its first step to just after its last). `build_kata_game.py --bodies a|b|ab` builds one body or both; `merge_kata_game.py` now adds to the existing sprite list instead of replacing it.
