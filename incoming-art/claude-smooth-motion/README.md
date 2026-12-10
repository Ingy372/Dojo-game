# Smooth motion sample (Claude, Dec 10 2026). NOT in the game: waits on Jay

Jay (Dec 10): the hero's kicks, punches and blocks look boxy and jerky; he filmed self-defense #1-15 slowly so the
moves can be mapped from him. He picked "option C": follow his joints in the video, then clean the result up.

**Look at `preview/defense-1-compare.html`**: Self-Defense #1 as the drill art is now beside the version made from
Jay's video, each at its own real speed, with slow motion buttons.

## How it works

1. `source/track_video.py` follows Jay's joints in a video with MediaPipe Pose (free, runs on this PC only, installed in
   `C:\Users\Muth3\dojo-mocap-venv`, outside the repository). **Jay's videos are never copied into the repository.**
2. `source/make_from_track.py` (inside Blender) stands the skeleton upright, smooths the jitter, works out the travel
   from the planted foot and stops planted feet sliding, removes the pauses and speeds the rest up evenly, then scales
   it to the hero's short arms and legs and keys every frame on the same rig the kata and drill moves use (30 fps).
   Hands near the head are placed from the head, because the hero's head is much bigger than his arms are long.
3. `source/preview_stills.py` renders quick white test pictures; `source/make_compare_page.py` builds the review page
   (`--video` adds Jay's video as a third column: that page stays in `build/`, which is not committed).

## What the video showed about #1 (differs from the drill art)

Jay parries with the LEFT open hand across to his right while the feet cross, blocks outward with the RIGHT arm (left
fist to the hip), then turns to face his right and punches left, then right. The drill art uses the left hand for
both the parry and the block and never turns.

## Not done yet

One take, body A only, two test views, not split into tap steps, not tinted, no partner. The sample runs 3.9 s (125
pictures) against 2 s (39 pictures) for the current four steps, so about three times the pictures: the download size
needs deciding before all 15 are made.
