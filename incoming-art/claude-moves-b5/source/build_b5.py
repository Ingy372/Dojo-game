"""
Dojo Ascent - art audit batch B5 (Claude Code, Dec 12, 2026): practice move icons for the kata and drill step cards.
Replaces the code-drawn placeholders in apps/client/src/ui/practicePad.ts:383-545 (drawMoveIcon).

12 base icons (fist, foot, forearm, knife hand, elbow, knee, stance, turn, escape, bow, kiai, breath) plus 7 small
direction tags (up, down, forward, back, arc, spin, double) that sit in the bottom-right corner of a base icon,
and 4 short motion loops (punch, kick, kiai, breath). Same toon look and 128 x 128 targets as batch B1, with a
slightly thicker outline because the step cards show these at about 36 px.

    blender -b -P build_b5.py -- --out <abs>/incoming-art/claude-moves-b5/source/b5.blend
    blender -b <abs>/.../b5.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-moves-b5/sprites
"""
import bpy, bmesh, math, sys, os, argparse
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iconkit as K_
from iconkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
scene = start("MovesB5", frames=12, fps=12)

OW = 0.032
SKIN, SKIN_D = "#f1c29a", "#d99b70"
GI, GI_D = "#f7f4ec", "#d9d3c4"
GOLD, GOLD_D, GOLD_L = "#f4c247", "#c98f2a", "#ffe38a"
INK = "#2a2335"
MAT, MAT_D = "#d9cf8f", "#4f7a4a"
AIR = "#a8e2f5"


def xf(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts); return bm


def rot(deg):
    """In-plane turn, counter-clockwise on screen."""
    return Matrix.Rotation(math.radians(-deg), 4, "Y")


def spark(ic, name, x, z, r=0.13, y=-0.25, parent=None, n=4):
    ic.put(name, slab(star_pts(r, 0.38, n, x, z, rot=90 if n == 4 else 90), 0.04, bevel=0.008, y=y), GOLD_L, flat=False, parent=parent, ow=OW * 0.8)


def fist(ic, pre, m, parent=None):
    """A right-facing fist (knuckles toward +x): four curled finger rolls on the front, the thumb across them."""
    ic.put(pre + "back", xf(ellipsoid((-0.06, 0.02, 0.0), (0.17, 0.12, 0.215), segs=28, rings=16), m), SKIN, parent=parent, ow=OW)
    for i, z in enumerate((0.135, 0.045, -0.045, -0.135)):
        ic.put(f"{pre}f{i}", xf(capsule((-0.07, -0.08, z), (0.11 - abs(z) * 0.15, -0.08, z), 0.064), m), SKIN, parent=parent, ow=OW * 0.8)
    ic.put(pre + "thumb", xf(capsule((-0.17, -0.15, -0.0), (0.03, -0.17, -0.075), 0.056), m), SKIN, parent=parent, ow=OW * 0.65)


def chaikin(pts, it=3):
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


def arm(ic, pre, m, length=0.5, parent=None, sleeve=True):
    """Wrist and gi sleeve coming in from the left of a fist or hand at the origin."""
    ic.put(pre + "wrist", xf(tube((-0.33, 0.02, 0), (-0.1, 0.02, 0), 0.115, 0.12, segs=20), m), SKIN, parent=parent, ow=OW)
    if sleeve:
        ic.put(pre + "sleeve", xf(tube((-0.3 - length, 0.02, 0), (-0.28, 0.02, 0), 0.19, 0.21, segs=24), m), GI, parent=parent, ow=OW)
        ic.put(pre + "cuff", xf(tube((-0.31, 0.02, 0), (-0.28, 0.02, 0), 0.205, 0.205, segs=24), m), GI_D, parent=parent, outline=False)


def knife_hand(ic, pre, m, parent=None):
    """An open hand, fingers together, pointing +x, thumb tucked along the top."""
    def rr(x0, z0, x1, z1, r, n=6):
        pts = []
        for cx, cz, a in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
            pts += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
        return pts
    ic.put(pre + "palm", xf(slab(rr(-0.2, -0.16, 0.12, 0.15, 0.08), 0.16, bevel=0.04, y=0.0), m), SKIN, parent=parent, ow=OW)
    ic.put(pre + "fingers", xf(slab(rr(0.0, -0.14, 0.46, 0.12, 0.11), 0.13, bevel=0.035, y=0.0), m), SKIN, parent=parent, ow=OW)
    for z in (-0.068, 0.0, 0.065):
        ic.put(f"{pre}g{z}", xf(slab([(0.12, z - 0.007), (0.4, z - 0.007), (0.4, z + 0.007), (0.12, z + 0.007)], 0.01, y=-0.086), m), SKIN_D, outline=False, flat=True, parent=parent)
    ic.put(pre + "thumb", xf(capsule((-0.17, -0.1, 0.1), (0.05, -0.11, 0.09), 0.056), m), SKIN, parent=parent, ow=OW * 0.8)


def footprint(ic, pre, x, z, mirror=1, s=1.0, y=-0.03, color=SKIN, parent=None):
    sole = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        w = 0.1 if math.sin(t) > 0 else 0.085          # wider at the ball, narrower heel
        sole.append((x + mirror * (math.cos(t) * w + 0.02 * math.sin(t) ** 2) * s, z + (math.sin(t) * 0.2 - 0.03) * s))
    ic.put(pre + "sole", slab(sole, 0.03, bevel=0.01, y=y), color, parent=parent, ow=OW * 0.7)
    for i, (tx, tz, r) in enumerate(((0.07, 0.23, 0.05), (0.0, 0.25, 0.038), (-0.055, 0.235, 0.033), (-0.095, 0.205, 0.028), (-0.12, 0.165, 0.025))):
        ic.put(f"{pre}t{i}", slab(circle_pts(r * s, 14, x + mirror * tx * s, z + tz * s), 0.03, bevel=0.008, y=y), color, parent=parent, ow=OW * 0.6)


# ------------------------------------------------------------------ 1. fist (punch)
def build_fist(ic, parent=None):
    m = Matrix.Translation((0.22, 0, 0.02)) @ Matrix.Scale(1.5, 4)
    arm(ic, "", m, length=0.2, parent=parent); fist(ic, "", m, parent=parent)

ic = Icon("fist", 0, yaw=-24, outline=OW / 1.22, scale=1.22)
build_fist(ic)
ic.target("fist", "Fist: punches, back fists (practice step cards)")

# ------------------------------------------------------------------ 2. foot (kick)
FOOT = chaikin([(-0.3, -0.21), (0.22, -0.21), (0.36, -0.16), (0.47, -0.06), (0.5, 0.03), (0.43, 0.05), (0.32, -0.01), (0.12, 0.06),
                 (-0.04, 0.16), (-0.06, 0.3), (-0.3, 0.3), (-0.33, 0.06), (-0.37, -0.1)], 3)

def build_foot(ic, parent=None):
    ic.put("foot", slab(FOOT, 0.2, bevel=0.07), SKIN, parent=parent, ow=OW)
    ic.put("pant", tube((-0.17, 0.0, 0.24), (-0.3, 0.0, 0.66), 0.19, 0.24, segs=24), GI, parent=parent, ow=OW)
    ic.put("hem", tube((-0.165, 0.0, 0.22), (-0.18, 0.0, 0.28), 0.195, 0.195, segs=24), GI_D, parent=parent, outline=False)
    ic.put("toeline", slab([(0.36, 0.0), (0.38, -0.01), (0.33, -0.12), (0.31, -0.11)], 0.01, y=-0.171), SKIN_D, outline=False, flat=True, parent=parent)

ic = Icon("foot", 1, yaw=-12, outline=OW / 1.05, scale=1.05)
build_foot(ic)
spark(ic, "spark", 0.6, -0.12, r=0.13, y=-0.2)
ic.target("foot", "Foot: kicks (practice step cards)")

# ------------------------------------------------------------------ 3. forearm (block)
ic = Icon("forearm", 2, yaw=-18, outline=OW)
m = Matrix.Translation((0.3, 0, 0.3)) @ rot(48) @ Matrix.Scale(1.05, 4)
arm(ic, "", m, length=0.42); fist(ic, "", m)
ic.put("fa", xf(tube((-0.62, 0.02, 0), (-0.25, 0.02, 0), 0.125, 0.125, segs=20), m), SKIN, ow=OW)   # bare forearm, the blocking edge
ic.put("sl2", xf(tube((-1.0, 0.02, 0), (-0.6, 0.02, 0), 0.2, 0.22, segs=24), m), GI, ow=OW)
ic.put("cuff2", xf(tube((-0.63, 0.02, 0), (-0.58, 0.02, 0), 0.225, 0.225, segs=24), m), GI_D, ow=OW * 0.7)
spark(ic, "spark", -0.3, 0.38, r=0.15, y=-0.2)
for i, a in enumerate((110, 145, 180)):
    x0, z0 = -0.3 + 0.2 * math.cos(math.radians(a)), 0.38 + 0.2 * math.sin(math.radians(a))
    x1, z1 = -0.3 + 0.32 * math.cos(math.radians(a)), 0.38 + 0.32 * math.sin(math.radians(a))
    ic.put(f"ln{i}", capsule((x0, -0.2, z0), (x1, -0.2, z1), 0.022), GOLD, ow=OW * 0.6)
ic.target("forearm", "Forearm with a spark on its edge: blocks (practice step cards)")

# ------------------------------------------------------------------ 4. knife hand / open hand
ic = Icon("knife-hand", 3, yaw=-20, outline=OW / 1.2, scale=1.2)
m = Matrix.Translation((0.02, 0, 0.0)) @ rot(40) @ Matrix.Scale(1.08, 4)
arm(ic, "", m, length=0.25); knife_hand(ic, "", m)
ic.target("knife-hand", "Open hand, fingers together: knife-hand blocks, spear hand, palm and chin strikes, parry")

# ------------------------------------------------------------------ 5. elbow
ic = Icon("elbow", 4, yaw=-16, outline=OW / 0.92, scale=0.92)
path = [(-0.62, 0, -0.31), (-0.4, 0, -0.3), (0.05, 0, -0.27), (0.2, 0, -0.22)]
ic.put("upper", sweep(path, 0.2, segs=24, r1=0.19), GI, ow=OW)
ic.put("joint", ellipsoid((0.24, 0, -0.18), (0.21, 0.2, 0.21), segs=24, rings=14), GI, ow=OW)
ic.put("lower", sweep([(0.24, 0, -0.16), (0.08, 0, 0.12), (-0.08, 0, 0.3)], 0.19, segs=24, r1=0.18), GI, ow=OW)
ic.put("cuff", tube((-0.11, 0, 0.35), (-0.07, 0, 0.29), 0.19, 0.19, segs=24), GI_D, ow=OW * 0.7)
m = Matrix.Translation((-0.28, 0, 0.56)) @ rot(122) @ Matrix.Scale(0.95, 4)
ic.put("wrist", xf(tube((-0.33, 0.02, 0), (-0.1, 0.02, 0), 0.115, 0.12, segs=20), m), SKIN, ow=OW)
fist(ic, "", m)
spark(ic, "spark", 0.5, -0.36, r=0.15, y=-0.25)
ic.target("elbow", "Bent arm with a spark on the elbow: elbow strikes, spin elbow")

# ------------------------------------------------------------------ 6. knee
ic = Icon("knee", 5, yaw=-14, outline=OW)
ic.put("thigh", capsule((-0.36, 0, -0.52), (0.12, 0, 0.12), 0.17), GI, ow=OW)
ic.put("shin", capsule((0.12, 0, 0.12), (0.2, 0, -0.38), 0.15), GI, ow=OW)
ic.put("hem", tube((0.19, 0, -0.34), (0.2, 0, -0.42), 0.155, 0.155, segs=24), GI_D, outline=False)
ic.put("foot", slab(chaikin([(0.12, -0.38), (0.28, -0.38), (0.42, -0.58), (0.44, -0.68), (0.36, -0.7), (0.14, -0.5)], 3), 0.18, bevel=0.06), SKIN, ow=OW)
spark(ic, "spark", 0.38, 0.36, r=0.16, y=-0.25)
for i, a in enumerate((20, 55, 90)):
    x0, z0 = 0.12 + 0.3 * math.cos(math.radians(a)), 0.12 + 0.3 * math.sin(math.radians(a))
    ic.put(f"ln{i}", capsule((x0, -0.2, z0), (x0 + 0.1 * math.cos(math.radians(a)), -0.2, z0 + 0.1 * math.sin(math.radians(a))), 0.022), GOLD, ow=OW * 0.6)
ic.target("knee", "Raised knee with a spark: knee strikes")

# ------------------------------------------------------------------ 7. stance (two footprints on a mat)
ic = Icon("stance", 6, tilt=-8, yaw=0, outline=OW)
ic.put("mat", slab([(-0.66, -0.52), (0.66, -0.52), (0.66, 0.5), (-0.66, 0.5)], 0.08, bevel=0.03, y=0.04), MAT_D, ow=OW)
ic.put("matin", slab([(-0.58, -0.44), (0.58, -0.44), (0.58, 0.42), (-0.58, 0.42)], 0.02, y=-0.01), MAT, outline=False)
for i in range(1, 4):
    z = -0.44 + i * 0.215
    ic.put(f"weave{i}", slab([(-0.58, z - 0.006), (0.58, z - 0.006), (0.58, z + 0.006), (-0.58, z + 0.006)], 0.005, y=-0.022), "#c2b777", outline=False, flat=True)
footprint(ic, "L", -0.27, -0.06, mirror=-1, s=1.45)
footprint(ic, "R", 0.29, 0.0, mirror=1, s=1.45)
ic.target("stance", "Two footprints on a mat: stances and steps")

# ------------------------------------------------------------------ 8. turn (one footprint, a round arrow)
ic = Icon("turn", 7, tilt=-8, outline=OW)
ic.put("mat", disc(0.6, 0.08, y=0.04, segs=48), MAT_D, ow=OW)
ic.put("matin", disc(0.52, 0.02, y=-0.01, segs=48), MAT, outline=False)
footprint(ic, "F", 0.0, -0.02, s=1.3)
ic.put("arrow", arc_arrow(0.6, 200, -100, w=0.11, head=0.2, depth=0.07, cx=0, cz=0), GOLD, ow=OW, at=(0, -0.08, 0))
ic.target("turn", "Footprint with a round arrow: turns, spins")

# ------------------------------------------------------------------ 9. escape (wrist breaking out of a hold)
ic = Icon("escape", 8, yaw=-10, outline=OW)
m = Matrix.Translation((0.0, 0, 0.36)) @ rot(90) @ Matrix.Scale(1.15, 4)
arm(ic, "", m, length=0.3); fist(ic, "", m)
for side in (-1, 1):
    a0, a1 = (110, 250) if side < 0 else (-70, 70)
    ic.put(f"ring{side}", sweep([(side * 0.12 + 0.24 * math.cos(math.radians(a0 + (a1 - a0) * i / 16)), -0.1, 0.08 + 0.24 * math.sin(math.radians(a0 + (a1 - a0) * i / 16))) for i in range(17)], 0.06, segs=16), "#8e6cd8", ow=OW)
    for i, a in enumerate((-30, 0, 30)):
        aa = math.radians(a); bx = side * 0.5
        ic.put(f"pop{side}{i}", capsule((bx + side * 0.02 * math.cos(aa), -0.2, 0.08 + 0.2 * math.sin(aa)), (bx + side * 0.15 * math.cos(aa), -0.2, 0.08 + 0.2 * math.sin(aa) + 0.13 * math.sin(aa)), 0.026), GOLD, ow=OW * 0.6)
ic.target("escape", "Fist pulling up out of a broken purple ring: escapes and releases from holds and grabs")

# ------------------------------------------------------------------ 10. bow (a student bowing)
ic = Icon("bow", 9, yaw=-6, outline=OW)
ic.put("mat", box((0, 0.0, -0.66), (1.1, 0.4, 0.07), bevel=0.02), MAT_D, ow=OW)
for s in (-1, 1):
    ic.put(f"leg{s}", capsule((-0.12, s * 0.07, -0.08), (-0.12, s * 0.07, -0.52), 0.1), GI, ow=OW)
    ic.put(f"foot{s}", ellipsoid((-0.07, s * 0.07, -0.6), (0.11, 0.06, 0.045)), SKIN, ow=OW * 0.7)
lean = math.radians(52)
hip = Vector((-0.12, 0, -0.04)); sh = hip + Vector((math.sin(lean), 0, math.cos(lean))) * 0.44
ic.put("torso", capsule(tuple(hip), tuple(sh), 0.16), GI, ow=OW)
ic.put("belt", tube(tuple(hip + Vector((math.sin(lean), 0, math.cos(lean))) * 0.02), tuple(hip + Vector((math.sin(lean), 0, math.cos(lean))) * 0.1), 0.172, 0.172, segs=24), "#2b2b33", ow=OW * 0.7)
ic.put("knot", ellipsoid(tuple(hip + Vector((0.12, -0.13, 0.08))), (0.05, 0.04, 0.04)), "#2b2b33", ow=OW * 0.6)
hd = sh + Vector((math.sin(lean + 0.25), 0, math.cos(lean + 0.25))) * 0.2
ic.put("head", ellipsoid(tuple(hd), (0.15, 0.15, 0.15), segs=24, rings=14), SKIN, ow=OW)
ic.put("hair", ellipsoid(tuple(hd + Vector((-0.04, 0, 0.04))), (0.14, 0.148, 0.13), segs=24, rings=14), "#4a3020", ow=OW)
ic.put("armR", capsule(tuple(sh + Vector((0, -0.12, -0.02))), tuple(hip + Vector((0.12, -0.14, 0.02))), 0.075), GI, ow=OW * 0.8)
ic.put("hand", ellipsoid(tuple(hip + Vector((0.14, -0.15, -0.02))), (0.06, 0.05, 0.07)), SKIN, ow=OW * 0.7)
ic.target("bow", "A student bowing on the mat: bows, respect steps")

# ------------------------------------------------------------------ 11. kiai (shout burst)
def build_kiai(ic, parent=None):
    pts = []
    n = 14
    for i in range(2 * n):
        a = math.radians(90 + i * 180 / n)
        r = (0.62 if i % 4 == 0 else 0.54) if i % 2 == 0 else 0.4
        pts.append((math.cos(a) * r * 1.08, math.sin(a) * r * 0.95))
    ic.put("burst", slab(pts, 0.12, bevel=0.025), "#fff1c2", parent=parent, ow=OW)
    ic.put("burst2", slab([(x * 0.7, z * 0.7) for x, z in pts], 0.02, y=-0.07), "#ffd34d", outline=False, parent=parent)
    ic.put("bar", slab([(-0.085, 0.36), (0.085, 0.36), (0.05, -0.08), (-0.05, -0.08)], 0.07, bevel=0.025, y=-0.1), "#e5503f", parent=parent, ow=OW)
    ic.put("dot", slab(circle_pts(0.075, 20, 0, -0.24), 0.07, bevel=0.025, y=-0.1), "#e5503f", parent=parent, ow=OW)

ic = Icon("kiai", 10, yaw=0, outline=OW)
build_kiai(ic)
ic.target("kiai", "Shout burst with a red '!': kiai")

# ------------------------------------------------------------------ 12. breath (air swirls)
def swirl(x0, x1, z, r0, turns=1.1, n=40):
    pts = [(x0 + (x1 - x0) * i / 10, 0, z) for i in range(10)]
    for i in range(n + 1):
        t = i / n; a = -math.pi / 2 + t * turns * 2 * math.pi; r = r0 * (1 - 0.65 * t)
        pts.append((x1 + r * math.cos(a), 0, z + r0 + r * math.sin(a)))
    return pts

def build_breath(ic, parent=None):
    for i, (x0, x1, z, r0) in enumerate(((-0.62, 0.12, 0.2, 0.17), (-0.7, 0.3, -0.12, 0.17), (-0.5, 0.0, -0.44, 0.13))):
        ic.put(f"s{i}", sweep(swirl(x0, x1, z, r0), 0.055, segs=12, r1=0.03), AIR, parent=parent, ow=OW)

ic = Icon("breath", 11, outline=OW)
build_breath(ic)
ic.target("breath", "Three air swirls: breathing, calm, ready")

# ------------------------------------------------------------------ direction tags (bottom-right corner)
TAGS = [("tag-up", "up"), ("tag-down", "down"), ("tag-forward", "forward"), ("tag-back", "back"), ("tag-arc", "arc"), ("tag-spin", "spin"), ("tag-double", "double")]
for j, (name, kind) in enumerate(TAGS):
    ic = Icon(name, 16 + j, outline=OW)
    cx, cz, R = 0.5, -0.5, 0.27
    ic.put("rim", disc(R, 0.06, x=cx, z=cz, y=0.02, segs=40), GOLD_D, ow=OW)
    ic.put("face", disc(R - 0.04, 0.02, x=cx, z=cz, y=-0.02, segs=40), "#2d2245", outline=False, flat=True)
    y = -0.06
    if kind in ("up", "down", "forward", "back"):
        d = {"up": (0, 1), "down": (0, -1), "forward": (1, 0), "back": (-1, 0)}[kind]
        ic.put("arr", straight_arrow(cx - d[0] * 0.15, cz - d[1] * 0.15, cx + d[0] * 0.16, cz + d[1] * 0.16, w=0.075, head=0.15, depth=0.04), GOLD, ow=OW * 0.6, at=(0, y, 0))
    elif kind == "arc":
        ic.put("arr", arc_arrow(0.13, 200, 10, w=0.065, head=0.12, depth=0.04, cx=cx, cz=cz - 0.06), GOLD, ow=OW * 0.6, at=(0, y, 0))
    elif kind == "spin":
        ic.put("arr", arc_arrow(0.13, 120, -170, w=0.06, head=0.11, depth=0.04, cx=cx, cz=cz), GOLD, ow=OW * 0.6, at=(0, y, 0))
    else:
        for k, dx in enumerate((-0.07, 0.06)):
            ic.put(f"chev{k}", slab([(cx + dx - 0.07, cz + 0.13), (cx + dx + 0.01, cz + 0.13), (cx + dx + 0.1, cz), (cx + dx + 0.01, cz - 0.13), (cx + dx - 0.07, cz - 0.13), (cx + dx + 0.02, cz)], 0.04, bevel=0.008, y=y), GOLD, ow=OW * 0.6)
    ic.target(name, f"Direction tag '{kind}': drawn on top of a base icon, sits in its bottom-right corner", group="tags")

# ------------------------------------------------------------------ motion loops
# punch: chamber, thrust, hold, pull back (8 frames, 12 fps, loop)
ic = Icon("fist-anim", 24, yaw=-24, outline=OW / 1.15, scale=1.15)
g = ic.group("arm")
m = Matrix.Translation((0.22, 0, 0.02)) @ Matrix.Scale(1.4, 4)
arm(ic, "", m, length=0.2, parent=g); fist(ic, "", m, parent=g)
st = ic.group("streaks", loc=(-0.05, 0, 0))
for i, z in enumerate((0.2, 0.0, -0.2)):
    ic.put(f"st{i}", capsule((-0.75 + abs(z), -0.25, z), (-0.35 + abs(z) * 0.5, -0.25, z), 0.03), GOLD, parent=st, ow=OW * 0.6)
for f, x, s in ((1, -0.16, 0.0), (2, -0.2, 0.0), (3, -0.02, 0.8), (4, 0.1, 1.0), (5, 0.1, 1.0), (6, 0.08, 0.6), (7, -0.04, 0.0), (8, -0.13, 0.0)):
    kf(g, f, loc=(x, 0, 0)); kf(st, f, loc=(x - 0.05, 0, 0), sc=(max(s, 0.001), 1, max(s, 0.001)))
ic.target("fist-anim", "Punch loop: the fist pulls back, thrusts forward with gold speed lines, and returns (8 frames, 12 fps)", frames=[1, 8], loop=True, group="anims")

# kick: the leg snaps up from the hip and comes back (8 frames, 12 fps, loop)
ic = Icon("foot-anim", 25, yaw=-12, outline=OW / 1.05, scale=1.05)
hipg = ic.group("hip", loc=(-0.3, 0, 0.66))
build_foot(ic, parent=hipg)
sp = ic.group("spark", loc=(0.6, 0, -0.12))
ic.put("spark", slab(star_pts(0.13, 0.38, 4, 0.6, -0.12), 0.04, bevel=0.008, y=-0.2), GOLD_L, parent=sp, ow=OW * 0.8)
for f, a, s in ((1, -26, 0), (2, -30, 0), (3, -14, 0), (4, 0, 1.0), (5, 2, 1.15), (6, -4, 0.6), (7, -16, 0), (8, -24, 0)):
    kf(hipg, f, loc=(-0.3, 0, 0.66), rot=(0, a, 0)); kf(sp, f, loc=(0.6, 0, -0.12), sc=max(s, 0.001))
ic.target("foot-anim", "Kick loop: the foot swings up from the hip, a spark at the top, and swings back (8 frames, 12 fps)", frames=[1, 8], loop=True, group="anims")

# kiai: the burst pops and wobbles (6 frames, 12 fps, loop)
ic = Icon("kiai-anim", 26, outline=OW)
g = ic.group("pop")
build_kiai(ic, parent=g)
for f, s, r in ((1, 0.86, 0), (2, 1.08, -4), (3, 1.0, 3), (4, 1.03, -2), (5, 0.96, 1), (6, 0.9, 0)):
    kf(g, f, sc=s, rot=(0, r, 0))
ic.target("kiai-anim", "Kiai loop: the shout burst pops and wobbles (6 frames, 12 fps)", frames=[1, 6], loop=True, group="anims")

# breath: the swirls drift and swell, in and out (12 frames, 12 fps, loop)
ic = Icon("breath-anim", 27, outline=OW)
g = ic.group("air")
build_breath(ic, parent=g)
for f in range(1, 13):
    t = (f - 1) / 12; w = math.sin(t * 2 * math.pi)
    kf(g, f, loc=(0.05 * w, 0, 0), sc=(1 + 0.06 * w, 1, 1 + 0.06 * w))
ic.target("breath-anim", "Breath loop: the air swirls swell and settle, one slow breath per second (12 frames, 12 fps)", frames=[1, 12], loop=True, group="anims")

save(A.out)
