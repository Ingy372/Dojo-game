"""
Dojo Ascent - art audit batches B4, B9, B11, B14 (Claude Code, Dec 12, 2026): small icons that the game
still draws in code or shows as emoji. See docs/art-audit-2026-12-12.md and ../README.md.

  B4  Town place icons (ui/townMap.ts drawPlaceIcon): home, dojo (belt knot), Street Smarts (shield), Tower.
  B11 Home screens: classes sundial, Sensei's Seal stamp, self-defense power icons, kata trophy, gear slot icons.
  B9  Creator tabs (scenes/CreateScene.ts TABS emoji): body, eyes, hairstyle, skin, hair colour, gi.
  B14 Small extras: book, wish star (empty / wished), chapter "!" badge, prayer-menu cross.

Same house look as batch B1 (incoming-art/claude-icons-b1/source/build_b1.py, helpers copied here): toon kit,
fixed light from the upper left, thick icon outline, 1.6 x 1.6 tile targets = 128 x 128 px at 80 px per tile,
anchor = centre. Icons that move have a 12-frame loop on frames 1-12 (12 fps) as a separate "-anim" target;
frame 13 is the resting pose used for the still.

    blender -b -P build_b4.py -- --out <ABS>/incoming-art/claude-icons-b4/source/b4.blend
    blender -b <ABS>/.../b4.blend -P incoming-art/tools/render_static.py -- --out <ABS>/incoming-art/claude-icons-b4/sprites
"""
import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, add_hull, ellipsoid, tube, box

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.name = "IconsB4"
scene.frame_start, scene.frame_end = 1, 13; scene.render.fps = 12
K = 1 / math.sin(math.radians(35))
ICON_OUTLINE = 0.024
REST = 13                      # the resting frame used by the still targets
LOOP = range(1, 13)            # the 12 frames of each idle loop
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
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    if parent is not None: e.parent = parent; e.matrix_parent_inverse = Matrix.Identity(4)
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; return e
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
def ring_slab(outer, inner, depth, y=0.0):
    """A flat ring between two outlines with the same number of points (hollow star, seal border)."""
    bm = bmesh.new(); n = len(outer)
    of = [bm.verts.new((x, y - depth / 2, z)) for x, z in outer]; ob = [bm.verts.new((x, y + depth / 2, z)) for x, z in outer]
    inf = [bm.verts.new((x, y - depth / 2, z)) for x, z in inner]; inb = [bm.verts.new((x, y + depth / 2, z)) for x, z in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([of[i], of[j], inf[j], inf[i]]); bm.faces.new([ob[i], inb[i], inb[j], ob[j]])
        bm.faces.new([of[i], ob[i], ob[j], of[j]]); bm.faces.new([inf[i], inf[j], inb[j], inb[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def disc(r, depth, y=0.0, segs=40, x=0.0, z=0.0):
    return tube((x, y + depth / 2, z), (x, y - depth / 2, z), r, r, segs=segs)
def sweep(pts, r, segs=14, r1=None):
    """A round tube along a path (cords, handles, arrows); r1 tapers it to the end."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
        rr = r if r1 is None else r + (r1 - r) * i / (len(pts) - 1)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / segs) + b * math.sin(k * 2 * math.pi / segs)) * rr) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs): bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def star_pts(r, inner=0.48, n=5, cx=0.0, cz=0.0, a0=90.0):
    return [(cx + math.cos(math.radians(a0) + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
             cz + math.sin(math.radians(a0) + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]
def star3d(r, inner=0.48, depth=0.16, n=5, cx=0.0, cz=0.0):
    """A chunky faceted star: the points ring plus a raised centre on the front and back."""
    bm = bmesh.new(); ring = [bm.verts.new((x, 0, z)) for x, z in star_pts(r, inner, n, cx, cz)]
    fa, ba = bm.verts.new((cx, -depth, cz)), bm.verts.new((cx, depth, cz))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; bm.faces.new([a, b, fa]); bm.faces.new([b, a, ba])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def circle_pts(r, n=32, cx=0.0, cz=0.0, a0=0.0, a1=360.0, rz=None):
    rz = r if rz is None else rz
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]
def bicone(top, mid, bot, r, segs=6):
    """A faceted gem: two cones back to back (top point, widest ring at mid, bottom point)."""
    bm = bmesh.new(); tv = bm.verts.new(top); bv = bm.verts.new(bot)
    ring = [bm.verts.new((mid[0] + r * math.cos(2 * math.pi * k / segs + math.pi / segs), mid[1] + r * 0.6 * math.sin(2 * math.pi * k / segs + math.pi / segs), mid[2])) for k in range(segs)]
    for k in range(segs):
        a, b = ring[k], ring[(k + 1) % segs]; bm.faces.new([a, b, tv]); bm.faces.new([b, a, bv])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def glyph(ch, font, size, extrude):
    """One character from a font as a mesh, standing in the xz plane facing -y, centred on the origin."""
    cu = bpy.data.curves.new("glyph", "FONT"); cu.body = ch; cu.font = bpy.data.fonts.load(font)
    cu.size = size; cu.extrude = extrude; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("glyph", cu); scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    xs = [v.co.x for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    bmesh.ops.translate(bm, vec=(-(min(xs) + max(xs)) / 2, 0, -(min(zs) + max(zs)) / 2), verts=bm.verts)
    return bm, (max(xs) - min(xs), max(zs) - min(zs))
def cut(bm, co, no):
    """Cut a mesh with a plane and throw away the side the normal points to (hair caps)."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    return bm

TARGETS = []
class Icon:
    """One icon: a pivot at its own spot, turned to face the camera (tilt) and a little to the side (yaw)."""
    def __init__(self, name, idx, tilt=-35, yaw=0, outline=ICON_OUTLINE, scale=1.0):
        self.name, self.lay, self.ow = name, name, outline
        self.c = Vector((0.8 + (idx % 8) * 3.0, -0.8 * K - (idx // 8) * 3.0, 0.0))
        self.piv = empty(name + "_pivot")
        self.piv.matrix_world = Matrix.Translation(self.c) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(scale, 4)
    def group(self, name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
        return empty(f"{self.name}_{name}", parent or self.piv, loc, rot)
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
    def still_and_loop(self, name, note, loop_note):
        self.target(name, note, frames=[REST, REST])
        self.target(name + "-anim", loop_note + " (loop, 12 frames at 12 fps)", frames=[1, 12], loop=True)

GOLD, GOLD_D, GOLD_L = "#f4c247", "#c98f2a", "#ffe38a"
STEEL, STEEL_D = "#c3ccd8", "#8994a6"
CREAM, CREAM_D = "#fbf7ee", "#e6dcc6"
WOOD, WOOD_D, WOOD_L = "#b5753f", "#6b4428", "#d9a066"
SKIN, SKIN_D = "#f0b98a", "#d99a6c"
INK = "#2a2335"
WARM_WIN = "#ffd98a"

def fist(ic, pre, cx, cz, s, skin, wrap=None, wrap_d=None, cuff=None, parent=None):
    """A chunky fist seen from the front: knuckles of four fingers, the thumb across, the wrist below."""
    back = wrap or skin
    ic.put(pre + "back", box((cx, 0.05 * s, cz + 0.02 * s), (0.52 * s, 0.32 * s, 0.44 * s), bevel=0.1 * s), back, parent=parent)
    for i, fx in enumerate((-0.19, -0.065, 0.065, 0.19)):
        ic.put(f"{pre}f{i}", box((cx + fx * s, -0.12 * s, cz + (0.07 - abs(fx) * 0.15) * s), (0.125 * s, 0.16 * s, 0.25 * s), bevel=0.05 * s), skin, parent=parent)
    ic.put(pre + "thumb", box((cx - 0.05 * s, -0.215 * s, cz - 0.11 * s), (0.34 * s, 0.11 * s, 0.12 * s), rot=(0, -6, 0), bevel=0.05 * s), skin, parent=parent)
    ic.put(pre + "wrist", tube((cx, 0.05 * s, cz - 0.16 * s), (cx, 0.05 * s, cz - 0.46 * s), 0.19 * s, 0.17 * s, segs=24), back, parent=parent)
    if wrap:
        for z in (-0.26, -0.37):
            ic.put(f"{pre}band{z}", tube((cx, 0.05 * s, cz + (z + 0.025) * s), (cx, 0.05 * s, cz + (z - 0.025) * s), 0.2 * s, 0.19 * s, segs=24), wrap_d, parent=parent)
        ic.put(pre + "strap", box((cx + 0.02 * s, -0.11 * s, cz + 0.205 * s), (0.5 * s, 0.05 * s, 0.05 * s), bevel=0.02 * s), wrap, outline=False, parent=parent)
    if cuff:
        ic.put(pre + "cuff", tube((cx, 0.05 * s, cz - 0.34 * s), (cx, 0.05 * s, cz - 0.46 * s), 0.21 * s, 0.21 * s, segs=24), cuff, parent=parent)

def rrect(cx, cz, w, h, r, n=4):
    """Points of a rounded rectangle in the xz plane."""
    pts = []
    for qx, qz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + qx * (w / 2 - r) + r * math.cos(a), cz + qz * (h / 2 - r) + r * math.sin(a)))
    return pts

def palm(ic, pre, cx, cz, s, skin, parent=None):
    """An open hand, palm toward the viewer (the 'stop' hand / skin tab)."""
    ic.put(pre + "wrist", tube((cx, 0.01, cz - 0.2 * s), (cx, 0.01, cz - 0.44 * s), 0.13 * s, 0.12 * s, segs=20), skin, parent=parent)
    for i, (fx, fz, a, ln) in enumerate(((-0.155, 0.25, -14, 0.14), (-0.055, 0.31, -5, 0.165), (0.055, 0.305, 5, 0.16), (0.155, 0.24, 14, 0.13))):
        ic.put(f"{pre}f{i}", ellipsoid((cx + fx * s, 0.01 * s, cz + fz * s), (0.05 * s, 0.055 * s, ln * s), rot=(0, a, 0), segs=16, rings=10), skin, parent=parent)
    ic.put(pre + "thumb", ellipsoid((cx - 0.24 * s, -0.01 * s, cz - 0.06 * s), (0.055 * s, 0.055 * s, 0.13 * s), rot=(0, -50, 0)), skin, parent=parent)
    ic.put(pre + "palm", slab(rrect(cx, cz - 0.05 * s, 0.42 * s, 0.38 * s, 0.12 * s), 0.13 * s, bevel=0.035 * s), skin, parent=parent)
    ic.put(pre + "crease", slab([(cx - 0.12 * s, cz - 0.02 * s), (cx + 0.1 * s, cz + 0.02 * s), (cx + 0.1 * s, cz + 0.0 * s), (cx - 0.12 * s, cz - 0.04 * s)], 0.01, y=-0.075 * s), SKIN_D, outline=False, flat=True, parent=parent)

# ================================================================== B4: Town place icons
# Place colours from ui/townMap.ts PLACE_COLOR: home gold, dojo red-orange, street green, tower violet.

# ---- home: a cosy cottage with a honey roof, a lit window and chimney smoke
ic = Icon("place-home", 0, tilt=-18, yaw=-22, scale=0.98)
ic.put("hill", ellipsoid((0, 0, -0.46), (0.5, 0.36, 0.08), segs=28, rings=10), "#7cc66a")
ic.put("walls", box((0, 0, -0.2), (0.58, 0.44, 0.42)), "#fff1d6")
roof = [(-0.48, 0.04), (-0.4, 0.01), (-0.34, 0.04), (0.0, 0.32), (0.34, 0.04), (0.4, 0.01), (0.48, 0.04), (0.42, 0.1), (0.0, 0.42), (-0.42, 0.1)]
ic.put("chimney", box((0.2, 0.06, 0.28), (0.11, 0.11, 0.26), bevel=0.015), "#a39686")
ic.put("chimcap", box((0.2, 0.06, 0.42), (0.15, 0.15, 0.04), bevel=0.012), "#7d7266")
ic.put("roof", slab(roof, 0.6, bevel=0.02), "#e8973a")
ic.put("ridge", box((0, 0, 0.4), (0.1, 0.64, 0.06), bevel=0.02), "#b8682a")
door = [(-0.07, -0.41), (0.07, -0.41), (0.07, -0.22)] + [(0.07 * math.cos(math.radians(a)), -0.22 + 0.07 * math.sin(math.radians(a))) for a in range(30, 180, 30)] + [(-0.07, -0.22)]
ic.put("door", slab(door, 0.03, y=-0.225), WOOD, outline=False)
ic.put("knob", ellipsoid((0.04, -0.245, -0.31), (0.015, 0.012, 0.015)), GOLD, outline=False)
ic.put("win", box((0.17, -0.225, -0.15), (0.13, 0.03, 0.13)), WARM_WIN, outline=False, flat=True)
ic.put("winx", box((0.17, -0.24, -0.15), (0.13, 0.01, 0.018)), WOOD_D, outline=False, flat=True)
ic.put("winy", box((0.17, -0.24, -0.15), (0.018, 0.01, 0.13)), WOOD_D, outline=False, flat=True)
ic.put("win2", box((-0.17, -0.225, -0.15), (0.13, 0.03, 0.13)), WARM_WIN, outline=False, flat=True)
ic.put("win2x", box((-0.17, -0.24, -0.15), (0.13, 0.01, 0.018)), WOOD_D, outline=False, flat=True)
ic.put("win2y", box((-0.17, -0.24, -0.15), (0.018, 0.01, 0.13)), WOOD_D, outline=False, flat=True)
puffs = []
for k in range(3):
    g = ic.group(f"puff{k}", loc=(0.2, 0.06, 0.46))
    ic.put(f"puff{k}", ellipsoid((0.2, 0.06, 0.46), (0.065, 0.065, 0.06), segs=16, rings=10), "#e4dfec", parent=g)
    for f in LOOP:
        t = ((f - 1) / 12 + k / 3) % 1
        s = (0.5 + 0.9 * t) * (1 if t < 0.72 else max(0.0, (1 - t) / 0.28))
        kf(g, f, loc=(0.2 + 0.16 * t, 0.06, 0.46 + 0.17 * t + 0.015 * math.sin(t * 6.28)), sc=max(s, 0.0001))
    kf(g, REST, loc=(0.2, 0.06, 0.46), sc=0.0001)
ic.still_and_loop("place-home", "Town: your Home Dojo (cosy cottage, honey roof, lit windows). Replaces the code house on the map, legend and door signs",
                  "Home with chimney smoke rising")

# ---- dojo: the Action Zone as a tied belt (the code icon's idea), tails flutter
ic = Icon("place-dojo", 1, tilt=-30, yaw=-8, scale=1.05)
BELT, BELT_D = "#e2533b", "#b23a2a"
band = [(-0.5, 0.16), (-0.25, 0.2), (0, 0.21), (0.25, 0.2), (0.5, 0.16), (0.5, -0.02), (0.25, 0.02), (0, 0.03), (-0.25, 0.02), (-0.5, -0.02)]
ic.put("band", slab(band, 0.14, bevel=0.03, y=0.04), BELT)
ic.put("stitch", slab([(x, z - 0.045) for x, z in band[:5]] + [(x, z - 0.07) for x, z in band[4::-1]], 0.01, y=-0.035), BELT_D, outline=False, flat=True)
tails = []
for side in (-1, 1):
    hx = side * 0.06
    g = ic.group(f"tail{side}", loc=(hx, -0.02, 0.04))
    tl = [(hx - 0.07 * side, 0.06), (hx + 0.07 * side, 0.06), (hx + side * 0.27, -0.44), (hx + side * 0.11, -0.47)]
    ic.put(f"tail{side}", slab(tl, 0.1, bevel=0.025, y=-0.02), BELT, parent=g)
    tip = [(hx + side * 0.24, -0.38), (hx + side * 0.27, -0.44), (hx + side * 0.11, -0.47), (hx + side * 0.085, -0.415)]
    ic.put(f"tip{side}", slab(tip, 0.02, y=-0.075), GOLD, outline=False, flat=True, parent=g)
    tails.append((g, side))
ic.put("knot", box((0, -0.06, 0.1), (0.24, 0.16, 0.24), rot=(0, 0, 0), bevel=0.06), BELT)
ic.put("knotfold", box((0, -0.145, 0.1), (0.2, 0.02, 0.05), rot=(0, 28, 0)), BELT_D, outline=False, flat=True)
for f in LOOP:
    ph = 2 * math.pi * (f - 1) / 12
    for g, side in tails: kf(g, f, rot=(0, side * (6 * math.sin(ph + (0 if side < 0 else 1.6))), 0))
for g, side in tails: kf(g, REST, rot=(0, 0, 0))
ic.still_and_loop("place-dojo", "Town: the Action Zone (a tied red belt with gold tips, like the code icon)", "Belt with its tails swaying")

# ---- street: a friendly green shield with a cream star, a sparkle glints across it
ic = Icon("place-street", 2, tilt=-28, yaw=-10, scale=1.05)
sh = [(-0.4, 0.38), (-0.2, 0.42), (0, 0.45), (0.2, 0.42), (0.4, 0.38), (0.4, -0.02), (0.32, -0.2), (0.18, -0.36), (0, -0.48), (-0.18, -0.36), (-0.32, -0.2), (-0.4, -0.02)]
ic.put("rim", slab([(x * 1.13, z * 1.1) for x, z in sh], 0.12, bevel=0.03, y=0.05), GOLD)
ic.put("face", slab(sh, 0.12, bevel=0.03, y=0.0), "#3fbf7f")
ic.put("shade", slab([(0.0, 0.43), (0.2, 0.40), (0.38, 0.36), (0.38, -0.02), (0.3, -0.19), (0.17, -0.34), (0, -0.45)], 0.01, y=-0.066), "#33a46c", outline=False, flat=True)
ic.put("star", slab(star_pts(0.21, 0.5, cz=0.0), 0.05, bevel=0.012, y=-0.085), "#fff6e0")
spark = ic.group("spark", loc=(-0.26, -0.13, 0.27))
ic.put("spark", slab(star_pts(0.13, 0.28, n=4, cx=-0.26, cz=0.27), 0.03, y=-0.13), "#fffbe6", outline=False, flat=True, parent=spark)
for f, s, a in ((1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0), (6, 0, 0), (7, 0.5, 15), (8, 1.0, 30), (9, 0.85, 45), (10, 0.45, 60), (11, 0.0001, 75), (12, 0.0001, 90)):
    kf(spark, f, loc=(-0.26, -0.13, 0.27), rot=(0, a, 0), sc=max(s, 0.0001))
kf(spark, REST, sc=0.0001)
ic.still_and_loop("place-street", "Town: the Street Smarts House (friendly green shield, gold rim, cream star)", "Shield with a sparkle glinting on its corner")

# ---- tower: a small three-roof pagoda with a gold light on top (the Tower light)
ic = Icon("place-tower", 3, tilt=-14, yaw=-20, scale=1.0)
ROOF, ROOF_D = "#a98bff", "#7a5fd6"
ic.put("base", box((0, 0, -0.48), (0.52, 0.52, 0.06), bevel=0.015), "#9a8f86")
for i, (z0, w, h) in enumerate(((-0.45, 0.28, 0.18), (-0.16, 0.21, 0.14), (0.08, 0.15, 0.12))):
    ic.put(f"wall{i}", box((0, 0, z0 + h / 2), (w * 1.3, w * 1.3, h)), "#fff1d6")
    rz = z0 + h
    ic.put(f"roof{i}", tube((0, 0, rz - 0.01), (0, 0, rz + 0.13), w * 1.6, w * 0.42, segs=4), ROOF, smooth=False)
    ic.put(f"rlip{i}", tube((0, 0, rz - 0.04), (0, 0, rz - 0.005), w * 1.62, w * 1.55, segs=4), ROOF_D, smooth=False)
    if i == 0:
        ic.put("door", box((0, -w * 0.66, z0 + 0.075), (0.11, 0.02, 0.15)), "#4a3a32", outline=False)
    else:
        ic.put(f"win{i}", box((0, -w * 0.66, z0 + h * 0.5), (0.07, 0.02, 0.07)), WARM_WIN, outline=False, flat=True)
ic.put("spire", tube((0, 0, 0.3), (0, 0, 0.42), 0.035, 0.02, segs=12), GOLD_D)
rays = ic.group("rays", loc=(0, 0.06, 0.47))
ic.put("rays", slab(star_pts(0.15, 0.45, n=8, cz=0.47), 0.02, y=0.06), GOLD_L, outline=False, flat=True, parent=rays)
ic.put("orb", ellipsoid((0, 0, 0.47), (0.065, 0.065, 0.065), segs=20, rings=12), GOLD)
for f in LOOP:
    ph = 2 * math.pi * (f - 1) / 12
    kf(rays, f, loc=(0, 0.06, 0.47), rot=(0, (f - 1) * 45 / 12, 0), sc=0.85 + 0.2 * math.sin(ph))
kf(rays, REST, loc=(0, 0.06, 0.47), rot=(0, 0, 0), sc=0.9)
ic.still_and_loop("place-tower", "Town: the Tower (violet three-roof pagoda with a gold light on top)", "Pagoda with its gold light glowing and turning")

# ================================================================== B11: Home screens
# ---- classes sundial: stone dial, gold gnomon, shadow moves round
ic = Icon("sundial", 4, tilt=12, yaw=-10, scale=1.05)
ic.put("foot", tube((0, 0, -0.42), (0, 0, -0.3), 0.3, 0.26, segs=32), "#a39686")
ic.put("post", tube((0, 0, -0.3), (0, 0, -0.06), 0.15, 0.13, segs=24), "#b9ad9c")
ic.put("plate", tube((0, 0, -0.08), (0, 0, 0.0), 0.47, 0.47, segs=48), GOLD_D)
ic.put("dial", tube((0, 0, 0.0), (0, 0, 0.02), 0.42, 0.42, segs=48), "#efe3c4", outline=False)
for i in range(12):
    a = math.radians(i * 30); w = 0.03 if i % 3 == 0 else 0.018; r0 = 0.3 if i % 3 == 0 else 0.33
    ic.put(f"mark{i}", box((math.cos(a) * 0.36, math.sin(a) * 0.36, 0.024), (0.38 - r0 + 0.02, w, 0.008), rot=(0, 0, i * 30)), "#8a6a3e", outline=False, flat=True)
shadow = ic.group("shadow", loc=(0, 0, 0.022))
_sh = bmesh.new(); _v = [_sh.verts.new(p) for p in ((0, 0, 0.022), (0.33, -0.075, 0.022), (0.33, 0.075, 0.022))]; _sh.faces.new(_v)
ic.put("shadow", _sh, "#8a7756", outline=False, flat=True, parent=shadow)
ic.put("gnomon", slab([(-0.02, 0.02), (0.32, 0.02), (-0.02, 0.38)], 0.05, bevel=0.012), GOLD, at=(-0.12, 0, 0))
ic.put("hub", tube((0, 0, 0.02), (0, 0, 0.05), 0.05, 0.05, segs=16), GOLD_D)
for f in LOOP: kf(shadow, f, loc=(0, 0, 0.022), rot=(0, 0, 120 + (f - 1) * 30))
kf(shadow, REST, loc=(0, 0, 0.022), rot=(0, 0, 150))
ic.still_and_loop("sundial", "Classes sundial on the Path (stone dial with a gold pointer)", "Sundial with its shadow moving round")

# ---- Sensei's Seal: a stamp seen from the front; red face with a raised 師, gold rim, wooden knob behind
FONT = "C:/Windows/Fonts/YuGothB.ttc" if os.path.exists("C:/Windows/Fonts/YuGothB.ttc") else "C:/Windows/Fonts/msgothic.ttc"
for idx, (name, face, rim, body, knob, char, note) in enumerate((
        ("seal-lit", "#e0533d", GOLD, "#a8382b", WOOD, "#fff6e0", "Sensei's Seal, lit (red stamp face with the character 師, gold rim)"),
        ("seal-dim", "#4a4458", "#6b6478", "#3a3546", "#5c5468", "#8a8296", "Sensei's Seal, not lit yet (grey; never shows a reason)"))):
    ic = Icon(name, 5 + idx, tilt=-35, yaw=0, scale=0.92)
    st = ic.group("stamp", loc=(0, 0, -0.04), rot=(42, 0, 0))
    st.location = (0, 0, -0.17)
    ic.put("knob", ellipsoid((0, 0.74, -0.04), (0.17, 0.15, 0.17), segs=20, rings=12), knob, parent=st)
    ic.put("neck", tube((0, 0.66, -0.04), (0, 0.4, -0.04), 0.09, 0.15, segs=20), knob, parent=st)
    ic.put("body", tube((0, 0.42, -0.04), (0, 0.06, -0.04), 0.24, 0.36, segs=40), body, parent=st)
    ic.put("rim", disc(0.43, 0.06, y=0.04, z=-0.04, segs=48), rim, parent=st)
    ic.put("face", disc(0.39, 0.1, y=-0.0, z=-0.04, segs=48), face, parent=st)
    ic.put("border", ring_slab(circle_pts(0.34, 48, cz=-0.04), circle_pts(0.305, 48, cz=-0.04), 0.02, y=-0.055), char, outline=False, flat=True, parent=st)
    gb, (gw, gh) = glyph("師", FONT, 0.5, 0.018)
    sc = 0.4 / max(gw, gh); bmesh.ops.scale(gb, vec=(sc, 1, sc), verts=gb.verts)
    bmesh.ops.translate(gb, vec=(0, -0.068, -0.04), verts=gb.verts)
    ic.put("glyph", gb, char, outline=False, smooth=False, flat=False, parent=st)
    ic.target(name, note)

# ---- self-defense powers (HomeScene Three Powers card): generic, Lightning Slip, Iron Grip, Thunder Throw
ic = Icon("defense", 7, tilt=-30, yaw=-6, scale=1.0)
ic.put("badge", disc(0.42, 0.1, y=0.08, segs=48), "#5aa9e6")
ic.put("badgerim", disc(0.46, 0.08, y=0.12, segs=48), GOLD)
palm(ic, "h", 0.0, -0.02, 1.1, SKIN)
ic.target("defense", "Self-defense power, generic (open 'stop' hand on a blue badge): the Three Powers card before a power is known")

ic = Icon("defense-slip", 8, tilt=-30, yaw=-8, scale=1.0)
bolt = [(-0.04, 0.5), (0.25, 0.5), (0.08, 0.13), (0.26, 0.13), (-0.16, -0.52), (-0.03, -0.04), (-0.21, -0.04)]
ic.put("bolt", slab(bolt, 0.14, bevel=0.03), "#ffd84a")
ic.put("boltshine", slab([(0.0, 0.44), (0.12, 0.44), (-0.04, 0.06), (-0.12, 0.06)], 0.01, y=-0.075), "#fff3b0", outline=False, flat=True)
for i, (z, x0, ln) in enumerate(((0.24, -0.2, 0.26), (0.02, -0.3, 0.2), (-0.2, -0.36, 0.16))):
    ic.put(f"streak{i}", box((x0 - ln / 2, 0.02, z), (ln, 0.05, 0.055), bevel=0.025), "#7fd4ff")
ic.target("defense-slip", "Lightning Slip power (gold lightning bolt with sky-blue speed streaks)")

ic = Icon("defense-grip", 9, tilt=-26, yaw=-10, scale=1.0)
fist(ic, "g", 0.0, 0.08, 1.05, STEEL, cuff=GOLD)
ic.put("rivet0", ellipsoid((-0.15, -0.115, 0.27), (0.025, 0.02, 0.025)), STEEL_D, outline=False)
ic.put("rivet1", ellipsoid((0.15, -0.115, 0.27), (0.025, 0.02, 0.025)), STEEL_D, outline=False)
ic.target("defense-grip", "Iron Grip power (a steel gauntlet fist with a gold cuff)")

ic = Icon("defense-throw", 10, tilt=-28, yaw=-6, scale=1.0)
ic.put("ground", ellipsoid((0.05, 0.05, -0.42), (0.46, 0.2, 0.05), segs=28, rings=8), "#a6825a")
ic.put("burst", slab(star_pts(0.2, 0.45, n=8, cx=0.22, cz=-0.32), 0.05, bevel=0.01, y=-0.06), GOLD)
arc = [(-0.02 + 0.32 * math.cos(math.radians(a)), -0.02, -0.08 + 0.36 * math.sin(math.radians(a))) for a in range(195, 25, -10)]
ic.put("arc", sweep(arc, 0.055, r1=0.075), "#8fb8ff")
end = Vector(arc[-1]); dirv = (Vector(arc[-1]) - Vector(arc[-2])).normalized()
ic.put("head", tube(end - dirv * 0.02, end + dirv * 0.2, 0.15, 0.0, segs=16), "#8fb8ff")
ic.target("defense-throw", "Thunder Throw power (a sky-blue throw arrow landing in a gold burst on the ground)")

# ---- kata trophy cup (gold, grey)
for idx, (name, cup, cup_d, cup_l, base, note) in enumerate((
        ("kata-trophy", GOLD, GOLD_D, GOLD_L, WOOD_D, "Kata trophy (small gold cup on a wooden base) for the Trophy Case"),
        ("kata-trophy-grey", "#b3bccb", "#7f889a", "#dde3ec", "#5c5468", "Kata trophy not earned yet (grey)"))):
    ic = Icon(name, 11 + idx, tilt=-22, yaw=-8, scale=1.0)
    ic.put("base", box((0, 0, -0.4), (0.44, 0.3, 0.14), bevel=0.03), base)
    ic.put("plaque", box((0, -0.152, -0.4), (0.22, 0.01, 0.06)), cup_l, outline=False, flat=True)
    ic.put("foot", tube((0, 0, -0.33), (0, 0, -0.27), 0.17, 0.12, segs=32), cup_d)
    ic.put("stem", tube((0, 0, -0.27), (0, 0, -0.06), 0.05, 0.07, segs=20), cup_d)
    ic.put("bowl", tube((0, 0, -0.08), (0, 0, 0.3), 0.12, 0.3, segs=40), cup)
    ic.put("inside", tube((0, 0, 0.3), (0, 0, 0.305), 0.26, 0.26, segs=40), cup_d, outline=False)
    for s in (-1, 1):
        h = [(s * (0.26 + 0.12 * math.sin(math.radians(a))), 0.0, 0.1 + 0.13 * math.cos(math.radians(a))) for a in range(0, 181, 15)]
        ic.put(f"handle{s}", sweep(h, 0.035), cup)
    ic.put("star", slab(star_pts(0.1, 0.48, cz=0.12), 0.03, bevel=0.008, y=-0.215), cup_l, outline=False)
    ic.target(name, note)

# ---- gear slot icons: hands (wrapped fist), gi collar, charm
ic = Icon("slot-hands", 13, tilt=-26, yaw=-10, scale=1.0)
fist(ic, "w", 0.0, 0.08, 1.05, SKIN, wrap=CREAM, wrap_d=CREAM_D)
ic.target("slot-hands", "Gear slot: hands (a fist with white hand wraps)")

ic = Icon("slot-gi", 14, tilt=-30, yaw=0, scale=1.0)
torso = [(-0.54, -0.14), (-0.5, 0.14), (-0.3, 0.3), (-0.13, 0.36), (0.13, 0.36), (0.3, 0.3), (0.5, 0.14), (0.54, -0.14), (0.36, -0.14), (0.34, -0.42), (-0.34, -0.42), (-0.36, -0.14)]
ic.put("torso", slab(torso, 0.16, bevel=0.04, y=0.04), CREAM)
ic.put("skin", slab([(-0.16, 0.37), (0.16, 0.37), (0.0, -0.06)], 0.03, y=-0.05), SKIN, outline=False, flat=True)
ic.put("lapR", slab([(0.08, 0.37), (0.2, 0.35), (-0.02, -0.3), (-0.15, -0.3)], 0.06, bevel=0.015, y=-0.07), "#d6c9ad")
ic.put("lapL", slab([(-0.2, 0.35), (-0.08, 0.37), (0.15, -0.3), (0.02, -0.3)], 0.06, bevel=0.015, y=-0.11), "#d6c9ad")
ic.put("belt", box((0, 0.0, -0.35), (0.72, 0.22, 0.1), bevel=0.02), "#8a8296")
ic.target("slot-gi", "Gear slot: gi (a white gi collar with crossed lapels)")

ic = Icon("slot-charm", 15, tilt=-30, yaw=-10, scale=1.0)
loop_pts = [(0.17 * math.cos(math.radians(a)), 0.0, 0.36 + 0.13 * math.sin(math.radians(a))) for a in range(-60, 241, 15)]
ic.put("cord", sweep(loop_pts, 0.025), "#e2733b")
ic.put("cap", tube((0, 0, 0.18), (0, 0, 0.27), 0.11, 0.06, segs=20), GOLD)
ic.put("gem", bicone((0, 0, 0.2), (0, 0, 0.0), (0, 0, -0.36), 0.25, segs=6), "#5fc79a", smooth=False)
ic.put("gemshine", slab([(-0.12, 0.1), (-0.06, 0.12), (-0.1, -0.12), (-0.15, -0.04)], 0.01, y=-0.165), "#bff0d6", outline=False, flat=True)
ic.put("tassel", tube((0, 0.04, -0.36), (0, 0.04, -0.5), 0.03, 0.06, segs=12), "#e2733b")
ic.target("slot-charm", "Gear slot: charm (a jade gem with a gold cap and an orange cord)")

# ================================================================== B9: Creator tabs (replace the emoji)
ic = Icon("tab-body", 16, tilt=-26, yaw=-10, scale=1.0)
ic.put("legL", ellipsoid((-0.09, 0, -0.38), (0.085, 0.085, 0.12)), CREAM)
ic.put("legR", ellipsoid((0.09, 0, -0.38), (0.085, 0.085, 0.12)), CREAM)
ic.put("armL", ellipsoid((-0.25, 0, -0.08), (0.075, 0.075, 0.17), rot=(0, 18, 0)), CREAM)
ic.put("armR", ellipsoid((0.25, 0, -0.08), (0.075, 0.075, 0.17), rot=(0, -18, 0)), CREAM)
ic.put("handL", ellipsoid((-0.3, 0, -0.24), (0.06, 0.06, 0.06)), SKIN)
ic.put("handR", ellipsoid((0.3, 0, -0.24), (0.06, 0.06, 0.06)), SKIN)
ic.put("body", box((0, 0, -0.1), (0.36, 0.26, 0.36), bevel=0.09), CREAM)
ic.put("belt", box((0, 0, -0.2), (0.38, 0.28, 0.06), bevel=0.02), "#8a8296")
ic.put("head", ellipsoid((0, 0, 0.25), (0.2, 0.19, 0.19), segs=24, rings=14), SKIN)
hair = cut(ellipsoid((0, 0.015, 0.28), (0.215, 0.205, 0.19), segs=24, rings=14), (0, -0.1, 0.27), (0, -0.55, -0.85))
ic.put("hair", hair, "#5a3a24")
for x in (-0.07, 0.07): ic.put(f"eye{x}", ellipsoid((x, -0.175, 0.22), (0.025, 0.012, 0.035)), INK, outline=False)
ic.target("tab-body", "Creator tab: Body (a small kid in a gi)")

ic = Icon("tab-eyes", 17, tilt=-32, yaw=0, scale=1.05)
for s in (-1, 1):
    x = s * 0.19
    ic.put(f"white{s}", ellipsoid((x, 0, -0.02), (0.16, 0.09, 0.22), segs=24, rings=14), "#ffffff")
    ic.put(f"iris{s}", ellipsoid((x + 0.02, -0.055, -0.05), (0.1, 0.04, 0.12), segs=20, rings=12), "#5a8fd6", outline=False)
    ic.put(f"pupil{s}", ellipsoid((x + 0.025, -0.08, -0.05), (0.055, 0.03, 0.068), segs=16, rings=10), INK, outline=False)
    ic.put(f"glint{s}", ellipsoid((x - 0.015, -0.105, 0.0), (0.025, 0.012, 0.025)), "#ffffff", outline=False, flat=True)
    brow = [(x - 0.12 + 0.24 * i / 6, 0.0, 0.28 + 0.05 * math.sin(math.pi * i / 6)) for i in range(7)]
    ic.put(f"brow{s}", sweep(brow, 0.028), "#5a3a24")
ic.target("tab-eyes", "Creator tab: Eyes (two big cartoon eyes)")

ic = Icon("tab-hair", 18, tilt=-26, yaw=-14, scale=1.05)
ic.put("head", ellipsoid((0, 0, -0.08), (0.28, 0.26, 0.3), segs=28, rings=16), SKIN)
cap = cut(ellipsoid((0, 0.03, 0.0), (0.31, 0.29, 0.3), segs=28, rings=16), (0, -0.12, -0.02), (0, -0.62, -0.78))
ic.put("cap", cap, "#7a4a2a")
for i, (x, z, a, sx) in enumerate(((-0.17, 0.12, 35, 0.12), (-0.02, 0.17, 10, 0.13), (0.14, 0.15, -25, 0.12))):
    ic.put(f"bang{i}", ellipsoid((x, -0.2, z), (sx, 0.08, 0.07), rot=(0, a, 0), segs=16, rings=10), "#7a4a2a")
ic.put("tuft", ellipsoid((0.05, 0.02, 0.32), (0.08, 0.06, 0.1), rot=(0, -30, 0)), "#7a4a2a")
for x in (-0.1, 0.1): ic.put(f"eye{x}", ellipsoid((x, -0.255, -0.1), (0.03, 0.014, 0.042)), INK, outline=False)
for x in (-0.18, 0.18): ic.put(f"blush{x}", ellipsoid((x, -0.22, -0.2), (0.045, 0.012, 0.025)), "#f59a8a", outline=False, flat=True)
ic.target("tab-hair", "Creator tab: Hairstyle (a head with a swoosh of hair)")

ic = Icon("tab-skin", 19, tilt=-30, yaw=-6, scale=1.0)
palm(ic, "h", 0.0, 0.0, 1.2, SKIN)
ic.target("tab-skin", "Creator tab: Skin (an open hand)")

ic = Icon("tab-haircolor", 20, tilt=-14, yaw=-8, scale=1.0)
pal = []
for i in range(41):
    a = math.radians(i * 9)
    x, z = math.cos(a) * 0.46, math.sin(a) * 0.36
    if i * 9 <= 18 or i * 9 >= 342:      # the notch on the right
        x -= 0.12 * (1 - abs(((i * 9 + 180) % 360) - 180) / 18)
    pal.append((x, z))
pal = pal[:-1]
ic.put("palette", slab(pal, 0.07, bevel=0.02), WOOD_L)
ic.put("hole", slab(circle_pts(0.055, 20, 0.22, -0.18), 0.01, y=-0.04), WOOD_D, outline=False, flat=True)
for i, (x, z, c) in enumerate(((-0.27, 0.06, "#5a3a24"), (-0.14, 0.2, "#f2c84b"), (0.04, 0.24, "#e2733b"), (0.2, 0.17, "#ff8ad8"), (-0.2, -0.13, INK), (0.0, -0.2, "#5aa9e6"))):
    ic.put(f"blob{i}", ellipsoid((x, -0.05, z), (0.075, 0.035, 0.065), segs=16, rings=10), c)
ic.put("brush", tube((0.42, -0.08, -0.4), (0.12, -0.1, 0.0), 0.025, 0.03, segs=12), WOOD_D)
ic.put("ferrule", tube((0.12, -0.1, 0.0), (0.07, -0.1, 0.07), 0.032, 0.034, segs=12), STEEL)
ic.put("tip", tube((0.07, -0.1, 0.07), (0.01, -0.1, 0.17), 0.034, 0.0, segs=12), "#e2733b")
ic.target("tab-haircolor", "Creator tab: Hair colour (a paint palette with hair-colour blobs and a brush)")

ic = Icon("tab-gi", 21, tilt=-30, yaw=0, scale=1.0)
ic.put("hook", sweep([(0, 0.02, 0.3), (0, 0.02, 0.4), (0.02, 0.02, 0.45)] + [(0.07 + 0.06 * math.cos(math.radians(a)), 0.02, 0.45 + 0.06 * math.sin(math.radians(a))) for a in range(180, -1, -30)], 0.02), STEEL_D)
jacket = [(-0.11, 0.3), (-0.3, 0.26), (-0.52, 0.0), (-0.42, -0.1), (-0.25, 0.05), (-0.27, -0.44), (0.27, -0.44), (0.25, 0.05), (0.42, -0.1), (0.52, 0.0), (0.3, 0.26), (0.11, 0.3)]
ic.put("hanger", sweep([(-0.3, 0.06, 0.24), (0, 0.06, 0.31), (0.3, 0.06, 0.24)], 0.025), WOOD)
ic.put("jacket", slab(jacket[::-1], 0.12, bevel=0.03), CREAM)
ic.put("neck", slab([(-0.11, 0.3), (0.11, 0.3), (0.0, 0.05)], 0.02, y=-0.06), "#d9cdb4", outline=False, flat=True)
ic.put("lapR", slab([(0.06, 0.31), (0.14, 0.29), (-0.04, -0.12), (-0.12, -0.12)], 0.05, bevel=0.012, y=-0.075), CREAM_D)
ic.put("lapL", slab([(-0.14, 0.29), (-0.06, 0.31), (0.1, -0.02), (0.02, -0.02)], 0.05, bevel=0.012, y=-0.1), CREAM_D)
ic.put("cuffL", slab([(-0.52, 0.0), (-0.42, -0.1), (-0.38, -0.06), (-0.48, 0.04)], 0.13, y=0.0), CREAM_D, outline=False)
ic.put("cuffR", slab([(0.52, 0.0), (0.42, -0.1), (0.38, -0.06), (0.48, 0.04)], 0.13, y=0.0), CREAM_D, outline=False)
ic.target("tab-gi", "Creator tab: Gi (a white gi jacket on a hanger)")

# ================================================================== B14: small extras
ic = Icon("book", 22, tilt=5, yaw=-6, scale=1.05)
for s in (-1, 1):
    a = 12 * -s
    cx, cz = s * 0.25 * math.cos(math.radians(12)), 0.25 * math.sin(math.radians(12))
    ic.put(f"cover{s}", box((cx * 1.04, 0, cz - 0.04), (0.53, 0.66, 0.04), rot=(0, a, 0), bevel=0.012), "#3f8fbf")
    ic.put(f"pages{s}", box((cx, 0, cz + 0.0), (0.48, 0.6, 0.07), rot=(0, a, 0), bevel=0.02), CREAM)
    for i, yy in enumerate((-0.18, -0.06, 0.06, 0.18)):
        ln = 0.3 if i != 3 else 0.18
        lx = s * (0.07 + ln / 2 + 0.04)
        ic.put(f"line{s}{i}", box((lx * math.cos(math.radians(12)), yy, lx * math.sin(math.radians(12)) * 1.0 + 0.04), (ln, 0.025, 0.005), rot=(0, a, 0)), "#b9ad99", outline=False, flat=True)
ic.put("spine", box((0, 0, -0.05), (0.06, 0.66, 0.05), bevel=0.015), "#2f6f99")
rb = slab([(-0.035, 0.02), (0.035, 0.02), (0.035, -0.22), (0.0, -0.18), (-0.035, -0.22)], 0.015)
bmesh.ops.rotate(rb, verts=rb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-60), 3, "X"))
ic.put("ribbon", rb, "#e2533b", at=(0.0, -0.32, 0.0))
ic.target("book", "Book (an open blue book with a ribbon): replaces the 📖 emoji on the Book button")

ic = Icon("wish-star", 23, tilt=-34, yaw=-6, scale=1.0)
for i, (c, dz, w) in enumerate((("#ff8ad8", 0.1, 0.06), ("#7fd4ff", 0.0, 0.07), ("#8af0c0", -0.1, 0.06))):
    p0x, p0z = 0.06, 0.06 + dz * 0.6
    p1x, p1z = -0.46, -0.3 + dz
    nx, nz = 0.6, -0.8
    ic.put(f"trail{i}", slab([(p0x + nz * w * 0 - 0.0, p0z + w), (p1x, p1z + w * 0.35), (p1x, p1z - w * 0.35), (p0x, p0z - w)], 0.04, bevel=0.012, y=0.08), c)
ic.put("star", star3d(0.34, 0.5, 0.14, cx=0.12, cz=0.12), GOLD, smooth=False)
ic.target("wish-star", "Wished star (a gold shooting star with a rainbow trail): replaces ★ My Wish in the Shop")

ic = Icon("wish-star-empty", 24, tilt=-34, yaw=-6, scale=1.0)
ic.put("ring", ring_slab(star_pts(0.46, 0.48, cz=-0.02), star_pts(0.3, 0.42, cz=-0.03), 0.1), GOLD_L, smooth=False)
ic.target("wish-star-empty", "Wish star, not wished yet (an empty pale-gold star outline): replaces ☆ Wish in the Shop")

ic = Icon("chapter-badge", 25, tilt=-32, yaw=0, scale=1.0)
bg = ic.group("badge")
ic.put("disc", disc(0.42, 0.12, segs=48), GOLD_D, parent=bg)
ic.put("face", disc(0.35, 0.13, segs=48), GOLD, outline=False, parent=bg)
ic.put("bar", slab([(-0.075, 0.27), (0.075, 0.27), (0.048, -0.07), (-0.048, -0.07)], 0.05, bevel=0.018, y=-0.08), "#2a1d10", outline=False, parent=bg)
ic.put("dot", disc(0.062, 0.05, y=-0.08, z=-0.2, segs=20), "#2a1d10", outline=False, parent=bg)
for f, a, s in ((1, 0, 1), (2, -16, 1.05), (3, 14, 1.08), (4, -9, 1.05), (5, 5, 1.02), (6, 0, 1), (7, 0, 1), (8, 0, 1), (9, 0, 1), (10, 0, 1), (11, 0, 1), (12, 0, 1)):
    kf(bg, f, rot=(0, a, 0), sc=s)
kf(bg, REST, rot=(0, 0, 0), sc=1)
ic.still_and_loop("chapter-badge", "Chapter card badge (a gold medal with a dark '!')", "Chapter badge giving a little wiggle, then resting")

ic = Icon("cross", 26, tilt=-32, yaw=-8, scale=1.0)
cw, ch_ = 0.085, 0.45
crs = [(-cw, ch_), (cw, ch_), (cw, 0.2), (0.27, 0.2), (0.27, 0.03), (cw, 0.03), (cw, -0.48), (-cw, -0.48), (-cw, 0.03), (-0.27, 0.03), (-0.27, 0.2), (-cw, 0.2)]
ic.put("cross", slab(crs, 0.1, bevel=0.03), GOLD)
ic.put("inlay", slab([(-0.025, 0.4), (0.025, 0.4), (0.025, 0.15), (0.22, 0.15), (0.22, 0.08), (0.025, 0.08), (0.025, -0.42), (-0.025, -0.42), (-0.025, 0.08), (-0.22, 0.08), (-0.22, 0.15), (-0.025, 0.15)], 0.01, y=-0.07), GOLD_L, outline=False, flat=True)
ic.target("cross", "Small gold cross ornament beside the prayer menu title")

scene.frame_set(REST)
scene["static_targets"] = json.dumps(TARGETS)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out))
print("saved", A.out, len(TARGETS), "targets")
