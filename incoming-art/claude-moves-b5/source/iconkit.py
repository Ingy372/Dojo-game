"""
Dojo Ascent - icon helpers for the art audit batches B5 / B8 / B13 (Claude Code, Dec 12, 2026).

Copied from incoming-art/claude-icons-b1/source/build_b1.py (same toon look, same icon pivot, same 128 x 128 targets)
so every new icon matches the B1 icons. Each batch folder keeps its own copy, so a folder rebuilds on its own.

Local icon frame: x right, z up, -y toward the viewer. 1 unit = 80 px; a 128 x 128 icon spans -0.8..0.8.
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, hull_material, add_hull, ellipsoid, tube, box, OUTLINE_W

K = 1 / math.sin(math.radians(35))
ICON_OUTLINE = 0.024
_m = {}
OUTLINE = None
COLL = {}
TARGETS = []


def start(name, frames=12, fps=12):
    global OUTLINE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.name = name
    sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = fps
    OUTLINE = outline_material()
    return sc


def M(h, flat=False):
    if (h, flat) not in _m: _m[(h, flat)] = toon_material(("F" if flat else "M") + h, h, *((1.0, 1.0) if flat else ()))
    return _m[(h, flat)]


def layer(n):
    if n not in COLL:
        c = bpy.data.collections.new("L_" + n); bpy.context.scene.collection.children.link(c); COLL[n] = c
    return COLL[n]


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    if parent is not None: e.parent = parent; e.matrix_parent_inverse = Matrix.Identity(4)
    e.location = loc; return e


def kf(ob, f, loc=None, rot=None, sc=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = [math.radians(a) for a in rot]; ob.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: ob.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc; ob.keyframe_insert("scale", frame=f)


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


def sweep(pts, r, segs=14, r1=None):
    """A round tube along a path (r -> r1 taper)."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
        rr = r if r1 is None else r + (r1 - r) * i / max(1, n - 1)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / segs) + b * math.sin(k * 2 * math.pi / segs)) * rr) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs): bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm


def capsule(p0, p1, r, segs=16):
    """Tube with round ends (finger, toe, limb)."""
    bm = tube(p0, p1, r, r, segs=segs)
    for p in (p0, p1):
        s = ellipsoid(p, (r, r, r), segs=segs, rings=10); me = bpy.data.meshes.new("_t"); s.to_mesh(me); s.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def merge(*bms):
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("_t"); b.to_mesh(me); b.free(); out.from_mesh(me); bpy.data.meshes.remove(me)
    return out


def star_pts(r, inner=0.48, n=5, cx=0.0, cz=0.0, rot=90.0):
    return [(cx + math.cos(math.radians(rot) + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
             cz + math.sin(math.radians(rot) + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]


def star3d(r, inner=0.48, depth=0.16, n=5):
    bm = bmesh.new(); ring = [bm.verts.new((x, 0, z)) for x, z in star_pts(r, inner, n)]
    fa, ba = bm.verts.new((0, -depth, 0)), bm.verts.new((0, depth, 0))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; bm.faces.new([a, b, fa]); bm.faces.new([b, a, ba])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm


def circle_pts(r, n=32, cx=0.0, cz=0.0, a0=0.0, a1=360.0, rz=None):
    rz = r if rz is None else rz
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def heart_pts(s=1.0, n=48, cx=0.0, cz=0.0):
    """Classic heart curve, about 2*s wide."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 16 * s, cz + (z + 2) / 16 * s))
    return pts


def puffy(pts, depth, bevel):
    """A slab with a big rounded bevel: a soft, pillowy flat shape (hearts, notes, bubbles)."""
    return slab(pts, depth, bevel=bevel)


def arc_arrow(r, a0, a1, w=0.07, head=0.16, depth=0.08, n=28, cx=0.0, cz=0.0):
    """A flat curved arrow from angle a0 to a1 (degrees, counter-clockwise if a1 > a0), head at a1."""
    sgn = 1 if a1 > a0 else -1
    a1b = a1 - sgn * math.degrees(head * 0.9 / r)
    outer = [(cx + (r + w / 2) * math.cos(math.radians(a0 + (a1b - a0) * i / n)), cz + (r + w / 2) * math.sin(math.radians(a0 + (a1b - a0) * i / n))) for i in range(n + 1)]
    inner = [(cx + (r - w / 2) * math.cos(math.radians(a0 + (a1b - a0) * i / n)), cz + (r - w / 2) * math.sin(math.radians(a0 + (a1b - a0) * i / n))) for i in range(n + 1)]
    ab = math.radians(a1b); at = math.radians(a1)
    tip = (cx + r * math.cos(at), cz + r * math.sin(at))
    ho = (cx + (r + head * 0.75) * math.cos(ab), cz + (r + head * 0.75) * math.sin(ab))
    hi = (cx + (r - head * 0.75) * math.cos(ab), cz + (r - head * 0.75) * math.sin(ab))
    pts = outer + [ho, tip, hi] + inner[::-1]
    if sgn < 0: pts = pts[::-1]
    return slab(pts, depth, bevel=0.012)


def straight_arrow(x0, z0, x1, z1, w=0.09, head=0.2, depth=0.08):
    d = Vector((x1 - x0, z1 - z0)); L = d.length; u = d / L; p = Vector((-u.y, u.x))
    b = Vector((x0, z0)); e = b + u * (L - head)
    pts = [b + p * w / 2, e + p * w / 2, e + p * head * 0.6, Vector((x1, z1)), e - p * head * 0.6, e - p * w / 2, b - p * w / 2]
    return slab([(q.x, q.y) for q in pts], depth, bevel=0.012)


class Icon:
    """One icon: a pivot at its own spot, turned to face the camera (tilt) and a little to the side (yaw)."""
    def __init__(self, name, idx, tilt=-35, yaw=0, outline=ICON_OUTLINE, scale=1.0, group="icons", lay=None):
        self.name, self.lay, self.ow, self.grp = name, lay or name, outline, group
        self.c = Vector((0.8 + (idx % 8) * 3.0, -0.8 * K - (idx // 8) * 3.0, 0.0))
        self.piv = empty(name + "_pivot")
        self.piv.matrix_world = Matrix.Translation(self.c) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(scale, 4)

    def group(self, name, loc=(0, 0, 0), parent=None):
        return empty(f"{self.name}_{name}", parent or self.piv, loc)

    def put(self, part, bm, color, outline=True, smooth=True, flat=False, parent=None, at=(0, 0, 0), lay=None, ow=None):
        if at != (0, 0, 0): bmesh.ops.translate(bm, vec=Vector(at), verts=bm.verts)
        me = bpy.data.meshes.new(f"{self.name}_{part}")
        for f in bm.faces: f.smooth = smooth
        bm.to_mesh(me); bm.free(); me.materials.append(color if not isinstance(color, str) else M(color, flat))
        ob = bpy.data.objects.new(me.name, me); L = layer(lay or self.lay); L.objects.link(ob)
        obs = [ob] + ([add_hull(ob, L, OUTLINE, ow or self.ow)] if outline else [])
        p = parent or self.piv
        if p.parent is not None or p is not self.piv:
            off = Vector(p.location)
            q = p.parent
            while q is not None and q is not self.piv:
                off += Vector(q.location); q = q.parent
            for o in obs:
                for v in o.data.vertices: v.co -= off
        for o in obs: o.parent = p; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0)
        return ob

    def target(self, name, note, frames=None, fps=12, loop=False, layers=None, group=None, extra=None):
        t = dict(name=name, layers=layers or [self.lay], rect=[self.c.x - 0.8, -self.c.y / K - 0.8, self.c.x + 0.8, -self.c.y / K + 0.8], top=0,
                 anchor=[self.c.x, -self.c.y / K], group=group or self.grp, note=note + ". 128 x 128, anchor = centre")
        if frames: t.update(frames=frames, fps=fps, loop=loop)
        if extra: t.update(extra)
        TARGETS.append(t)


def save(path, frame=1):
    bpy.context.scene.frame_set(frame)
    bpy.context.scene["static_targets"] = json.dumps(TARGETS)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
    print("saved", path, len(TARGETS), "targets")
