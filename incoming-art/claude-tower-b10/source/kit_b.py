"""
Dojo Ascent - small build kit for the Dec 12 art-audit batches (Claude Code). Same house look as every other
Blender sprite: toon_kit materials and outlines, the render_static camera (35 deg, orthographic), and the
B1 icon idea (a pivot turned to face the camera). A copy of this file lives in each batch's source/ folder so
every batch rebuilds on its own.

    from kit_b import *      (after sys.path has this folder and incoming-art/tools)
"""
import bpy, bmesh, math, json
from mathutils import Vector, Matrix
from toon_kit import srgb, toon_material, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W

K = 1 / math.sin(math.radians(35)); COS = math.cos(math.radians(35))
scene = None
_m = {}
OUTLINE = None
COLL = {}
TARGETS = []

def start(name, frame_end=12, fps=12):
    global scene, OUTLINE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene; scene.name = name
    scene.frame_start, scene.frame_end = 1, frame_end; scene.render.fps = fps
    OUTLINE = outline_material()
    return scene

def M(h, shadow=0.66, hi=1.10, flat=False):
    """Toon material for a hex colour. flat=True: no shading at all (glows, lights, painted marks)."""
    if flat: shadow, hi = 1.0, 1.0
    key = (h, shadow, hi)
    if key not in _m: _m[key] = toon_material(f"M{h}_{shadow}_{hi}", h, shadow, hi)
    return _m[key]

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

def linear(ob):
    """Constant-speed keys (spins that loop)."""
    ad = ob.animation_data
    if not ad or not ad.action: return
    def fcurves(act):
        if hasattr(act, "fcurves"):
            try: return list(act.fcurves)
            except Exception: pass
        out = []
        for l in getattr(act, "layers", []):
            for s in l.strips:
                for cb in s.channelbags: out += list(cb.fcurves)
        return out
    for fc in fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ------------------------------------------------------------------ meshes (local frame: x right, z up, -y toward viewer)
def slab(pts, depth, bevel=0.0, y=0.0):
    """Flat shape (points in the xz plane) pushed back into a slab facing -y."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y - depth / 2, z)) for x, z in pts]; f = bm.faces.new(vs)
    if f.normal.y > 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return bm

def flat_slab(pts, depth, bevel=0.0, z=0.0):
    """Flat shape (points in the xy plane, ground) pushed up into a slab."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in pts]; f = bm.faces.new(vs)
    if f.normal.z < 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return bm

def disc(r, depth, y=0.0, segs=40, x=0.0, z=0.0):
    return tube((x, y + depth / 2, z), (x, y - depth / 2, z), r, r, segs=segs)

def sweep(pts, r, segs=12, closed=False):
    """A round tube along a path (cords, rings, ribs)."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]; n = len(pts)
    a = None
    for i, p in enumerate(pts):
        if closed: t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        else: t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None: a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized()
        else: a = (a - t * a.dot(t)).normalized()          # carry the frame along the path (no twists)
        b = t.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / segs) + b * math.sin(k * 2 * math.pi / segs)) * r) for k in range(segs)])
    for i in range(n - 1 + (1 if closed else 0)):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(segs): bm.faces.new([A[k], A[(k + 1) % segs], B[(k + 1) % segs], B[k]])
    if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm

def ring_pts(r, n=40, z=0.0, axis="z", c=(0, 0, 0)):
    """Points of a circle (closed loop, no repeat) around an axis."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n; ca, sa = math.cos(a) * r, math.sin(a) * r
        p = (ca, sa, z) if axis == "z" else (ca, z, sa) if axis == "y" else (z, ca, sa)
        out.append((p[0] + c[0], p[1] + c[1], p[2] + c[2]))
    return out

def lathe(prof, segs=36):
    """Revolve a profile [(r, z), ...] around the z axis; ends with r = 0 close to a point."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r <= 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for k in range(segs): bm.faces.new([A[0], B[k], B[(k + 1) % segs]])
        elif len(B) == 1:
            for k in range(segs): bm.faces.new([A[k], A[(k + 1) % segs], B[0]])
        else:
            for k in range(segs): bm.faces.new([A[k], A[(k + 1) % segs], B[(k + 1) % segs], B[k]])
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm

def star_pts(r, inner=0.48, n=5, cx=0.0, cz=0.0, a0=90.0):
    return [(cx + math.cos(math.radians(a0) + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
             cz + math.sin(math.radians(a0) + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]

def circle_pts(r, n=32, cx=0.0, cz=0.0, a0=0.0, a1=360.0):
    full = a1 - a0 >= 360
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if full else 1))]

def xform(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts); return bm

def rotx(deg): return Matrix.Rotation(math.radians(deg), 4, "X")
def roty(deg): return Matrix.Rotation(math.radians(deg), 4, "Y")
def rotz(deg): return Matrix.Rotation(math.radians(deg), 4, "Z")
def T(*v): return Matrix.Translation(Vector(v))

# ------------------------------------------------------------------ a prop or icon: a pivot in the world
class Prop:
    """One sprite subject. world = its spot; tilt -35 turns a flat-front thing to face the camera (icons, UI art);
    tilt 0 leaves it standing on the ground for in-world props seen by the game camera."""
    def __init__(self, name, col, row, tilt=0.0, yaw=0.0, scale=1.0, outline=None, lay=None, ground=False):
        self.name, self.lay = name, lay or name
        self.col, self.row = col, row
        self.ow = OUTLINE_W if outline is None else outline
        self.c = Vector((col, -row * K, 0.0))
        self.piv = empty(name + "_pivot")
        # ground=True: a flat thing lying on the floor, stretched by 1/sin(35) in depth like the game's grid,
        # so a circle on the ground shows as a circle on screen (as the code draws it)
        st = Matrix.Diagonal((1, K, 1, 1)) if ground else Matrix.Identity(4)
        self.piv.matrix_world = Matrix.Translation(self.c) @ st @ rotx(tilt) @ rotz(yaw) @ Matrix.Scale(scale, 4)
        self.off = {self.piv.name: Vector((0, 0, 0))}
    def group(self, name, loc=(0, 0, 0), parent=None):
        p = parent or self.piv
        g = empty(f"{self.name}_{name}", p, loc)
        self.off[g.name] = self.off[p.name] + Vector(loc)
        return g
    def put(self, part, bm, color, outline=True, smooth=False, parent=None, lay=None, ow=None):
        me = bpy.data.meshes.new(f"{self.name}_{part}")
        for f in bm.faces: f.smooth = smooth
        bm.to_mesh(me); bm.free(); me.materials.append(color if not isinstance(color, str) else M(color))
        L = layer(lay or self.lay)
        ob = bpy.data.objects.new(me.name, me); L.objects.link(ob)
        obs = [ob] + ([add_hull(ob, L, OUTLINE, ow or self.ow)] if outline else [])
        p = parent or self.piv
        off = self.off[p.name]
        for o in obs:
            for v in o.data.vertices: v.co -= off
            o.parent = p; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0)
        return ob
    def target(self, name, note, rect, top=0.0, anchor=None, layers=None, frames=None, fps=12, loop=False, group=None, **extra):
        t = dict(name=name, layers=layers or [self.lay], rect=rect, top=top, anchor=anchor or [self.col, self.row], group=group or self.name, note=note)
        if frames: t.update(frames=frames, fps=fps, loop=loop)
        t.update(extra)
        TARGETS.append(t); return t
    def icon_target(self, name, note, half=0.8, frames=None, fps=12, loop=False, group="icons", layers=None):
        px = round(half * 2 * 80)
        return self.target(name, f"{note}. {px} x {px}, anchor = centre",
                           [self.col - half, self.row - half, self.col + half, self.row + half], 0, [self.col, self.row],
                           layers, frames, fps, loop, group)

def finish(path):
    scene.frame_set(1)
    scene["static_targets"] = json.dumps(TARGETS)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("saved", path, len(TARGETS), "targets")
