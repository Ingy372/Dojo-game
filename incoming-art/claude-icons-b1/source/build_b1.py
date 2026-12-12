"""
Dojo Ascent - art audit batch B1 + B2 (Claude Code, Dec 12, 2026): shared icons and the shared stage pedestal.
Replaces pictures the game drew in code (padlock, coin, star, door, bag, house, stopwatch, dice, pedestal).
See docs/art-audit-2026-12-12.md.

Same house look as every other icon (incoming-art/icons/source/build_icons.py): toon kit, fixed light,
thick icon outline, 1.6 x 1.6 tile targets = 128 x 128 px at 80 px per tile, anchor = centre.
Icons that move have a short animation (frames on one timeline, 12 fps):
  padlock-unlock 1-12, coin-spin 1-8, stopwatch-tick 1-12, door-open 1-10.

    blender -b -P incoming-art/claude-icons-b1/source/build_b1.py -- --out incoming-art/claude-icons-b1/source/b1.blend
    blender -b incoming-art/claude-icons-b1/source/b1.blend -P incoming-art/tools/render_static.py -- --out incoming-art/claude-icons-b1/sprites --only icons --frames
    blender -b incoming-art/claude-icons-b1/source/b1.blend -P incoming-art/tools/render_static.py -- --out incoming-art/claude-icons-b1/sprites-stage --only stage --ppt 120
"""
import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.name = "IconsB1"
scene.frame_start, scene.frame_end = 1, 12; scene.render.fps = 12
K = 1 / math.sin(math.radians(35))
ICON_OUTLINE = 0.024
_m = {}
def M(h, flat=False):
    if (h, flat) not in _m: _m[(h, flat)] = toon_material(("F" if flat else "M") + h, h, *((1.0, 1.0) if flat else ()))
    return _m[(h, flat)]
OUTLINE = outline_material()
COLL = {}
def layer(n):
    if n not in COLL:
        c = bpy.data.collections.new("L_" + n); scene.collection.children.link(c); COLL[n] = c
    return COLL[n]
def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    if parent is not None: e.parent = parent; e.matrix_parent_inverse = Matrix.Identity(4)
    e.location = loc; return e
def kf(ob, f, loc=None, rot=None, sc=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = [math.radians(a) for a in rot]; ob.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: ob.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc; ob.keyframe_insert("scale", frame=f)

# ------------------------------------------------------------------ mesh helpers (local frame: x right, z up, -y toward viewer)
def slab(pts, depth, bevel=0.0, y=0.0):
    """Flat shape (points in the xz plane) pushed back into a slab facing -y."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y - depth / 2, z)) for x, z in pts]; f = bm.faces.new(vs)
    if f.normal.y > 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return bm
def disc(r, depth, y=0.0, segs=40, x=0.0, z=0.0):
    return tube((x, y + depth / 2, z), (x, y - depth / 2, z), r, r, segs=segs)
def sweep(pts, r, segs=14):
    """A round tube along a path (the padlock shackle, cords)."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / segs) + b * math.sin(k * 2 * math.pi / segs)) * r) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs): bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def star_pts(r, inner=0.48, n=5, cx=0.0, cz=0.0):
    return [(cx + math.cos(math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
             cz + math.sin(math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]
def star3d(r, inner=0.48, depth=0.16, n=5):
    """A chunky faceted star: the points ring plus a raised centre on the front and back."""
    bm = bmesh.new(); ring = [bm.verts.new((x, 0, z)) for x, z in star_pts(r, inner, n)]
    fa, ba = bm.verts.new((0, -depth, 0)), bm.verts.new((0, depth, 0))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; bm.faces.new([a, b, fa]); bm.faces.new([b, a, ba])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def circle_pts(r, n=32, cx=0.0, cz=0.0, a0=0.0, a1=360.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]

TARGETS = []
class Icon:
    """One icon: a pivot at its own spot, turned to face the camera (tilt) and a little to the side (yaw)."""
    def __init__(self, name, idx, tilt=-35, yaw=0, outline=ICON_OUTLINE, scale=1.0):
        self.name, self.lay, self.ow = name, name, outline
        self.c = Vector((0.8 + (idx % 8) * 3.0, -0.8 * K - (idx // 8) * 3.0, 0.0))
        self.piv = empty(name + "_pivot")
        self.piv.matrix_world = Matrix.Translation(self.c) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(scale, 4)
    def group(self, name, loc=(0, 0, 0), parent=None):
        return empty(f"{self.name}_{name}", parent or self.piv, loc)
    def put(self, part, bm, color, outline=True, smooth=True, flat=False, parent=None, at=(0, 0, 0)):
        if at != (0, 0, 0): bmesh.ops.translate(bm, vec=Vector(at), verts=bm.verts)
        me = bpy.data.meshes.new(f"{self.name}_{part}")
        for f in bm.faces: f.smooth = smooth
        bm.to_mesh(me); bm.free(); me.materials.append(color if not isinstance(color, str) else M(color, flat))
        ob = bpy.data.objects.new(me.name, me); layer(self.lay).objects.link(ob)
        obs = [ob] + ([add_hull(ob, layer(self.lay), OUTLINE, self.ow)] if outline else [])
        p = parent or self.piv
        if p.parent is not None or p is not self.piv:   # parts on an animated group are placed relative to it
            off = Vector(p.location)
            for o in obs:
                for v in o.data.vertices: v.co -= off
        for o in obs: o.parent = p; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0)
        return ob
    def target(self, name, note, frames=None, fps=12, loop=False):
        t = dict(name=name, layers=[self.lay], rect=[self.c.x - 0.8, -self.c.y / K - 0.8, self.c.x + 0.8, -self.c.y / K + 0.8], top=0,
                 anchor=[self.c.x, -self.c.y / K], group="icons", note=note + ". 128 x 128, anchor = centre")
        if frames: t.update(frames=frames, fps=fps, loop=loop)
        TARGETS.append(t)

GOLD, GOLD_D, GOLD_L = "#f4c247", "#c98f2a", "#ffe38a"
STEEL, STEEL_D = "#c3ccd8", "#8994a6"
INK = "#2a2335"

# ------------------------------------------------------------------ 1. padlock (locked, open, unlock animation)
ic = Icon("padlock", 0, tilt=-22, yaw=-12, scale=1.15)
body = ic.group("body")
sh = ic.group("shackle", loc=(0.19, 0, 0.02), parent=body)       # hinge on the right leg
ic.put("case", box((0, 0, -0.17), (0.64, 0.26, 0.5), bevel=0.07), GOLD, parent=body)
ic.put("band", box((0, 0, 0.06), (0.66, 0.28, 0.06), bevel=0.02), GOLD_D, parent=body)
ic.put("hole", slab(circle_pts(0.065, 20, 0, -0.1), 0.02, y=-0.13), INK, outline=False, flat=True, parent=body)
ic.put("slot", slab([(-0.03, -0.12), (0.03, -0.12), (0.045, -0.3), (-0.045, -0.3)], 0.02, y=-0.13), INK, outline=False, flat=True, parent=body)
ic.put("shine", slab([(-0.27, 0.0), (-0.21, 0.0), (-0.21, -0.32), (-0.27, -0.32)], 0.01, y=-0.135), GOLD_L, outline=False, flat=True, parent=body)
arc = [(-0.19, 0, -0.05), (-0.19, 0, 0.12)] + [(math.cos(math.radians(180 - 180 * i / 16)) * 0.19, 0, 0.12 + math.sin(math.radians(180 - 180 * i / 16)) * 0.19) for i in range(1, 16)] + [(0.19, 0, 0.12), (0.19, 0, -0.05)]
ic.put("loop", sweep(arc, 0.062), STEEL, parent=sh)
# unlock: two shakes, the shackle pops up and swings open, a little settle
for f, br, up, sw in ((1, 0, 0, 0), (2, -8, 0, 0), (3, 8, 0, 0), (4, -4, 0, 0), (5, 0, 0.06, 0), (6, 0, 0.2, 0), (7, 0, 0.19, 60), (8, 0, 0.18, 125), (9, 0, 0.18, 150), (10, 0, 0.18, 140), (11, 0, 0.18, 145), (12, 0, 0.18, 145)):
    kf(body, f, rot=(0, br, 0)); kf(sh, f, loc=(0.19, 0, 0.02 + up), rot=(0, 0, sw))
ic.target("padlock-locked", "Padlock, locked (Path Gate, locked shop cards, practice 'Make it real')", frames=[1, 1])
ic.target("padlock-open", "Padlock, open (an unlocked Gate step)", frames=[12, 12])
ic.target("padlock-unlock", "Padlock unlocking: two shakes, the shackle pops up and swings open (1 s, once)", frames=[1, 12])

# ------------------------------------------------------------------ 2. gold coin (still + spin)
ic = Icon("coin", 1, tilt=-30)
spin = ic.group("spin")
ic.put("disc", disc(0.44, 0.12, segs=48), GOLD_D, parent=spin)
ic.put("face", disc(0.36, 0.13, segs=48), GOLD, outline=False, parent=spin)
ic.put("star", slab(star_pts(0.22), 0.04, bevel=0.012, y=-0.075), GOLD_L, outline=False, parent=spin)
ic.put("starb", slab(star_pts(0.22), 0.04, bevel=0.012, y=0.075), GOLD_L, outline=False, parent=spin)
for i in range(8): kf(spin, i + 1, rot=(0, 0, i * 45))
ic.target("coin", "Gold coin (prices and coin counts in the Shop)", frames=[1, 1])
ic.target("coin-spin", "Gold coin spinning (loop, 8 frames at 12 fps): for a coin pop or reward", frames=[1, 8], loop=True)

# ------------------------------------------------------------------ 3. stars (gold, grey)
for idx, (name, col, dark, note) in enumerate((("star", GOLD, GOLD_D, "Gold star (best time, Mastered, trophies without an icon)"),
                                               ("star-grey", "#b3bccb", "#7f889a", "Grey star: not earned yet"))):
    ic = Icon(name, 2 + idx, tilt=-38, yaw=-6)
    ic.put("star", star3d(0.54, 0.5, 0.17), col, smooth=False)
    ic.target(name, note)

# ------------------------------------------------------------------ 4. stopwatch (still + ticking)
ic = Icon("stopwatch", 4, tilt=-30, yaw=-8)
ic.put("case", disc(0.42, 0.16, z=-0.05, segs=48), STEEL)
ic.put("face", disc(0.35, 0.17, z=-0.05, segs=48), "#fbf7ee", outline=False)
ic.put("crown", tube((0, 0, 0.37), (0, 0, 0.47), 0.06, 0.06, segs=16), STEEL_D)
ic.put("cap", box((0, 0, 0.5), (0.2, 0.1, 0.07), bevel=0.02), "#e5503f")
ic.put("btn", tube((0.28, 0, 0.27), (0.35, 0, 0.34), 0.045, 0.045, segs=12), "#e5503f")
for i in range(12):
    a = math.radians(90 - i * 30); r0, r1 = (0.25, 0.32) if i % 3 == 0 else (0.28, 0.32)
    w = 0.03 if i % 3 == 0 else 0.018; ca, sa = math.cos(a), math.sin(a)
    ic.put(f"tick{i}", slab([(ca * r0 - sa * w / 2, -0.05 + sa * r0 + ca * w / 2), (ca * r1 - sa * w / 2, -0.05 + sa * r1 + ca * w / 2),
                             (ca * r1 + sa * w / 2, -0.05 + sa * r1 - ca * w / 2), (ca * r0 + sa * w / 2, -0.05 + sa * r0 - ca * w / 2)], 0.01, y=-0.09), INK, outline=False, flat=True)
hand = ic.group("hand", loc=(0, 0, -0.05))
ic.put("hand", slab([(-0.018, -0.05), (0.018, -0.05), (0.012, 0.22), (-0.012, 0.22)], 0.012, y=-0.1), "#e5503f", outline=False, flat=True, parent=hand)
ic.put("hub", slab(circle_pts(0.04, 16, 0, -0.05), 0.016, y=-0.105), INK, outline=False, flat=True)
for i in range(12): kf(hand, i + 1, loc=(0, 0, -0.05), rot=(0, i * 30, 0))
ic.target("stopwatch", "Stopwatch (Time Trial switch)", frames=[1, 1])
ic.target("stopwatch-tick", "Stopwatch with the hand sweeping round (loop, 1 s): while a Time Trial runs", frames=[1, 12], loop=True)

# ------------------------------------------------------------------ 5. door (still + opening with warm light)
ic = Icon("door", 5, tilt=-25, yaw=-14)
arch = [(-0.27, -0.48), (0.27, -0.48), (0.27, 0.1)] + [(0.27 * math.cos(math.radians(a)), 0.1 + 0.27 * math.sin(math.radians(a))) for a in range(15, 180, 15)] + [(-0.27, 0.1)]
frame = [(x * 1.25, z * 1.12 - 0.02) for x, z in arch]
ic.put("frame", slab(frame, 0.14, bevel=0.025, y=0.05), "#6b4428")
ic.put("light", slab(arch, 0.02, y=-0.02), "#ffd98a", outline=False, flat=True)
leaf = ic.group("leaf", loc=(-0.27, -0.03, 0))
ic.put("panel", slab(arch, 0.07, bevel=0.015, y=-0.06), "#b5753f", parent=leaf, at=(0, 0, 0))
for x in (-0.09, 0.09):
    ic.put(f"plank{x}", slab([(x - 0.006, -0.46), (x + 0.006, -0.46), (x + 0.006, 0.3 if x else 0.36), (x - 0.006, 0.3 if x else 0.36)], 0.01, y=-0.1), "#8a5530", outline=False, flat=True, parent=leaf)
for z in (-0.3, 0.05):
    ic.put(f"strap{z}", box((0, -0.1, z), (0.5, 0.02, 0.05)), "#4a3a32", outline=False, parent=leaf)
ic.put("knob", ellipsoid((0.17, -0.12, -0.12), (0.045, 0.04, 0.045)), GOLD, parent=leaf)
ic.put("step", box((0, -0.08, -0.53), (0.78, 0.3, 0.07), bevel=0.02), "#9a8f86")
for f, a in ((1, 0), (3, 0), (4, -8), (6, -55), (8, -80), (9, -76), (10, -78)): kf(leaf, f, loc=(-0.27, -0.03, 0), rot=(0, 0, a))
ic.target("door", "Wooden door ('Head home' on the knock-out card)", frames=[1, 1])
ic.target("door-open", "Door swinging open with warm light behind (once, 10 frames at 12 fps)", frames=[1, 10])

# ------------------------------------------------------------------ 6. bag (gear bag)
ic = Icon("bag", 6, tilt=-24, yaw=-12)
ic.put("pouch", ellipsoid((0, 0, -0.14), (0.4, 0.3, 0.36), segs=24, rings=14), "#b07a4a")
ic.put("neck", tube((0, 0, 0.14), (0, 0, 0.3), 0.15, 0.24, segs=20), "#c48a56")
ic.put("tie", tube((0, 0, 0.13), (0, 0, 0.19), 0.19, 0.19, segs=24), "#d8352a")
ic.put("cord1", sweep([(0.04, -0.18, 0.16), (0.09, -0.27, 0.06), (0.11, -0.31, -0.04)], 0.024), "#d8352a")
ic.put("cord2", sweep([(-0.02, -0.18, 0.16), (-0.06, -0.28, 0.07), (-0.07, -0.33, -0.02)], 0.024), "#d8352a")
ic.put("knot1", ellipsoid((0.11, -0.31, -0.06), (0.04, 0.04, 0.04)), "#d8352a")
ic.put("knot2", ellipsoid((-0.07, -0.33, -0.04), (0.04, 0.04, 0.04)), "#d8352a")
ic.put("patch", slab(star_pts(0.12, 0.5, cz=-0.2), 0.02, y=-0.29), GOLD, outline=False)
ic.target("bag", "Cloth gear bag with a red drawstring (empty Gear / Bag panel)")

# ------------------------------------------------------------------ 7. house (home)
ic = Icon("house", 7, tilt=-18, yaw=-22)
ic.put("walls", box((0, 0, -0.2), (0.62, 0.46, 0.42)), "#f3ead6")
for x in (-0.31, 0.31): ic.put(f"post{x}", box((x, -0.23, -0.2), (0.06, 0.06, 0.44)), "#6b4428")
ic.put("beam", box((0, -0.23, -0.0), (0.66, 0.06, 0.05)), "#6b4428")
roof = [(-0.5, 0.06), (-0.42, 0.03), (-0.36, 0.06), (0.0, 0.34), (0.36, 0.06), (0.42, 0.03), (0.5, 0.06), (0.44, 0.12), (0.0, 0.44), (-0.44, 0.12)]
ic.put("roof", slab(roof, 0.62, bevel=0.02), "#4d6fa8")
ic.put("ridge", box((0, 0, 0.42), (0.1, 0.66, 0.06), bevel=0.02), "#2f4a78")
ic.put("door", box((0, -0.235, -0.27), (0.18, 0.02, 0.28)), "#b5753f", outline=False)
ic.put("win", box((-0.19, -0.235, -0.16), (0.12, 0.02, 0.12)), "#ffd98a", outline=False)
ic.put("win2", box((0.19, -0.235, -0.16), (0.12, 0.02, 0.12)), "#ffd98a", outline=False)
ic.put("base", box((0, 0, -0.43), (0.72, 0.56, 0.05), bevel=0.015), "#9a8f86")
ic.target("house", "Little home with a blue roof (home, dojo pieces)")

# ------------------------------------------------------------------ 8. dice (Surprise me)
ic = Icon("dice", 8, tilt=-20, yaw=-28)
ic.put("cube", box((0, 0, 0), (0.56, 0.56, 0.56), bevel=0.1), "#fbf7ee")
def pip(i, x, z, face):
    r = 0.055
    if face == "front": ic.put(f"pip{i}", disc(r, 0.02, y=-0.285, x=x, z=z, segs=16), INK, outline=False, flat=True)
    elif face == "left": ic.put(f"pip{i}", tube((-0.285, x, z), (-0.29, x, z), r, r, segs=16), INK, outline=False, flat=True)
    else: ic.put(f"pip{i}", tube((x, z, 0.285), (x, z, 0.29), r, r, segs=16), "#e5503f", outline=False, flat=True)
n = 0
for x, z in ((-0.15, 0.15), (0.15, 0.15), (0, 0), (-0.15, -0.15), (0.15, -0.15)): pip(n, x, z, "front"); n += 1
for x, z in ((-0.14, 0.14), (0.14, -0.14)): pip(n, x, z, "left"); n += 1
pip(n, 0, 0, "top")
ic.target("dice", "Dice ('Surprise me' in the character creator)")

# ------------------------------------------------------------------ B2. shared stage pedestal (world scale, under the hero)
PED = "pedestal"
def pput(part, bm, color, outline=True):
    me = bpy.data.meshes.new("ped_" + part)
    for f in bm.faces: f.smooth = abs(f.normal.z) < 0.5      # round sides smooth, flat caps flat
    bm.to_mesh(me); bm.free(); me.materials.append(M(color))
    ob = bpy.data.objects.new(me.name, me); layer(PED).objects.link(ob)
    if outline: add_hull(ob, layer(PED), OUTLINE, OUTLINE_W * 1.5)
PX, PY = 40.0, -40.0 * K          # far from the icons
pput("drum", tube((PX, PY, 0.0), (PX, PY, 0.22), 0.9, 0.86, segs=64), "#6b4428")
pput("band", tube((PX, PY, 0.12), (PX, PY, 0.17), 0.905, 0.895, segs=64), GOLD)
pput("top", tube((PX, PY, 0.22), (PX, PY, 0.26), 0.86, 0.83, segs=64), "#efe3c4")
pput("mon", tube((PX, PY, 0.26), (PX, PY, 0.265), 0.55, 0.55, segs=64), "#e3d4ae", outline=False)
pput("mon2", tube((PX, PY, 0.265), (PX, PY, 0.27), 0.5, 0.5, segs=64), "#efe3c4", outline=False)
TARGETS.append(dict(name="stage-pedestal", layers=[PED], rect=[PX - 1.0, 40.0 - 0.7, PX + 1.0, 40.0 + 0.7], top=0.3, anchor=[PX, 40.0], group="stage",
                    note="Shared round stage for the hero (Create, Shop, Board, Equipment): dark wood drum, gold band, cream top. "
                         "Anchor = the centre of the top where the hero's feet go is 0.27 tile above the anchor (about 0.22 tile on screen). Spotlight stays code"))

scene.frame_set(1)
scene["static_targets"] = json.dumps(TARGETS)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out))
print("saved", A.out, len(TARGETS), "targets")
