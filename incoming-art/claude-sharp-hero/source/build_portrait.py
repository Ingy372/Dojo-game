"""Sensei portrait (Dec 12 audit: Street Smarts blows the staff-jay game sprite up 1.45x as Sensei's head-and-shoulders
portrait, which looks blurry). Takes the approved staff_jay.blend (claude-staff, unchanged) and adds what a talking
portrait needs, saved as a NEW file in this folder:

  * a "talk" shape key on Jay's open grin: the lower lip moves down/up (the upper teeth stay), driven by a custom
    property rig["talk"] (no Python drivers, so it renders in background mode);
  * portrait_talk: 24 frames at 12 fps (2 s, the same breathing as npc_idle, played at half speed so the body moves
    exactly like the idle) with the mouth opening and closing like speech, ending closed so it loops;
  * npc_idle gets talk = 0 so the idle keeps the normal grin.

    blender -b incoming-art/claude-staff/source/staff_jay.blend -P build_portrait.py -- --save <out.blend>
"""
import bpy, sys, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--save", required=True)
ap.add_argument("--open", type=float, default=1.25, help="lower lip at most this far down (1 = the grin as modelled)")
ap.add_argument("--shut", type=float, default=0.35, help="lower lip at least this far down")
a = ap.parse_args(argv)

rig = bpy.data.objects["MartialArtistRig"]
grin = bpy.data.objects["grin"]

# ---- the talk shape key: value v moves the lower lip to (1 + (open-1) * v) of the modelled depth
mw3 = grin.matrix_world.to_3x3()
up_local = (mw3.inverted() @ Vector((0, 0, 1))).normalized()
grin.shape_key_add(name="Basis", from_mix=False)
key = grin.shape_key_add(name="talk", from_mix=False)
hs = [v.co.dot(up_local) for v in grin.data.vertices]
top = max(hs)
for v, h in zip(grin.data.vertices, hs):
    d = top - h                                     # how far below the top lip line
    key.data[v.index].co = v.co - up_local * d * (a.open - 1.0)
key.slider_min = -10.0
key.slider_max = 10.0
rig["talk"] = 0.0
fc = key.driver_add("value")
drv = fc.driver
drv.type = "AVERAGE"
var = drv.variables.new()
var.name = "talk"
var.type = "SINGLE_PROP"
var.targets[0].id_type = "OBJECT"
var.targets[0].id = rig
var.targets[0].data_path = '["talk"]'

def talk_value(t):
    """t = 0 (shut) .. 1 (open) -> shape key value."""
    k = a.shut + (a.open - a.shut) * t
    return (k - 1.0) / (a.open - 1.0)

# ---- npc_idle: the grin as modelled (talk = 0 means k = 1)
idle = bpy.data.actions["npc_idle"]
rig.animation_data.action = idle
rig["talk"] = 0.0
rig.keyframe_insert('["talk"]', frame=1)

# ---- portrait_talk: npc_idle at half speed (24 frames, values between the keys averaged, wrapping 12 -> 1)
talk = idle.copy()
talk.name = "portrait_talk"
talk.use_fake_user = True
talk["sprite_fps"] = 12
talk["sprite_loop"] = True
talk["sprite_tags"] = ""
cb = talk.layers[0].strips[0].channelbags[0]
src = {}
for f in list(cb.fcurves):
    if f.data_path == '["talk"]':
        cb.fcurves.remove(f)
        continue
    vals = [f.evaluate(x) for x in range(1, 13)]
    src[(f.data_path, f.array_index)] = (f, vals)
for (dp, ix), (f, vals) in src.items():
    f.keyframe_points.clear()
    for n in range(24):
        i = n // 2
        v = vals[i] if n % 2 == 0 else (vals[i] + vals[(i + 1) % 12]) / 2
        kp = f.keyframe_points.insert(n + 1, v)
        kp.interpolation = "LINEAR"
talk.frame_start, talk.frame_end = 1, 24
talk.use_frame_range = True
rig.animation_data.action = talk
MOUTH = [0.0, 0.55, 1.0, 0.6, 0.15, 0.7, 1.0, 0.45, 0.05, 0.0, 0.6, 0.95,
         0.75, 0.25, 0.7, 1.0, 0.5, 0.1, 0.0, 0.45, 0.85, 0.5, 0.15, 0.0]
for n, t in enumerate(MOUTH):
    rig["talk"] = talk_value(t)
    rig.keyframe_insert('["talk"]', frame=n + 1)
for f in cb.fcurves:
    if f.data_path == '["talk"]':
        for kp in f.keyframe_points:
            kp.interpolation = "CONSTANT"     # one mouth shape per frame
rig.animation_data.action = idle
rig["talk"] = 0.0

# only the two portrait actions are sprite actions in this file
for act in bpy.data.actions:
    if act.name not in ("npc_idle", "portrait_talk") and "sprite_fps" in act:
        del act["sprite_fps"]
bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("PORTRAIT_BUILT", a.save)
