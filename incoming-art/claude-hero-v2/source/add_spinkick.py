"""Spin kick for the fight hero (Claude, Dec 14; Jay: the Tower's SPIN KICK button should play a real spin kick).

Cuts the spin kick out of kick combo 1 (Jay's own filmed motion, action smooth_kick_1 in
incoming-art/claude-smooth-motion/build/hero_smooth_<body>.blend, frames 213-262 of the 30-a-second action) and makes a
one-shot `spinkick` action on the fight hero: 12 pictures at 24 a second (0.5 s, like `strike`), starting and ending on
the guard (idle frame 1). The turn is played fast and the kick itself at about half the filmed speed-up, so the hit
lands on picture 7 (counting from 0). The hero stays on his spot (the filmed drift is taken out).

    blender -b hero2_stances_a.blend -P add_spinkick.py -- --from <hero_smooth_a.blend> --save <out.blend>
"""
import bpy, sys, json, argparse
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="src", required=True); ap.add_argument("--action", default="smooth_kick_1"); ap.add_argument("--save", required=True)
a = ap.parse_args(argv)

# (source frame, share of the filmed pose; the rest is the guard)
PLAN = [(213, 0.0), (222, 0.75), (231, 1), (238, 1), (244, 1), (249, 1), (251.5, 1), (254, 1), (256.5, 1), (259, 1), (261, 0.7), (262.5, 0.0)]
HIT = 7; FPS = 24
CTRL = ["hips", "chest", "head", "foot_ik.L", "foot_ik.R", "knee_pole.L", "knee_pole.R", "hand_ik.L", "hand_ik.R", "elbow_pole.L", "elbow_pole.R"]

sc = bpy.context.scene; rig = bpy.data.objects["MartialArtistRig"]; pb = rig.pose.bones
with bpy.data.libraries.load(a.src) as (src, dst):
    dst.actions = [a.action]
film = dst.actions[0]

def use(act):
    rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and getattr(act, "slots", None) and rig.animation_data.action_slot is None:
        rig.animation_data.action_slot = act.slots[0]

def pose(act, f):
    use(act); sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
    return {b: pb[b].matrix.copy() for b in CTRL}

guard = pose(bpy.data.actions["idle"], 1)
shots = [pose(film, f) for f, _ in PLAN]
d0 = shots[0]["hips"].translation - guard["hips"].translation; d1 = shots[-1]["hips"].translation - guard["hips"].translation
f0, f1 = PLAN[0][0], PLAN[-1][0]

act = bpy.data.actions["strike"].copy(); act.name = "spinkick"
def curves_of(x):
    if hasattr(x, "fcurves") and len(getattr(x, "fcurves", [])): return list(x.fcurves)
    return [fc for layer in x.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
for fc in curves_of(act):
    v = fc.evaluate(1)
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
    fc.keyframe_points.insert(1, v)
use(act)
for i, ((f, w), shot) in enumerate(zip(PLAN, shots)):
    sc.frame_set(i + 1)
    k = (f - f0) / (f1 - f0); drift = d0.lerp(d1, k); drift.z = 0
    for b in CTRL:
        gl, gr, gs = guard[b].decompose(); sl, sr, ss = shot[b].decompose()
        m = Matrix.LocRotScale(gl.lerp(sl - drift, w), gr.slerp(sr, w), gs)
        pb[b].matrix = m; bpy.context.view_layer.update()
    for b in CTRL:
        pb[b].keyframe_insert("location", frame=i + 1)
        pb[b].keyframe_insert("rotation_quaternion" if pb[b].rotation_mode == "QUATERNION" else "rotation_euler", frame=i + 1)
for fc in curves_of(act):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
act.frame_range = (1, len(PLAN)) if hasattr(act, "use_frame_range") else act.frame_range
if hasattr(act, "use_frame_range"): act.use_frame_range = True; act.frame_start = 1; act.frame_end = len(PLAN)
act["sprite_fps"] = FPS; act["sprite_loop"] = False; act["sprite_tags"] = "impact:%d" % HIT; act["sprite_order"] = 3
act["sprite_info"] = json.dumps({"keyFrames": {"turn": "1-5", "impact": HIT, "land": "9-11"},
    "note": "Spin kick (spinning outside kick, right leg), cut from Jay's filmed kick combo 1: turns the back, looks round, the leg whips across at chest height, lands on the guard. 12 frames = 0.5 s; the hit is frame %d (0.29 s). Played in place" % HIT})
act.use_fake_user = True
bpy.data.actions.remove(film)
bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("SPINKICK saved", a.save, tuple(act.frame_range))
