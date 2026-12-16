"""Cuts a whole mapped kata into the game's tap steps, one per move (Claude, Dec 16 2026; a test for Jay).

    blender -b build/kata/game_bf1_a.blend -P make_kata_clips.py -- --anim mapped_bf1 --curves build/kata/game_bf1_a_curves.json [--dir N]

The curves file (make_from_track.py --dump) lists the pictures each move lands on and is held to ("holds"). Step k
runs from the last held picture of the move before (picture 1 for the first move) to three pictures after its own move
lands, and holds its last picture. The pictures in between, where the hero only stands still, are left out, so the
motion starts the moment the move is tapped.

A kata walks over the floor and a sprite frame is small, so the hero is drawn with its hips kept over the frame's feet
point (kata_follow.py) and each step carries "rootTrack": per picture, how far (frame pixels: right, down) the game
must shift the sprite so the hero is where it really is on the floor, measured from the kata's first picture.
"""
import bpy, sys, json, math, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--anim", required=True); ap.add_argument("--curves", required=True); ap.add_argument("--dir", default="N")
ap.add_argument("--ppt", type=float, default=120.0); ap.add_argument("--elev", type=float, default=35.0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
C = json.load(open(A.curves)); hips = [r["hips"][:2] for r in C["frames"]]; holds = C["holds"]
th = math.radians({"N": 180, "S": 0}[A.dir])
def shift(f):                                            # frame f (from 1) -> sprite shift in frame pixels
    l, fw = hips[f - 1][0] - hips[0][0], hips[f - 1][1] - hips[0][1]; x, y = l, -fw
    wx, wy = x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)
    return [round(wx * A.ppt, 2), round(-wy * A.ppt * math.sin(math.radians(A.elev)), 2)]
src = bpy.data.actions[A.anim]; prev = 1; names = []
for i, (F, H) in enumerate(holds, 1):
    a, b = prev, min(F + 3, H); name = "%s_s%d" % (A.anim, i)
    if name in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[name])
    act = src.copy(); act.name = name; act.use_fake_user = True; act.frame_range = (a, b); act.use_frame_range = True
    act["sprite_fps"] = int(src["sprite_fps"]); act["sprite_loop"] = False; act["sprite_tags"] = ""; act["sprite_order"] = 900 + i
    act["sprite_info"] = json.dumps({"holdLastFrame": True, "note": "Move %d of %s, from Jay's video" % (i, A.anim), "rootTrack": [shift(f) for f in range(a, b + 1)]})
    print("clip", name, a, b); prev = H; names.append(name)
bpy.ops.wm.save_mainfile()
print("CLIPS " + ",".join(names))
