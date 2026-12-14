"""Dojo Ascent - the living title screen (Claude Code, Dec 3 2026; Jay: "the home screen of the game should be a huge
hook ... make everything look detailed and nice").

A dawn vista in the house look (toon_kit cel shading and outlines): far snowy mountains, a valley with a little
village and sakura trees, the Tower (tower_model.py, the same model the town will use) on its plinth, and a grassy
rise in front with a stone path, lanterns and two sakura trees framing the picture. The sky gradient, glow, petals
and motion are added in the game.

Every layer is rendered on its own, full frame and see-through, so the game can move them apart (parallax) and
light them:

    blender -b -P build_title.py -- --out <dir> [--res 1920] [--samples 8] [--only far,tower] [--preview]

--preview renders everything at once (small) to check the framing. pack_title.py crops and packs the layers.
"""
import bpy, sys, os, math, random, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from toon_kit import *
from tower_model import build_tower
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, default=1920)
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--only", default="")
ap.add_argument("--preview", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
A.out = os.path.abspath(A.out); os.makedirs(A.out, exist_ok=True)

ASPECT = 844 / 390          # a phone held sideways
W = A.res; H = round(W / ASPECT)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; coll = sc.collection
OUT_M = outline_material(); MATS = {}

# ----------------------------------------------------------------------------------------------- camera
CAM_LOC = Vector((0.0, -6.0, 3.4))
CAM_PITCH = 4.7            # degrees up from level
LENS = 26.0
cd = bpy.data.cameras.new("Cam"); cd.lens = LENS; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"; cd.clip_end = 2000
cam = bpy.data.objects.new("Cam", cd); coll.objects.link(cam); sc.camera = cam
cam.location = CAM_LOC; cam.rotation_euler = (math.radians(90 + CAM_PITCH), 0, 0)
PX_PER_UNIT_AT_1 = W / (2 * math.tan(math.atan(18 / LENS)))   # screen pixels per world unit at distance 1

def mat(h, shadow=0.66):
    k = f"{h}{shadow}"
    if k not in MATS: MATS[k] = toon_material("M" + k, h, shadow=shadow)
    return MATS[k]

def emit_mat(h, strength=1.0):
    k = f"E{h}{strength}"
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(h); e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs["Surface"])
    MATS[k] = m; return m

LAYER = ["mid"]
def add(name, bm, hexc, outline=True, glow=False, px=2.2, shadow=0.66):
    """One mesh in the current layer. Outlines are sized by distance so they are about `px` pixels everywhere."""
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(emit_mat(hexc) if glow else mat(hexc, shadow))
    ob = bpy.data.objects.new(f"{LAYER[0]}:{name}", me); coll.objects.link(ob)
    ob["layer"] = LAYER[0]; ob["glow"] = 1 if glow else 0
    for p in me.polygons: p.use_smooth = False
    if outline:
        c = sum((v.co for v in me.vertices), Vector()) / max(1, len(me.vertices))
        dist = max(1.0, (c - CAM_LOC).length)
        hull = add_hull(ob, coll, OUT_M, px * dist / PX_PER_UNIT_AT_1)
        hull["layer"] = LAYER[0]; hull["glow"] = 0; hull["hull"] = 1
    return ob

def tower_add(name, bm, hexc, outline=True, glow=False):
    return add(name, bm, hexc, outline, glow, px=2.4)

# ----------------------------------------------------------------------------------------------- the pieces
def sakura(cx, cy, s, px=2.2, sway_name=None):
    add("trunk", tube((cx, cy, 0), (cx - 0.15 * s, cy, 1.0 * s), 0.2 * s, 0.13 * s, segs=8), "#6b4428", px=px)
    add("br1", tube((cx - 0.15 * s, cy, 0.9 * s), (cx - 0.8 * s, cy, 1.6 * s), 0.1 * s, 0.06 * s, segs=6), "#6b4428", px=px)
    add("br2", tube((cx - 0.15 * s, cy, 0.9 * s), (cx + 0.7 * s, cy - 0.1 * s, 1.55 * s), 0.1 * s, 0.06 * s, segs=6), "#6b4428", px=px)
    blobs = ((0, 0, 1.9, 1.3, 0.95, "#f6c3d6"), (-0.8, 0.1, 1.65, 0.75, 0.6, "#f2b0c8"), (0.85, 0.1, 1.7, 0.75, 0.6, "#f2b0c8"),
             (-0.3, -0.25, 2.4, 0.7, 0.5, "#fbdbe6"), (0.4, -0.3, 2.3, 0.6, 0.45, "#fde7ef"), (0.05, -0.45, 1.5, 0.65, 0.42, "#eea3bf"))
    for k, (dx, dy, z, sx, sz, col) in enumerate(blobs):
        add(f"bl{k}", ellipsoid((cx + dx * s, cy + dy * s, z * s), (sx * s, 0.75 * s, sz * s), segs=24, rings=14), col, k < 3, px=px)
    for k in range(12):
        a = random.uniform(0, 2 * math.pi)
        add(f"dot{k}", ellipsoid((cx + math.cos(a) * 1.15 * s, cy - 0.7 * s, (1.9 + math.sin(a) * 0.75) * s), (0.08 * s, 0.05 * s, 0.08 * s), segs=6, rings=4), "#fff3f7", False)

def pine(cx, cy, s, px=2.0):
    add("ptrunk", tube((cx, cy, 0), (cx + 0.2 * s, cy, 1.8 * s), 0.17 * s, 0.1 * s, segs=6), "#6b4428", px=px)
    for k, (dx, z, sx) in enumerate(((0.0, 1.0, 1.1), (0.35, 1.6, 0.9), (-0.2, 2.15, 0.72), (0.25, 2.6, 0.48))):
        add(f"pad{k}", ellipsoid((cx + dx * s, cy, z * s), (sx * s, 0.8 * s, 0.28 * s), segs=14, rings=6), ("#4f8a4a", "#5f9e55")[k % 2], px=px)

def round_tree(cx, cy, s, px=2.0):
    add("rtrunk", tube((cx, cy, 0), (cx, cy, 1.0 * s), 0.15 * s, 0.1 * s, segs=6), "#7a5232", px=px)
    add("rleaf", ellipsoid((cx, cy, 1.6 * s), (1.0 * s, 0.9 * s, 0.85 * s), segs=14, rings=8), "#6fae5a", px=px)
    add("rleaf2", ellipsoid((cx + 0.4 * s, cy - 0.3 * s, 1.35 * s), (0.55 * s, 0.5 * s, 0.45 * s), segs=10, rings=6), "#5f9e55", px=px)
    add("rleaf3", ellipsoid((cx - 0.3 * s, cy - 0.3 * s, 2.0 * s), (0.5 * s, 0.45 * s, 0.42 * s), segs=10, rings=6), "#86c46c", False)

def house(cx, cy, w, d, h, roof, wall="#efe3c6", px=2.0):
    add("hwall", box((cx, cy, h / 2), (w, d, h)), wall, px=px)
    add("hbeam", box((cx, cy - d / 2 - 0.02, h * 0.55), (w * 1.01, 0.05, 0.12)), "#6b4428", False)
    add("glow_hwin", box((cx - w * 0.22, cy - d / 2 - 0.03, h * 0.5), (w * 0.22, 0.04, h * 0.3)), "#ffe39a", False, True)
    add("hroof", tube((cx, cy, h), (cx, cy, h + h * 0.8), (w * 0.82), 0.08, segs=4, sx=1.0, sy=d / w), roof, px=px)
    add("hridge", box((cx, cy, h + h * 0.04), (w * 1.18, d * 1.18, 0.1)), "#3d4775", False)

def lantern(cx, cy, s, px=2.4):
    add("lbase", box((cx, cy, 0.15 * s), (0.6 * s, 0.6 * s, 0.3 * s)), "#a9a4bc", px=px)
    add("lpost", tube((cx, cy, 0.3 * s), (cx, cy, 1.0 * s), 0.13 * s, 0.11 * s, segs=8), "#b9b4c8", px=px)
    add("lbox", box((cx, cy, 1.25 * s), (0.5 * s, 0.5 * s, 0.44 * s)), "#cfc8ba", px=px)
    add("glow_lpane", box((cx, cy - 0.26 * s, 1.25 * s), (0.28 * s, 0.03 * s, 0.26 * s)), "#ffe39a", False, True)
    add("lroof", tube((cx, cy, 1.47 * s), (cx, cy, 1.8 * s), 0.5 * s, 0.05 * s, segs=4), "#4f5d8f", px=px)

# --- far: snowy mountains in the dawn haze (no outline: they are far away)
LAYER[0] = "far"
for k, (x, y, r, h, col) in enumerate(((-150, 420, 90, 105, "#9a8cc4"), (-60, 470, 110, 140, "#8f80bb"), (40, 440, 85, 95, "#a596cc"),
                                        (130, 480, 120, 150, "#8f80bb"), (230, 430, 95, 110, "#9a8cc4"), (-240, 460, 100, 120, "#a596cc"))):
    add(f"mtn{k}", tube((x, y, -5), (x, y, h), r, 2, segs=7), col, False, shadow=0.8)
    add(f"snow{k}", tube((x, y - 0.5, h * 0.72), (x, y - 0.5, h + 0.6), r * 0.3, 2.5, segs=7), "#f6ecf6", False, shadow=0.85)
for k, (x, y, r, h, col) in enumerate(((-110, 300, 70, 45, "#8aa8b8"), (-10, 320, 80, 55, "#94b2bf"), (100, 300, 75, 48, "#8aa8b8"), (200, 330, 90, 60, "#94b2bf"))):
    add(f"ridge{k}", ellipsoid((x, y, -8), (r, 30, h), segs=14, rings=8), col, False, shadow=0.8)

# --- clouds: three soft cloud banks, each its own sprite so they drift on their own
for k, (x, y, z, s) in enumerate(((-95, 380, 88, 1.0), (40, 400, 112, 1.25), (150, 390, 80, 0.9))):
    LAYER[0] = f"cloud{k}"
    for j, (dx, dz, sx, sz) in enumerate(((0, 0, 22, 7), (-16, -2, 13, 5), (17, -1.5, 14, 5.5), (5, 4, 12, 5), (-6, 3, 9, 4))):
        add(f"c{j}", ellipsoid((x + dx * s, y, z + dz * s), (sx * s, 6 * s, sz * s), segs=14, rings=8), "#ffe6ee" if j % 2 == 0 else "#ffd9e4", False, shadow=0.78)

# --- mid: the valley floor, hills, the village and the tree line around the Tower
LAYER[0] = "mid"
add("ground", box((0, 160, -0.05), (900, 340, 0.1)), "#86b874", False)
for k in range(26):   # patches of lighter and darker grass so the valley is not one flat colour
    x = random.uniform(-60, 60); y = random.uniform(14, 80)
    add(f"patch{k}", ellipsoid((x, y, 0.0), (random.uniform(2, 6), random.uniform(1.5, 4), 0.05), segs=12, rings=3), random.choice(("#7caf6c", "#92c47e", "#7aa96a")), False)
for k, (x, y, r, h, col) in enumerate(((-75, 150, 55, 18, "#7fb27a"), (-20, 175, 50, 22, "#88ba7f"), (45, 160, 60, 20, "#7fb27a"), (110, 185, 55, 24, "#88ba7f"), (-140, 180, 60, 22, "#88ba7f"))):
    add(f"hill{k}", ellipsoid((x, y, -2), (r, 22, h), segs=20, rings=10), col, True, px=1.6, shadow=0.75)
# the path from the front up to the Tower's stairs: flat stone slabs, narrowing with distance
TOWER_AT = (13.9, 44.0, 0.0)
STAIRS_Y = TOWER_AT[1] - 6.0
for k in range(28):
    t = k / 27
    y = 9.0 + t * (STAIRS_Y - 9.0)
    x = 3.0 + (TOWER_AT[0] - 3.0) * t + math.sin(t * 3.0) * 1.6
    add(f"slab{k}", box((x, y, 0.02), (2.2 - t * 0.2, 1.25, 0.08), (0, 0, random.uniform(-6, 6))), random.choice(("#cfc8ba", "#c4bdb0", "#d6cfc2")), True, px=1.6)
# the village: little houses in the valley left of the Tower, and two beyond it
for (x, y, w, d, h, roof) in ((-12, 50, 3.2, 2.4, 1.8, "#4f5d8f"), (-18, 57, 2.8, 2.2, 1.6, "#7a4a3a"), (-7, 62, 3.0, 2.2, 1.7, "#4f5d8f"),
                              (-24, 50, 2.6, 2.0, 1.5, "#4f5d8f"), (-30, 63, 3.4, 2.4, 1.9, "#7a4a3a"), (-38, 54, 3.0, 2.2, 1.7, "#4f5d8f"),
                              (36, 70, 3.0, 2.2, 1.7, "#7a4a3a"), (42, 64, 2.6, 2.0, 1.5, "#4f5d8f")):
    house(x, y, w, d, h, roof)
# trees: sakura, pines and round trees scattered through the valley, never in front of the Tower
k = 0
tries = 0
while k < 24 and tries < 400:
    tries += 1
    x = random.uniform(-50, 55); y = random.uniform(42, 90)
    if 5 < x < 23 and y < 62: continue          # keep the Tower and its path clear
    if abs(x - (3.0 + (TOWER_AT[0] - 3.0) * (y - 9) / (STAIRS_Y - 9))) < 4 and y < STAIRS_Y: continue
    kind = k % 3
    s = random.uniform(1.5, 2.2)
    (sakura if kind == 0 else pine if kind == 1 else round_tree)(x, y, s)
    k += 1

# --- the Tower on its plinth (the hero of the picture)
LAYER[0] = "tower"
TOWER_S = 1.0
info = build_tower(tower_add, center=TOWER_AT, s=TOWER_S)

# --- near: a grassy rise across the bottom, the path's first stones, lanterns, rocks and tufts
LAYER[0] = "near"
for k, (x, y, sx, sz, col) in enumerate(((-10, 10.4, 8.5, 0.9, "#6fa463"), (-2.0, 10.0, 4.0, 0.55, "#79ad6a"), (11.5, 10.8, 7.5, 0.9, "#6fa463"), (19, 11.4, 6, 1.0, "#79ad6a"), (-19, 11.8, 6, 1.1, "#6fa463"))):
    add(f"rise{k}", ellipsoid((x, y, -0.3), (sx, 1.4, sz), segs=20, rings=8), col, True, px=2.4, shadow=0.78)
for k in range(5):
    t = k / 4
    add(f"nslab{k}", box((2.2 + t * 0.7, 8.4 + t * 1.6, 0.05), (1.7, 0.85, 0.1), (0, 0, random.uniform(-8, 8))), random.choice(("#cfc8ba", "#d6cfc2")), True, px=2.4)
lantern(-1.4, 13.5, 1.0)
lantern(7.6, 15.5, 0.95)
for k, (x, y, s) in enumerate(((-7, 11.4, 0.7), (13.5, 11.8, 0.6), (-13, 12.2, 0.9), (17, 13, 0.5))):
    add(f"rock{k}", ellipsoid((x, y, 0.1), (0.9 * s, 0.7 * s, 0.55 * s), segs=7, rings=4), "#a9a4bc", True, px=2.4)
    add(f"moss{k}", ellipsoid((x - 0.1 * s, y - 0.1 * s, 0.45 * s), (0.5 * s, 0.4 * s, 0.15 * s), segs=7, rings=3), "#7caf6c", False)
for k in range(36):
    x = random.uniform(-19, 21); y = random.uniform(9.2, 12.8)
    if abs(x - 2.6) < 2.2: continue
    add(f"tuft{k}", tube((x, y, 0.1), (x + random.uniform(-0.1, 0.1), y, 0.5 + random.uniform(0, 0.3)), 0.16, 0.02, segs=3), random.choice(("#5f9e55", "#86c46c", "#6fae5a")), False)

# --- the two framing sakura trees, each its own sprite so it can sway
TREE_L = (-13.5, 15.5, 2.1)
TREE_R = (17.0, 17.5, 2.6)
LAYER[0] = "treeL"
sakura(*TREE_L, px=2.6)
LAYER[0] = "treeR"
sakura(*TREE_R, px=2.6)

# ----------------------------------------------------------------------------------------------- render
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.samples = A.samples; sc.cycles.use_denoising = False; sc.cycles.device = "CPU"
r_.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
r_.resolution_x, r_.resolution_y = W, H; r_.resolution_percentage = 100
r_.image_settings.file_format = "PNG"; r_.image_settings.color_mode = "RGBA"
sc.cycles.max_bounces = 0; sc.cycles.diffuse_bounces = 0; sc.cycles.transparent_max_bounces = 8
try: r_.threads_mode = "FIXED"; r_.threads = 4         # stay light: other renders share this PC
except Exception: pass

LAYERS = ["far", "cloud0", "cloud1", "cloud2", "mid", "tower", "near", "treeL", "treeR"]
# layers drawn later sit in front of earlier ones; glow layers show only the lit parts, hidden behind whatever covers them
GLOWS = {"tower-glow": ("tower", ["tower", "near", "treeL", "treeR"]), "mid-glow": ("mid", ["mid", "tower", "near", "treeL", "treeR"]),
         "near-glow": ("near", ["near", "treeL", "treeR"])}

def show(layer=None, glow_of=None, covers=()):
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        L = o.get("layer")
        o.is_holdout = False
        if glow_of:
            if L == glow_of and o.get("glow"): o.hide_render = False
            elif L in covers: o.hide_render = False; o.is_holdout = True
            else: o.hide_render = True
        else:
            o.hide_render = (layer is not None and L != layer)

def render(name):
    r_.filepath = os.path.join(A.out, f"{name}.png"); bpy.ops.render.render(write_still=True); print("WROTE", name)

if A.preview:
    show(None); render("preview")
else:
    only = set(filter(None, A.only.split(",")))
    for L in LAYERS:
        if only and L not in only: continue
        show(L); render(L)
    for G_, (src, covers) in GLOWS.items():
        if only and G_ not in only: continue
        show(glow_of=src, covers=covers); render(G_)
    # where the light sits on screen, for the game's glow and rays
    from bpy_extras.object_utils import world_to_camera_view
    import json
    def scr(p):
        v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x, 4), round(1 - v.y, 4)]
    json.dump({"size": [W, H], "light": scr(info["light"]), "door": scr(info["door"]), "top": scr(info["top"]),
               "treeL": scr((TREE_L[0] - 0.1, TREE_L[1], 0)), "treeR": scr((TREE_R[0] - 0.1, TREE_R[1], 0)), "hero": scr((2.7, 10.2, 0.1))},
              open(os.path.join(A.out, "title_meta.json"), "w"), indent=1)
