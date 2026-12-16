"""Runs another Blender script (render_sprites.py, hair_pin.py) with the hero kept over the frame's feet point.

    blender -b game_bf1_a.blend -P kata_follow.py -- <curves.json> <script.py> <that script's own arguments>

A whole kata walks out of a sprite frame. On every picture the character's root is moved so its hips are over the
origin, whichever way the root is turned; the game puts the travel back from each step's "rootTrack"
(make_kata_clips.py). (Claude, Dec 16 2026.)
"""
import bpy, sys, json, math
argv = sys.argv[sys.argv.index("--") + 1:]
HIPS = [r["hips"][:2] for r in json.load(open(argv[0]))["frames"]]
def follow(scene, *_):
    root = bpy.data.objects["CHAR_ROOT"]; l, fw = HIPS[max(0, min(len(HIPS) - 1, scene.frame_current - 1))]; th = root.rotation_euler.z; x, y = l, -fw
    root.location.x = -(x * math.cos(th) - y * math.sin(th)); root.location.y = -(x * math.sin(th) + y * math.cos(th))
bpy.app.handlers.frame_change_pre.append(follow)
sys.argv = sys.argv[:sys.argv.index("--") + 1] + argv[2:]
exec(compile(open(argv[1], encoding="utf-8").read(), argv[1], "exec"))
