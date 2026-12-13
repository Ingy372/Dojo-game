"""
Dojo Ascent - art audit B15 part 1: the hero's shop auras, modelled (Claude Code, Dec 12, 2026).
Replaces the code drawing in apps/client/src/fx/aura.ts (AuraFx.draw, lines 52-123), from the recipes in
content/shop/catalog.json (style, colours, motes, size). One looping aura per shop aura id.

Same format as the elite auras (incoming-art/elite-auras): a BACK layer (under the hero: floor glow, rings, the motes
behind the hero) and a FRONT layer (the motes in front of the hero). Frame: 256 x 256 at 120 px per tile (the hero's
scale), feet at (128, 216); wider than the hero's 192 x 240 frame so rings and motes keep a margin on every side. 20 frames, 10 fps, seamless loop (2 s).
Every motion is periodic over the loop: rising motes rise once or twice per loop; orbiting motes move exactly
"number of colours" places round the ring per loop, so each mote lands where a same-coloured mote started.

    blender -b -P build_auras.py -- --out <abs>/auras.blend
    blender -b <abs>/auras.blend -P incoming-art/tools/render_static.py -- --out <abs raw dir> --ppt 120 --samples 16
"""
import bpy, sys, os, math, argparse, json
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_b15 import *
from mathutils import Vector

N = 20                     # frames per loop (10 fps -> 2 s)
HERE = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(HERE, "..", "..", "..", "content", "shop", "catalog.json"), encoding="utf8"))
AURAS = [(it["id"], it["name"], it["aura"]) for it in CAT["items"] if "aura" in it]
MOTE = 1.45                # motes are drawn 1.45x the code's size, so a shape reads at phone size
OW = 0.011                 # outline width (world units) on motes: about 1.3 px at 120 ppt

def frames():
    for f in range(N): yield f + 1, f / N

for idx, (aid, aname, R) in enumerate(AURAS):
    col0, row0 = 4.0 + (idx % 5) * 4.0, 4.0 + (idx // 5) * 5.0
    sp = Spot(aid, col0, row0, tilt=0, unit=1.0, outline=OW, lay=aid + "-back")
    cy = sp.c.y
    BACK, FRONT = aid + "-back", aid + "-front"
    cols = R["colors"]; nc = len(cols); c0 = cols[0]; c1 = cols[1] if nc > 1 else c0
    w = R["size"]; h = w * 0.42                     # on-screen ellipse, tiles (as the code)
    ky = K                                           # screen rows -> world y
    style = R["style"]
    def sxy(dx, dy, lift=0.0):
        """screen offset from the feet (tiles; dy down) + lift (tiles up on screen) -> pivot-local world coords"""
        return (dx, -dy * ky, lift / COS35)
    pulse_vals = []
    # ---- floor glow: two soft discs (back only)
    for k, (cc, s, a) in enumerate(((lighten(c0, 0.25), 1.0, 0.34), (lighten(c1, 0.3), 0.62, 0.3))):
        rx, ry = w / 2 * s, h / 2 * s * ky
        m, v = glow_mat(f"{aid}_glow{k}", cc, a, radial=(rx, ry), power=1.2)
        bm = bmesh.new()
        import bmesh as _b
        pts = circle_pts(1.0, 48)
        bm = _b.new(); vs = [bm.verts.new((x * rx, z * ry, 0.002 + k * 0.001)) for x, z in pts]; bm.faces.new(vs)
        sp.put(f"glow{k}", bm, m, outline=False, lay=BACK)
        pulse_vals.append(v)
    # ---- ground rings (back only)
    ring_mats = []
    if style == "rainbow":
        n = nc * 3
        spin = sp.group("rainbow_squash"); spin.scale = (1.0, (h / w) * ky, 1.0)
        rot = sp.group("rainbow_spin", parent=spin)
        for i in range(n):
            a0 = i / n * 360
            m, v = glow_mat(f"{aid}_arc{i}", cols[i % nc], 0.95)
            bm = torus(w / 2, 0.034, segs=10, rsegs=8, axis="Z", arc=(a0, a0 + 360 / n * 0.8), center=(0, 0, 0.03))
            sp.put(f"arc{i}", bm, m, outline=False, lay=BACK, parent=rot, smooth=True)
        for f, t in frames(): kf(rot, f, rot=(0, 0, t * 360 * nc / n))   # nc places per loop
        for i, (s, a) in enumerate(((0.8, 0.55),)):
            m, v = glow_mat(f"{aid}_ring_in", "#ffffff", 0.45)
            sp.put("ring_in", torus(w / 2 * s, 0.012, segs=64, rsegs=6, axis="Z", sy=(h / w) * ky, center=(0, 0, 0.01)), m, outline=False, lay=BACK)
    else:
        for k, (cc, s, a, r) in enumerate(((c0, 1.0, 0.85, 0.022), (c1, 0.8, 0.6, 0.012))):
            m, v = glow_mat(f"{aid}_ring{k}", cc, a)
            sp.put(f"ring{k}", torus(w / 2 * s, r, segs=72, rsegs=8, axis="Z", sy=(h / w) * ky, center=(0, 0, 0.012)), m, outline=False, lay=BACK)
            ring_mats.append(v)
    if style == "water":
        for i in range(3):
            m, v = glow_mat(f"{aid}_ripple{i}", c1, 0.75)
            g = sp.group(f"ripple{i}")
            sp.put(f"ripple{i}", torus(w / 2, 0.016, segs=72, rsegs=6, axis="Z", sy=(h / w) * ky, center=(0, 0, 0.006)), m, outline=False, lay=BACK, parent=g)
            for f, t in frames():
                k = (t + i / 3) % 1
                kf(g, f, sc=(0.3 + k * 0.9, 0.3 + k * 0.9, 1)); key_value(v, f, min(1.0, k * 5) * (1 - k) ** 1.2)
    for f, t in frames():
        p = 0.75 + 0.25 * math.sin(2 * math.pi * t)
        for v in pulse_vals: key_value(v, f, p)
        for v in ring_mats: key_value(v, f, 0.8 + 0.2 * math.sin(2 * math.pi * t))

    # ---- motes: each mote is an animated empty with a BACK copy and a FRONT copy (cut at the feet line)
    def mote(i, build, cc, rim=None, flat=True, alpha=None, outline=True):
        g = sp.group(f"mote{i}"); g.rotation_mode = "YXZ"   # spin about the facing axis first, then tilt to the camera
        for lay, front in ((BACK, False), (FRONT, True)):
            sh = 0.8 if flat else None
            base = M(cc, shadow=sh) if alpha is None else alpha_mat(M(cc, shadow=sh), alpha)
            ink = rim or darken(cc, 0.45)
            for part, bm, mcol in build():
                mm = base if mcol is None else (M(mcol, shadow=sh) if alpha is None else alpha_mat(M(mcol, shadow=sh), alpha))
                sp.put(f"m{i}{part}{'F' if front else 'B'}", bm, mm, outline=outline and part == "a", ink=ink, lay=lay, parent=g,
                       mat_fn=lambda m_, fr=front: cut(m_, cy, fr))
        return g

    tile = 1.0
    if style in ("flame", "gold", "smoke", "spark"):
        nm = R["motes"]
        cycles = 1 if style == "smoke" else 2
        rise = {"gold": 1.1, "smoke": 0.7}.get(style, 0.7)
        for i in range(nm):
            ph = rnd(i, 1); a = rnd(i, 3) * 2 * math.pi; cc = cols[i % nc]
            size = tile * (0.035 + rnd(i, 2) * 0.03) * MOTE
            if style == "flame":
                core = cols[(i + 1) % nc]
                def build(size=size, core=core):
                    return [("a", ellipsoid((0, 0, size * 0.9), (size, size * 0.8, size * 1.0), segs=12, rings=8), None),
                            ("t", tube((0, 0, size * 1.2), (0, 0, size * 3.2), size * 0.82, 0.0, segs=12), None),
                            ("c", ellipsoid((0, -size * 0.45, size * 1.15), (size * 0.5, size * 0.45, size * 0.75), segs=10, rings=6), "#fff1b8")]
                g = mote(i, build, cc, rim=darken(cc, 0.5))
            elif style == "gold":
                def build(size=size):
                    return [("a", ellipsoid((0, 0, 0), (size * 0.9,) * 3, segs=12, rings=8), None),
                            ("c", ellipsoid((-size * 0.25, -size * 0.6, size * 0.25), (size * 0.38,) * 3, segs=8, rings=6), "#ffffff")]
                g = mote(i, build, cc, rim=darken(cc, 0.45))
            elif style == "smoke":
                def build(size=size):
                    return [("a", ellipsoid((0, 0, 0), (size,) * 3, segs=12, rings=8), None),
                            ("b", ellipsoid((size * 0.7, size * 0.1, -size * 0.2), (size * 0.7,) * 3, segs=10, rings=6), None),
                            ("d", ellipsoid((-size * 0.65, size * 0.1, -size * 0.25), (size * 0.6,) * 3, segs=10, rings=6), None)]
                g = mote(i, build, lighten(cc, 0.3), flat=False, alpha=0.5, outline=False)
            else:  # spark: a little zigzag bolt standing up
                s = size
                pts = [(-0.2 * s, 3.4 * s), (1.3 * s, 3.4 * s), (0.5 * s, 1.9 * s), (1.4 * s, 1.9 * s), (-0.6 * s, -0.4 * s), (0.0, 1.3 * s), (-0.9 * s, 1.3 * s)]
                def build(pts=pts, s=s):
                    return [("a", slab([(x - 0.3 * s, z - 1.4 * s) for x, z in pts], s * 0.5, bevel=s * 0.08), None)]
                g = mote(i, build, cc, rim=darken(cc, 0.55))
            for f, t in frames():
                k = (t * cycles + ph) % 1
                dx = math.cos(a) * w * 0.45 * (1 - k * 0.3); dy = math.sin(a) * h * 0.45
                alpha = math.sin(k * math.pi)
                if style == "smoke": sc = (0.9 + k * 1.6) * (alpha ** 0.6)
                elif style == "flame": sc = alpha ** 0.6 * (1 - 0.35 * k)
                elif style == "spark": sc = (1.0 if math.sin(2.0 * f + i * 3) > -0.2 else 0.0) * (alpha ** 0.4)
                else: sc = alpha ** 0.5
                loc = sxy(dx, dy, k * rise)
                kf(g, f, loc=loc, rot=(-35 if style == "spark" else 0, 0, 0), sc=max(sc, 0.0001))   # bolts face the camera
    else:
        # orbiters: frost sparkles, leaves, petals, stars, koi (water), little sparkles (rainbow)
        nm = R["motes"]; shift = nc
        if style == "water": nm, shift = 6, 2
        if style == "rainbow": nm, shift = 10, 5
        for i in range(nm):
            ci = i % (2 if style == "water" else nc)
            cc = (["#ff9a4a", "#fff6ee"][ci]) if style == "water" else cols[ci]
            size = tile * (0.045 + 0.02 * ((ci * 7) % 3) / 2) * MOTE
            if style == "frost":
                def build(size=size):
                    return [("a", star3d(size * 1.25, 0.32, size * 0.35, n=4), None),
                            ("b", star3d(size * 0.7, 0.3, size * 0.25, n=4), "#ffffff")]
                g = mote(i, build, cc, rim="#3f86b0")
            elif style == "leaf":
                s = size
                lp = [(0.55 * s * math.sin(math.pi * k / 8) ** 0.8, -1.1 * s + 2.2 * s * k / 8) for k in range(9)] + \
                     [(-0.55 * s * math.sin(math.pi * k / 8) ** 0.8, -1.1 * s + 2.2 * s * k / 8) for k in range(7, 0, -1)]
                def build(lp=lp, s=s):
                    return [("a", slab(lp, s * 0.22, bevel=s * 0.07), None),
                            ("v", slab([(-0.05 * s, -1.0 * s), (0.05 * s, -1.0 * s), (0.04 * s, 0.9 * s), (-0.04 * s, 0.9 * s)], s * 0.05, y=-s * 0.13), darken(cc, 0.3))]
                g = mote(i, build, cc, rim=darken(cc, 0.55))
            elif style == "petal":
                s = size
                pp = [(0, 0.7 * s)] + [(math.cos(math.radians(a)) * 0.62 * s, math.sin(math.radians(a)) * 1.0 * s) for a in range(104, 437, 12)]
                def build(pp=pp, s=s):
                    return [("a", slab(pp, s * 0.2, bevel=s * 0.08), None)]
                g = mote(i, build, cc, rim="#c8607e")
            elif style == "water":
                s = size * 1.1
                def build(s=s, cc=cc):
                    return [("a", ellipsoid((0, 0, 0), (s * 1.3, s * 0.55, s * 0.5), segs=14, rings=8), None),
                            ("t", slab([(-1.15 * s, 0), (-2.0 * s, 0.55 * s), (-1.8 * s, 0), (-2.0 * s, -0.55 * s)], s * 0.18, bevel=s * 0.05), None),
                            ("p", ellipsoid((0.25 * s, -0.25 * s, 0.25 * s), (s * 0.45, s * 0.3, s * 0.28), segs=10, rings=6), "#ff9a4a" if cc != "#ff9a4a" else "#fff6ee")]
                g = mote(i, build, cc, rim="#9a4a1a")
            else:  # star (starfall) and rainbow sparkles
                s = size * (0.8 if style == "rainbow" else 1.0)
                def build(s=s):
                    return [("a", star3d(s * 1.25, 0.46, s * 0.4, n=5), None)]
                g = mote(i, build, cc, rim=darken(cc, 0.5))
            for f, t in frames():
                a = 2 * math.pi * (i + shift * t) / nm
                L = 0.5 + 0.5 * math.sin(2 * a + 1.0)
                lift = tile * (0.15 + 0.35 * L + 0.08 * math.sin(2 * math.pi * 2 * t + 3 * a))
                if style == "water": lift = tile * (0.06 + 0.05 * math.sin(2 * math.pi * 2 * t + 2 * a))
                dx, dy = math.cos(a) * w * 0.55, math.sin(a) * h * 0.55
                loc = sxy(dx, dy, lift)
                if style == "water":
                    # swim along the ring (direction of travel), tail wagging
                    heading = math.degrees(math.atan2(-math.cos(a) * h * ky, -math.sin(a) * w))
                    kf(g, f, loc=loc, rot=(0, 0, heading + 12 * math.sin(2 * math.pi * 4 * t + i)))
                elif style in ("leaf", "petal"):
                    # tumble: turn about the facing axis and flutter about the long axis (whole turns per loop)
                    kf(g, f, loc=loc, rot=(-35 + 35 * math.sin(2 * math.pi * 2 * t + i), 360 * t * (1 if i % 2 else -1) + i * 40, 25 * math.sin(2 * math.pi * t + i)))
                else:
                    tw = 1.0 + 0.18 * math.sin(2 * math.pi * 3 * t + i * 1.7)
                    kf(g, f, loc=loc, rot=(-35, math.degrees(a) + 360 * t * (1 if i % 2 else -1), 0), sc=tw)

    TARGETS.append(dict(name=f"{aid}--back", layers=[BACK], rect=[col0 - 16 / 15, row0 - 0.3, col0 + 16 / 15, row0 + 1 / 3], top=1.5,
                        anchor=[col0, row0], group="auras", frames=[1, N], fps=10, loop=True,
                        note=f"{aname}: back layer (under the hero)"))
    TARGETS.append(dict(name=f"{aid}--front", layers=[FRONT], rect=[col0 - 16 / 15, row0 - 0.3, col0 + 16 / 15, row0 + 1 / 3], top=1.5,
                        anchor=[col0, row0], group="auras", frames=[1, N], fps=10, loop=True,
                        note=f"{aname}: front layer (over the hero)"))

save(A.out, N)
