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
