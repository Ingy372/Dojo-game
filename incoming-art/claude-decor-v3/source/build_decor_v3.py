"""Home Dojo decorations v3 (Claude, Dec 13; from docs/dojo-trophies-decor-ideas.md, Jay: "its all going to get complete").
Batch 1: the three Tower find sets (Tower Path, Sunrise Garden, Ember Kitchens) and six pieces of training gear.
Same game camera, grid and static renderer as decor v2; rendered at 80 and at 160 px per tile (the sharp copy).

    blender -b -P build_decor_v3.py -- --out decor_v3.blend
    blender -b decor_v3.blend -P ../../tools/render_static.py -- --out ../sprites
    blender -b decor_v3.blend -P ../../tools/render_static.py -- --out ../sprites-2x --ppt 160
"""
import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "claude-hero-v2", "source"))
from toon_kit import outline_material, add_hull, ellipsoid, tube, box  # noqa: E402
from hero_shading import glossy  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
A = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
K = 1 / math.sin(math.radians(35))
OUTLINE = outline_material()
OW = 0.02
WF = 1.0


def grid(c, r, z=0.0):
    return Vector((c, -r * K, z))


def M(hex_color, rim=0.2, glow=0.0, flat=False):
    return glossy(f"d_{hex_color}_{rim}_{glow}_{flat}", hex_color, rim=rim, glow=glow, flat=flat)


COLL = {}


def layer(name):
    if name not in COLL:
        c = bpy.data.collections.new("L_" + name)
        scene.collection.children.link(c)
        COLL[name] = c
    return COLL[name]


def put(lay, name, bm, mat, outline=True, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat if not isinstance(mat, str) else M(mat))
    ob = bpy.data.objects.new(name, me)
    layer(lay).objects.link(ob)
    if outline:
        add_hull(ob, layer(lay), OUTLINE, OW)
    return ob


n = [0]


def nm(lay):
    n[0] += 1
    return f"{lay}_{n[0]}"


def B(lay, c, s, mat, rot=(0, 0, 0), bevel=0.0, outline=True):
    return put(lay, nm(lay), box(c, s, rot=rot, bevel=bevel), mat, outline, smooth=bevel > 0)


def E(lay, c, s, mat, rot=(0, 0, 0), outline=True, segs=18, rings=12):
    return put(lay, nm(lay), ellipsoid(c, s, rot=rot, segs=segs, rings=rings), mat, outline)


def T(lay, p0, p1, r0, r1, mat, segs=16, outline=True, sx=1, sy=1):
    return put(lay, nm(lay), tube(p0, p1, r0, r1, segs=segs, sx=sx, sy=sy), mat, outline)


def cone(lay, base, h, r, mat, segs=8, rot=None, outline=True, r2=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r2, depth=h)
    m = Matrix.Translation(base + Vector((0, 0, h / 2)))
    if rot:
        m = Matrix.Translation(base) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4() @ Matrix.Translation((0, 0, h / 2))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return put(lay, nm(lay), bm, mat, outline, smooth=False)


def ring(lay, c, R, r, mat, segs=24, outline=False, scale_y=1.0):
    bm = bmesh.new()
    for i in range(segs):
        t = i / segs * math.tau
        p = c + Vector((math.cos(t) * R, math.sin(t) * R * scale_y, 0))
        e = ellipsoid(p, (r, r, r), segs=8, rings=6)
        me = bpy.data.meshes.new("tmp")
        e.to_mesh(me)
        e.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return put(lay, nm(lay), bm, mat, outline)


TARGETS = []


def emit(name, w, h, place, top, info):
    if place == "wall":
        TARGETS.append(dict(name=name, layers=[name], rect=[0, 0, w, 1], top=top, anchor=[w / 2, 1], footprint=[w, h], place="wall",
                            group="decor-v3", info=info, note="wall item: anchorPx = bottom-centre of its top-wall cell"))
    else:
        TARGETS.append(dict(name=name, layers=[name], rect=[-0.15, 0, w + 0.15, h + 0.12], top=top, anchor=[w / 2, h], footprint=[w, h],
                            place="floor", group="decor-v3", info=info, note="anchorPx = bottom-centre of the footprint"))


WOOD_D, WOOD, WOOD_L = "#6b4428", "#a46e40", "#d0a06a"
GOLD, RED, JADE, STONE, STONE_D = "#f2c14e", "#d23a32", "#56c48e", "#c9c2b2", "#98917f"




def _star(c, r, depth=0.02):
    bm = bmesh.new()
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((c.x + math.cos(a) * rr, c.z + math.sin(a) * rr))
    front = [bm.verts.new((px, c.y - depth / 2, pz)) for px, pz in pts]
    back = [bm.verts.new((px, c.y + depth / 2, pz)) for px, pz in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((front[i], front[j], back[j], back[i]))
    return bm



V = Vector
MOSS, LEAF, LEAF_D, COPPER, IRON, CREAM, TERRA = "#6fae4c", "#5cb85a", "#3f8f45", "#d98a4a", "#3a3640", "#fbf2dc", "#c9683f"


def rnd(i, k=1.0):
    """a steady 'random' number in -k..k for piece i (no real randomness: the same picture every build)"""
    return k * (((i * 7919 + 104729) % 1000) / 500 - 1)


def flower(lay, p, col, r=0.035, centre="#ffd75a"):
    for k in range(5):
        a = k / 5 * math.tau
        E(lay, p + V((math.cos(a) * r, 0, math.sin(a) * r)), (r * 0.62, r * 0.3, r * 0.62), col, outline=False, segs=8, rings=6)
    E(lay, p + V((0, -r * 0.3, 0)), (r * 0.42, r * 0.3, r * 0.42), centre, outline=False, segs=8, rings=6)


def bush(lay, c, pts, col=LEAF, col2=LEAF_D):
    for i, (x, y, z, s) in enumerate(pts):
        E(lay, c + V((x, y, z)), (s, s * 0.9, s * 0.85), col if i % 3 else col2)


def planks(lay, c, w, d, h, n, col=WOOD, col2=WOOD_L):
    """a face made of n upright planks"""
    for i in range(n):
        x = c.x - w / 2 + (i + 0.5) * w / n
        B(lay, V((x, c.y, c.z)), (w / n - 0.008, d, h), col if i % 2 else col2, bevel=0.008)


def arc(lay, pts, r, mat, segs=6, outline=False):
    for a, b in zip(pts, pts[1:]):
        T(lay, a, b, r, r, mat, segs=segs, outline=outline)


# =============================================================== TOWER PATH (White)
def mossy_stone(lay):
    c = grid(0.5, 0.55)
    E(lay, c + V((-0.08, 0.02, 0.2)), (0.3, 0.26, 0.24), STONE_D, rot=(0, 8, 10))
    E(lay, c + V((0.2, -0.08, 0.12)), (0.18, 0.16, 0.14), STONE, rot=(0, -10, 0))
    E(lay, c + V((-0.28, -0.12, 0.07)), (0.11, 0.1, 0.08), STONE)
    E(lay, c + V((-0.1, 0.0, 0.36)), (0.24, 0.2, 0.1), MOSS, rot=(0, 8, 10))
    E(lay, c + V((-0.24, -0.02, 0.3)), (0.1, 0.12, 0.08), "#5a9a40", rot=(0, 30, 0))
    E(lay, c + V((0.2, -0.07, 0.22)), (0.13, 0.11, 0.05), MOSS)
    for i, (x, z) in enumerate(((-0.02, 0.44), (-0.18, 0.42), (0.22, 0.28))):
        flower(lay, c + V((x, -0.16, z)), "#ffffff" if i != 1 else "#ffd0e4", 0.03)
    for i in range(5):
        cone(lay, c + V((0.33 + rnd(i, 0.04), -0.14 + rnd(i + 3, 0.03), 0)), 0.12 + rnd(i + 5, 0.03), 0.012, LEAF, segs=4, rot=(rnd(i, 14), rnd(i + 1, 14), 0), outline=False)


def path_lantern(lay):
    c = grid(0.5, 0.55)
    E(lay, c + V((0, 0, 0.05)), (0.2, 0.18, 0.07), STONE_D)
    T(lay, c + V((-0.08, 0, 0.05)), c + V((-0.08, 0, 1.2)), 0.04, 0.035, WOOD_D)
    T(lay, c + V((-0.08, 0, 1.1)), c + V((0.2, 0, 1.18)), 0.028, 0.024, WOOD_D)
    T(lay, c + V((-0.08, 0, 0.9)), c + V((0.08, 0, 1.13)), 0.018, 0.018, WOOD)
    E(lay, c + V((-0.08, 0, 1.22)), (0.05, 0.05, 0.04), WOOD)
    L = c + V((0.2, 0, 0.86))
    T(lay, c + V((0.2, 0, 1.16)), L + V((0, 0, 0.17)), 0.008, 0.008, IRON, outline=False)
    cone(lay, L + V((0, 0, 0.11)), 0.09, 0.15, "#4a3a34", segs=4, rot=(0, 0, 45))
    B(lay, L, (0.17, 0.17, 0.22), M("#ffe9a8", glow=0.95), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(lay, L + V((sx * 0.085, sy * 0.085, 0)), (0.018, 0.018, 0.24), "#4a3a34", outline=False)
    B(lay, L + V((0, -0.087, 0)), (0.17, 0.006, 0.016), "#4a3a34", outline=False)
    B(lay, L + V((0, 0, -0.12)), (0.2, 0.2, 0.03), "#4a3a34")
    T(lay, L + V((0, 0, -0.13)), L + V((0, 0, -0.24)), 0.012, 0.0, RED, outline=False)
    E(lay, c + V((0.12, -0.1, 0.03)), (0.08, 0.06, 0.035), MOSS, outline=False)


def flower_pot(lay):
    c = grid(0.5, 0.55)
    T(lay, c + V((0, 0, 0)), c + V((0, 0, 0.3)), 0.15, 0.21, TERRA, segs=20)
    T(lay, c + V((0, 0, 0.28)), c + V((0, 0, 0.36)), 0.235, 0.235, "#d97a4e", segs=20)
    E(lay, c + V((0, 0, 0.355)), (0.2, 0.2, 0.03), "#5a3d2a", outline=False)
    T(lay, c + V((0, 0, 0.12)), c + V((0, 0, 0.15)), 0.186, 0.192, "#f6e3c0", segs=20, outline=False)
    stems = ((-0.12, 0.66, "#ff6f91"), (0.02, 0.82, "#ffd24a"), (0.14, 0.62, "#ff8a3d"), (-0.03, 0.56, "#c58af9"), (0.09, 0.74, "#ffffff"))
    for i, (x, z, col) in enumerate(stems):
        T(lay, c + V((x * 0.3, 0, 0.35)), c + V((x, 0, z)), 0.012, 0.01, LEAF_D, outline=False)
        E(lay, c + V((x * 0.7 + 0.05 * (1 if i % 2 else -1), 0, 0.4 + (z - 0.4) * 0.5)), (0.07, 0.02, 0.03), LEAF, rot=(0, 30 * (1 if i % 2 else -1), 0))
        flower(lay, c + V((x, -0.03, z)), col, 0.055)
    for sx in (-1, 1):
        E(lay, c + V((sx * 0.2, -0.02, 0.42)), (0.11, 0.03, 0.045), LEAF, rot=(0, sx * 25, 0))


def pillar_piece(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0, 0.06)), (0.58, 0.5, 0.12), STONE_D, bevel=0.02)
    B(lay, c + V((0, 0, 0.155)), (0.48, 0.42, 0.07), STONE, bevel=0.02)
    T(lay, c + V((0, 0, 0.19)), c + V((0, 0, 0.78)), 0.17, 0.155, STONE, segs=20)
    for k in range(10):
        a = k / 10 * math.tau
        T(lay, c + V((math.cos(a) * 0.165, math.sin(a) * 0.165, 0.22)), c + V((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.76)), 0.014, 0.014, STONE_D, segs=6, outline=False)
    T(lay, c + V((0, 0, 0.76)), c + V((0.03, 0, 0.9)), 0.16, 0.13, STONE, segs=7)        # the broken top
    E(lay, c + V((0.05, 0, 0.9)), (0.12, 0.11, 0.035), STONE_D, rot=(0, 14, 0), outline=False)
    E(lay, c + V((0.3, -0.16, 0.06)), (0.11, 0.09, 0.06), STONE, rot=(0, 0, 30))           # a fallen chunk
    for i in range(9):                                                                # ivy winding up
        a = i * 0.75 + 2.6
        p = c + V((math.cos(a) * 0.175, math.sin(a) * 0.175, 0.2 + i * 0.065))
        E(lay, p, (0.05, 0.03, 0.04), LEAF if i % 2 else LEAF_D, rot=(0, rnd(i, 40), math.degrees(a)), outline=i % 2 == 0)
    E(lay, c + V((-0.04, 0.0, 0.93)), (0.09, 0.08, 0.04), MOSS)


def hedge_planter(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0, 0.14)), (0.7, 0.4, 0.26), WOOD_D)
    planks(lay, c + V((0, -0.2, 0.15)), 0.72, 0.03, 0.3, 5)
    B(lay, c + V((0, 0, 0.3)), (0.78, 0.46, 0.04), WOOD_D, bevel=0.01)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.34, -0.2, 0.02)), (0.07, 0.07, 0.05), WOOD_D)
    bush(lay, c, ((-0.22, 0, 0.5, 0.2), (0.0, 0.02, 0.56, 0.24), (0.22, 0, 0.5, 0.2), (-0.1, -0.08, 0.46, 0.16), (0.12, -0.08, 0.46, 0.16), (0.02, 0.0, 0.7, 0.15)))
    for i, (x, z) in enumerate(((-0.26, 0.56), (-0.08, 0.68), (0.1, 0.52), (0.27, 0.6), (0.02, 0.5), (-0.18, 0.44))):
        flower(lay, c + V((x, -0.22, z)), "#ffffff" if i % 2 else "#ffe27a", 0.028)


def stone_bench(lay):
    c = grid(1.0, 0.55)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.6, 0, 0.16)), (0.2, 0.38, 0.32), STONE_D, bevel=0.03)
        E(lay, c + V((sx * 0.6, -0.2, 0.16)), (0.06, 0.015, 0.09), STONE, outline=False)
    B(lay, c + V((0, 0, 0.37)), (1.62, 0.46, 0.11), STONE, bevel=0.03)
    E(lay, c + V((-0.55, -0.04, 0.43)), (0.2, 0.14, 0.03), MOSS, outline=False)
    E(lay, c + V((0.66, 0.08, 0.43)), (0.12, 0.1, 0.03), MOSS, outline=False)
    E(lay, c + V((-0.74, -0.2, 0.33)), (0.07, 0.04, 0.1), MOSS, outline=False)
    E(lay, c + V((0.3, -0.05, 0.47)), (0.17, 0.13, 0.05), "#c9483f")                       # a cushion someone left
    E(lay, c + V((0.3, -0.05, 0.505)), (0.03, 0.03, 0.012), GOLD, outline=False)
    for i in range(4):
        cone(lay, c + V((-0.78 + rnd(i, 0.03), -0.24 + rnd(i + 2, 0.02), 0)), 0.13, 0.012, LEAF, segs=4, rot=(rnd(i, 15), rnd(i + 1, 15), 0), outline=False)


# =============================================================== SUNRISE GARDEN (Yellow)
YARN = ("#ffcf3f", "#ff8a5c", "#ff6f91", "#7fd3c1", "#b79cf0")
YARN_D = ("#d9a520", "#d9663c", "#d94a6f", "#55ad9a", "#9076d0")


def spool_stool(lay):
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.06)), 0.3, 0.3, WOOD, segs=24)
    T(lay, c + V((0, 0, 0.06)), c + V((0, 0, 0.4)), 0.2, 0.2, YARN[0], segs=22)              # the thread wound on it
    for k in range(8):
        z = 0.06 + (k + 0.5) / 8 * 0.34
        T(lay, c + V((0, 0, z - 0.004)), c + V((0, 0, z + 0.004)), 0.2025, 0.2025, YARN_D[0], segs=22, outline=False)
    T(lay, c + V((0, 0, 0.4)), c + V((0, 0, 0.46)), 0.3, 0.3, WOOD, segs=24)
    T(lay, c + V((0, 0, 0.455)), c + V((0, 0, 0.462)), 0.25, 0.25, WOOD_L, segs=24, outline=False)
    E(lay, c + V((0, 0, 0.5)), (0.24, 0.24, 0.07), "#ff8a5c", segs=24)
    E(lay, c + V((0, 0, 0.565)), (0.035, 0.035, 0.015), CREAM, outline=False)
    arc(lay, [c + V(p) for p in ((0.19, -0.06, 0.2), (0.3, -0.16, 0.05), (0.36, -0.2, 0.012), (0.3, -0.27, 0.012), (0.2, -0.3, 0.012))], 0.012, YARN[0])   # a loose end


def woven_hanging(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.04
    T(lay, V((x - 0.4, y, 1.36)), V((x + 0.4, y, 1.36)), 0.025, 0.025, WOOD_D)
    for sx in (-1, 1):
        E(lay, V((x + sx * 0.41, y, 1.36)), (0.04, 0.04, 0.04), GOLD)
    B(lay, V((x, y, 1.0)), (0.66, 0.02, 0.66), "#7a4a2a")
    cols = ("#ffe9a8", "#ffcf3f", "#ffa94a", "#ff8a5c", "#f2647a", "#b96ad9")
    for i, col in enumerate(cols):
        z = 1.3 - i * 0.105
        B(lay, V((x, y - 0.012, z - 0.05)), (0.64, 0.02, 0.1), M(col, rim=0.1), outline=False)
        if i in (0, 5):
            for k in range(8):
                B(lay, V((x - 0.28 + k * 0.08, y - 0.024, z - 0.05)), (0.03, 0.004, 0.03), M("#ffffff" if i else "#7a4a2a", flat=True), rot=(0, 45, 0), outline=False)
    E(lay, V((x, y - 0.026, 0.99)), (0.14, 0.006, 0.14), M("#fff3c0", glow=0.6), outline=False, segs=24)     # the woven sun
    for k in range(12):
        a = k / 12 * math.tau
        B(lay, V((x + math.cos(a) * 0.2, y - 0.026, 0.99 + math.sin(a) * 0.2)), (0.05, 0.004, 0.018), M("#fff3c0", flat=True), rot=(0, -math.degrees(a), 0), outline=False)
    for k in range(13):
        T(lay, V((x - 0.3 + k * 0.05, y - 0.01, 0.68)), V((x - 0.3 + k * 0.05, y - 0.01, 0.56 - 0.03 * (k % 2))), 0.01, 0.006, cols[k % 6], outline=False, segs=6)


def sunrise_window(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.03
    c = V((x, y, 1.0))
    T(lay, c + V((0, 0.02, 0)), c + V((0, -0.02, 0)), 0.42, 0.42, WOOD_D, segs=32)
    T(lay, c + V((0, -0.021, 0)), c + V((0, -0.026, 0)), 0.35, 0.35, M("#ffb87a", glow=0.5, flat=True), segs=32, outline=False)     # the dawn sky
    T(lay, c + V((0, -0.027, 0.04)), c + V((0, -0.03, 0.04)), 0.29, 0.29, M("#ffd9a0", glow=0.55, flat=True), segs=32, outline=False)
    T(lay, c + V((0, -0.031, 0.1)), c + V((0, -0.034, 0.1)), 0.2, 0.2, M("#ffeec4", glow=0.6, flat=True), segs=32, outline=False)
    for k in range(9):                                                                    # the sun's rays
        a = math.radians(10 + k * 20)
        T(lay, c + V((math.cos(a) * 0.13, -0.036, -0.12 + math.sin(a) * 0.13)), c + V((math.cos(a) * 0.3, -0.036, -0.12 + math.sin(a) * 0.3)), 0.016, 0.004, M("#fff6d8", glow=0.9, flat=True), segs=6, outline=False, sy=0.2)
    E(lay, c + V((0, -0.038, -0.12)), (0.12, 0.005, 0.12), M("#fffbe6", glow=1.0, flat=True), outline=False, segs=24)
    for dx, hw, h, col in ((-0.12, 0.15, 0.1, "#6fbf6a"), (0.12, 0.16, 0.13, "#4fa860"), (0.0, 0.13, 0.07, "#8fd47a")):   # hills in front of the sun
        E(lay, c + V((dx, -0.04, -0.29)), (hw, 0.005, h), M(col, flat=True), outline=False, segs=24)
    for k in range(40):                                                                   # the round frame
        a = k / 40 * math.tau
        E(lay, c + V((math.cos(a) * 0.385, -0.045, math.sin(a) * 0.385)), (0.055, 0.03, 0.055), WOOD, outline=False, segs=8, rings=6)
    B(lay, c + V((0, -0.05, 0)), (0.018, 0.02, 0.72), WOOD, outline=False)
    B(lay, c + V((0, -0.05, 0)), (0.72, 0.02, 0.018), WOOD, outline=False)
    B(lay, c + V((0, -0.07, -0.43)), (0.62, 0.12, 0.05), WOOD_L, bevel=0.01)                 # the sill, with a little plant
    T(lay, c + V((0.2, -0.08, -0.405)), c + V((0.2, -0.08, -0.33)), 0.04, 0.05, TERRA, segs=10)
    for k in range(3):
        E(lay, c + V((0.2 + (k - 1) * 0.04, -0.08, -0.27 + (k % 2) * 0.03)), (0.03, 0.02, 0.05), LEAF, rot=(0, (k - 1) * 25, 0))


def loom_model(lay):
    c = grid(0.5, 0.55)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.3, 0, 0.03)), (0.07, 0.5, 0.06), WOOD_D, bevel=0.01)
        B(lay, c + V((sx * 0.3, 0.14, 0.42)), (0.06, 0.06, 0.8), WOOD, bevel=0.01)
        B(lay, c + V((sx * 0.3, -0.16, 0.22)), (0.06, 0.06, 0.4), WOOD, bevel=0.01)
        T(lay, c + V((sx * 0.3, -0.16, 0.38)), c + V((sx * 0.3, 0.14, 0.62)), 0.022, 0.022, WOOD_D)
    B(lay, c + V((0, 0.14, 0.82)), (0.7, 0.07, 0.06), WOOD_D, bevel=0.01)
    T(lay, c + V((-0.33, -0.16, 0.36)), c + V((0.33, -0.16, 0.36)), 0.05, 0.05, CREAM, segs=14)       # the cloth roll at the front
    T(lay, c + V((-0.33, 0.14, 0.66)), c + V((0.33, 0.14, 0.66)), 0.035, 0.035, WOOD_L, segs=12)      # the warp beam at the back
    for k in range(11):                                                                    # the warp threads
        xx = -0.25 + k * 0.05
        T(lay, c + V((xx, -0.16, 0.4)), c + V((xx, 0.14, 0.68)), 0.006, 0.006, YARN[k % 5], segs=5, outline=False)
    for i, col in enumerate(("#ffcf3f", "#ff8a5c", "#ffcf3f", "#f2647a")):                 # the cloth already woven
        t0 = 0.02 + i * 0.07
        B(lay, c + V((0, -0.16 + 0.3 * (t0 + 0.035), 0.406 + 0.28 * (t0 + 0.035))), (0.54, 0.075, 0.012), M(col, rim=0.1), rot=(43, 0, 0), outline=False)
    B(lay, c + V((0, 0.0, 0.56)), (0.62, 0.03, 0.05), WOOD_D, rot=(43, 0, 0), bevel=0.005)       # the beater
    E(lay, c + V((0.12, -0.25, 0.03)), (0.11, 0.04, 0.03), WOOD_L, rot=(0, 0, 20))                 # the shuttle
    E(lay, c + V((0.12, -0.25, 0.045)), (0.05, 0.02, 0.02), YARN[2], rot=(0, 0, 20), outline=False)


def yarn_ball(lay, p, r, i):
    E(lay, p, (r, r, r), YARN[i % 5], segs=16, rings=10)
    for rot in ((0, 0, 0), (70, 0, 30 + i * 20), (-60, 25, -40), (90, 0, 90)):                      # the wound strands
        T(lay, p + Euler([math.radians(a) for a in rot]).to_matrix() @ V((0, 0, -0.008 * r / 0.1)), p + Euler([math.radians(a) for a in rot]).to_matrix() @ V((0, 0, 0.008 * r / 0.1)), r * 1.012, r * 1.012, YARN_D[i % 5], segs=18, outline=False)


def yarn_basket(lay):
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.3)), 0.22, 0.3, "#c9975a", segs=22)
    for k in range(5):
        z = 0.03 + k * 0.06
        r = 0.22 + 0.08 * (z / 0.3)
        T(lay, c + V((0, 0, z)), c + V((0, 0, z + 0.012)), r * 1.01, r * 1.015, "#9a6a3a", segs=22, outline=False)
    for k in range(16):
        a = k / 16 * math.tau
        T(lay, c + V((math.cos(a) * 0.222, math.sin(a) * 0.222, 0.0)), c + V((math.cos(a) * 0.303, math.sin(a) * 0.303, 0.3)), 0.012, 0.012, "#e0b377", segs=5, outline=False)
    T(lay, c + V((0, 0, 0.28)), c + V((0, 0, 0.33)), 0.315, 0.315, "#a8733f", segs=22)
    E(lay, c + V((0, 0, 0.32)), (0.28, 0.28, 0.02), "#6b4428", outline=False)
    for i, (x, y, z, r) in enumerate(((-0.13, 0.02, 0.4, 0.13), (0.12, 0.05, 0.41, 0.125), (0.0, -0.1, 0.38, 0.12), (0.02, 0.06, 0.55, 0.115), (-0.19, -0.11, 0.33, 0.07))):
        yarn_ball(lay, c + V((x, y, z)), r, i)
    for k in range(2):                                                                     # two needles
        T(lay, c + V((0.1 + k * 0.05, -0.02, 0.4)), c + V((0.3 + k * 0.04, -0.08, 0.86 - k * 0.07)), 0.011, 0.006, WOOD_L, segs=6)
        E(lay, c + V((0.3 + k * 0.04, -0.08, 0.87 - k * 0.07)), (0.022, 0.022, 0.022), RED)
    yarn_ball(lay, c + V((0.36, -0.2, 0.075)), 0.075, 0)                                    # one rolled out
    arc(lay, [c + V(p) for p in ((0.3, -0.18, 0.02), (0.22, -0.25, 0.012), (0.12, -0.24, 0.012), (0.05, -0.3, 0.012))], 0.01, YARN[0])


def garden_arch(lay):
    c = grid(0.5, 0.55)
    R, H = 0.36, 0.95
    for sx in (-1, 1):
        B(lay, c + V((sx * R, 0, H / 2)), (0.07, 0.16, H), WOOD_L, bevel=0.01)
        B(lay, c + V((sx * R, 0, 0.04)), (0.13, 0.22, 0.08), WOOD_D, bevel=0.01)
    prev = None
    for k in range(13):                                                                   # the curved top
        a = math.pi * k / 12
        p = c + V((math.cos(a) * R, 0, H + math.sin(a) * R * 0.85))
        if prev is not None:
            T(lay, prev, p, 0.04, 0.04, WOOD_L, segs=8, sy=2.0)
        prev = p
    for k in range(5):                                                                    # trellis bars
        z = 0.2 + k * 0.17
        for sx in (-1, 1):
            B(lay, c + V((sx * R, 0, z)), (0.02, 0.2, 0.02), WOOD, outline=False)
    n = 26                                                                                # the vine and its flowers
    for i in range(n):
        t = i / (n - 1)
        if t < 0.38:
            p = c + V((-R + rnd(i, 0.02), -0.09, 0.1 + t / 0.38 * (H - 0.1)))
        elif t < 0.66:
            a = math.pi * (1 - (t - 0.38) / 0.28)
            p = c + V((math.cos(a) * R, -0.09, H + math.sin(a) * R * 0.85))
        else:
            p = c + V((R + rnd(i, 0.02), -0.09, H - (t - 0.66) / 0.34 * (H - 0.45)))
        E(lay, p + V((rnd(i + 9, 0.04), 0, rnd(i + 4, 0.03))), (0.07, 0.035, 0.05), LEAF if i % 2 else LEAF_D, rot=(0, rnd(i, 50), 0), outline=i % 2 == 0)
        if i % 3 == 1:
            flower(lay, p + V((rnd(i + 2, 0.03), -0.04, 0.02)), "#ffd84a" if i % 2 else "#fff3b8", 0.04, centre="#ff9a3d")
    E(lay, c + V((-R - 0.05, -0.1, 0.07)), (0.12, 0.09, 0.07), LEAF_D)


# =============================================================== EMBER KITCHENS (Orange)
def pot(lay, p, r, h, col=COPPER, handle=True):
    T(lay, p, p + V((0, 0, h)), r * 0.88, r, M(col, rim=0.4), segs=18)
    T(lay, p + V((0, 0, h - 0.01)), p + V((0, 0, h + 0.012)), r * 1.06, r * 1.06, M("#f0b27a", rim=0.4), segs=18, outline=False)
    E(lay, p + V((0, 0, h + 0.008)), (r * 0.9, r * 0.9, 0.006), "#5a3320", outline=False)
    if handle:
        for sx in (-1, 1):
            E(lay, p + V((sx * (r + 0.02), 0, h * 0.75)), (0.03, 0.015, 0.02), IRON)


def pot_rack(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.1
    B(lay, V((x, y + 0.07, 1.36)), (0.86, 0.03, 0.1), WOOD_D, bevel=0.01)
    T(lay, V((x - 0.42, y, 1.3)), V((x + 0.42, y, 1.3)), 0.018, 0.018, IRON, segs=8)
    for sx in (-1, 1):
        T(lay, V((x + sx * 0.4, y + 0.07, 1.34)), V((x + sx * 0.4, y, 1.3)), 0.014, 0.014, IRON, segs=6, outline=False)
    # a frying pan, a pot, a ladle, a small pan
    T(lay, V((x - 0.3, y, 1.29)), V((x - 0.3, y, 1.02)), 0.016, 0.02, IRON, segs=8)
    T(lay, V((x - 0.3, y + 0.02, 0.88)), V((x - 0.3, y - 0.02, 0.88)), 0.15, 0.15, M(COPPER, rim=0.4), segs=22)
    T(lay, V((x - 0.3, y - 0.021, 0.88)), V((x - 0.3, y - 0.026, 0.88)), 0.125, 0.125, M("#f3bb86", rim=0.4), segs=22, outline=False)
    T(lay, V((x - 0.02, y, 1.29)), V((x - 0.02, y, 1.14)), 0.007, 0.007, IRON, outline=False)
    pot(lay, V((x - 0.02, y, 0.92)), 0.13, 0.2)
    T(lay, V((x + 0.2, y, 1.29)), V((x + 0.2, y, 0.92)), 0.012, 0.012, WOOD_L, segs=8)
    E(lay, V((x + 0.2, y, 0.86)), (0.06, 0.03, 0.065), M("#e9e3d8", rim=0.5))
    T(lay, V((x + 0.36, y, 1.29)), V((x + 0.36, y, 1.1)), 0.014, 0.018, IRON, segs=8)
    T(lay, V((x + 0.36, y + 0.02, 1.0)), V((x + 0.36, y - 0.02, 1.0)), 0.1, 0.1, M(IRON, rim=0.4), segs=20)
    T(lay, V((x + 0.36, y - 0.021, 1.0)), V((x + 0.36, y - 0.025, 1.0)), 0.08, 0.08, M("#5a5562", rim=0.3), segs=20, outline=False)
    for dx in (-0.3, -0.02, 0.2, 0.36):
        E(lay, V((x + dx, y, 1.3)), (0.025, 0.025, 0.03), GOLD, outline=False)


def bricks(lay, x0, x1, z0, z1, y, rows, per=3, col="#b5573c", col2="#cf7350"):
    """a brick face between x0..x1 and z0..z1, every other row shifted half a brick"""
    bw, bh = (x1 - x0) / per, (z1 - z0) / rows
    for r in range(rows):
        k = -1
        while True:
            a = x0 + (k + (0.5 if r % 2 else 0.0)) * bw
            b = a + bw
            k += 1
            if a >= x1 - 0.005:
                break
            a, b = max(a, x0), min(b, x1)
            if b - a < 0.02:
                continue
            B(lay, V(((a + b) / 2, y, z0 + (r + 0.5) * bh)), (b - a - 0.014, 0.012, bh - 0.014), M(col if (r + k) % 2 else col2, rim=0.1), outline=False)


def warm_hearth(lay):
    c = grid(0.5, 0.5)
    B(lay, c + V((0, 0.02, 0.4)), (0.84, 0.5, 0.8), "#7d3f2e", bevel=0.02)
    bricks(lay, c.x - 0.4, c.x + 0.4, 0.0, 0.8, c.y - 0.235, 8)
    B(lay, c + V((0, -0.01, 0.84)), (0.94, 0.6, 0.08), STONE, bevel=0.02)                   # the mantel
    B(lay, c + V((0.2, 0.1, 1.06)), (0.24, 0.24, 0.4), "#7d3f2e", bevel=0.01)                 # chimney
    bricks(lay, c.x + 0.08, c.x + 0.32, 0.88, 1.24, c.y + 0.1 - 0.122, 4, per=2)
    B(lay, c + V((0.2, 0.1, 1.28)), (0.3, 0.3, 0.05), STONE_D, bevel=0.01)
    B(lay, c + V((0, -0.244, 0.24)), (0.5, 0.02, 0.44), "#2a1c1c", outline=False)             # the fire's mouth, with an arched top
    E(lay, c + V((0, -0.244, 0.46)), (0.25, 0.01, 0.12), "#2a1c1c", outline=False, segs=20)
    E(lay, c + V((0, -0.252, 0.2)), (0.22, 0.008, 0.2), M("#ff8a2a", glow=0.6, flat=True), outline=False, segs=20)
    for i, (dx, h, col) in enumerate(((-0.1, 0.26, "#ff7a2a"), (0.02, 0.34, "#ffab3d"), (0.12, 0.22, "#ff7a2a"), (-0.02, 0.2, "#ffe27a"), (0.06, 0.13, "#fff3b8"))):
        r = 0.075 - i * 0.008
        cone(lay, c + V((dx, -0.262 - i * 0.003, 0.12)), h, r, M(col, glow=0.95, flat=True), segs=8, outline=False)
        E(lay, c + V((dx, -0.262 - i * 0.003, 0.12)), (r, 0.02, r * 0.7), M(col, glow=0.95, flat=True), outline=False)
    for sx in (-1, 1):
        T(lay, c + V((sx * 0.17, -0.27, 0.07)), c + V((-sx * 0.12, -0.3, 0.1)), 0.035, 0.03, "#5a3320", segs=8)
    B(lay, c + V((0, -0.32, 0.025)), (0.64, 0.12, 0.05), STONE_D, bevel=0.01)
    pot(lay, c + V((-0.24, -0.05, 0.88)), 0.09, 0.12)
    E(lay, c + V((-0.02, -0.08, 0.91)), (0.08, 0.06, 0.04), "#e8c98a")                        # a bread roll


def spice_shelf(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.08
    B(lay, V((x, y + 0.06, 1.0)), (0.84, 0.03, 0.74), WOOD_D, bevel=0.01)
    cols = ("#e8453a", "#f2a93b", "#f7dc6f", "#7dc36b", "#b9793f", "#d9d0c0", "#8a5fbf", "#e0703a")
    for r, z in enumerate((0.72, 1.06)):
        B(lay, V((x, y, z)), (0.84, 0.17, 0.04), WOOD, bevel=0.01)
        for k in range(4):
            p = V((x - 0.3 + k * 0.2, y - 0.01, z + 0.02))
            hh = 0.16 + 0.04 * ((k + r) % 2)
            T(lay, p, p + V((0, 0, hh)), 0.065, 0.065, M("#dff3f6", rim=0.5), segs=14)
            T(lay, p + V((0, 0, 0.01)), p + V((0, 0, hh * 0.7)), 0.067, 0.067, cols[r * 4 + k], segs=14, outline=False)
            T(lay, p + V((0, 0, hh)), p + V((0, 0, hh + 0.04)), 0.055, 0.055, "#a8733f", segs=14)
            B(lay, p + V((0, -0.066, hh * 0.4)), (0.06, 0.006, 0.05), M(CREAM, flat=True), outline=False)
    for k in range(3):                                                                     # dried peppers and garlic hanging under it
        px = x - 0.28 + k * 0.1
        T(lay, V((px, y - 0.05, 0.7)), V((px, y - 0.05, 0.6)), 0.005, 0.005, WOOD_D, outline=False)
        E(lay, V((px, y - 0.05, 0.55)), (0.028, 0.028, 0.065), RED, rot=(0, rnd(k, 12), 0))
    for k in range(2):
        px = x + 0.16 + k * 0.13
        T(lay, V((px, y - 0.05, 0.7)), V((px, y - 0.05, 0.62)), 0.005, 0.005, WOOD_D, outline=False)
        E(lay, V((px, y - 0.05, 0.57)), (0.055, 0.05, 0.05), "#f4efe2")
        cone(lay, V((px, y - 0.05, 0.6)), 0.05, 0.02, "#f4efe2", segs=6, outline=False)


def dough_table(lay):
    c = grid(0.5, 0.55)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(lay, c + V((sx * 0.33, sy * 0.17, 0.22)), (0.07, 0.07, 0.44), WOOD_D, bevel=0.01)
    B(lay, c + V((0, 0, 0.16)), (0.66, 0.36, 0.03), WOOD, bevel=0.005)
    B(lay, c + V((0, 0, 0.47)), (0.86, 0.52, 0.07), WOOD_L, bevel=0.015)
    E(lay, c + V((-0.05, 0.0, 0.508)), (0.3, 0.2, 0.004), M("#ffffff", flat=True), outline=False, segs=20)   # flour
    E(lay, c + V((-0.12, 0.02, 0.56)), (0.15, 0.13, 0.075), "#f3dfb2", segs=18)              # the dough
    a, b = c + V((0.04, -0.16, 0.54)), c + V((0.36, -0.06, 0.54))
    T(lay, a, b, 0.035, 0.035, WOOD, segs=12)                                             # rolling pin
    for t in (-0.12, 1.12):
        E(lay, a.lerp(b, t), (0.03, 0.02, 0.02), WOOD_D, rot=(0, 0, 17))
    T(lay, c + V((0.24, 0.12, 0.505)), c + V((0.24, 0.12, 0.6)), 0.075, 0.095, "#7fb7d9", segs=16)      # a bowl of eggs
    E(lay, c + V((0.24, 0.12, 0.6)), (0.085, 0.085, 0.012), "#ffffff", outline=False)
    for i in range(3):
        E(lay, c + V((0.2 + i * 0.04, 0.125 - 0.02 * (i % 2), 0.625)), (0.028, 0.028, 0.035), "#f6ead0")
    B(lay, c + V((-0.3, -0.262, 0.36)), (0.16, 0.01, 0.2), M("#e8453a", rim=0.1))                # a tea towel over the edge
    B(lay, c + V((-0.3, -0.268, 0.33)), (0.16, 0.004, 0.03), M("#ffffff", flat=True), outline=False)
    E(lay, c + V((0.12, 0.0, 0.22)), (0.13, 0.11, 0.06), "#e8c98a")                            # a flour sack on the lower shelf
    pot(lay, c + V((-0.16, 0.0, 0.175)), 0.07, 0.09)


def kettle_stove(lay):
    c = grid(0.5, 0.55)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T(lay, c + V((sx * 0.22, sy * 0.15, 0)), c + V((sx * 0.2, sy * 0.14, 0.12)), 0.025, 0.035, IRON, segs=8)
    B(lay, c + V((0, 0, 0.32)), (0.56, 0.42, 0.42), M("#4a4652", rim=0.35), bevel=0.04)
    B(lay, c + V((0, 0, 0.545)), (0.62, 0.48, 0.04), M("#5c5866", rim=0.35), bevel=0.01)
    B(lay, c + V((0, -0.212, 0.3)), (0.3, 0.02, 0.2), "#1f1a22", outline=False)
    for k in range(5):
        B(lay, c + V((-0.12 + k * 0.06, -0.222, 0.3)), (0.03, 0.012, 0.16), M("#ff9a3d" if k % 2 else "#ffc85a", glow=0.95, flat=True), outline=False)
    B(lay, c + V((0, -0.226, 0.3)), (0.32, 0.01, 0.022), IRON, outline=False)
    E(lay, c + V((0.2, -0.222, 0.46)), (0.022, 0.012, 0.022), GOLD, outline=False)
    T(lay, c + V((-0.2, 0.12, 0.56)), c + V((-0.2, 0.12, 1.0)), 0.05, 0.05, M("#4a4652", rim=0.35), segs=12)       # stovepipe
    T(lay, c + V((-0.2, 0.12, 0.98)), c + V((-0.2, 0.12, 1.03)), 0.065, 0.065, M("#5c5866", rim=0.35), segs=12)
    k0 = c + V((0.1, -0.02, 0.565))                                                     # the kettle
    E(lay, k0 + V((0, 0, 0.11)), (0.15, 0.14, 0.12), M("#d94a3a", rim=0.5), segs=20)
    T(lay, k0, k0 + V((0, 0, 0.03)), 0.12, 0.13, M("#b53a2e", rim=0.3), segs=20, outline=False)
    E(lay, k0 + V((0, 0, 0.23)), (0.06, 0.06, 0.02), M("#b53a2e", rim=0.3))
    E(lay, k0 + V((0, 0, 0.26)), (0.022, 0.022, 0.022), "#2a2230")
    T(lay, k0 + V((0.12, 0, 0.1)), k0 + V((0.24, 0, 0.2)), 0.035, 0.018, M("#d94a3a", rim=0.5), segs=10)
    arc(lay, [k0 + V((math.cos(math.pi * k / 9) * 0.1, 0, 0.2 + math.sin(math.pi * k / 9) * 0.11)) for k in range(10)], 0.014, "#2a2230")
    for dx, dz, r in ((0.27, 0.27, 0.035), (0.3, 0.36, 0.05), (0.26, 0.47, 0.062)):          # steam
        E(lay, k0 + V((dx, 0, dz)), (r, r * 0.6, r), M("#ffffff", flat=True, glow=0.3), outline=False)


def chef_stool(lay):
    c = grid(0.5, 0.55)
    for k in range(3):
        a = math.radians(90 + k * 120)
        T(lay, c + V((math.cos(a) * 0.24, math.sin(a) * 0.2, 0)), c + V((math.cos(a) * 0.14, math.sin(a) * 0.12, 0.44)), 0.03, 0.035, WOOD_D, segs=8)
    T(lay, c + V((0, 0, 0.2)), c + V((0, 0, 0.225)), 0.17, 0.17, WOOD, segs=18)
    T(lay, c + V((0, 0, 0.44)), c + V((0, 0, 0.5)), 0.25, 0.25, WOOD_L, segs=22)
    E(lay, c + V((0, 0, 0.52)), (0.22, 0.22, 0.05), "#e8453a", segs=22)
    h = c + V((0.02, 0, 0.56))                                                          # the chef's hat
    T(lay, h, h + V((0, 0, 0.16)), 0.12, 0.125, "#ffffff", segs=18)
    for k in range(9):
        a = k / 9 * math.tau
        T(lay, h + V((math.cos(a) * 0.121, math.sin(a) * 0.121, 0.02)), h + V((math.cos(a) * 0.126, math.sin(a) * 0.126, 0.15)), 0.006, 0.006, "#d6dbe6", segs=5, outline=False)
    for k, (dx, dy, r) in enumerate(((0, 0, 0.14), (-0.09, 0.0, 0.11), (0.09, 0.0, 0.11), (0.0, -0.07, 0.1), (0.0, 0.07, 0.1))):
        E(lay, h + V((dx, dy, 0.24 - (0.02 if k else 0))), (r, r, r * 0.8), "#ffffff", segs=14)
    T(lay, c + V((-0.2, -0.16, 0.0)), c + V((-0.26, -0.2, 0.62)), 0.012, 0.012, WOOD_L, segs=6)      # a wooden spoon leaning on it
    E(lay, c + V((-0.265, -0.2, 0.67)), (0.04, 0.015, 0.06), WOOD_L)


# =============================================================== TRAINING GEAR
MAT_BLUE, PAD_RED = "#3a6ea5", "#d23a32"


def heavy_bag(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.08, 0.04)), (0.78, 0.5, 0.08), IRON, bevel=0.02)
    T(lay, c + V((-0.28, 0.12, 0.08)), c + V((-0.28, 0.12, 1.5)), 0.045, 0.045, M("#5c5866", rim=0.35), segs=12)
    T(lay, c + V((-0.28, 0.12, 1.46)), c + V((0.14, 0.0, 1.46)), 0.04, 0.04, M("#5c5866", rim=0.35), segs=12)
    T(lay, c + V((-0.28, 0.12, 1.1)), c + V((-0.06, 0.06, 1.44)), 0.022, 0.022, IRON, segs=8)
    E(lay, c + V((-0.28, 0.12, 1.5)), (0.055, 0.055, 0.04), IRON)
    b = c + V((0.12, -0.02, 0.38))
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                       # four chains
        T(lay, b + V((sx * 0.13, sy * 0.13, 0.78)), c + V((0.12, 0.0, 1.42)), 0.008, 0.008, "#c9c2b2", segs=5, outline=False)
    T(lay, b, b + V((0, 0, 0.78)), 0.2, 0.2, M(PAD_RED, rim=0.4), segs=24)
    E(lay, b, (0.2, 0.2, 0.06), M(PAD_RED, rim=0.4), segs=24)
    E(lay, b + V((0, 0, 0.78)), (0.2, 0.2, 0.05), M("#a82a26", rim=0.3), segs=24)
    for z in (0.12, 0.66):
        T(lay, b + V((0, 0, z)), b + V((0, 0, z + 0.06)), 0.203, 0.203, "#2a2230", segs=24, outline=False)
    T(lay, b + V((0, 0, 0.32)), b + V((0, 0, 0.5)), 0.204, 0.204, M("#ffffff", rim=0.1), segs=24, outline=False)
    put(lay, nm(lay), _star(b + V((0, -0.2, 0.41)), 0.07, 0.02), M(GOLD, flat=True), outline=False, smooth=False)


def speed_bag(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.02
    B(lay, V((x, y, 1.32)), (0.5, 0.04, 0.34), WOOD_D, bevel=0.01)
    for sx in (-1, 1):
        T(lay, V((x + sx * 0.2, y, 1.25)), V((x + sx * 0.2, y - 0.3, 1.2)), 0.018, 0.018, IRON, segs=8)
        E(lay, V((x + sx * 0.2, y - 0.02, 1.25)), (0.03, 0.015, 0.03), GOLD, outline=False)
    T(lay, V((x, y - 0.24, 1.2)), V((x, y - 0.24, 1.24)), 0.27, 0.27, WOOD_L, segs=28, sy=0.8)
    T(lay, V((x, y - 0.24, 1.2)), V((x, y - 0.24, 1.08)), 0.03, 0.02, M("#c9c2b2", rim=0.5), segs=10)
    p = V((x, y - 0.24, 0.8))
    E(lay, p, (0.17, 0.17, 0.2), M(PAD_RED, rim=0.5), segs=20)
    T(lay, p + V((0, 0, 0.1)), p + V((0, 0, 0.3)), 0.12, 0.03, M(PAD_RED, rim=0.5), segs=20)
    T(lay, p + V((0, 0, -0.025)), p + V((0, 0, 0.025)), 0.173, 0.173, "#2a2230", segs=20, outline=False)
    E(lay, p + V((0, -0.165, 0.0)), (0.055, 0.02, 0.055), M("#ffffff", flat=True), outline=False)
    put(lay, nm(lay), _star(p + V((0, -0.18, 0.0)), 0.04, 0.02), M(GOLD, flat=True), outline=False, smooth=False)


def kicking_shield(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.12, 0.03)), (0.7, 0.3, 0.06), WOOD_D, bevel=0.01)                     # a low rack
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.3, 0.16, 0.35)), (0.05, 0.05, 0.64), WOOD, bevel=0.01)
    B(lay, c + V((0, 0.16, 0.66)), (0.66, 0.05, 0.05), WOOD, bevel=0.01)
    s = c + V((0, -0.04, 0.44))
    B(lay, s, (0.52, 0.16, 0.74), M(MAT_BLUE, rim=0.4), rot=(-12, 0, 0), bevel=0.06)          # the shield, leaning back
    B(lay, s + V((0, -0.085, 0.0)), (0.36, 0.01, 0.52), M("#2c5684", rim=0.2), rot=(-12, 0, 0), outline=False, bevel=0.03)
    E(lay, s + V((0, -0.095, 0.0)), (0.13, 0.01, 0.13), M("#ffffff", flat=True), rot=(-12, 0, 0), outline=False, segs=24)
    E(lay, s + V((0, -0.1, 0.0)), (0.085, 0.01, 0.085), M(PAD_RED, flat=True), rot=(-12, 0, 0), outline=False, segs=24)
    E(lay, s + V((0, -0.105, 0.0)), (0.04, 0.01, 0.04), M("#ffffff", flat=True), rot=(-12, 0, 0), outline=False, segs=16)
    for sx in (-1, 1):                                                                 # side handles
        arc(lay, [s + V((sx * (0.26 + math.cos(math.pi * k / 6 - math.pi / 2) * 0.05), 0.02, math.sin(math.pi * k / 6 - math.pi / 2) * 0.12)) for k in range(7)], 0.016, "#2a2230")
    f = c + V((0.3, -0.2, 0.0))                                                         # a focus mitt beside it
    E(lay, f + V((0, 0, 0.05)), (0.11, 0.09, 0.05), M(PAD_RED, rim=0.4))
    E(lay, f + V((0, 0, 0.1)), (0.045, 0.04, 0.012), M("#ffffff", flat=True), outline=False)


def bo_rack(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.05, 0.05)), (0.74, 0.34, 0.1), WOOD_D, bevel=0.015)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.33, 0.12, 0.6)), (0.06, 0.07, 1.1), WOOD, bevel=0.01)
        E(lay, c + V((sx * 0.33, 0.12, 1.17)), (0.05, 0.05, 0.04), WOOD_D)
    for z in (0.5, 1.0):
        B(lay, c + V((0, 0.1, z)), (0.72, 0.05, 0.07), WOOD_L, bevel=0.01)
    wraps = (PAD_RED, MAT_BLUE, "#f2c14e", "#3fa66a")
    for k in range(4):                                                                 # four staffs
        xx = -0.21 + k * 0.14
        hh = 1.42 - 0.05 * (k % 2)
        T(lay, c + V((xx, 0.03, 0.1)), c + V((xx, 0.03, hh)), 0.022, 0.02, "#e0b377" if k % 2 else "#c9975a", segs=10)
        T(lay, c + V((xx, 0.03, 0.66)), c + V((xx, 0.03, 0.84)), 0.026, 0.026, wraps[k], segs=10, outline=False)
        T(lay, c + V((xx, 0.03, hh - 0.04)), c + V((xx, 0.03, hh)), 0.023, 0.021, wraps[k], segs=10, outline=False)


def board_stack(lay):
    c = grid(0.5, 0.55)
    for sx in (-1, 1):                                                                 # two cinder blocks
        B(lay, c + V((sx * 0.3, 0, 0.14)), (0.2, 0.42, 0.28), M("#a9a59c", rim=0.15), bevel=0.012)
        for dz in (-0.055, 0.065):
            B(lay, c + V((sx * 0.3, -0.212, 0.14 + dz)), (0.12, 0.01, 0.085), "#6f6b66", outline=False)
    for k in range(4):                                                                 # the boards
        z = 0.3 + k * 0.042
        B(lay, c + V((rnd(k, 0.012), rnd(k + 2, 0.012), z)), (0.84, 0.4, 0.036), "#f0d6a0" if k % 2 else "#e6c486", bevel=0.004)
        T(lay, c + V((-0.36, -0.2015, z)), c + V((0.36, -0.2015, z + rnd(k, 0.006))), 0.0025, 0.0025, "#c9a162", segs=4, outline=False)
    z = 0.3 + 4 * 0.042 + 0.02                                                         # the top board, broken clean in two
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.25, 0, z + 0.012)), (0.38, 0.4, 0.036), "#f7e2b4", rot=(0, sx * 5, sx * 4), bevel=0.004)
        for k in range(5):                                                             # the splintered edge
            cone(lay, c + V((sx * 0.06, -0.17 + k * 0.085, z + 0.0)), 0.06, 0.03, "#e6c486", segs=4, rot=(0, -sx * 90, 0), outline=False)
    put(lay, nm(lay), _star(c + V((0, -0.22, z + 0.2)), 0.08, 0.02), M("#fff3b8", glow=0.9, flat=True), outline=False, smooth=False)   # the "crack!" spark
    for k in range(3):
        a = math.radians(50 + k * 40)
        T(lay, c + V((math.cos(a) * 0.12, -0.22, z + 0.2 + math.sin(a) * 0.12)), c + V((math.cos(a) * 0.2, -0.22, z + 0.2 + math.sin(a) * 0.2)), 0.012, 0.003, M("#fff3b8", glow=0.9, flat=True), segs=5, outline=False)


def nunchaku_stand(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.02, 0.04)), (0.66, 0.34, 0.08), "#2a2230", bevel=0.015)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.24, 0.06, 0.34)), (0.06, 0.07, 0.56), WOOD_D, bevel=0.01)
        for z in (0.3, 0.52):
            T(lay, c + V((sx * 0.24, 0.04, z)), c + V((sx * 0.24, -0.1, z + 0.03)), 0.018, 0.018, WOOD_L, segs=8)
    B(lay, c + V((0, 0.08, 0.6)), (0.6, 0.04, 0.06), WOOD_D, bevel=0.01)
    for z, col, col2 in ((0.56, "#3a6ea5", "#f2c14e"), (0.34, "#d23a32", "#2a2230")):                      # two foam pairs on the pegs
        for sx in (-1, 1):
            a, b = c + V((sx * 0.05, -0.06, z)), c + V((sx * 0.36, -0.06, z))
            T(lay, a, b, 0.036, 0.04, M(col, rim=0.35), segs=12)
            T(lay, a.lerp(b, 0.78), a.lerp(b, 0.96), 0.043, 0.043, col2, segs=12, outline=False)
            E(lay, a, (0.02, 0.03, 0.03), "#c9c2b2", outline=False)
        arc(lay, [c + V((-0.05 + 0.1 * k / 6, -0.06, z - 0.05 * math.sin(math.pi * k / 6))) for k in range(7)], 0.007, CREAM, segs=5)   # the cord sags between them
    B(lay, c + V((0, -0.155, 0.04)), (0.3, 0.008, 0.045), M(GOLD, rim=0.3), outline=False)                      # a small name plate


SETS = [
    ("path", "Tower Path", [("mossy-stone", mossy_stone, 1, 1, "floor", 0.3), ("path-lantern", path_lantern, 1, 1, "floor", 1.2), ("flower-pot", flower_pot, 1, 1, "floor", 0.7),
                            ("pillar-piece", pillar_piece, 1, 1, "floor", 0.8), ("hedge-planter", hedge_planter, 1, 1, "floor", 0.6), ("stone-bench", stone_bench, 2, 1, "floor", 0.3)]),
    ("sunrise", "Sunrise Garden", [("spool-stool", spool_stool, 1, 1, "floor", 0.4), ("woven-hanging", woven_hanging, 1, 1, "wall", 0.9), ("sunrise-window", sunrise_window, 1, 1, "wall", 0.9),
                                   ("loom-model", loom_model, 1, 1, "floor", 0.7), ("yarn-basket", yarn_basket, 1, 1, "floor", 0.7), ("garden-arch", garden_arch, 1, 1, "floor", 1.2)]),
    ("ember", "Ember Kitchens", [("pot-rack", pot_rack, 1, 1, "wall", 0.9), ("warm-hearth", warm_hearth, 1, 1, "floor", 1.1), ("spice-shelf", spice_shelf, 1, 1, "wall", 0.9),
                                 ("dough-table", dough_table, 1, 1, "floor", 0.5), ("kettle-stove", kettle_stove, 1, 1, "floor", 0.9), ("chef-stool", chef_stool, 1, 1, "floor", 0.7)]),
    ("gear", "Training gear", [("heavy-bag", heavy_bag, 1, 1, "floor", 1.4), ("speed-bag", speed_bag, 1, 1, "wall", 0.9), ("kicking-shield", kicking_shield, 1, 1, "floor", 0.6),
                               ("bo-rack", bo_rack, 1, 1, "floor", 1.3), ("board-stack", board_stack, 1, 1, "floor", 0.5), ("nunchaku-stand", nunchaku_stand, 1, 1, "floor", 0.5)]),
]
exec(compile(open(os.path.join(HERE, "batch2.py"), encoding="utf8").read(), "batch2.py", "exec"))     # batch 2 adds its sets
exec(compile(open(os.path.join(HERE, "batch3.py"), encoding="utf8").read(), "batch3.py", "exec"))     # batch 3: the dojo weapons
exec(compile(open(os.path.join(HERE, "batch4.py"), encoding="utf8").read(), "batch4.py", "exec"))     # batch 4: more training gear
exec(compile(open(os.path.join(HERE, "batch5.py"), encoding="utf8").read(), "batch5.py", "exec"))     # batch 5: kung fu hall
exec(compile(open(os.path.join(HERE, "batch6.py"), encoding="utf8").read(), "batch6.py", "exec"))     # batch 6: class gear
for key, title, pieces in SETS:
    for name, fn, w, h, place, top in pieces:
        full = f"decor-v3-{name}"
        fn(full)
        emit(full, w, h, place, top, {"set": key, "setName": title})

scene.frame_set(1)
scene["static_targets"] = json.dumps(TARGETS)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out))
print("saved", A.out, len(TARGETS), "targets")
