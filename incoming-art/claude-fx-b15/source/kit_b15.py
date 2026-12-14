"""
Dojo Ascent - art audit batch B15 helpers (Claude Code, Dec 12, 2026).
Mesh helpers copied from claude-icons-b1/source/build_b1.py, plus: see-through glow materials, a material "cut"
(keep only the part behind / in front of the hero's feet, for back and front aura layers), a shine sweep
material, and a Spot class (a pivot + render target, like build_b1's Icon but with its own size / spot).
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, hull_material, add_hull, ellipsoid, tube, box, strip, srgb, OUTLINE_W

K = 1 / math.sin(math.radians(35))
COS35 = math.cos(math.radians(35))
scene = bpy.context.scene
TARGETS = []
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

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def rgbhex(c): return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)
def lighten(h, k=.35): return rgbhex([v + (255 - v) * k for v in hexrgb(h)])
def darken(h, k=.25): return rgbhex([v * (1 - k) for v in hexrgb(h)])

# ------------------------------------------------------------------ materials
_m = {}
def M(h, flat=False, shadow=None):
    key = (h, flat, shadow)
    if key not in _m:
        if flat: _m[key] = toon_material("F" + h, h, 1.0, 1.0)
        elif shadow is not None: _m[key] = toon_material(f"S{shadow}" + h, h, shadow, 1.06)
        else: _m[key] = toon_material("M" + h, h)
    return _m[key]
OUTLINE = outline_material()
_h = {}
def RIM(h):
    if h not in _h: _h[h] = hull_material("RIM" + h, h)
    return _h[h]

def _out(mat):
    nt = mat.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    return nt, out, out.inputs["Surface"].links[0].from_socket

def fade(mat, fac_socket_fn, name):
    """Copy of mat that is see-through where fac_socket_fn(nt) is 0 (1 = the material as it was)."""
    m = mat.copy(); m.name = name
    nt, out, src = _out(m)
    clear = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac_socket_fn(nt), mix.inputs["Fac"]); nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(src, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m

_cut = {}
def cut(mat, cy, front):
    """Keep only the part of mat in front of (world y < cy) or behind (y >= cy) the hero's feet."""
    key = (mat.name, round(cy, 4), front)
    if key in _cut: return _cut[key]
    def fac(nt):
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        cmp = nt.nodes.new("ShaderNodeMath"); cmp.operation = "LESS_THAN" if front else "GREATER_THAN"
        cmp.inputs[1].default_value = cy
        nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], cmp.inputs[0])
        return cmp.outputs[0]
    _cut[key] = fade(mat, fac, f"{mat.name}_{'F' if front else 'B'}{cy:.2f}")
    return _cut[key]

def alpha_mat(mat, a, name=None):
    """Copy of mat at a fixed opacity a (0..1)."""
    def fac(nt):
        v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = a; return v.outputs[0]
    return fade(mat, fac, name or f"{mat.name}_a{a:.2f}")

def glow_mat(name, hexc, alpha, radial=None, power=1.6, keyed=True, plane="xy"):
    """Flat emission with opacity. radial=(rx, ry): opacity falls from the centre (object coords) to 0 at the edge.
    Returns (material, value_node): value_node.outputs[0] scales the opacity (keyframe it for pulses)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    emit = nt.nodes.new("ShaderNodeEmission"); emit.inputs["Color"].default_value = srgb(hexc)
    clear = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    val = nt.nodes.new("ShaderNodeValue"); val.outputs[0].default_value = 1.0
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = alpha
    nt.links.new(val.outputs[0], a.inputs[0])
    fac = a.outputs[0]
    if radial:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / radial[0], 1 / radial[1], 0.0) if plane == "xy" else (1 / radial[0], 0.0, 1 / radial[1])
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.use_clamp = True
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ln.inputs[0])
        nt.links.new(ln.outputs["Value"], inv.inputs[1]); nt.links.new(inv.outputs[0], pw.inputs[0])
        nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(a.outputs[0], mul.inputs[1]); fac = mul.outputs[0]
    nt.links.new(fac, mix.inputs["Fac"]); nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m, val

def key_value(val, f, v):
    val.outputs[0].default_value = v; val.outputs[0].keyframe_insert("default_value", frame=f)

def shine_add(mat, pivot, width=0.18, strength=0.55, direction=(0.7071, 0, 0.7071)):
    """Copy of a toon material with a bright diagonal band that sweeps across, measured in pivot's own coords.
    Returns (material, value_node): key value_node to the band's position along direction."""
    m = mat.copy(); m.name = mat.name + "_shine_" + pivot.name
    nt, out, src = _out(m)
    emit_old = src.node
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = pivot
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = direction
    pos = nt.nodes.new("ShaderNodeValue"); pos.outputs[0].default_value = -9.0
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    band = nt.nodes.new("ShaderNodeMath"); band.operation = "LESS_THAN"; band.inputs[1].default_value = width / 2
    soft = nt.nodes.new("ShaderNodeMath"); soft.operation = "MULTIPLY"; soft.inputs[1].default_value = strength
    nt.links.new(tc.outputs["Object"], dot.inputs[0]); nt.links.new(dot.outputs["Value"], sub.inputs[0]); nt.links.new(pos.outputs[0], sub.inputs[1])
    nt.links.new(sub.outputs[0], ab.inputs[0]); nt.links.new(ab.outputs[0], band.inputs[0]); nt.links.new(band.outputs[0], soft.inputs[0])
    # colour = old emission colour mixed toward warm white by the band
    col_src = emit_old.inputs["Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MIX"
    nt.links.new(soft.outputs[0], mix.inputs["Factor"]); nt.links.new(col_src, mix.inputs[6]); mix.inputs[7].default_value = (1.0, 0.97, 0.88, 1)
    nt.links.new(mix.outputs[2], emit_old.inputs["Color"])
    return m, pos

# ------------------------------------------------------------------ mesh helpers (local frame: x right, z up, -y toward viewer)
def slab(pts, depth, bevel=0.0, y=0.0, segs=2):
    bm = bmesh.new(); vs = [bm.verts.new((x, y - depth / 2, z)) for x, z in pts]; f = bm.faces.new(vs)
    if f.normal.y > 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, affect="EDGES", clamp_overlap=True)
    return bm
def disc(r, depth, y=0.0, segs=40, x=0.0, z=0.0):
    return tube((x, y + depth / 2, z), (x, y - depth / 2, z), r, r, segs=segs)
def annulus(r0, r1, depth, y=0.0, segs=64, bevel=0.0):
    """A flat ring (washer) facing -y."""
    bm = bmesh.new()
    outer = [bm.verts.new((r1 * math.cos(2 * math.pi * i / segs), y - depth / 2, r1 * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    inner = [bm.verts.new((r0 * math.cos(2 * math.pi * i / segs), y - depth / 2, r0 * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs; bm.faces.new([outer[i], outer[j], inner[j], inner[i]])
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return bm
def torus(R, r, segs=64, rsegs=12, axis="Y", sx=1.0, sy=1.0, arc=(0.0, 360.0), center=(0, 0, 0)):
    """Torus around axis (Y = facing the viewer for icons, Z = lying on the ground). arc in degrees for a part ring."""
    bm = bmesh.new(); rings = []
    full = arc[1] - arc[0] >= 360
    n = segs if full else segs + 1
    for i in range(n):
        a = math.radians(arc[0] + (arc[1] - arc[0]) * i / segs)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for k in range(rsegs):
            b = 2 * math.pi * k / rsegs
            rad = R + r * math.cos(b); h = r * math.sin(b)
            if axis == "Y": p = (rad * ca * sx, h, rad * sa * sy)
            else: p = (rad * ca * sx, rad * sa * sy, h)
            ring.append(bm.verts.new(Vector(p) + Vector(center)))
        rings.append(ring)
    for i in range(n if full else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(rsegs): bm.faces.new([a[k], a[(k + 1) % rsegs], b[(k + 1) % rsegs], b[k]])
    if not full: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def sweep(pts, r, segs=14, r1=None):
    """A round tube along a path; r1 = end radius (tapers)."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
        rr = r if r1 is None else r + (r1 - r) * i / (n - 1)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / segs) + b * math.sin(k * 2 * math.pi / segs)) * rr) for k in range(segs)])
    for i in range(n - 1):
        for k in range(segs): bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def star_pts(r, inner=0.48, n=5, cx=0.0, cz=0.0, rot=0.0):
    return [(cx + math.cos(math.pi / 2 + rot + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
             cz + math.sin(math.pi / 2 + rot + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]
def star3d(r, inner=0.48, depth=0.16, n=5):
    bm = bmesh.new(); ring = [bm.verts.new((x, 0, z)) for x, z in star_pts(r, inner, n)]
    fa, ba = bm.verts.new((0, -depth, 0)), bm.verts.new((0, depth, 0))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; bm.faces.new([a, b, fa]); bm.faces.new([b, a, ba])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def circle_pts(r, n=32, cx=0.0, cz=0.0, a0=0.0, a1=360.0, sz=1.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + sz * r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]
def arrow_pts(path, w, head_w, head_l):
    """Flat arrow outline along a 2D path (x, z): shaft of width w, head at the end."""
    P = [Vector((x, z)) for x, z in path]
    # cut the shaft where the head starts
    total = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)); acc = 0; shaft = [P[0]]
    for i in range(len(P) - 1):
        seg = (P[i + 1] - P[i]).length
        if acc + seg >= total - head_l:
            shaft.append(P[i] + (P[i + 1] - P[i]) * ((total - head_l - acc) / seg)); break
        acc += seg; shaft.append(P[i + 1])
    L, R = [], []
    for i, p in enumerate(shaft):
        t = (shaft[min(i + 1, len(shaft) - 1)] - shaft[max(i - 1, 0)]).normalized(); nrm = Vector((-t.y, t.x))
        ww = w * (0.55 + 0.45 * i / max(1, len(shaft) - 1))
        L.append(p + nrm * ww / 2); R.append(p - nrm * ww / 2)
    base = shaft[-1]; tip = P[-1]; t = (tip - base).normalized(); nrm = Vector((-t.y, t.x))
    pts = L + [base + nrm * head_w / 2, tip, base - nrm * head_w / 2] + R[::-1]
    return [(p.x, p.y) for p in pts]

def rnd(i, k):
    """Same little hash as fx/aura.ts, so motes keep the code's spread."""
    x = math.sin(i * 127.1 + k * 311.7) * 43758.5453
    return x - math.floor(x)

# ------------------------------------------------------------------ spots (a pivot + a render target)
class Spot:
    """One picture: a pivot at world spot (col, row) on the ground grid; tilt -35 faces the camera (icons),
    tilt 0 lies on the ground (auras). unit = world units per drawing unit (e.g. 1/160 to draw in px at 160 ppt)."""
    def __init__(self, name, col, row, tilt=-35.0, yaw=0.0, unit=1.0, outline=0.024, lay=None, ink=None):
        self.name, self.lay, self.unit = name, lay or name, unit
        self.ow = outline; self.ink = ink
        self.col, self.row = col, row
        self.c = Vector((col, -row * K, 0.0))
        self.piv = empty(name + "_pivot")
        self.piv.matrix_world = Matrix.Translation(self.c) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(unit, 4)
    def group(self, name, loc=(0, 0, 0), parent=None):
        return empty(f"{self.name}_{name}", parent or self.piv, loc)
    def put(self, part, bm, color, outline=True, smooth=True, flat=False, parent=None, at=None, lay=None, ow=None, ink=None, mat_fn=None):
        """bm is in the parent's own coords (drawing units). color: hex or a material. mat_fn(mat) -> material (cuts)."""
        if at: bmesh.ops.translate(bm, vec=Vector(at), verts=bm.verts)
        me = bpy.data.meshes.new(f"{self.name}_{part}")
        for f in bm.faces: f.smooth = smooth
        bm.to_mesh(me); bm.free()
        mat = color if not isinstance(color, str) else M(color, flat)
        if mat_fn: mat = mat_fn(mat)
        me.materials.append(mat)
        coll = layer(lay or self.lay)
        ob = bpy.data.objects.new(me.name, me); coll.objects.link(ob)
        obs = [ob]
        if outline:
            ow = (ow if ow is not None else self.ow) / self.unit
            ink = ink or self.ink
            om = RIM(ink) if ink else OUTLINE
            if mat_fn: om = mat_fn(om)
            obs.append(add_hull(ob, coll, om, ow))
        for o in obs: o.parent = parent or self.piv; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        return ob
    def icon_target(self, name, half, note, frames=None, fps=12, loop=False, group="icons", lay=None):
        t = dict(name=name, layers=[lay or self.lay], rect=[self.col - half, self.row - half, self.col + half, self.row + half], top=0,
                 anchor=[self.col, self.row], group=group, note=note)
        if frames: t.update(frames=frames, fps=fps, loop=loop)
        TARGETS.append(t); return t

def save(path, frame_end):
    scene.frame_start, scene.frame_end = 1, frame_end
    scene.frame_set(1)
    scene.cycles.transparent_max_bounces = 64      # see-through cut copies stack up; too few bounces renders black
    scene.cycles.max_bounces = 64
    scene["static_targets"] = json.dumps(TARGETS)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
    print("saved", path, len(TARGETS), "targets")
