"""
Dojo Ascent - art audit B15 part 2: the 16 shop effect particle shapes, modelled (Claude Code, Dec 12, 2026).
Replaces drawShape() in apps/client/src/fx/shopFx.ts (lines 23-95). Same ids as FX_SHAPES in packages/sim/src/shop.ts.

Each shape is WHITE with a 45%-grey edge, so the game tints it with the recipe colour (Phaser setTint multiplies):
the body becomes the colour and the edge becomes 45% of the colour, exactly the code's edgeOf() rule.
64 x 64 per frame (80 px per tile), anchor = centre, 8 frames at 12 fps, looping (a little tumble / twinkle / flutter);
frame 1 alone works as a still. The game still moves, turns, scales and fades each particle as it does today.

    blender -b -P build_fx.py -- --out <abs>/fx.blend
    blender -b <abs>/fx.blend -P incoming-art/tools/render_static.py -- --out <abs raw dir> --ppt 80 --samples 16
"""
import bpy, sys, os, math, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_b15 import *
from mathutils import Vector

N = 8
SHAPES = ['petal', 'leaf', 'ink', 'star', 'bubble', 'confetti', 'dot', 'sparkle', 'ribbon', 'heart', 'puff', 'blob', 'ring', 'spark', 'lantern', 'firework']
WHITE = M("#ffffff", shadow=0.8)
SOFT = M("#e4e4e4", shadow=0.85)        # a slightly darker white for inner parts (still tints to the colour)
EDGE = "#737373"                         # 45% grey: tints to the code's edge colour
U = 1 / 80                               # draw in pixels at 80 px per tile

def T(f): return (f - 1) / N             # 0..1 over the loop

for i, name in enumerate(SHAPES):
    s = Spot(name, 2.0 + (i % 8) * 2.0, 30.0 + (i // 8) * 2.0, unit=U, outline=0.02, ink=EDGE, lay="fx-" + name)
    g = s.group("anim"); g.rotation_mode = "YXZ"
    put = lambda part, bm, mat=WHITE, **k: s.put(part, bm, mat, parent=k.pop("parent", g), **k)
    if name == "petal":
        pp = [(0, 15)] + [(math.cos(math.radians(a)) * 13, math.sin(math.radians(a)) * 22 - 2) for a in range(104, 437, 10)]
        put("petal", slab(pp, 4, bevel=1.6))
        put("crease", slab([(-0.8, -18), (0.8, -18), (0.6, 4), (-0.6, 4)], 0.6, y=-2.6), SOFT, outline=False)
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(28 * math.sin(2 * math.pi * t + 1.2), 0, 55 * math.sin(2 * math.pi * t)))
    elif name == "leaf":
        lp = [(12 * math.sin(math.pi * k / 10) ** 0.75, -24 + 48 * k / 10) for k in range(11)] + [(-12 * math.sin(math.pi * k / 10) ** 0.75, -24 + 48 * k / 10) for k in range(9, 0, -1)]
        put("leaf", slab(lp, 4, bevel=1.5))
        put("vein", slab([(-1.2, -22), (1.2, -22), (0.7, 20), (-0.7, 20)], 0.8, y=-2.5), M("#bdbdbd", flat=True), outline=False)
        for z in (-10, 0, 10):
            put(f"v{z}", slab([(0, z - 1), (0, z + 1), (8, z + 7), (8, z + 5.6)], 0.6, y=-2.5), M("#bdbdbd", flat=True), outline=False)
            put(f"w{z}", slab([(0, z - 1), (0, z + 1), (-8, z + 7), (-8, z + 5.6)], 0.6, y=-2.5), M("#bdbdbd", flat=True), outline=False)
        g.rotation_euler = (0, math.radians(-30), 0)
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(25 * math.sin(2 * math.pi * t), -30 + 12 * math.sin(2 * math.pi * t), 50 * math.sin(2 * math.pi * t + 0.8)))
    elif name == "ink":
        path = [(-21 + 42 * u, 0, 6 - 12 * u + 4 * math.sin(math.pi * u)) for u in [k / 12 for k in range(13)]]
        put("stroke", sweep(path, 7.5, segs=12, r1=2.4))
        put("drop1", ellipsoid((16, 0, 12), (3.2, 2.5, 3.2), segs=10, rings=6))
        put("drop2", ellipsoid((-14, 0, -13), (2.4, 2, 2.4), segs=10, rings=6))
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(0, 0, 14 * math.sin(2 * math.pi * t)), sc=(1 + 0.05 * math.sin(2 * math.pi * t), 1, 1 - 0.05 * math.sin(2 * math.pi * t)))
    elif name == "star":
        put("star", star3d(25, 0.47, 7, n=5), smooth=False)
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(0, 0, 28 * math.sin(2 * math.pi * t)))
    elif name == "sparkle":
        put("sparkle", star3d(25, 0.3, 6, n=4), smooth=False)
        put("core", star3d(12, 0.3, 7, n=4), SOFT, outline=False, smooth=False)
        for f in range(1, N + 1):
            t = T(f); k = 0.82 + 0.18 * (0.5 + 0.5 * math.cos(2 * math.pi * t)); kf(g, f, rot=(0, 90 * t, 0), sc=k)
    elif name == "bubble":
        put("ball", ellipsoid((0, 0, 0), (21, 21, 21), segs=32, rings=16), alpha_mat(M("#ffffff", shadow=0.85), 0.28), outline=False)
        put("rim", torus(21, 2.4, segs=48, rsegs=8), WHITE)
        put("shine", ellipsoid((-8, -16, 8), (5, 2, 3.4), rot=(0, 40, 0), segs=12, rings=6), M("#ffffff", flat=True), outline=False)
        put("shine2", ellipsoid((9, -18, -9), (1.8, 1, 1.8), segs=8, rings=4), M("#ffffff", flat=True), outline=False)
        for f in range(1, N + 1):
            t = T(f); w = 0.05 * math.sin(2 * math.pi * t); kf(g, f, sc=(1 + w, 1, 1 - w))
    elif name == "confetti":
        put("card", box((0, 0, 0), (28, 2.4, 16), bevel=0.6))
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(360 * t, 0, 18 + 10 * math.sin(2 * math.pi * t)))
    elif name == "dot":
        m, v = glow_mat("dot_halo", "#ffffff", 0.5, radial=(22, 22), power=1.3, plane="xz")
        put("halo", disc(22, 0.5, y=4, segs=40), m, outline=False)
        put("dot", ellipsoid((0, 0, 0), (11, 11, 11), segs=24, rings=12))
        for f in range(1, N + 1):
            t = T(f); key_value(v, f, 0.75 + 0.25 * math.cos(2 * math.pi * t)); kf(g, f, sc=1 + 0.06 * math.cos(2 * math.pi * t))
    elif name == "ribbon":
        for f in range(1, N + 1):
            t = T(f); gf = s.group(f"r{f}", parent=g)
            path = [(-23 + 46 * u, 2 * math.sin(2 * math.pi * (u + t)), 8 * math.sin(2 * math.pi * (u + t))) for u in [k / 24 for k in range(25)]]
            bm = bmesh.new(); vs = []
            for x, y, z in path:
                vs.append((bm.verts.new((x, y - 1.2, z - 3.6)), bm.verts.new((x, y - 1.2, z + 3.6)), bm.verts.new((x, y + 1.2, z + 3.6)), bm.verts.new((x, y + 1.2, z - 3.6))))
            for a, b in zip(vs, vs[1:]):
                for k in range(4): bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
            bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            s.put(f"ribbon{f}", bm, WHITE, parent=gf)
            for ff in range(1, N + 1): kf(gf, ff, sc=1.0 if ff == f else 0.0)
        for f in range(1, N + 1): kf(g, f, rot=(-20, 0, 0))
    elif name == "heart":
        hp = []
        for k in range(0, 33):
            a = 2 * math.pi * k / 32
            x = 16 * math.sin(a) ** 3; z = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            hp.append((x * 1.45, z * 1.45 + 2))
        put("heart", slab(hp[:-1], 9, bevel=4, segs=3))
        put("shine", ellipsoid((-11, -6.5, 10), (4.5, 1.2, 3), rot=(0, 30, 0), segs=10, rings=5), M("#ffffff", flat=True), outline=False)
        for f in range(1, N + 1):
            t = T(f); b = 1 + 0.08 * max(0, math.sin(4 * math.pi * t)) ; kf(g, f, sc=b, rot=(0, 0, 10 * math.sin(2 * math.pi * t)))
    elif name == "puff":
        for k, (x, z, r) in enumerate(((-10, -2, 11), (10, -2, 11), (0, 7, 13), (-17, -8, 7), (16, -8, 8))):
            put(f"p{k}", ellipsoid((x, -k * 0.4, z), (r, r * 0.9, r), segs=20, rings=10))
        for f in range(1, N + 1):
            t = T(f); w = 0.05 * math.sin(2 * math.pi * t); kf(g, f, sc=(1 + w, 1, 1 - w))
    elif name == "blob":
        put("body", ellipsoid((0, 0, 1), (17, 15, 15), segs=24, rings=12))
        put("d1", ellipsoid((15, -2, 10), (6, 5, 6), segs=14, rings=8))
        put("d2", ellipsoid((-14, -2, -12), (4.4, 4, 4.4), segs=12, rings=6))
        put("shine", ellipsoid((-6, -14, 8), (4, 1.5, 3), rot=(0, 35, 0), segs=10, rings=5), M("#ffffff", flat=True), outline=False)
        for f in range(1, N + 1):
            t = T(f); w = 0.07 * math.sin(2 * math.pi * t); kf(g, f, sc=(1 + w, 1, 1 - w))
    elif name == "ring":
        put("ring", torus(19, 4, segs=48, rsegs=12))
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(0, 0, 32 * math.sin(2 * math.pi * t)))
    elif name == "spark":
        bm = tube((-26, 0, 0), (0, 0, 0), 0.0, 5.5, segs=10); bm2 = tube((0, 0, 0), (26, 0, 0), 5.5, 0.0, segs=10)
        put("spark1", bm, smooth=False); put("spark2", bm2, smooth=False)
        put("glint", star3d(7, 0.35, 5, n=4), M("#ffffff", flat=True), outline=False, at=(0, -3, 0))
        for f in range(1, N + 1):
            t = T(f); kf(g, f, sc=(0.85 + 0.15 * math.cos(2 * math.pi * t), 1, 1 + 0.25 * math.cos(2 * math.pi * t)))
    elif name == "lantern":
        piv = s.group("swing", loc=(0, 0, 25), parent=g)
        body = s.group("body", loc=(0, 0, -25), parent=piv)
        put("paper", ellipsoid((0, 0, 0), (17, 15, 20), segs=28, rings=14), parent=body)
        for z in (-12, 0, 12):
            rr = 17 * math.sqrt(max(0, 1 - (z / 20) ** 2))
            put(f"rib{z}", torus(rr + 0.4, 0.9, segs=40, rsegs=6, axis="Z", center=(0, 0, z)), SOFT, outline=False, parent=body)
        m, v = glow_mat("lantern_glow", "#fff6dc", 0.95, radial=(10, 13), power=0.6, plane="xz")
        put("glow", slab(circle_pts(9, 28, sz=1.25), 0.4, y=-15.6), m, outline=False, parent=body)
        put("capT", tube((0, 0, 16), (0, 0, 22), 8, 7, segs=24), M("#8c8c8c", shadow=0.75), parent=body)
        put("capB", tube((0, 0, -22), (0, 0, -16), 7, 8, segs=24), M("#8c8c8c", shadow=0.75), parent=body)
        put("tassel", tube((0, 0, -22), (0, 0, -29), 1.4, 2.6, segs=8), M("#8c8c8c", shadow=0.75), parent=body)
        for f in range(1, N + 1):
            t = T(f); kf(piv, f, loc=(0, 0, 25), rot=(0, 9 * math.sin(2 * math.pi * t), 0)); key_value(v, f, 0.8 + 0.2 * math.sin(2 * math.pi * 2 * t))
    elif name == "firework":
        put("core", ellipsoid((0, 0, 0), (5.5, 5.5, 5.5), segs=16, rings=8))
        for k in range(8):
            a = k / 8 * 2 * math.pi; ca, sa = math.cos(a), math.sin(a)
            put(f"ray{k}", tube((ca * 9, 0, sa * 9), (ca * 21, 0, sa * 21), 1.6, 2.8, segs=8))
            put(f"tip{k}", ellipsoid((ca * 23.5, 0, sa * 23.5), (3.4, 3.4, 3.4), segs=10, rings=6))
        for f in range(1, N + 1):
            t = T(f); kf(g, f, rot=(0, 45 * t, 0), sc=0.88 + 0.12 * math.sin(math.pi * t) ** 0.5)
    s.icon_target(name, 0.4, f"Shop effect shape '{name}' (white, tint with the recipe colour). 64 x 64, anchor = centre",
                  frames=[1, N], fps=12, loop=True, group="fx")

save(A.out, N)
