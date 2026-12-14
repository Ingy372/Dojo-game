"""Hair drawn once and pinned to the head (Claude, Dec 13 2026; test on self-defense #16).

Every hairstyle is fixed rigidly to the head bone, and the house camera has no perspective, so a picture of the hair
at a given head angle is right wherever the head is on screen. Two jobs:

  atlas:  blender -b hero.blend -P hair_pin.py -- atlas --out DIR --name player-a [--layers hair-01,hair-02]
          Draws each hairstyle at every head angle (YAWS turns x PITCHES tips), the body as a holdout so the head and
          shoulders hide what is behind them. One animation per tip ("pin_p0".."pin_pN"), one frame per turn.
  track:  blender -b hero.blend -P hair_pin.py -- track --anims a,b --directions S --json sprites/body-a/player-a.json
          Writes "headTrack" into each animation of an existing sprite JSON: per direction, per frame,
          [x, y, roll in degrees, turn, tip]; x, y = the head's pivot in frame pixels; turn and tip in atlas
          steps, with fractions (2.25 = a quarter of the way from picture 2 to picture 3).

The game (LayeredSprite) blends the four hair pictures around (turn, tip) at x, y turned by the roll.
Head angle = Rz(roll) Rx(tip) Ry(turn) in camera axes (x right, y up, z toward the viewer).
"""
import bpy, sys, os, json, math, argparse
import numpy as np
from mathutils import Vector, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view

YAW_STEP = 3; YAWS = 360 // YAW_STEP
PITCH0, PITCH_STEP, PITCHES = 14, 4, 11           # tips 14..54 degrees; steps this fine so the hair never visibly jumps (Jay, Dec 13: 6 x 8 degree steps were "a little jumpy") (measured range in the filmed moves: 19..52)
PIN = 144; PIN_H = 192; PIN_AX, PIN_AY = 72, 100  # atlas frame (tall: long hair hangs low) and the head pivot's pixel in it
PPT = 120.0                                       # pixels per tile, as the drill renders (192 / 1.6)
ELEV = 35.0
DIRS = {"N": 180, "NE": 135, "E": 90, "SE": 45, "S": 0, "SW": -45, "W": -90, "NW": -135}

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser(); ap.add_argument("job"); ap.add_argument("--out"); ap.add_argument("--name", default="player-a")
ap.add_argument("--layers", default=""); ap.add_argument("--anims", default=""); ap.add_argument("--directions", default="S")
ap.add_argument("--json"); ap.add_argument("--size", type=int, default=192); ap.add_argument("--height", type=int, default=240)
ap.add_argument("--anchor-y", type=float, default=0.856); ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--yaws", default=""); ap.add_argument("--pitches", default="")
A = ap.parse_args(argv)
scene = bpy.context.scene
root = bpy.data.objects["CHAR_ROOT"]
rig = [o for o in root.children_recursive if o.type == "ARMATURE"][0]
HB = rig.pose.bones["head"]
CAM_R = Euler((math.radians(90 - ELEV), 0, 0), "XYZ").to_matrix()
RZ = lambda a: Matrix.Rotation(a, 3, "Z"); RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y")

def setup(w, h):
    r = scene.render; r.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = A.samples
    scene.cycles.use_denoising = False; scene.cycles.use_adaptive_sampling = False; scene.cycles.max_bounces = 0
    scene.cycles.transparent_max_bounces = 16; scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; scene.cycles.filter_width = 1.2
    r.film_transparent = True; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1; r.use_border = False
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"; scene.view_settings.look = "None"; scene.view_settings.exposure = 0; scene.view_settings.gamma = 1
    scene.world = scene.world or bpy.data.worlds.new("World"); scene.world.use_nodes = False; scene.world.color = (0, 0, 0)
    old = bpy.data.objects.get("SPRITE_CAM")
    if old: bpy.data.objects.remove(old, do_unlink=True)
    for ob in list(scene.objects):
        if ob.type == "LIGHT": ob.hide_render = True
    cd = bpy.data.cameras.new("SPRITE_CAM"); cd.type = "ORTHO"; cd.ortho_scale = w / PPT; cd.sensor_fit = "HORIZONTAL"; cd.clip_start, cd.clip_end = 0.1, 100
    cam = bpy.data.objects.new("SPRITE_CAM", cd); scene.collection.objects.link(cam)
    cam.rotation_euler = Euler((math.radians(90 - ELEV), 0, 0), "XYZ"); scene.camera = cam
    return cam

def aim(cam, world_pt, px, py, w, h):
    """Moves the camera so world_pt lands on pixel (px, py) (from the top-left)."""
    right = CAM_R @ Vector((1, 0, 0)); up = CAM_R @ Vector((0, 1, 0)); fwd = CAM_R @ Vector((0, 0, -1))
    centre = world_pt - right * ((px - w / 2) / PPT) + up * ((py - h / 2) / PPT)
    cam.location = centre - fwd * 20
    bpy.context.view_layer.update()

def head_world():
    M = rig.matrix_world @ HB.matrix
    return M.to_translation(), M.to_3x3().normalized()

def split(Rw):
    """World head rotation -> (roll, tip, turn) with Rc = Rz(roll) Rx(tip) Ry(turn)."""
    Rc = CAM_R.inverted() @ Rw
    roll = math.atan2(-Rc[0][1], Rc[1][1])
    M = RZ(-roll) @ Rc
    return roll, math.atan2(M[2][1], M[1][1]), math.atan2(M[0][2], M[0][0])

def layers_all():
    out = []
    for lc in bpy.context.view_layer.layer_collection.children:
        c = lc.collection
        if c.name.startswith("L_"):
            out.append(dict(name=c.name[2:], lc=lc, order=int(c.get("sprite_order", len(out))), overlay=bool(c.get("sprite_overlay", False)), group=c.get("sprite_group")))
    return sorted(out, key=lambda l: l["order"])

def activate(all_layers, active):                 # as render_sprites.set_active_layer
    for l in all_layers:
        on = l is active
        l["lc"].holdout = not on
        l["lc"].collection.hide_render = (l["overlay"] and not active["overlay"] and not on)
        if l["group"] and not on: l["lc"].collection.hide_render = True
        if active["group"] and l["overlay"] and not on: l["lc"].collection.hide_render = True

def load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False); w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(px); bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1]

def save_rgba(arr, path):
    h, w, _ = arr.shape; img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True); img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)

if A.job == "atlas":
    out = os.path.abspath(A.out); tmp = os.path.join(out, "frames"); os.makedirs(tmp, exist_ok=True)
    cam = setup(PIN, PIN_H)
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    allL = layers_all(); want = [x for x in A.layers.split(",") if x]
    hairs = [l for l in allL if l["name"].startswith("hair-") and (not want or l["name"] in want)]
    yaws = [int(v) for v in A.yaws.split(",")] if A.yaws else list(range(YAWS))
    pitches = [int(v) for v in A.pitches.split(",")] if A.pitches else list(range(PITCHES))
    rot0 = root.rotation_euler.copy(); rest = HB.matrix.copy()
    _, R_rest = head_world(); _, _, yaw_rest = split(R_rest)
    edge = 0
    meta = dict(character=A.name, frameWidth=PIN, frameHeight=PIN_H, anchor=dict(x=PIN_AX, y=PIN_AY), pixelsPerTile=PPT, directions=["S"],
                layers=[dict(name=l["name"], order=l["order"], tint=True, optional=True, group=l["group"]) for l in hairs], animations={},
                hairPin=dict(yawStepDeg=YAW_STEP, yaws=YAWS, pitch0Deg=PITCH0, pitchStepDeg=PITCH_STEP, pitches=PITCHES,
                             note="pin_p<tip>: frame = turn index. Head angle = Rz(roll) Rx(tip) Ry(turn) in camera axes."))
    for pi in pitches:
        tip = math.radians(PITCH0 + pi * PITCH_STEP)
        for yi in yaws:
            turn = math.radians(yi * YAW_STEP)
            # the body turns with the head (as it mostly does), then the head takes the exact angle
            root.rotation_euler = Euler((rot0.x, rot0.y, turn - yaw_rest), "XYZ"); HB.matrix = rest
            bpy.context.view_layer.update()
            Rw = CAM_R @ RX(tip) @ RY(turn)
            pos, _ = head_world()
            HB.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(pos) @ Rw.to_4x4())
            bpy.context.view_layer.update()
            pos, Rnow = head_world(); r_, t_, y_ = split(Rnow)
            assert abs(r_) < 1e-3 and abs(t_ - tip) < 1e-3, (r_, t_, tip)
            aim(cam, pos, PIN_AX, PIN_AY, PIN, PIN_H)
            for l in hairs:
                activate(allL, l)
                scene.render.filepath = os.path.join(tmp, l["name"], "p%d_%03d.png" % (pi, yi))
                bpy.ops.render.render(write_still=True)
        print("[hair_pin] tip", pi, "done", flush=True)
    for pi in pitches:
        sheets = {}
        for l in hairs:
            sheet = np.zeros((PIN_H, PIN * len(yaws), 4), dtype=np.float32)
            for k, yi in enumerate(yaws):
                px = load_rgba(os.path.join(tmp, l["name"], "p%d_%03d.png" % (pi, yi))); px[px[..., 3] < 0.5 / 255] = 0
                a = px[..., 3]; edge = max(edge, float(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())))
                sheet[:, k * PIN:(k + 1) * PIN] = px
            fn = "%s_%s_pin_p%d.png" % (A.name, l["name"], pi); save_rgba(sheet, os.path.join(out, fn)); sheets[l["name"]] = fn
        meta["animations"]["pin_p%d" % pi] = dict(frames=len(yaws), fps=1, durationSec=len(yaws), loop=False, tags={}, sheets=sheets)
    json.dump(meta, open(os.path.join(out, A.name + ".json"), "w", newline="\n"), indent=2)
    print("[hair_pin] atlas done; hair touching the frame edge (should be 0):", round(edge, 3))

if A.job == "track":
    cam = setup(A.size, A.height)
    up = CAM_R @ Vector((0, 1, 0)); H = A.height
    zt = (A.anchor_y - 0.5) * (A.size / PPT) * (H / A.size) / up.z
    cam.location = Vector((0, 0, zt)) - (CAM_R @ Vector((0, 0, -1))) * 20; bpy.context.view_layer.update()
    meta = json.load(open(A.json)); rot0 = root.rotation_euler.copy(); dirs = A.directions.split(",")
    assert dirs == meta["directions"], (dirs, meta["directions"])
    for name in A.anims.split(","):
        act = bpy.data.actions[name]; rig.animation_data.action = act
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); rows = []
        for d in dirs:
            root.rotation_euler = Euler((rot0.x, rot0.y, math.radians(DIRS[d])), "XYZ"); row = []
            for f in range(f0, f1 + 1):
                scene.frame_set(f); pos, Rw = head_world(); roll, tip, turn = split(Rw)
                p = world_to_camera_view(scene, cam, pos)
                # turn and tip as fractions of a step: the game blends the neighbouring pictures, so the hair never
                # snaps from one to the next (Jay, Dec 14: whole steps "visibly twitch", even at 3 x 4 degrees)
                yi = round((math.degrees(turn) / YAW_STEP) % YAWS, 3)
                pi = round(min(PITCHES - 1, max(0, (math.degrees(tip) - PITCH0) / PITCH_STEP)), 3)
                row.append([round(p.x * A.size, 2), round((1 - p.y) * H, 2), round(math.degrees(roll), 2), yi, pi])
            rows.append(row)
        assert len(rows[0]) == meta["animations"][name]["frames"]
        meta["animations"][name]["headTrack"] = rows
        print("[hair_pin] track", name, len(rows[0]), rows[0][0], rows[0][-1])
    root.rotation_euler = rot0
    meta["hairPinFrame"] = dict(width=PIN, height=PIN_H, anchor=dict(x=PIN_AX, y=PIN_AY))
    json.dump(meta, open(A.json, "w", newline="\n"), indent=2)
