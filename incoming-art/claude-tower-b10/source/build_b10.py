"""
Dojo Ascent - art audit batch B10 "Tower bits" (Claude Code, Dec 12, 2026). Waiting for Jay's OK.
Replaces pictures the game draws in code (docs/art-audit-2026-12-12.md, B10):
  twist icons (lantern, ice, bell)        ui/twist.ts:6-26
  Loom Keeper's flying spool             scenes/GameScene.ts:1418-1430
  spool icon on the boss bar             scenes/GameScene.ts:3409-3413
  loot drop (plain coloured ball)        scenes/GameScene.ts:3673
  glowing bow mat at the Tower door      scenes/GameScene.ts:3158
  hold ring (marked placeholder)         scenes/GameScene.ts:260-261, 4254-4260
  Gate doors of the promotion ceremony   ui/Celebrations.ts:212-215

Groups (render with --only <group>):
  icons  twist icons + boss-bar spool, 128 x 128 at 80 px per tile, icon look of batch B1
  world  flying spool, loot pouch, bow mat, hold ring: game camera (35 deg), render at --ppt 160 (sharp set)
  gate   promotion Gate: frame, light, doors (30 frames), render at --ppt 160

    B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H=$(pwd -W)/incoming-art/claude-tower-b10
    "$B" -b -P incoming-art/claude-tower-b10/source/build_b10.py -- --out $H/source/b10.blend
    "$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites --only icons
    "$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites --only world --ppt 160
    "$B" -b $H/source/b10.blend -P incoming-art/tools/render_static.py -- --out $H/sprites-gate --only gate --ppt 160
    python incoming-art/claude-tower-b10/source/make_preview.py
"""
import sys, os, math, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import bmesh
from mathutils import Vector, Matrix
import kit_b as kb
from kit_b import (M, Prop, kf, linear, slab, flat_slab, disc, sweep, ring_pts, lathe, star_pts, circle_pts, xform,
                   rotx, roty, rotz, T, ellipsoid, tube, box, OUTLINE_W, COS)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
kb.start("TowerB10", frame_end=30, fps=12)
ICON_OUTLINE = 0.024
WORLD_OUTLINE = 0.016          # about 2.5 px at 160 px per tile
GOLD, GOLD_D, GOLD_L = "#f4c247", "#c98f2a", "#ffe38a"
INK = "#2a2335"

# ================================================================== icons (128 x 128)
# ------------------------------------------------------------------ twist: lantern (sways)
ic = Prop("twist-lantern", 0.8, 0.8, tilt=-26, yaw=-8, outline=ICON_OUTLINE)
sw = ic.group("sway", loc=(0, 0, 0.66))
PAPER = M("#ff8a3d", shadow=0.78, hi=1.14)
ic.put("loop", sweep([(math.cos(math.radians(a)) * 0.07, 0, 0.6 + math.sin(math.radians(a)) * 0.07) for a in range(-20, 205, 15)], 0.018), "#5a3420", parent=sw)
ic.put("capt", tube((0, 0, 0.38), (0, 0, 0.5), 0.2, 0.17, segs=32), "#5a3420", parent=sw)
ic.put("capb", tube((0, 0, -0.5), (0, 0, -0.38), 0.17, 0.2, segs=32), "#5a3420", parent=sw)
ic.put("paper", ellipsoid((0, 0, 0), (0.37, 0.37, 0.44), segs=40, rings=24), PAPER, smooth=True, parent=sw)
for z in (-0.33, -0.22, -0.11, 0.0, 0.11, 0.22, 0.33):
    r = 0.37 * math.sqrt(max(0.0, 1 - (z / 0.44) ** 2)) + 0.003
    ic.put(f"rib{z}", sweep(ring_pts(r, 48, z), 0.011, segs=8, closed=True), "#c4502a", outline=False, smooth=True, parent=sw)
ic.put("cord", tube((0, 0, -0.62), (0, 0, -0.5), 0.025, 0.025, segs=10), "#d8352a", parent=sw)
ic.put("tassel", tube((0, 0, -0.78), (0, 0, -0.6), 0.075, 0.03, segs=16), "#d8352a", parent=sw)
for f in range(12): kf(sw, f + 1, loc=(0, 0, 0.66), rot=(0, 6 * math.sin(2 * math.pi * f / 12), 0))
ic.icon_target("twist-lantern", "Twist icon: paper lantern (dark rooms)", frames=[1, 1])
ic.icon_target("twist-lantern-sway", "Twist icon: lantern swaying gently (loop, 12 frames at 12 fps)", frames=[1, 12], loop=True)

# ------------------------------------------------------------------ twist: ice (snowflake, slow turn)
ic = Prop("twist-ice", 3.8, 0.8, tilt=-35, outline=ICON_OUTLINE)
sp = ic.group("spin")
ICE, ICE_L = M("#8fcaf8", shadow=0.72), M("#e4f5ff", shadow=0.85)
def arm_pts(a):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    def R(x, z): return (x * ca - z * sa, x * sa + z * ca)
    w = 0.05
    return [R(*p) for p in ((0.05, -w), (0.5, -w), (0.6, 0), (0.5, w), (0.05, w))]
def branch_pts(a, at, ang, ln):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    def R(x, z): return (x * ca - z * sa, x * sa + z * ca)
    out = []
    for s in (1, -1):
        b = math.radians(ang * s); w = 0.032
        dx, dz = math.cos(b), math.sin(b); nx, nz = -dz, dx
        p0 = (at, 0); p1 = (at + dx * ln, dz * ln)
        out.append([R(p0[0] + nx * w, p0[1] + nz * w), R(p1[0] + nx * w * 0.6, p1[1] + nz * w * 0.6), R(p1[0] + dx * 0.035, p1[1] + dz * 0.035),
                    R(p1[0] - nx * w * 0.6, p1[1] - nz * w * 0.6), R(p0[0] - nx * w, p0[1] - nz * w)])
    return out
for i in range(6):
    a = 90 + i * 60
    ic.put(f"arm{i}", slab(arm_pts(a), 0.08, bevel=0.018), ICE, parent=sp)
    for j, (at, ln) in enumerate(((0.27, 0.17), (0.42, 0.11))):
        for k, pts in enumerate(branch_pts(a, at, 52, ln)):
            ic.put(f"br{i}{j}{k}", slab(pts, 0.07, bevel=0.012), ICE, parent=sp)
hexa = [(math.cos(math.radians(30 + 60 * i)) * 0.15, math.sin(math.radians(30 + 60 * i)) * 0.15) for i in range(6)]
ic.put("hex", slab(hexa, 0.12, bevel=0.025), ICE, parent=sp)
ic.put("gem", slab([(x * 0.5, z * 0.5) for x, z in hexa], 0.02, y=-0.065), ICE_L, outline=False, parent=sp)
ic.put("shine", slab([(-0.1, 0.36), (-0.06, 0.36), (-0.06, 0.48), (-0.1, 0.48)], 0.01, y=-0.045), M("#ffffff", flat=True), outline=False, parent=sp)
for f in range(12): kf(sp, f + 1, rot=(0, -60 * f / 12, 0))
linear(sp)
ic.icon_target("twist-ice", "Twist icon: snowflake (icy floor rooms)", frames=[1, 1])
ic.icon_target("twist-ice-spin", "Twist icon: snowflake turning slowly (loop, 12 frames at 12 fps)", frames=[1, 12], loop=True)

# ------------------------------------------------------------------ twist: bell (rings)
ic = Prop("twist-bell", 6.8, 0.8, tilt=-24, yaw=-6, outline=ICON_OUTLINE)
sw = ic.group("swing", loc=(0, 0, 0.62))
BRONZE = M("#eab045")
prof = [(0, 0.42), (0.07, 0.42), (0.13, 0.39), (0.17, 0.32), (0.19, 0.2), (0.2, 0.05), (0.23, -0.1), (0.29, -0.22),
        (0.36, -0.3), (0.385, -0.345), (0.36, -0.37), (0.3, -0.36), (0, -0.31)]
ic.put("bell", lathe(prof, 48), BRONZE, smooth=True, parent=sw)
ic.put("band1", sweep(ring_pts(0.196, 48, 0.2), 0.016, 8, closed=True), "#b77a22", outline=False, smooth=True, parent=sw)
ic.put("band2", sweep(ring_pts(0.262, 48, -0.17), 0.016, 8, closed=True), "#b77a22", outline=False, smooth=True, parent=sw)
ic.put("lip", sweep(ring_pts(0.375, 48, -0.345), 0.022, 8, closed=True), "#ffd56b", outline=False, smooth=True, parent=sw)
ic.put("shine", slab([(-0.13, 0.25), (-0.09, 0.27), (-0.15, -0.12), (-0.2, -0.13)], 0.01, y=-0.215), M("#fff1b8", flat=True), outline=False, parent=sw)
ic.put("loop", sweep([(math.cos(math.radians(a)) * 0.08, 0, 0.47 + math.sin(math.radians(a)) * 0.08) for a in range(-30, 215, 15)], 0.025), "#d8352a", parent=sw)
cl = ic.group("clapper", loc=(0, 0, 0.0), parent=sw)
ic.put("rod", tube((0, 0, -0.42), (0, 0, 0.0), 0.02, 0.02, segs=8), "#6b4428", parent=cl)
ic.put("ball", ellipsoid((0, 0, -0.44), (0.075, 0.075, 0.075), segs=20, rings=12), "#8a5a22", smooth=True, parent=cl)
for f in range(12):
    ph = 2 * math.pi * f / 12
    kf(sw, f + 1, loc=(0, 0, 0.62), rot=(0, 15 * math.sin(ph), 0))
    kf(cl, f + 1, loc=(0, 0, 0.0), rot=(0, -12 * math.sin(ph - 0.9), 0))
ic.icon_target("twist-bell", "Twist icon: bell (bell rooms)", frames=[1, 1])
ic.icon_target("twist-bell-ring", "Twist icon: bell swinging and ringing (loop, 12 frames at 12 fps)", frames=[1, 12], loop=True)

# ------------------------------------------------------------------ spool (shared by the boss-bar icon and the flying spool)
def spool(P, parent, L, R, flange, thread, thread_d, axle, m=Matrix.Identity(4), tail=True, lay=None):
    t = L * 0.13
    def fl(z0, z1):
        b = 0.18 * t
        return lathe([(0, z0), (R * 0.9, z0), (R, z0 + b * (1 if z1 > z0 else -1)), (R, z1 - b * (1 if z1 > z0 else -1)), (R * 0.9, z1), (0, z1)], 48)
    P.put("flange_t", xform(fl(L / 2 - t, L / 2), m), flange, smooth=True, parent=parent, lay=lay)
    P.put("flange_b", xform(fl(-L / 2, -L / 2 + t), m), flange, smooth=True, parent=parent, lay=lay)
    h = L / 2 - t; rb = R * 0.72
    P.put("thread", xform(lathe([(0, -h), (rb * 0.96, -h), (rb, -h * 0.7), (rb * 1.03, 0), (rb, h * 0.7), (rb * 0.96, h), (0, h)], 48), m), thread, smooth=True, parent=parent, lay=lay)
    n = 6
    for i in range(n):
        z = -h * 0.8 + i * (1.6 * h) / (n - 1)
        pts = [(x, y, z + 0.06 * L * math.sin(math.atan2(y, x)) / 2) for x, y, _ in ring_pts(rb * 1.03 * (1 - 0.12 * (abs(z) / h) ** 2) + 0.002, 40)]
        P.put(f"wind{i}", xform(sweep(pts, 0.008 * L / 0.5, 6, closed=True), m), thread_d, outline=False, smooth=True, parent=parent, lay=lay)
    if axle:
        P.put("axle", xform(tube((0, 0, -L / 2 - 0.05 * L), (0, 0, L / 2 + 0.05 * L), R * 0.22, R * 0.22, segs=20), m), axle, smooth=True, parent=parent, lay=lay)
    if tail:
        pts = [(rb * 0.77, -rb * 0.64, 0.3 * h), (R * 0.97, -R * 0.52, 0.12 * h), (R * 1.14, -R * 0.42, -0.3 * h),
               (R * 1.2, -R * 0.38, -0.85 * h), (R * 1.13, -R * 0.42, -1.3 * h), (R * 1.02, -R * 0.5, -1.5 * h)]
        P.put("tail", xform(sweep(pts, 0.016 * L / 0.5, 8), m), thread, smooth=True, parent=parent, lay=lay)

ic = Prop("spool-icon", 9.8, 0.8, tilt=-28, yaw=-10, outline=ICON_OUTLINE)
spool(ic, None, 1.0, 0.4, M("#ffd36b"), M("#cfc9ec", shadow=0.72), "#9f97cf", M("#a8742e"))
ic.icon_target("spool-icon", "Loom Keeper's gold spool for the boss bar (shown at 24 px while its spool pegs keep it safe)")

# ================================================================== world props (game camera, 160 px per tile)
# ------------------------------------------------------------------ flying spool (tumbles in the air)
P = Prop("spool-fly", 20.0, 2.0, outline=WORLD_OUTLINE)
sp = P.group("spin")
spool(P, sp, 0.48, 0.2, M("#c99258"), M("#cfc9ec", shadow=0.72), "#a59fd0", M("#7e5533"), m=roty(90), tail=False)
for f in range(13): kf(sp, f + 1, rot=(f * 60, f * 30, 0))
linear(sp)
P.target("spool-fly", "Loom Keeper's wooden spool tumbling through the air on its way to the red circle (loop, 12 frames at 12 fps). "
         "The code keeps the arc, the ground shadow and the red warning circle; draw this at the spool's spot. Anchor = the spool's centre",
         [19.5, 1.5, 20.5, 2.5], 0, [20.0, 2.0], frames=[1, 12], loop=True, group="world")

# ------------------------------------------------------------------ loot pouch (rarity-tinted cloth, hop and land, sparkle)
P = Prop("loot", 24.0, 2.0, outline=WORLD_OUTLINE, lay="loot-cloth")
hop = P.group("hop")
CLOTH = M("#f3efe6", shadow=0.70)            # near white: the game tints it with the rarity colour
CLOTH_D = M("#d9d2c2", shadow=0.70)
S = 1.25
def sc(v): return tuple(c * S for c in v)
def frill():
    bm = lathe([(0, 0.322), (0.075, 0.322), (0.085, 0.35), (0.135, 0.43), (0.12, 0.447), (0.06, 0.41), (0, 0.405)], 64)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.1:
            th = math.atan2(v.co.y, v.co.x); k = 1 + 0.09 * math.cos(8 * th)
            v.co.x *= k; v.co.y *= k; v.co.z += 0.02 * math.sin(8 * th)
    return xform(bm, Matrix.Scale(S, 4))
P.put("frill", frill(), CLOTH, smooth=True, parent=hop)
P.put("inside", lathe([(0, 0.405 * S), (0.06 * S, 0.41 * S), (0.0, 0.412 * S)], 32), CLOTH_D, outline=False, smooth=True, parent=hop)
P.put("body0", xform(lathe([(0, 0.0), (0.12, 0.004), (0.19, 0.04), (0.215, 0.11), (0.2, 0.2), (0.15, 0.272), (0.085, 0.315), (0, 0.322)], 48), Matrix.Scale(S, 4)), CLOTH, smooth=True, parent=hop)
P.put("cord", sweep([Vector(p) * S for p in ring_pts(0.088, 32, 0.325)], 0.018 * S, 8, closed=True), M(GOLD), smooth=True, parent=hop, lay="loot")
P.put("knot", ellipsoid(sc((0.0, -0.095, 0.322)), sc((0.032, 0.025, 0.03)), segs=12, rings=8), M(GOLD), smooth=True, parent=hop, lay="loot")
for s in (1, -1):
    P.put(f"end{s}", sweep([sc((0, -0.095, 0.322)), sc((0.03 * s, -0.15, 0.29)), sc((0.05 * s, -0.18, 0.245))], 0.011 * S, 6), M(GOLD), smooth=True, parent=hop, lay="loot")
    P.put(f"bead{s}", ellipsoid(sc((0.052 * s, -0.183, 0.232)), sc((0.024, 0.024, 0.028)), segs=12, rings=8), M(GOLD_D), smooth=True, parent=hop, lay="loot")
patch = xform(slab(star_pts(0.055 * S, 0.5), 0.012 * S), T(0, -0.222 * S, 0.13 * S) @ rotx(-8))
P.put("patch", patch, M(GOLD_L, shadow=0.85), outline=False, parent=hop, lay="loot")
# hop: pops out small, spins up, lands with a squash and one little bounce (24 fps)
for f, z, s3, rz in ((1, 0.0, (0.35, 0.35, 0.35), 0), (3, 0.5, (0.85, 0.85, 0.95), 60), (5, 0.78, (1, 1, 1), 150), (6, 0.8, (1, 1, 1), 200),
                     (8, 0.45, (0.95, 0.95, 1.06), 290), (9, 0.0, (1, 1, 1), 360), (10, 0.0, (1.2, 1.2, 0.76), 360), (11, 0.08, (0.94, 0.94, 1.08), 360),
                     (12, 0.14, (1, 1, 1), 360), (13, 0.05, (1, 1, 1), 360), (14, 0.0, (1.08, 1.08, 0.92), 360), (15, 0.0, (0.98, 0.98, 1.02), 360), (16, 0.0, (1, 1, 1), 360)):
    kf(hop, f, loc=(0, 0, z), rot=(0, 0, rz), sc=s3)
# sparkles: little four-point glints that wink around the knot (layer "loot-sparkle", white: tint or leave white)
SPARK = M("#ffffff", flat=True)
sparks = []
for i, (x, z, s0) in enumerate(((-0.2, 0.52, 1.0), (0.22, 0.42, 0.75), (0.06, 0.66, 0.6))):
    loc = (x * S, -0.2, z * S)
    g = P.group(f"spark{i}", loc=loc)
    pts = star_pts(0.08 * S, 0.22, 4)
    P.put(f"spark{i}", xform(slab(pts, 0.005), T(*loc) @ rotx(-35)), SPARK, outline=False, parent=g, lay="loot-sparkle")
    sparks.append((g, s0))
def spark_key(g, f, v): kf(g, f, sc=max(v, 0.001))
for i, (g, s0) in enumerate(sparks):
    spark_key(g, 1, 0); spark_key(g, 9 + i, 0); spark_key(g, 11 + i, s0 * 1.2); spark_key(g, 14 + i, 0)
    # idle loop 17-28 (12 frames): each glint winks once, at its own time
    st = 17 + i * 4
    spark_key(g, 17, 0) if st > 17 else None
    spark_key(g, st, 0.001); spark_key(g, st + 2, s0); spark_key(g, st + 4, 0.001)
    spark_key(g, 29, 0)
P.target("loot-drop", "Loot drop: a cloth pouch pops out, spins up, lands with a squash and a little bounce; a glint winks as it lands (once, 16 frames at 24 fps). "
         "Layers bottom to top: loot-cloth (near white: setTint with RARITY_COLOR), loot (gold cord, star patch: never tinted), loot-sparkle (white glints). "
         "Anchor = the ground spot under the pouch; the code keeps a small ground shadow and the rarity ring",
         [23.45, 1.6, 24.55, 2.35], 1.55, [24.0, 2.0], layers=["loot-cloth", "loot", "loot-sparkle"], frames=[1, 16], fps=24, group="world")
P.target("loot-idle", "Loot pouch resting on the ground, glints winking in turn (loop, 12 frames at 12 fps). Same layers, size and anchor as loot-drop",
         [23.45, 1.6, 24.55, 2.35], 1.55, [24.0, 2.0], layers=["loot-cloth", "loot", "loot-sparkle"], frames=[17, 28], loop=True, group="world")

# ------------------------------------------------------------------ bow mat (woven rush mat with gold footprints)
P = Prop("bow-mat", 30.0, 2.0, outline=WORLD_OUTLINE, ground=True)
W, D, H = 1.5, 0.8, 0.035
def rrect(w, d, r, n=8):
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out
P.put("base", box((0, 0, H / 2), (W, D, H), bevel=0.012), M("#cdb574"))
for i in range(17):
    y = -D / 2 + 0.1 + i * (D - 0.2) / 16
    P.put(f"weave{i}", box((0, y, H + 0.002), (W - 0.2, 0.03, 0.012), bevel=0.004), M("#e3d096" if i % 2 == 0 else "#d3bc7c"), outline=False)
for s_ in (1, -1):
    P.put(f"heri{s_}", box((0, s_ * (D / 2 - 0.05), H / 2 + 0.006), (W, 0.1, H + 0.014), bevel=0.01), M("#2f4a78"))
    P.put(f"thread{s_}", box((0, s_ * (D / 2 - 0.05), H + 0.016), (W - 0.04, 0.018, 0.006)), M(GOLD), outline=False)
    P.put(f"end{s_}", box((s_ * (W / 2 - 0.05), 0, H / 2 + 0.003), (0.1, D - 0.2, H + 0.008), bevel=0.006), M("#bfa463"), outline=False)
def hull2d(pts):
    pts = sorted(set(pts))
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    lo, up = half(pts), half(pts[::-1])
    return lo[:-1] + up[:-1]
def foot(cx, cy, mirror):
    """A footprint (toes up the mat): ball and heel joined, five toes in an arc, big toe on the inside."""
    for lift, col, grow in ((0.004, GOLD_D, 0.012), (0.008, GOLD_L, 0.0)):
        ball = circle_pts(0.056 + grow, 20, cx - mirror * 0.008, cy + 0.03)
        heel = circle_pts(0.04 + grow, 20, cx + mirror * 0.006, cy - 0.085)
        P.put(f"sole{cx}{lift}", flat_slab(hull2d([(round(x, 5), round(y, 5)) for x, y in ball + heel]), 0.006, z=H + lift), M(col, shadow=0.85), outline=False)
        for j, (dx, dy, r) in enumerate(((-0.045, 0.118, 0.024), (-0.012, 0.13, 0.017), (0.014, 0.124, 0.015), (0.035, 0.11, 0.013), (0.052, 0.09, 0.011))):
            P.put(f"toe{cx}{lift}{j}", flat_slab(circle_pts(r + grow, 14, cx + mirror * dx, cy + dy), 0.006, z=H + lift), M(col, shadow=0.85), outline=False)
foot(-0.1, -0.02, -1); foot(0.1, -0.02, 1)
P.put("glow", flat_slab(rrect(W + 0.2, D + 0.2, 0.16), 0.012, z=0.0), M("#ffe08a", flat=True), outline=False, lay="bow-mat-glow")
P.target("bow-mat", "Bow mat in front of the Tower door: a woven rush mat with a blue cloth border and two gold footprints (where to stand and bow). "
         "Layers: bow-mat-glow (a soft gold rim under the mat: pulse its alpha in code, as today) and bow-mat. Anchor = the mat's centre on the ground",
         [29.1, 1.4, 30.9, 2.6], 0.15, [30.0, 2.0], layers=["bow-mat-glow", "bow-mat"], group="world")

# ------------------------------------------------------------------ hold ring (bronze ring on the ground around a held enemy)
P = Prop("hold-ring", 36.0, 2.0, outline=WORLD_OUTLINE, ground=True)
R0 = 0.72
def flat(bm, k=0.55): return xform(bm, Matrix.Diagonal((1, 1, k, 1)))
P.put("ring", xform(flat(sweep(ring_pts(R0, 72), 0.065, 12, closed=True)), T(0, 0, 0.04)), M("#c98a3c"), smooth=True)
P.put("inner", xform(flat(sweep(ring_pts(R0 - 0.1, 72), 0.02, 8, closed=True)), T(0, 0, 0.012)), M("#8a5220"), smooth=True)
P.put("hi", xform(flat(sweep(ring_pts(R0, 72), 0.02, 8, closed=True)), T(0, 0, 0.072)), M("#f0b868", flat=True), outline=False, smooth=True)
for i in range(4):
    a = 45 + 90 * i
    m = rotz(a) @ T(R0, 0, 0)
    P.put(f"clasp{i}", xform(box((0, 0, 0.05), (0.13, 0.19, 0.075), bevel=0.02), m), M("#9a5a22"))
    P.put(f"stud{i}", xform(ellipsoid((0, 0, 0.095), (0.035, 0.035, 0.03), segs=12, rings=8), m), M(GOLD), smooth=True)
for i in range(24):
    if i % 6 in (1, 2, 3, 4):
        a = 15 * i + 7.5
        P.put(f"notch{i}", xform(box((0, 0, 0.07), (0.05, 0.012, 0.012)), rotz(a) @ T(R0, 0, 0)), M("#8a5220"), outline=False)
P.target("hold-ring", "Hold ring (the Lock power): a bronze ring with four clasps lying on the ground around the held enemy's feet. "
         "Scale it to the enemy (the ring's middle line is 0.72 tile from the centre); the code keeps its gentle breathing. "
         "Never yellow, so it is never mixed up with a warning. Anchor = the ring's centre on the ground",
         [35.1, 1.1, 36.9, 2.9], 0.12, [36.0, 2.0], group="world")


# ================================================================== promotion Gate (the biggest real-achievement moment)
# Seen straight on, a little from below (grand). Floor of the gateway = local z 0. Three layers, each its own target
# with the same anchor point (the middle of the threshold), stacked bottom to top: gate-light, (code: tier label),
# gate-doors, gate-frame.
GO = 0.018
G = Prop("gate", 50.0, 6.0, tilt=-29, outline=GO, lay="gate-frame")
RED, RED_D, LACQ, LACQ_D = "#d0443a", "#a8302a", "#9c3426", "#6a1f17"
STONE, STONE_D = "#b3a89c", "#8a7f76"
GOLDM = M(GOLD); GOLDF = M("#ffd56b", shadow=0.72, hi=1.15)
# steps and threshold
G.put("step2", box((0, -0.12, -0.17), (3.4, 0.86, 0.11), bevel=0.02), STONE_D)
G.put("step1", box((0, -0.06, -0.06), (3.05, 0.62, 0.12), bevel=0.02), STONE)
# pillars
for sx in (-1, 1):
    x = 1.13 * sx
    G.put(f"base{sx}", box((x, 0, 0.1), (0.42, 0.42, 0.2), bevel=0.03), STONE)
    G.put(f"pillar{sx}", tube((x, 0, 0.18), (x, 0, 2.36), 0.145, 0.135, segs=32), M(RED), smooth=True)
    for z in (0.28, 2.2):
        G.put(f"band{sx}{z}", tube((x, 0, z), (x, 0, z + 0.07), 0.158, 0.158, segs=32), GOLDM, smooth=True)
    G.put(f"brk{sx}", box((x, 0, 2.38), (0.36, 0.34, 0.08), bevel=0.015), M(RED_D))
# beams, plaque
G.put("lintel", box((0, 0, 2.48), (2.8, 0.28, 0.18), bevel=0.025), M(RED))
G.put("panel", box((0, 0.02, 2.66), (2.6, 0.2, 0.2)), M("#5a1f1a"))
G.put("beam", box((0, 0, 2.84), (3.2, 0.3, 0.16), bevel=0.025), M(RED))
for sx in (-1, 1):
    G.put(f"cap{sx}", box((1.62 * sx, 0, 2.84), (0.1, 0.32, 0.18), bevel=0.015), GOLDM)
    G.put(f"capl{sx}", box((1.42 * sx, 0, 2.48), (0.08, 0.3, 0.2), bevel=0.012), GOLDM)
G.put("plaqueg", box((0, -0.115, 2.66), (0.98, 0.04, 0.44), bevel=0.02), GOLDM)
G.put("plaque", box((0, -0.14, 2.66), (0.86, 0.03, 0.34), bevel=0.012), M("#2f4a78"), outline=False)
G.put("plaquestar", xform(slab(star_pts(0.13, 0.48), 0.03, bevel=0.008), T(0, -0.165, 2.66)), GOLDF, outline=False)
for sx in (-1, 1):
    G.put(f"pdot{sx}", ellipsoid((0.3 * sx, -0.16, 2.66), (0.035, 0.02, 0.035), segs=12, rings=8), GOLDF, outline=False, smooth=True)
# two festival lanterns hanging from the beam ends
for sx in (-1, 1):
    x = 1.58 * sx
    G.put(f"lcord{sx}", tube((x, 0, 2.3), (x, 0, 2.76), 0.012, 0.012, segs=8), "#5a3420", outline=False)
    G.put(f"lcapt{sx}", tube((x, 0, 2.2), (x, 0, 2.27), 0.085, 0.07, segs=24), "#5a3420")
    G.put(f"lpaper{sx}", ellipsoid((x, 0, 2.0), (0.15, 0.15, 0.2), segs=32, rings=18), M("#ff6a3a", shadow=0.78, hi=1.14), smooth=True)
    for z in (1.88, 1.96, 2.04, 2.12):
        r = 0.15 * math.sqrt(max(0.0, 1 - ((z - 2.0) / 0.2) ** 2)) + 0.002
        G.put(f"lrib{sx}{z}", sweep(ring_pts(r, 40, z, c=(x, 0, 0)), 0.007, 6, closed=True), M("#c4402a"), outline=False, smooth=True)
    G.put(f"lcapb{sx}", tube((x, 0, 1.74), (x, 0, 1.81), 0.07, 0.085, segs=24), "#5a3420")
    G.put(f"ltas{sx}", tube((x, 0, 1.58), (x, 0, 1.74), 0.045, 0.015, segs=12), M(GOLD))
# curved roof
def roof_z(x, y):
    return 3.0 + 0.5 * (1 - abs(y) / 0.62) + 0.26 * (abs(x) / 1.95) ** 3 + 0.05 * (abs(y) / 0.62) ** 2
def roof():
    nx, ny, th = 40, 16, 0.1
    bm = bmesh.new(); top, bot = [], []
    for i in range(nx + 1):
        rt, rb = [], []
        for j in range(ny + 1):
            x = -1.95 + 3.9 * i / nx; y = -0.62 + 1.24 * j / ny; z = roof_z(x, y)
            rt.append(bm.verts.new((x, y, z))); rb.append(bm.verts.new((x, y, z - th)))
        top.append(rt); bot.append(rb)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]])
            bm.faces.new([bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]])
    for i in range(nx):
        for j in (0, ny):
            bm.faces.new([top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]])
    for j in range(ny):
        for i in (0, nx):
            bm.faces.new([top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
G.put("roof", roof(), M("#3f6290"), smooth=True)
for k in range(-10, 11):
    x = k * 0.18
    pts = [(x, y, roof_z(x, y) + 0.025) for y in [-0.62 + 0.62 * t / 10 for t in range(11)]]
    G.put(f"tile{k}", sweep(pts, 0.028, 8), M("#2d4a72"), outline=False, smooth=True)
G.put("eave", sweep([(x, -0.62, roof_z(x, -0.62) - 0.045) for x in [-1.95 + 3.9 * t / 40 for t in range(41)]], 0.04, 10), GOLDM, smooth=True)
G.put("ridge", sweep([(x, 0, roof_z(x, 0) + 0.03) for x in [-1.75 + 3.5 * t / 30 for t in range(31)]], 0.075, 12), M("#2d4a72"), smooth=True)
for sx in (-1, 1):
    G.put(f"ridgeend{sx}", ellipsoid((1.78 * sx, 0, roof_z(1.78, 0) + 0.06), (0.1, 0.1, 0.1), segs=16, rings=10), GOLDM, smooth=True)
    G.put(f"tip{sx}", ellipsoid((1.95 * sx, -0.62, roof_z(1.95, -0.62) + 0.02), (0.07, 0.07, 0.07), segs=14, rings=8), GOLDM, smooth=True)
G.put("jewel", ellipsoid((0, -0.02, roof_z(0, 0) + 0.12), (0.12, 0.1, 0.14), segs=20, rings=12), GOLDM, smooth=True)
G.put("jewel2", ellipsoid((0, -0.08, roof_z(0, 0) + 0.13), (0.06, 0.05, 0.07), segs=16, rings=10), M("#e5503f", shadow=0.8, hi=1.2), outline=False, smooth=True)

# doors: hinged at the pillars, they swing in (away from us) to let the light out
DOOR_W, DOOR_H, DY = 0.97, 2.3, 0.07
def door(sx):
    """sx = -1: left door (hinge on the left), +1: right door."""
    hx = DOOR_W * sx
    grp = G.group(f"door{sx}", loc=(hx, DY, 0.0))
    def put(n, bm, col, **kw): return G.put(f"d{sx}{n}", bm, col, parent=grp, lay="gate-doors", **kw)
    put("panel", box((sx * DOOR_W / 2, DY, 0.02 + DOOR_H / 2), (DOOR_W, 0.1, DOOR_H), bevel=0.015), M(LACQ))
    yf = DY - 0.05
    for n, (x0, x1, z0, z1) in enumerate(((0.0, 0.07, 0.04, 2.3), (0.9, 0.97, 0.04, 2.3), (0.0, 0.97, 2.23, 2.3), (0.0, 0.97, 0.04, 0.11), (0.0, 0.97, 0.98, 1.06))):
        put(f"rim{n}", box((sx * (x0 + x1) / 2, yf - 0.012, (z0 + z1) / 2), (x1 - x0, 0.03, z1 - z0), bevel=0.008), M(LACQ_D), outline=False)
    for z in (0.3, 0.55, 0.8, 1.3, 1.55, 1.8, 2.05):
        for x in (0.2, 0.45, 0.7):
            if z > 1.2 and x < 0.4 and abs(z - 1.6) < 0.35: continue      # room for the medallion
            put(f"stud{z}{x}", ellipsoid((sx * x, yf - 0.03, z), (0.034, 0.03, 0.034), segs=12, rings=8), GOLDF, outline=False, smooth=True)
    a0, a1 = (90, 270) if sx < 0 else (-90, 90)
    for n, (r, col, d) in enumerate(((0.3, GOLDM, 0.03), (0.235, M(GOLD_D), 0.04), (0.17, GOLDF, 0.05))):
        put(f"med{n}", slab(circle_pts(r, 24, 0, 1.6, a0, a1), d, y=yf - 0.015 - d / 2), col, outline=(n == 0))
    half = [(x, z) for x, z in star_pts(0.12, 0.45, 8, 0, 1.6)[:9]] + [(0, 1.6)]          # the left half (x <= 0)
    if sx > 0: half = [(-x, z) for x, z in half]
    put("medstar", slab(half, 0.02, y=yf - 0.07), M("#c94a2a", shadow=0.8), outline=False)
    for z in (0.42, 1.9):
        put(f"hinge{z}", box((sx * 0.8, yf - 0.02, z), (0.34, 0.03, 0.09), bevel=0.01), M("#b98a2e"), outline=False)
        put(f"hpin{z}", ellipsoid((sx * 0.68, yf - 0.04, z), (0.03, 0.02, 0.03), segs=10, rings=6), GOLDF, outline=False, smooth=True)
    put("plate", disc(0.085, 0.03, y=yf - 0.02, x=sx * 0.18, z=1.08, segs=28), GOLDM)
    put("knock", sweep(ring_pts(0.085, 32, 0, axis="y", c=(sx * 0.18, yf - 0.05, 0.97)), 0.02, 8, closed=True), GOLDM, smooth=True)
    return grp
dl, dr = door(-1), door(1)
def ease(t): return t * t * (3 - 2 * t)
ang = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0.6, 6: -0.2, 7: 1.4, 8: 0.1, 9: 2.0, 10: 0.6, 11: 3.0}
for f in range(12, 27): ang[f] = 3 + 99 * ease((f - 11) / 15)
ang.update({27: 105, 28: 99, 29: 101.5, 30: 100})
for f, a in ang.items():
    kf(dl, f, loc=(-DOOR_W, DY, 0), rot=(0, 0, a))
    kf(dr, f, loc=(DOOR_W, DY, 0), rot=(0, 0, -a))

# light beyond the gate (white and cream: the game tints it with the new belt's colour)
LY = 0.75
def rect_hit(cx, cz, ang_, hw, z0, z1):
    dx, dz = math.cos(ang_), math.sin(ang_); ts = []
    if abs(dx) > 1e-6: ts += [(hw - cx) / dx if dx > 0 else (-hw - cx) / dx]
    if abs(dz) > 1e-6: ts += [(z1 - cz) / dz if dz > 0 else (z0 - cz) / dz]
    t = min(t for t in ts if t > 0); return (cx + dx * t, cz + dz * t)
HW, Z0, Z1 = 1.0, 0.0, 2.4
G.put("lightbg", box((0, LY + 0.02, (Z0 + Z1) / 2), (2 * HW, 0.02, Z1 - Z0)), M("#ffe39a", flat=True), outline=False, lay="gate-light")
CZ = 1.25
for i in range(16):
    a = math.radians(i * 22.5 + 5); w = math.radians(5.5)
    p1, p2 = rect_hit(0, CZ, a - w, HW, Z0, Z1), rect_hit(0, CZ, a + w, HW, Z0, Z1)
    G.put(f"ray{i}", slab([(0, CZ), p1, p2], 0.005, y=LY), M("#fff3c8", flat=True), outline=False, lay="gate-light")
G.put("sun", slab(circle_pts(0.62, 48, 0, CZ), 0.005, y=LY - 0.01), M("#fff8e0", flat=True), outline=False, lay="gate-light")
G.put("sun2", slab(circle_pts(0.38, 40, 0, CZ), 0.005, y=LY - 0.02), M("#ffffff", flat=True), outline=False, lay="gate-light")

GR = [G.col - 2.05, G.row - 4.25, G.col + 2.05, G.row + 0.45]
G.target("gate-frame", "Promotion Gate, the frame: stone steps, red pillars with gold bands, the beam with a gold star plaque, a curved blue roof. "
         "Top layer (draw over the doors). Anchor = the middle of the threshold", GR, 0, [G.col, G.row], layers=["gate-frame"], group="gate")
G.target("gate-light", "Promotion Gate, the light beyond (cream rays and a white sun): bottom layer, tint it with the new belt's colour; "
         "the tier label goes on top of it, under the doors. Same size and anchor as gate-frame", GR, 0, [G.col, G.row], layers=["gate-light"], group="gate")
G.target("gate-doors", "Promotion Gate, the doors: closed (4 frames), rumble (7 frames), then swing open into the light with a little settle "
         "(once, 30 frames at 24 fps = 1.25 s). Middle layer. Sheet is a grid (gate-doors_grid.png, 6 columns x 5 rows)",
         [G.col - 1.05, G.row - 2.55, G.col + 1.05, G.row + 0.2], 0, [G.col, G.row], layers=["gate-doors"], frames=[1, 30], fps=24, group="gate")

kb.finish(os.path.abspath(A.out))
