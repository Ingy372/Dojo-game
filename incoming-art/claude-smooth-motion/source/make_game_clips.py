"""Cuts a smooth technique into the game's tap steps (Claude, Dec 13 2026).

    blender -b build/hero_smooth_a.blend -P make_game_clips.py -- --anim smooth_defense_16 --cuts 1-43,43-72,72-86,86-98

Each step becomes its own action (<anim>_s1, _s2, ...) that plays that span of frames and holds its last picture; the
next step starts on the picture the one before ended on. render_sprites.py then renders them like any other move.
"""
import bpy, sys, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--anim", required=True); ap.add_argument("--cuts", required=True)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
src = bpy.data.actions[A.anim]
for i, span in enumerate(A.cuts.split(","), 1):
    a, b = (int(v) for v in span.split("-")); name = "%s_s%d" % (A.anim, i)
    if name in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[name])
    act = src.copy(); act.name = name; act.use_fake_user = True
    act.frame_range = (a, b); act.use_frame_range = True
    act["sprite_fps"] = int(src["sprite_fps"]); act["sprite_loop"] = False; act["sprite_tags"] = ""; act["sprite_order"] = 900 + i
    act["sprite_info"] = json.dumps({"holdLastFrame": True, "note": "Step %d of %s, from Jay's video" % (i, A.anim), **({"startsFrom": "the end of %s_s%d" % (A.anim, i - 1)} if i > 1 else {})})
    print("clip", name, a, b)
bpy.ops.wm.save_mainfile()
