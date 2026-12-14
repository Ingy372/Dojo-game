"""
Dojo Ascent - art audit batch B6 "Star Wall" (Claude Code, Dec 12, 2026). Waiting for Jay's OK.
Replaces the pictures ui/starWall.ts:133-187 draws in code: the pine wall, the target (idle / lit / gold / hit)
and the throwing star. The Star Wall is a practice game seen straight on (a menu-style overlay), so everything
is turned to face the camera. Targets are friendly wooden practice boards (a painted plywood cut-out with a
bullseye on a post), never anything that looks like a person getting hurt.

Rendered at 128 px per tile (--ppt 128): the target is 1 tile tall (128 px = the code's size `s`).

    B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H=$(pwd -W)/incoming-art/claude-starwall-b6
    "$B" -b -P incoming-art/claude-starwall-b6/source/build_b6.py -- --out $H/source/b6.blend
    "$B" -b $H/source/b6.blend -P incoming-art/tools/render_static.py -- --out $H/sprites --ppt 128
    python incoming-art/claude-starwall-b6/source/make_preview.py
"""
import sys, os, math, argparse, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from mathutils import Vector, Matrix
import kit_b as kb
from kit_b import (M, Prop, kf, linear, slab, disc, sweep, star_pts, circle_pts, xform, rotx, roty, T, ellipsoid, tube, box)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
kb.start("StarWallB6", frame_end=12, fps=24)
OW = 0.022                        # outline, about 2.8 px at 128 px per tile

# ------------------------------------------------------------------ the pine wall (2.6 : 1, like the code's wall)
WW, WH = 10.4, 4.0
P = Prop("wall", 10.0, 6.0, tilt=-35, outline=OW)
PINES = ["#d8a868", "#dcae70", "#d2a160", "#ddb276", "#d5a566"]
rng = random.Random(42)
n = 18; pw = WW / n
P.put("back", box((0, 0.06, 0), (WW, 0.06, WH)), M("#8a5a2c"), outline=False)
for i in range(n):
    x = -WW / 2 + pw * (i + 0.5)
    P.put(f"plank{i}", box((x, 0, 0), (pw - 0.025, 0.08, WH), bevel=0.02), M(PINES[rng.randrange(len(PINES))], shadow=0.8), outline=False)
    for k in range(2):                                  # grain lines
        gx = x + pw * (rng.random() - 0.5) * 0.6
        pts = [(gx + 0.03 * math.sin(z * 2.3 + i), -0.045, z) for z in [-WH / 2 + 0.1 + (WH - 0.2) * t / 24 for t in range(25)]]
        P.put(f"grain{i}{k}", sweep(pts, 0.006, 6), M("#b5854a", flat=True), outline=False)
    for k in range(2):                                  # knots
        kz = -WH / 2 + 0.3 + (WH - 0.6) * rng.random(); kx = x + pw * (rng.random() - 0.5) * 0.4
        P.put(f"knot{i}{k}", xform(slab(circle_pts(0.07, 20), 0.01), T(kx, -0.045, kz) @ Matrix.Diagonal((0.75, 1, 1.5, 1))), M("#c48e52", flat=True), outline=False)
        P.put(f"knotc{i}{k}", xform(slab(circle_pts(0.03, 14), 0.01), T(kx, -0.05, kz) @ Matrix.Diagonal((0.75, 1, 1.5, 1))), M("#a8733e", flat=True), outline=False)
    for z in (WH / 2 - 0.18, -WH / 2 + 0.18):          # nail heads
        P.put(f"nail{i}{z}", disc(0.025, 0.02, y=-0.05, x=x, z=z, segs=12), M("#7c7f88"), outline=False, smooth=True)
F = 0.16
for nme, c, sz in (("ft", (0, -0.02, WH / 2 + F / 2), (WW + 2 * F, 0.14, F)), ("fb", (0, -0.02, -WH / 2 - F / 2), (WW + 2 * F, 0.14, F)),
                   ("fl", (-WW / 2 - F / 2, -0.02, 0), (F, 0.14, WH)), ("fr", (WW / 2 + F / 2, -0.02, 0), (F, 0.14, WH))):
    P.put(nme, box(c, sz, bevel=0.03), M("#5a3a1e"))
P.target("wall", "Star Wall pine wall in its dark wood frame. The pine area (inside the frame) is the code's wall rect x0..x1, y0..y1: "
         "stretch the image so the inner rect matches (frame = 0.16 tile = 20 px on each side at 128 px per tile). Anchor = centre",
         [P.col - WW / 2 - 0.2, P.row - WH / 2 - 0.2, P.col + WW / 2 + 0.2, P.row + WH / 2 + 0.2], 0, [P.col, P.row], group="wall",
         info={"innerRectPx": [round(0.2 * 128, 1), round(0.2 * 128, 1), round(WW * 128, 1), round(WH * 128, 1)], "innerRectNote": "x, y, width, height of the pine area inside the frame (at 128 px per tile)"})

# ------------------------------------------------------------------ the practice target (a painted plywood board on a post)
def board_pts():
    """Head and shoulders outline of the board (centre of the code's target = 0, 0; 1 = the code's s)."""
    pts = circle_pts(0.18, 28, 0, 0.3, -58, 238)                       # head (open at the bottom)
    pts += [(-0.07, 0.17), (-0.09, 0.13)]                                 # neck
    sh = [(-0.2, 0.12), (-0.3, 0.08), (-0.36, 0.0), (-0.38, -0.1), (-0.38, -0.36)]
    pts += sh + [(0.38, -0.36)] + [(-x, z) for x, z in sh[::-1]] + [(0.09, 0.13), (0.07, 0.17)]
    return pts
STATES = {"idle": ("#e8b828", "#a87e10", False), "lit": ("#ffd83a", "#c99a14", False), "gold": ("#ffb627", "#b8780e", True)}
def target(name, col, paint, edge, gold, lay=None):
    T_ = Prop(name, col, 12.0, tilt=-35, outline=OW, lay=lay)
    tilt = T_.group("tilt", loc=(0, 0, -0.4))
    put = lambda n, bm, c, **kw: T_.put(n, bm, c, parent=tilt, **kw)
    put("post", box((0, 0.07, -0.3), (0.1, 0.06, 0.24), bevel=0.015), M("#8a5a2c"))
    put("edge", slab(board_pts(), 0.07, bevel=0.012, y=0.025), M(edge))
    put("face", slab(board_pts(), 0.02, y=-0.015), M(paint, shadow=0.85, hi=1.12), outline=False)
    rings = ((0.2, "#f7f1e3"), (0.155, "#e5503f"), (0.11, "#f7f1e3"), (0.06, "#e5503f")) if not gold else \
            ((0.2, "#fff6d8"), (0.155, "#f4c247"), (0.11, "#fff6d8"), (0.06, "#e8a020"))
    for i, (r, c) in enumerate(rings):
        put(f"ring{i}", slab(circle_pts(r, 40, 0, -0.13), 0.01, y=-0.03 - i * 0.004), M(c, shadow=0.9), outline=(i == 0))
    if gold:
        put("star", slab(star_pts(0.05, 0.48, 5, 0, -0.13), 0.01, y=-0.05), M("#fff8e0", flat=True), outline=False)
        put("shine1", slab(star_pts(0.045, 0.25, 4, -0.24, 0.36), 0.005, y=-0.04), M("#ffffff", flat=True), outline=False)
        put("shine2", slab(star_pts(0.03, 0.25, 4, 0.27, -0.02), 0.005, y=-0.04), M("#ffffff", flat=True), outline=False)
    put("shine", slab([(-0.15, 0.4), (-0.09, 0.44), (-0.17, 0.25), (-0.2, 0.3)], 0.005, y=-0.03), M("#fff6c8", flat=True), outline=False)
    T_.put("bracket", box((0, 0.05, -0.43), (0.8, 0.08, 0.07), bevel=0.015), M("#3a3a42"))
    for x in (-0.3, 0.3):
        T_.put(f"bolt{x}", disc(0.022, 0.02, y=0.0, x=x, z=-0.43, segs=12), M("#a0a4ae"), outline=False, smooth=True)
    return T_, tilt
rect = lambda c: [c - 0.6, 12.0 - 0.6, c + 0.6, 12.0 + 0.6]
for i, (st, (paint, edge, gold)) in enumerate(STATES.items()):
    T_, _ = target(f"target-{st}", 30.0 + i * 3, paint, edge, gold)
    T_.target(f"target-{st}", {"idle": "Target waiting (not lit)", "lit": "Target lit: tap it! (the code keeps the glow ring and the timer ring)",
                               "gold": "Gold target: worth extra (bullseye with a star, sparkle glints)"}[st] +
              ". A plywood practice board on a post, bullseye on the chest where the stars land. 154 x 154, anchor = the code's target centre",
              rect(T_.col), 0, [T_.col, 12.0], group="targets")
# hit: the board rocks back on its post and springs forward with a wobble (once, 10 frames at 24 fps)
T_, tl = target("target-hit", 40.0, STATES["lit"][0], STATES["lit"][1], False)
for f, a in ((1, 0), (2, 24), (3, 34), (4, 22), (5, -10), (6, -14), (7, 6), (8, 7), (9, -2), (10, 0)):
    kf(tl, f, loc=(0, 0, -0.4), rot=(-a, 0, 0))
T_.target("target-hit", "Target hit: rocks back on its post and springs forward with a wobble (once, 10 frames at 24 fps). Same size and anchor as the others",
          rect(T_.col), 0, [T_.col, 12.0], frames=[1, 10], fps=24, group="targets")
T_, tl = target("target-hit-gold", 43.0, STATES["gold"][0], STATES["gold"][1], True)
for f, a in ((1, 0), (2, 24), (3, 34), (4, 22), (5, -10), (6, -14), (7, 6), (8, 7), (9, -2), (10, 0)):
    kf(tl, f, loc=(0, 0, -0.4), rot=(-a, 0, 0))
T_.target("target-hit-gold", "Gold target hit (same rock and wobble)", rect(T_.col), 0, [T_.col, 12.0], frames=[1, 10], fps=24, group="targets")

# ------------------------------------------------------------------ the throwing star (a rounded practice star) and its spin
S = Prop("star", 50.0, 12.0, tilt=-35, outline=OW)
sp = S.group("spin")
pts = star_pts(0.42, 0.34, 4, a0=45)
S.put("rim", slab(pts, 0.06, bevel=0.02), M("#3a3f4a"), parent=sp)
S.put("blade", slab([(x * 0.84, z * 0.84) for x, z in pts], 0.075, bevel=0.018), M("#cfd6e2", shadow=0.72, hi=1.15), outline=False, parent=sp)
for i in range(4):
    a = math.radians(45 + 90 * i); ca, sa = math.cos(a), math.sin(a)
    S.put(f"edge{i}", slab([(ca * 0.1 - sa * 0.01, sa * 0.1 + ca * 0.01), (ca * 0.3 - sa * 0.008, sa * 0.3 + ca * 0.008),
                             (ca * 0.3 + sa * 0.008, sa * 0.3 - ca * 0.008), (ca * 0.1 + sa * 0.01, sa * 0.1 - ca * 0.01)], 0.01, y=-0.045), M("#ffffff", flat=True), outline=False, parent=sp)
S.put("hub", disc(0.1, 0.09, segs=28), M("#4a78c8"), parent=sp, smooth=True)
S.put("hole", disc(0.04, 0.1, y=-0.002, segs=20), M("#1c1a26", flat=True), outline=False, parent=sp)
for f in range(7): kf(sp, f + 1, rot=(0, -15 * f, 0))
linear(sp)
S.target("star", "Throwing star (rounded practice star): stuck in the wall and in flight. 128 x 128 (code radius 16 = show at 32 px). Anchor = centre",
         [49.5, 11.5, 50.5, 12.5], 0, [50.0, 12.0], frames=[1, 1], group="star")
S.target("star-spin", "Throwing star spinning (loop, 6 frames at 24 fps = a quarter turn; the code still moves and turns it)",
         [49.5, 11.5, 50.5, 12.5], 0, [50.0, 12.0], frames=[1, 6], fps=24, loop=True, group="star")

kb.finish(os.path.abspath(A.out))
