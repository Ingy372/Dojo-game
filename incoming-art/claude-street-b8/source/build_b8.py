"""
Dojo Ascent - art audit batch B8 (Claude Code, Dec 12, 2026): Street Smarts props and the Street House badges.
Replaces code drawings in apps/client/src/scenes/StreetSmartsScene.ts (571-598 ball, candy, toy robot; 525 heart and
561 music-note text emotes; 840 stars) and StreetHouseScene.ts (213 and 272-277 badge discs with a star or '?').

Friendly toys and sweets, never scary. Same toon look and 128 x 128 icon targets as batch B1.

    blender -b -P build_b8.py -- --out <abs>/incoming-art/claude-street-b8/source/b8.blend
    blender -b <abs>/.../b8.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-street-b8/sprites
"""
import bpy, bmesh, math, sys, os, argparse
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iconkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
scene = start("StreetB8", frames=12, fps=12)

OW = 0.03
INK = "#2a2335"
GOLD, GOLD_D, GOLD_L = "#f4c247", "#c98f2a", "#ffe38a"
RED, RED_D = "#e8574a", "#b83a32"
PINK, PINK_L = "#ef5f8f", "#ffc2d6"
GREY, GREY_D = "#9aa6b4", "#6f7b8a"
CYAN = "#7fd0f0"
YEL = "#f6d55c"


def shadow(ic, z=-0.62, r=0.34, parent=None):
    ic.put("shadow", disc(r, 0.01, z=z, y=0.3, segs=40), "#000000", outline=False, flat=True, parent=parent)


# ------------------------------------------------------------------ 1. ball (still + bounce)
def build_ball(ic, parent=None):
    ic.put("ball", ellipsoid((0, 0, 0), (0.4, 0.4, 0.4), segs=40, rings=24), RED, parent=parent)
    band = tube((0, 0, -0.055), (0, 0, 0.055), 0.405, 0.405, segs=48)
    bmesh.ops.transform(band, matrix=Matrix.Rotation(math.radians(-28), 4, "Y") @ Matrix.Rotation(math.radians(20), 4, "X"), verts=band.verts)
    ic.put("band", band, "#fbf7ee", outline=False, parent=parent)
    ic.put("star", slab(star_pts(0.1, 0.48, 5, 0.12, 0.17), 0.03, bevel=0.008, y=-0.38), YEL, outline=False, parent=parent)

ic = Icon("ball", 0, tilt=-30, outline=OW)
build_ball(ic)
ic.target("ball", "Bouncy red ball with a white stripe (Street Smarts 'ball' cue)")

ic = Icon("ball-bounce", 8, tilt=-30, outline=OW)
sh = ic.group("sh", loc=(0, 0.3, -0.66))
ic.put("shadow", slab(circle_pts(0.3, 40, 0, -0.66, rz=0.075), 0.01, y=0.3), "#000000", outline=False, flat=True, parent=sh, lay="ball-bounce-shadow")
g = ic.group("ball", loc=(0, 0, -0.3))
build_ball(ic, parent=g)
# up and down: rises slow, falls fast, squashes on the ground (8 frames, 12 fps)
for f, z, sx, sz, ss in ((1, -0.33, 1.14, 0.82, 1.0), (2, -0.2, 0.95, 1.05, 0.85), (3, -0.02, 1.0, 1.0, 0.7), (4, 0.1, 1.0, 1.0, 0.6), (5, 0.12, 1.0, 1.0, 0.58),
                        (6, 0.05, 1.0, 1.0, 0.64), (7, -0.1, 0.96, 1.05, 0.78), (8, -0.26, 1.0, 1.0, 0.92)):
    kf(g, f, loc=(0, 0, z), sc=(sx * 0.82, sx * 0.82, sz * 0.82)); kf(sh, f, loc=(0, 0.3, -0.66), sc=(ss, ss, ss))
ic.target("ball-bounce", "Ball bouncing in place (loop, 8 frames at 12 fps): when the ball is thrown or passed. Two layers: draw "
          "ball-bounce-shadow first at about 25% alpha (a black ellipse that shrinks as the ball rises), then the ball", frames=[1, 8], loop=True, group="anims",
          layers=["ball-bounce-shadow", "ball-bounce"])

# ------------------------------------------------------------------ 2. candy (wrapped sweet)
ic = Icon("candy", 1, tilt=-32, yaw=-8, outline=OW)
ic.put("sweet", ellipsoid((0, 0, 0), (0.3, 0.24, 0.24), segs=32, rings=18), YEL)
for i, x in enumerate((-0.15, 0.0, 0.15)):
    r = 0.24 * math.sqrt(max(0.0, 1 - (x / 0.3) ** 2)) * 1.0 + 0.004
    st = tube((x - 0.025, 0, 0), (x + 0.025, 0, 0), r, r, segs=32)
    bmesh.ops.transform(st, matrix=Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(0), 4, "Y") @ Matrix.Translation((-x, 0, 0)), verts=st.verts)
    ic.put(f"stripe{i}", st, RED, outline=False)
for s in (-1, 1):
    ic.put(f"twist{s}", tube((s * 0.26, 0, 0), (s * 0.36, 0, 0), 0.08, 0.05, segs=16), PINK)
    ic.put(f"wrap{s}", tube((s * 0.34, 0, 0), (s * 0.66, 0, 0), 0.05, 0.22, segs=10), "#f48fbd")
    for k in range(5):
        a = math.radians(-60 + 30 * k)
        ic.put(f"pleat{s}{k}", capsule((s * 0.4, -0.06 * math.cos(a), 0.06 * math.sin(a)), (s * 0.64, -0.2 * math.cos(a), 0.2 * math.sin(a)), 0.012, segs=8), "#d9578f", outline=False)
ic.put("shine", ellipsoid((-0.1, -0.2, 0.11), (0.08, 0.03, 0.05)), "#fff4c2", outline=False, flat=True)
ic.target("candy", "Wrapped sweet with pink twists (Street Smarts 'candy' cue)")

# ------------------------------------------------------------------ 3. toy robot
ic = Icon("toy-robot", 2, tilt=-30, yaw=-14, outline=OW)
ic.put("head", box((0, 0, 0.2), (0.44, 0.34, 0.32), bevel=0.06), GREY)
ic.put("visor", box((0, -0.168, 0.21), (0.36, 0.02, 0.2), bevel=0.02), "#2d3a52", outline=False)
for x in (-0.09, 0.09):
    ic.put(f"eye{x}", disc(0.05, 0.03, y=-0.185, x=x, z=0.23, segs=20), CYAN, outline=False, flat=True)
    ic.put(f"glint{x}", disc(0.017, 0.02, y=-0.2, x=x - 0.015, z=0.25, segs=12), "#ffffff", outline=False, flat=True)
ic.put("smile", sweep([(-0.06 + 0.12 * i / 8, -0.185, 0.15 - 0.03 * math.sin(math.pi * i / 8)) for i in range(9)], 0.012, segs=8), CYAN, outline=False)
for s in (-1, 1):
    ic.put(f"ear{s}", tube((s * 0.22, 0, 0.2), (s * 0.27, 0, 0.2), 0.06, 0.06, segs=16), GREY_D)
ic.put("stalk", tube((0, 0, 0.36), (0, 0, 0.47), 0.018, 0.018, segs=8), GREY_D)
ic.put("bulb", ellipsoid((0, 0, 0.5), (0.055, 0.055, 0.055)), YEL)
ic.put("neck", tube((0, 0, 0.0), (0, 0, 0.05), 0.08, 0.08, segs=16), GREY_D)
ic.put("body", box((0, 0, -0.2), (0.48, 0.32, 0.36), bevel=0.06), RED)
ic.put("panel", box((0, -0.16, -0.18), (0.24, 0.02, 0.17), bevel=0.02), "#fbf7ee", outline=False)
ic.put("btn", disc(0.04, 0.02, y=-0.175, x=-0.05, z=-0.16, segs=16), YEL, outline=False, flat=True)
ic.put("btn2", disc(0.03, 0.02, y=-0.175, x=0.06, z=-0.16, segs=16), CYAN, outline=False, flat=True)
for s in (-1, 1):
    ic.put(f"arm{s}", capsule((s * 0.27, 0, -0.1), (s * 0.36, -0.05, -0.28), 0.05), GREY)
    ic.put(f"hand{s}", ellipsoid((s * 0.37, -0.06, -0.33), (0.06, 0.06, 0.06)), GREY_D)
    ic.put(f"leg{s}", tube((s * 0.12, 0, -0.38), (s * 0.12, 0, -0.5), 0.05, 0.05, segs=12), GREY_D)
    ic.put(f"foot{s}", box((s * 0.13, -0.03, -0.54), (0.16, 0.2, 0.08), bevel=0.03), GREY)
ic.target("toy-robot", "Little toy robot, red body, smiling (Street Smarts 'toy' cue, also inside the speech bubble)")

# ------------------------------------------------------------------ 4. heart emote (still + beat)
def build_heart(ic, parent=None):
    ic.put("heart", slab(heart_pts(0.5, 64, 0, -0.04), 0.2, bevel=0.08), PINK, parent=parent)
    ic.put("shine", ellipsoid((-0.22, -0.13, 0.17), (0.08, 0.02, 0.05), rot=(0, -30, 0)), PINK_L, outline=False, flat=True, parent=parent)

ic = Icon("heart", 3, outline=OW)
build_heart(ic)
ic.target("heart", "Puffy pink heart emote (Street Smarts 'hearts' cue: the game floats three of them up)")

ic = Icon("heart-beat", 9, outline=OW)
g = ic.group("beat")
build_heart(ic, parent=g)
for f, s in ((1, 0.9), (2, 1.06), (3, 0.96), (4, 1.03), (5, 0.92), (6, 0.9), (7, 0.9), (8, 0.9)):
    kf(g, f, sc=s)
ic.target("heart-beat", "Heart beating twice and resting (loop, 8 frames at 12 fps)", frames=[1, 8], loop=True, group="anims")

# ------------------------------------------------------------------ 5. music note (still + bob)
def build_note(ic, parent=None):
    ic.put("head", slab(circle_pts(0.17, 32, -0.12, -0.32, rz=0.125), 0.13, bevel=0.045), "#ffd166", parent=parent, at=(0, 0, 0))
    ic.put("stem", box((0.03, 0, 0.06), (0.07, 0.1, 0.72), bevel=0.02), "#ffd166", parent=parent)
    flag = [(0.0, 0.42), (0.06, 0.42), (0.16, 0.32), (0.28, 0.18), (0.29, 0.02), (0.22, -0.08), (0.24, 0.06), (0.2, 0.18), (0.12, 0.25), (0.06, 0.28), (0.0, 0.3)]
    ic.put("flag", slab(flag, 0.09, bevel=0.02), "#ffd166", parent=parent)
    ic.put("shine", ellipsoid((-0.18, -0.08, -0.27), (0.05, 0.02, 0.03), rot=(0, -25, 0)), "#fff1b8", outline=False, flat=True, parent=parent)

ic = Icon("music-note", 4, outline=OW)
g = ic.group("tilt"); build_note(ic, parent=g); g.rotation_euler = (0, math.radians(-12), 0)
ic.target("music-note", "Gold music note emote (Street Smarts 'sound' cue: the doorbell)")

ic = Icon("music-note-bob", 10, outline=OW)
g = ic.group("bob"); build_note(ic, parent=g)
for f in range(1, 9):
    t = (f - 1) / 8; kf(g, f, loc=(0, 0, 0.05 * math.sin(t * 2 * math.pi)), rot=(0, -12 + 14 * math.sin(t * 2 * math.pi), 0))
ic.target("music-note-bob", "Music note bobbing and rocking (loop, 8 frames at 12 fps)", frames=[1, 8], loop=True, group="anims")

# ------------------------------------------------------------------ 6. badges (none / earned / gold) + gold shine
def question_mark(ic, col, parent=None):
    pts = [(math.cos(math.radians(a)) * 0.13 + 0.0, 0.0, math.sin(math.radians(a)) * 0.13 + 0.12) for a in range(160, -71, -15)]
    pts += [(0.04, 0, -0.02), (0.0, 0, -0.06), (0.0, 0, -0.1)]
    ic.put("q", sweep([(x, -0.11, z) for x, _, z in pts], 0.05, segs=12), col, parent=parent, ow=OW * 0.8)
    ic.put("qdot", ellipsoid((0.0, -0.11, -0.24), (0.06, 0.04, 0.06)), col, parent=parent, ow=OW * 0.8)

def badge(ic, face, rim, rim_l, mark, mark_col, parent=None):
    ic.put("rim", disc(0.56, 0.12, segs=64), rim, parent=parent)
    ic.put("face", disc(0.47, 0.13, segs=64), face, outline=False, parent=parent)
    ic.put("ring", tube((0, -0.06, 0), (0, -0.07, 0), 0.43, 0.43, segs=64), rim_l, outline=False, flat=True, parent=parent)
    ic.put("ringin", tube((0, -0.065, 0), (0, -0.075, 0), 0.41, 0.41, segs=64), face, outline=False, flat=True, parent=parent)
    for k in range(16):           # little notches round the edge, like a medal
        a = math.radians(k * 22.5)
        ic.put(f"n{k}", ellipsoid((0.515 * math.cos(a), -0.06, 0.515 * math.sin(a)), (0.03, 0.02, 0.03), segs=10, rings=6), rim_l, outline=False, flat=True, parent=parent)
    if mark == "star":
        st = star3d(0.27, 0.48, 0.09); bmesh.ops.translate(st, vec=(0, -0.08, -0.01), verts=st.verts)
        ic.put("star", st, mark_col, smooth=False, parent=parent, ow=OW * 0.8)
    else:
        question_mark(ic, mark_col, parent=parent)

ic = Icon("badge-none", 5, tilt=-35, yaw=-10, outline=OW)
badge(ic, "#3a3560", "#5a5480", "#4a4478", "q", "#8f88a8")
ic.target("badge-none", "Street House badge, not earned yet: dim purple medal with a '?'")

ic = Icon("badge-earned", 6, tilt=-35, yaw=-10, outline=OW)
badge(ic, "#c8955a", "#8a5f32", "#e0b57a", "star", "#fbf7ee")
ic.target("badge-earned", "Street House badge, earned (some stars): bronze medal with a white star")

def gold_badge(ic, parent=None):
    badge(ic, GOLD, GOLD_D, GOLD_L, "star", "#fff6d8", parent=parent)

ic = Icon("badge-gold", 7, tilt=-35, yaw=-10, outline=OW)
gold_badge(ic)
ic.put("spark", slab(star_pts(0.12, 0.3, 4, 0.42, 0.42), 0.03, bevel=0.006, y=-0.2), "#fffbe8", ow=OW * 0.6)
ic.target("badge-gold", "Street House badge, gold (every star): gold medal with a cream star and a twinkle")

ic = Icon("badge-gold-shine", 11, tilt=-35, yaw=-10, outline=OW)
gold_badge(ic)
sp = ic.group("spark", loc=(0.42, -0.2, 0.42))
ic.put("spark", slab(star_pts(0.17, 0.3, 4, 0.42, 0.42), 0.03, bevel=0.006, y=-0.2), "#fffbe8", parent=sp, ow=OW * 0.6)
sp2 = ic.group("spark2", loc=(-0.38, -0.2, -0.3))
ic.put("spark2", slab(star_pts(0.12, 0.3, 4, -0.38, -0.3), 0.03, bevel=0.006, y=-0.2), "#fffbe8", parent=sp2, ow=OW * 0.6)
for f, a, b in ((1, 0.0, 0.0), (2, 0.6, 0.0), (3, 1.15, 0.0), (4, 0.8, 0.3), (5, 0.3, 0.9), (6, 0.0, 1.1), (7, 0.0, 0.6), (8, 0.0, 0.0), (9, 0, 0), (10, 0, 0), (11, 0, 0), (12, 0, 0)):
    kf(sp, f, loc=(0.42, -0.2, 0.42), sc=max(a, 0.001), rot=(0, f * 8, 0)); kf(sp2, f, loc=(-0.38, -0.2, -0.3), sc=max(b, 0.001))
ic.target("badge-gold-shine", "Gold badge with two twinkles (loop, 12 frames at 12 fps): when a badge turns gold, or on the badge wall", frames=[1, 12], loop=True, group="anims")

save(A.out)
