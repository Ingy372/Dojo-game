"""
Dojo Ascent - art audit batch B13 (Claude Code, Dec 12, 2026): town life creatures.
Replaces the code-drawn birds (apps/client/src/fx/townLife.ts:170-180) and butterflies (townLife.ts:247-257).
The Sensei portrait badge (ui/senseiCalls.ts:127-140) is made by render_badge.py from Jay's staff model.

World creatures use the game camera (render_static.py: orthographic, 35 degrees, 80 px per tile, ground grid rule).
  bird        a small sparrow, facing right (the game flips it with scaleX = -1 for left)
              bird-hop  frames 1-8  (12 fps, loop): crouch, hop, land, peck
              bird-fly  frames 1-6  (16 fps, loop): wings flapping, body level
  butterfly   butterfly-fly frames 1-6 (16 fps, loop), two layers: butterfly-wings (white, tint it in the game)
              under butterfly-body (body, wing tips and spots, never tinted)

    blender -b -P build_b13.py -- --out <abs>/incoming-art/claude-townlife-b13/source/b13.blend
    blender -b <abs>/.../b13.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-townlife-b13/sprites
    blender -b <abs>/.../b13.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-townlife-b13/sprites-2x --ppt 160
"""
import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iconkit
from iconkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
scene = start("TownLifeB13", frames=8, fps=12)
OW = OUTLINE_W
K = 1 / math.sin(math.radians(35))

BROWN, BROWN_D, CREAM, BEAK = "#8a6a4c", "#5e4634", "#efe2c8", "#e9a23b"
INK = "#14121c"


def put(lay, name, bm, color, parent, outline=True, ow=OW, smooth=True, flat=False):
    me = bpy.data.meshes.new(name)
    for f in bm.faces: f.smooth = smooth
    bm.to_mesh(me); bm.free(); me.materials.append(M(color, flat))
    ob = bpy.data.objects.new(name, me); L = layer(lay); L.objects.link(ob)
    obs = [ob] + ([add_hull(ob, L, iconkit.OUTLINE, ow)] if outline else [])
    off = Vector((0, 0, 0)); q = parent          # parts are given in the root's frame: undo the groups' offsets
    while q is not None and q.parent is not None:
        off += Vector(q.location); q = q.parent
    for o in obs:
        for v in o.data.vertices: v.co -= off
    for o in obs: o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0)
    return ob


def xf(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts); return bm


def ground(col, row):
    return Vector((col, -row * K, 0))


# ------------------------------------------------------------------ bird
def bird(lay, col, row, folded=True, lift=0.0):
    root = empty(lay + "_root", loc=ground(col, row))
    body = empty(lay + "_body", root, (0, 0, 0))   # lifted by its keyframes
    put(lay, lay + "_torso", ellipsoid((0, 0, 0.085), (0.088, 0.062, 0.06), rot=(0, -12, 0), segs=20, rings=12), BROWN, body)
    put(lay, lay + "_belly", ellipsoid((0.018, 0, 0.068), (0.066, 0.052, 0.042), rot=(0, -12, 0), segs=20, rings=12), CREAM, body, outline=False)
    put(lay, lay + "_tail", xf(slab([(-0.0, -0.022), (-0.0, 0.022), (-0.075, 0.03), (-0.085, 0.0), (-0.075, -0.03)], 0.012, bevel=0.004), Matrix.Translation((-0.07, 0, 0.1)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(0), 4, "Y")), BROWN_D, body)
    head = empty(lay + "_head", body, (0.07, 0, 0.125))
    put(lay, lay + "_skull", ellipsoid((0.07, 0, 0.128), (0.048, 0.044, 0.046), segs=20, rings=12), BROWN, head)
    put(lay, lay + "_cheek", ellipsoid((0.084, -0.022, 0.118), (0.026, 0.022, 0.02)), CREAM, head, outline=False)
    put(lay, lay + "_beak", tube((0.11, 0, 0.124), (0.152, 0, 0.12), 0.015, 0.002, segs=10), BEAK, head, ow=OW * 0.7)
    for s in (-1, 1):
        put(lay, f"{lay}_eye{s}", ellipsoid((0.094, s * 0.034, 0.138), (0.01, 0.008, 0.011), segs=10, rings=6), INK, head, outline=False, flat=True)
    if folded:
        for s in (-1, 1):
            put(lay, f"{lay}_leg{s}", tube((0.0, s * 0.02, 0.04), (0.005, s * 0.02, 0.0), 0.006, 0.006, segs=6), BEAK, body, outline=False)
    wings = []
    if folded:      # wings closed along the body's sides
        for s in (-1, 1):
            put(lay, f"{lay}_fold{s}", ellipsoid((-0.025, s * 0.052, 0.098), (0.07, 0.014, 0.038), rot=(0, -14, 0), segs=16, rings=8), BROWN_D, body)
            put(lay, f"{lay}_foldtip{s}", ellipsoid((-0.07, s * 0.058, 0.104), (0.03, 0.012, 0.022), rot=(0, -14, 0), segs=12, rings=6), "#4a3628", body, outline=False)
    else:           # open wings that beat (hinged at the shoulders)
        WING = [(0.035, 0.0), (0.03, 0.05), (0.008, 0.1), (-0.025, 0.14), (-0.05, 0.145), (-0.06, 0.12), (-0.05, 0.1), (-0.065, 0.085), (-0.055, 0.06), (-0.065, 0.045), (-0.05, 0.02), (-0.045, 0.0)]
        for s in (-1, 1):
            w = empty(f"{lay}_wing{s}", body, (0.0, s * 0.02, 0.135))
            bm = slab([(x, s * y) for x, y in WING], 0.012, bevel=0.003)
            put(lay, f"{lay}_wingm{s}", xf(bm, Matrix.Translation((0.0, s * 0.02, 0.135)) @ Matrix.Rotation(math.radians(-90), 4, "X")), BROWN_D, w)
            wings.append((s, w))
    return root, body, head, wings


def wing_pose(wings, f, a):
    for s, w in wings:
        kf(w, f, loc=tuple(w.location), rot=(s * a, 0, 0))


TARGETS = iconkit.TARGETS
def target(name, layers, col, row, frames, fps, loop, note, w=0.32, top=0.45, back=0.22, front=0.12):
    TARGETS.append(dict(name=name, layers=layers, rect=[col - w, row - back, col + w, row + front], top=top, anchor=[col, row],
                        frames=frames, fps=fps, loop=loop, group="town", note=note))

# hop loop (wings folded): crouch, hop, peak, land, peck, stand
root, body, head, wings = bird("bird-hop", 2, 2)
for f, z, sx, sz, tilt, hd in ((1, 0, 1, 1, 0, 0), (2, 0, 1.08, 0.86, 0, 0), (3, 0.05, 0.95, 1.08, -6, 0), (4, 0.08, 1, 1, -4, 0), (5, 0.045, 1, 1.03, 0, 0),
                               (6, 0, 1.08, 0.88, 4, 0), (7, 0, 1, 1, 18, 20), (8, 0, 1, 1, 6, 6)):
    kf(body, f, loc=(0, 0, z), rot=(0, tilt, 0), sc=(sx, 1, sz))
target("bird-hop", ["bird-hop"], 2, 2, [1, 8], 12, True, "Sparrow on the ground, facing right: crouch, hop, land, peck (loop). Anchor = the ground under its feet. The game still moves it between hops")
TARGETS.append(dict(TARGETS[-1], name="bird", frames=[1, 1], loop=False, note="Sparrow standing, facing right (still)"))

# fly loop: body raised a little so the wings fit, wings beat
root, body, head, wings = bird("bird-fly", 6, 2, folded=False, lift=0.12)
for f, a, z in ((1, 70, 0.13), (2, 32, 0.125), (3, -18, 0.115), (4, -46, 0.11), (5, -12, 0.115), (6, 38, 0.125)):
    wing_pose(wings, f, a); kf(body, f, loc=(0, 0, z), rot=(0, -8, 0))
target("bird-fly", ["bird-fly"], 6, 2, [1, 6], 16, True, "Sparrow flying, facing right, wings beating (loop). Anchor = the ground point 0.12 tile below the body, same as bird-hop, so swapping the two keeps the bird in place")

# ------------------------------------------------------------------ butterfly
WINGS, BODY = "butterfly-wings", "butterfly-body"
FORE = [(0.008, 0.012), (0.04, 0.07), (0.085, 0.098), (0.122, 0.09), (0.13, 0.055), (0.105, 0.012), (0.05, -0.006)]
HIND = [(0.008, -0.004), (0.06, -0.012), (0.094, -0.045), (0.088, -0.085), (0.055, -0.098), (0.025, -0.075), (0.008, -0.035)]
def smooth(pts, it=2):
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts
def flat(pts, z=0.0, th=0.008, s=1):
    """Wing outline drawn in the x-y plane (seen from above), mirrored for the left side."""
    bm = slab([(s * x, y) for x, y in smooth(pts)], th, bevel=0.002)
    return xf(bm, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(-90), 4, "X"))

broot = empty("bf_root", loc=ground(10, 2) + Vector((0, 0, 0.0)))
broot.rotation_euler = (math.radians(55), 0, 0)
bbody = empty("bf_body", broot)
put(BODY, "bf_thorax", capsule((0, -0.05, 0.004), (0, 0.045, 0.004), 0.013), "#3a2c3a", bbody, ow=OW * 0.8)
put(BODY, "bf_head", ellipsoid((0, 0.064, 0.006), (0.016, 0.016, 0.016)), "#3a2c3a", bbody, ow=OW * 0.8)
for s in (-1, 1):
    put(BODY, f"bf_ant{s}", capsule((s * 0.006, 0.075, 0.008), (s * 0.03, 0.115, 0.012), 0.0035, segs=6), "#3a2c3a", bbody, outline=False)
    put(BODY, f"bf_antb{s}", ellipsoid((s * 0.031, 0.117, 0.012), (0.007, 0.007, 0.007)), "#3a2c3a", bbody, outline=False)
bwings = []
for s in (-1, 1):
    w = empty(f"bf_wing{s}", bbody, (s * 0.008, 0, 0))
    put(WINGS, f"bf_fore{s}", flat(FORE, s=s), "#ffffff", w, ow=OW * 0.9)
    put(WINGS, f"bf_hind{s}", flat(HIND, z=-0.002, s=s), "#ffffff", w, ow=OW * 0.9)
    tip = [(0.085, 0.098), (0.122, 0.09), (0.13, 0.055), (0.112, 0.05), (0.1, 0.075)]
    put(BODY, f"bf_tip{s}", flat(tip, z=0.006, th=0.003, s=s), "#3a2c3a", w, outline=False, flat=True)
    put(BODY, f"bf_dot{s}", xf(ellipsoid((s * 0.06, -0.06, 0.006), (0.009, 0.009, 0.003)), Matrix.Identity(4)), "#3a2c3a", w, outline=False, flat=True)
    put(BODY, f"bf_dot2{s}", xf(ellipsoid((s * 0.09, 0.07, 0.007), (0.009, 0.009, 0.003)), Matrix.Identity(4)), "#ffffff", w, outline=False, flat=True)
    bwings.append((s, w))
for f, a, z in ((1, 8, 0.0), (2, 40, 0.004), (3, 72, 0.008), (4, 48, 0.006), (5, 12, 0.002), (6, -14, -0.002)):
    for s, w in bwings: kf(w, f, loc=tuple(w.location), rot=(0, -s * a, 0))
    kf(bbody, f, loc=(0, 0, z))
TARGETS.append(dict(name="butterfly-fly", layers=[WINGS, BODY], rect=[10 - 0.22, 2 - 0.24, 10 + 0.22, 2 + 0.16], top=0.0, anchor=[10, 2],
                    frames=[1, 6], fps=16, loop=True, group="town",
                    note="Butterfly, back to the camera, wings flapping (loop). Draw butterfly-wings tinted (white art, Phaser tint = wing colour), then "
                         "butterfly-body on top untinted. Anchor = the butterfly's centre"))

save(A.out)
