"""Dojo Ascent - the town, v2: modelled and lit (Claude Code, Dec 12 2026; Jay: "it should feel beautiful", anything
that looks drawn must be modelled).

Same town as incoming-art/claude-town/source/build_town.py (Nov 18-19): the SAME layout, tile anchors, sort rows,
blocked cells, piece ids, belt stages and night layers, so the game can switch packs with no code change. What is new:

- "toon + sun" materials (as the Action Zone entrance, incoming-art/claude-az-outside): every toon colour is its
  shadow step (66 %) as emission plus a flat diffuse part lit by a sun from exactly the toon light direction, so
  unshadowed colours are the house toon colours and cast shadows drop to the toon shadow step.
- Cast shadows: the ground carries the shadows of the ground's own walls, gate, trees and Tower and of every piece
  that is there from belt 1 to the end (stage 1, no `until`). A piece that comes or goes with the belt stages throws
  its shadow through its own extra flat sprite `<id>-shadow` (same stage/until), so no shadow is ever baked into a
  stage where its piece is missing. Inside each piece sprite: its own shadows (roof overhang on walls, posts on
  plaster) and those of the always-there pieces.
- Ground: paving of varied stone sizes and tones with worn edges, moss in the joints and a few cracks; lawn with
  colour patches, grass tufts and tiny flowers; raked sand with real ridges; a pond with a stone rim, depth and
  lily pads; gravel with pebbles.
- Roofs with rows of round tiles, hip ridges, a ridge with thickness, fascia boards and rafter ends; walls with
  stone footings, posts, rails, plaster panels and board wainscots.
- The shared Tower model (incoming-art/tools/tower_model.py) at the old Tower's place and size.
- The Action Zone building is the entrance's approved Blender rebuild (claude-az-outside), moved to its town spot.

    blender -b -P build_town.py -- --mode meta    --out <dir>     just town_meta.json
    blender -b -P build_town.py -- --mode ground,props,lights,shadows --out <dir> [--ppt 80|160] [--gpu]
    blender -b -P build_town.py -- --mode blend   --out <dir>     saves town_v2.blend next to this script
Then pack_town.py crops, writes the sprites and the stage previews."""
import bpy, bmesh, sys, os, math, json, argparse, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from toon_kit import srgb, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W, LIGHT_DIR
from tower_model import build_tower
from mathutils import Vector, Euler, Matrix

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--mode", default="meta")
ap.add_argument("--samples", type=int, default=24); ap.add_argument("--ppt", type=int, default=80)
ap.add_argument("--only", default="", help="comma list of piece ids to render (props / lights / shadows)")
ap.add_argument("--gpu", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
os.makedirs(A.out, exist_ok=True)
MODES = [m for m in A.mode.split(",") if m]

EL = 35.0; K = 1 / math.sin(math.radians(EL))
COLS, ROWS = 46, 30
TOP = 9
random.seed(11)
LD = LIGHT_DIR
SUN = 3.284          # a white diffuse face pointed at a sun of this strength renders 1.0 (measured for the entrance)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; coll = sc.collection
cy_ = sc.cycles
for k_, v_ in (("max_bounces", 0), ("diffuse_bounces", 0), ("glossy_bounces", 0), ("transmission_bounces", 0),
               ("volume_bounces", 0), ("transparent_max_bounces", 24)):
    try: setattr(cy_, k_, v_)
    except Exception: pass
OUT_M = outline_material()

def shade(h, f):
    h = h.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(h[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4))

# ===================================================================================== materials (toon + sun)
MATS = {}
def _rgb(nt, h):
    n = nt.nodes.new("ShaderNodeRGB"); n.outputs[0].default_value = srgb(h); return n.outputs[0]
def _ramp(nt, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; els = r.color_ramp.elements
    def cv(c): return (*([c] * 3 if not isinstance(c, tuple) else c[:3]), 1)
    els[0].position, els[0].color = stops[0][0], cv(stops[0][1])
    els[1].position, els[1].color = stops[1][0], cv(stops[1][1])
    for p, c in stops[2:]:
        e = els.new(p); e.color = cv(c)
    return r
def _mult(nt, a, b):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs["Factor"].default_value = 1.0
    nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7]); return m.outputs[2]
def _material(key, color_fn, flat=False):
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    out = nt.nodes.new("ShaderNodeOutputMaterial"); col = color_fn(nt)
    em = nt.nodes.new("ShaderNodeEmission")
    if flat:
        nt.links.new(col, em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
    else:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        lv = nt.nodes.new("ShaderNodeCombineXYZ")
        lv.inputs[0].default_value, lv.inputs[1].default_value, lv.inputs[2].default_value = LD
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(lv.outputs[0], dot.inputs[1])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["From Min"].default_value = -1.0; rm.inputs["From Max"].default_value = 1.0
        nt.links.new(dot.outputs["Value"], rm.inputs["Value"])
        rE = _ramp(nt, [(0.0, 0.66), (0.47, 0.5), (0.93, 0.55)]); rD = _ramp(nt, [(0.0, 0.0), (0.47, 0.5), (0.93, 0.55)])
        nt.links.new(rm.outputs["Result"], rE.inputs["Fac"]); nt.links.new(rm.outputs["Result"], rD.inputs["Fac"])
        nt.links.new(_mult(nt, col, rE.outputs["Color"]), em.inputs["Color"])
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(_mult(nt, col, rD.outputs["Color"]), df.inputs["Color"]); nt.links.new(lv.outputs[0], df.inputs["Normal"])
        ad = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(df.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Surface"])
    MATS[key] = m
    return key
def C(h):
    """toon + sun (receives and casts shadows)"""
    k = "T" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h))
def T0(h):
    """the classic toon (no sun, receives no shadows): the far hills, so nothing near throws a shadow on the horizon"""
    k = "C" + h
    if k not in MATS:
        from toon_kit import toon_material
        MATS[k] = toon_material(k, h)
    return k
def F(h):
    """flat glowing colour (lenses, warm interior light, glints)"""
    k = "F" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h), flat=True)
def Aph(h, a):
    """flat colour at an opacity (soft contact shadows, glass, water, glows)"""
    k = f"A{h}{a:.3f}"
    if k in MATS: return k
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(h)
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = a
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    MATS[k] = m; return k
def NOISE(key, hexes, scale, fine_hex=None, fine_scale=9.0, fine_t=0.66):
    """toon + sun with a colour that changes in soft patches (lawn, gravel, joints): world-space noise, flat colour steps"""
    if key in MATS: return key
    def fn(nt):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        n = len(hexes)
        stops = [(0.0 if i == 0 else 0.5 + (i - n / 2) * 0.06, tuple(srgb(h))) for i, h in enumerate(hexes)]
        r = _ramp(nt, stops); nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); col = r.outputs["Color"]
        if fine_hex:
            nf = nt.nodes.new("ShaderNodeTexNoise"); nf.inputs["Scale"].default_value = fine_scale; nf.inputs["Detail"].default_value = 1.0
            nt.links.new(tc.outputs["Object"], nf.inputs["Vector"])
            th = nt.nodes.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = fine_t
            nt.links.new(nf.outputs["Fac"], th.inputs[0])
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
            nt.links.new(th.outputs[0], mx.inputs["Factor"]); nt.links.new(col, mx.inputs[6]); nt.links.new(_rgb(nt, fine_hex), mx.inputs[7])
            col = mx.outputs[2]
        return col
    return _material(key, fn)

# ===================================================================================== geometry accumulator
# Everything is merged per (piece, lit, material, outline) into one object, so the 40 000 stones, tufts and tiles
# stay fast. ob["grp"] = the piece id ("ground" for the ground), ob["lit"] = a night light, ob["kind"] = main /
# alpha / hull / catcher.
GRP = ["ground"]
META = {}
GROUND_BLOCK = set()
ACC = {}
OBJS = []

def piece(pid, anchor, stage=1, until=None, sort=None, flat=False, block=()):
    """Starts a standing piece. anchor = the tile point on the ground the picture is pinned to; sort = the row it sorts
    by against the hero (default the anchor row); block = the walk cells (col, row) it fills while shown."""
    GRP[0] = pid
    META[pid] = dict(id=pid, anchorTile=[round(anchor[0], 3), round(anchor[1], 3)],
                     sortRow=round(anchor[1] if sort is None else sort, 3), stage=stage, until=until, flat=flat,
                     block=sorted({(int(c), int(r)) for c, r in block}))

def ground():
    GRP[0] = "ground"

LIT_TOKENS = ("glow", "pap", "mdln", "mkinside", "wglass", "wlow", "blind", "lens", "hwin", "twin", "twlight", "twhalo", "halo", "glint", "mdshoji", "glanb")
LIT_EXACT = {"lan", "win", "glass1", "glass-1", "lanb"}
def is_lit(n):
    return n in LIT_EXACT or any(t in n for t in LIT_TOKENS)

def merge(dst, src):
    vm = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass
    src.free()

def _acc(bm, mk, ol, lit, shadow=True):
    key = (GRP[0], bool(lit), mk, round(ol, 3), shadow)
    if key not in ACC: ACC[key] = bmesh.new()
    merge(ACC[key], bm)

def add(name, bm, hexc, outline=True, w=1.6, mk=None):
    _acc(bm, mk or C(hexc), w if outline else 0, is_lit(name))

def add_a(name, bm, hexc, a):
    _acc(bm, Aph(hexc, a), 0, is_lit(name), False)

def put(_layer, bm, mk, ol=1.3, frame=None, shadow=True, lit=False):
    """the entrance script's helper (claude-az-outside), into the current piece"""
    _acc(bm, mk, ol, lit, shadow and not mk.startswith(("A", "F")))

def vis(ob, shadow=True, camera=True):
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        try: setattr(ob, a, False)
        except Exception: pass
    ob.visible_shadow = shadow; ob.visible_camera = camera

def flush():
    for (grp, lit, mk, ol, shadow), bm in ACC.items():
        nm = f"{grp}:{mk}:{ol}:{int(lit)}:{int(shadow)}"
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(MATS[mk])
        for p in me.polygons: p.use_smooth = False
        ob = bpy.data.objects.new(nm, me); coll.objects.link(ob)
        ob["grp"] = grp; ob["lit"] = 1 if lit else 0
        ob["kind"] = "main" if (shadow and not mk.startswith(("A", "F"))) else "alpha"
        vis(ob, ob["kind"] == "main"); OBJS.append(ob)
        if ol:
            h = add_hull(ob, coll, OUT_M, OUTLINE_W * ol); vis(h, False)
            h["grp"] = grp; h["lit"] = 0; h["kind"] = "hull"; OBJS.append(h)
    ACC.clear()

def G(c, r, z=0.0): return Vector((c, -r * K, z))
def D(rows): return rows * K

# small mesh helpers (as the entrance)
def prism_z(pts, z0, z1):
    bm = bmesh.new(); b = [bm.verts.new((x, y, z0)) for x, y in pts]; t = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(b); bm.faces.new(t[::-1]); n = len(pts)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def prism_y(pts, y0, y1):
    bm = bmesh.new(); a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a); bm.faces.new(b[::-1]); n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def prism_x(pts, x0, x1):
    """a prism along x whose profile is pts = [(y, z), ...]"""
    bm = bmesh.new(); a = [bm.verts.new((x0, y, z)) for y, z in pts]; b = [bm.verts.new((x1, y, z)) for y, z in pts]
    bm.faces.new(a); bm.faces.new(b[::-1]); n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def bx(x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), bevel=bevel)
def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return bm
def slab_rot(center, size, ry):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    return xform(bm, Matrix.Translation(center) @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Diagonal((*size, 1)))
def seg_box(p0, p1, wd, ht, up=Vector((0, 0, 1))):
    """a thin bar from p0 to p1 (width wd sideways, height ht along `up`)"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L_ = d.length
    if L_ < 1e-6: return bmesh.new()
    xa = d / L_; za = Vector(up).normalized(); ya = za.cross(xa).normalized(); za = xa.cross(ya).normalized()
    M = Matrix((xa, ya, za)).transposed().to_4x4()
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    return xform(bm, Matrix.Translation((p0 + p1) / 2) @ M @ Matrix.Diagonal((L_, wd, ht, 1)))
def ring(cx, cy, rx, ry, z, r, n=28, segs=6):
    bm = bmesh.new()
    pts = [Vector((cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n), z)) for i in range(n + 1)]
    for i in range(n): merge(bm, tube(pts[i] - (pts[i + 1] - pts[i]) * 0.08, pts[i + 1] + (pts[i + 1] - pts[i]) * 0.08, r, r, segs=segs))
    return bm

def shadow(c, r, rx, ry, a=0.1):
    """soft contact shadow on the ground under a standing thing (three rings, darker toward the middle)"""
    blob(c, r, rx, ry, a * 1.6)
def blob(c, r, rx, ry, a=0.16, z=0.004):
    M_ = Matrix.Translation(G(c, r, z)) @ Matrix.Diagonal((rx, D(ry), 1, 1))
    for r0, r1, aa in ((0.0, 0.5, a), (0.5, 0.78, a * 0.7), (0.78, 1.0, a * 0.4)):
        bm = bmesh.new(); n = 32
        inner = [bm.verts.new((r0 * math.cos(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)] if r0 else None
        outer = [bm.verts.new((r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        if inner: [bm.faces.new((inner[i], outer[i], outer[(i + 1) % n], inner[(i + 1) % n])) for i in range(n)]
        else: bm.faces.new(outer)
        _acc(xform(bm, M_), Aph("#1e2a1c", aa), 0, False, False)
def contact_line(x0, x1, row, a=0.22, depth=0.12):
    """a soft dark line where a wall meets the ground, in front of it"""
    _acc(bx(x0, x1, G(0, row).y - depth, G(0, row).y + 0.02, 0.012, 0.013), Aph("#1e1a16", a), 0, False, False)
    _acc(bx(x0, x1, G(0, row).y - depth * 2.2, G(0, row).y - depth, 0.011, 0.012), Aph("#1e1a16", a * 0.45), 0, False, False)

def cells(c0, c1, r0, r1):
    return [(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)]

FONT = None
for fp in ("C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(fp): FONT = bpy.data.fonts.load(fp); break
def text_bm(s, height, width, extr, bevel=0.01):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = 1.0; cu.extrude = extr; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.bevel_depth = bevel; cu.bevel_resolution = 1
    if FONT: cu.font = FONT
    ob = bpy.data.objects.new("txt", cu); sc.collection.objects.link(ob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
    sx = width / (max(xs) - min(xs)); sy = height / (max(ys) - min(ys)); mx_, my_ = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in bm.verts: v.co = Vector(((v.co.x - mx_) * sx, -v.co.z, (v.co.y - my_) * sy))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return bm

# ===================================================================================== modelled roofs and walls
def _face_tiles(A_, B_, D_, C_, col, sp=0.2, rr=0.045, course=0.26, caps=True):
    """Round tiles on one roof face. A_->B_ = the eave (left to right seen from outside), D_ above A_, C_ above B_
    (the top edge; D_ == C_ for a hip triangle). Tile rows run up the slope, course steps run along it."""
    A_, B_, C_, D_ = Vector(A_), Vector(B_), Vector(C_), Vector(D_)
    s = (B_ - A_); Le = s.length; s /= Le
    hv = (D_ - A_) - s * (D_ - A_).dot(s); H = hv.length; u = hv / H
    a_ = (D_ - A_).dot(s); b_ = (C_ - A_).dot(s)
    n = s.cross(u)
    if n.z < 0: n = -n
    def span(h):   # the face's extent along s at height h
        return a_ * h / H, Le - (Le - b_) * h / H
    # course steps: thin darker bands along the face
    hh = course
    while hh < H - 0.05:
        s0, s1 = span(hh)
        if s1 - s0 > 0.1:
            _acc(seg_box(A_ + s * s0 + u * hh + n * 0.012, A_ + s * s1 + u * hh + n * 0.012, 0.035, 0.03, n), C(shade(col, 0.8)), 0, False)
        hh += course
    # tile rows
    k = 0
    while True:
        x = sp * (k + 0.5); k += 1
        if x > Le - sp * 0.3: break
        frac = 1.0
        if x < a_: frac = x / a_
        elif x > b_: frac = (Le - x) / max(1e-6, Le - b_)
        if frac * H < 0.06: continue
        p0 = A_ + s * x + n * rr * 0.7 - u * 0.04; p1 = A_ + s * x + u * (frac * H) + n * rr * 0.7
        _acc(tube(p0, p1, rr, rr, segs=6), C(col), 0, False)
        if caps and frac > 0.25:   # the round end tile at the eave
            _acc(tube(p0 - u * 0.01, p0 + u * 0.035, rr * 1.35, rr * 1.35, segs=10), C(shade(col, 1.12)), 0.8, False)

def hip_roof(name, cx, rf, rb, zb, w, h, col, ox=0.35, oy=0.3, inset=0.6, flick=True, ridge="#d9a441", fascia="#5a3a26"):
    """A hip roof of round tiles over a building whose front wall is at row rf and back wall at row rb (rf > rb):
    a solid body, tile rows on all four faces, hip ridges, a thick ridge with end ornaments, fascia boards, rafter
    ends under the front eave and upturned corners."""
    y0, y1 = -(rf + oy) * K, -(rb - oy) * K; ym = (y0 + y1) / 2; zt = zb + h
    xa, xb = cx - w / 2 - ox, cx + w / 2 + ox; xr0, xr1 = cx - w / 2 + inset, cx + w / 2 - inset
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((xa, y0, zb), (xb, y0, zb), (xb, y1, zb), (xa, y1, zb), (xr0, ym, zt), (xr1, ym, zt))]
    for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (0, 3, 2, 1)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    add(name, bm, shade(col, 0.86))
    E = [Vector(p) for p in ((xa, y0, zb), (xb, y0, zb), (xb, y1, zb), (xa, y1, zb))]; R0, R1 = Vector((xr0, ym, zt)), Vector((xr1, ym, zt))
    _face_tiles(E[0], E[1], R0, R1, col)                    # front
    _face_tiles(E[2], E[3], R1, R0, col)                    # back
    _face_tiles(E[1], E[2], R1, R1, col)                    # right hip end
    _face_tiles(E[3], E[0], R0, R0, col)                    # left hip end
    hc = shade(col, 0.72)
    for e, r_ in ((E[0], R0), (E[1], R1), (E[2], R1), (E[3], R0)):   # hip ridges
        add(name + "hip", tube(e + Vector((0, 0, 0.06)), r_ + Vector((0, 0, 0.06)), 0.075, 0.075, segs=8), hc, True, 1.2)
    # the ridge: a block with a round cap and ornaments at both ends
    add(name + "rblock", bx(xr0 - 0.05, xr1 + 0.05, ym - 0.12, ym + 0.12, zt - 0.04, zt + 0.12), hc, True, 1.3)
    add(name + "ridge", tube((xr0 - 0.12, ym, zt + 0.15), (xr1 + 0.12, ym, zt + 0.15), 0.085, 0.085, segs=10), ridge or hc, True, 1.3)
    for sx, xx in ((-1, xr0 - 0.12), (1, xr1 + 0.12)):
        add(f"{name}orn{sx}", box((xx, ym, zt + 0.22), (0.2, 0.22, 0.3), bevel=0.04), ridge or hc, True, 1.2)
        add(f"{name}orn2{sx}", ellipsoid((xx + sx * 0.06, ym - 0.12, zt + 0.36), (0.09, 0.05, 0.09), segs=10, rings=6), shade(ridge or hc, 1.1), False)
    # fascia boards round the eave, rafter ends under the front eave
    add(name + "fasf", bx(xa - 0.03, xb + 0.03, y0 - 0.06, y0 + 0.02, zb - 0.14, zb + 0.01), fascia, True, 1.2)
    for xx in (xa, xb):
        add(name + "fass", bx(xx - 0.05, xx + 0.05, y0, y1, zb - 0.14, zb + 0.01), fascia, True, 1.0)
    add(name + "fasb", bx(xa, xb, y1 - 0.02, y1 + 0.06, zb - 0.14, zb + 0.01), fascia, False)
    n_r = max(3, int((xb - xa) / 0.34))
    for k in range(n_r + 1):
        xx = xa + 0.15 + k * (xb - xa - 0.3) / n_r
        add(name + "raft", bx(xx - 0.035, xx + 0.035, y0 + 0.02, y0 + 0.5, zb - 0.2, zb - 0.12), shade(fascia, 1.25), False)
    if flick:   # upturned eave corners
        for sx in (-1, 1):
            for yy in (y0, y1):
                add(f"{name}fl{sx}{yy:.1f}", box((cx + sx * (w / 2 + ox - 0.05), yy, zb + 0.1), (0.42, 0.18, 0.1), rot=(0, sx * -24, 0)), hc, True, 1.2)

def walls(name, cx, rf, depth, w, h, base=0.16, plaster="#efe3c6", wood="#7a5232", posts=None, wains=0.45, gaps=()):
    """Front wall of a timber building: stone footing blocks, a board wainscot (with gaps for doors), plaster panels,
    posts, a mid rail and a top beam (they stand out from the plaster and throw their shadows on it)."""
    yf = -rf * K
    add(name + "base", box(G(cx, rf - depth / 2 + 0.1, base / 2), (w + 0.3, D(depth + 0.25), base)), "#a9adc4")
    rnd = random.Random(sum(map(ord, name)))
    x = cx - w / 2 - 0.15
    while x < cx + w / 2 + 0.15 - 0.05:
        L_ = min(rnd.uniform(0.35, 0.6), cx + w / 2 + 0.15 - x)
        add(name + "fb", bx(x + 0.012, x + L_ - 0.012, yf - 0.15 - 0.0, yf - 0.05, 0.0, base + 0.01, bevel=0.01),
            rnd.choice(("#a9adc4", "#b4b7cc", "#9ea2b8", "#b0aec0")), True, 0.9)
        x += L_
    add(name + "wall", box(G(cx, rf - depth / 2, base + h / 2), (w, D(depth), h)), plaster)
    # wainscot boards
    if wains:
        zt = base + wains * h
        x = cx - w / 2 + 0.02; k = 0
        while x < cx + w / 2 - 0.05:
            x1 = min(x + 0.17, cx + w / 2 - 0.02)
            if not any(g0 < (x + x1) / 2 < g1 for g0, g1 in gaps):
                add(name + "wb", bx(x + 0.008, x1 - 0.008, yf - 0.035, yf + 0.01, base, zt), (shade(wood, 1.06), shade(wood, 0.96))[k % 2], False)
            x = x1; k += 1
        for g0, g1 in [(cx - w / 2, cx + w / 2)]:
            pass
        add(name + "wcap", bx(cx - w / 2, cx + w / 2, yf - 0.06, yf + 0.01, zt, zt + 0.05), shade(wood, 0.85), True, 0.8)
    for x in (posts if posts is not None else [-w / 2 + 0.08, w / 2 - 0.08]):
        add(name + "post", bx(cx + x - 0.08, cx + x + 0.08, yf - 0.09, yf + 0.04, base, base + h), wood, True, 1.2)
    add(name + "beam", bx(cx - w / 2 - 0.05, cx + w / 2 + 0.05, yf - 0.1, yf + 0.04, base + h - 0.16, base + h), shade(wood, 0.88), True, 1.2)
    add(name + "rail", bx(cx - w / 2, cx + w / 2, yf - 0.07, yf + 0.02, base + h * 0.62, base + h * 0.62 + 0.07), shade(wood, 0.92), True, 0.9)
    contact_line(cx - w / 2 - 0.2, cx + w / 2 + 0.2, rf + 0.08)

def shoji(name, cx, rf, z0, w, h, n=2):
    """Paper sliding panels with a wood lattice, set into the front wall."""
    add(name + "pap", box(G(cx, rf + 0.01, z0 + h / 2), (w, 0.04, h)), "#fbf3df", False)
    add(name + "frame", bx(cx - w / 2 - 0.05, cx + w / 2 + 0.05, -(rf + 0.012) * K, -(rf + 0.012) * K + 0.02, z0 - 0.05, z0 + h + 0.05), "#6b4428", True, 0.9)
    for k in range(n + 1):
        add(name + f"v{k}", box(G(cx - w / 2 + w * k / n, rf + 0.03, z0 + h / 2), (0.05, 0.03, h)), "#8a5e38", False)
    for k in range(1, n * 3):
        add(name + f"vv{k}", box(G(cx - w / 2 + w * k / (n * 3), rf + 0.025, z0 + h / 2), (0.018, 0.02, h)), "#a07850", False)
    for k in range(1, 4):
        add(name + f"h{k}", box(G(cx, rf + 0.03, z0 + h * k / 4), (w, 0.03, 0.035)), "#8a5e38", False)

def noren(name, cx, rf, z, w, col, n=3, emblem="#fbf3df"):
    add(name + "rod", tube(G(cx - w / 2 - 0.05, rf + 0.12, z + 0.02), G(cx + w / 2 + 0.05, rf + 0.12, z + 0.02), 0.03, 0.03), "#6b4428", False)
    for k in range(n):
        add(name + f"c{k}", box(G(cx - w / 2 + w * (k + 0.5) / n, rf + 0.12, z - 0.22), (w / n - 0.04, 0.04, 0.44)), col)
    add(name + "em", ellipsoid(G(cx, rf + 0.15, z - 0.2), (0.11, 0.02, 0.11), segs=12, rings=4), emblem, False)

def wall_cap(name, x0, x1, row, z, deep, col="#4a4f66", along="x"):
    """A low tiled cap on a garden wall: a dark block, round tiles across it and a ridge tile along the top."""
    if along == "x":
        yc = -row * K
        add(name + "cap", bx(x0 - 0.1, x1 + 0.1, yc - deep / 2, yc + deep / 2, z, z + 0.1), col, True, 1.2)
        x = x0
        while x < x1:
            add(name + "ct", tube((x, yc - deep / 2 - 0.02, z + 0.1), (x, yc + deep / 2 + 0.02, z + 0.1), 0.04, 0.04, segs=6), shade(col, 1.12), False)
            x += 0.2
        add(name + "cr", tube((x0 - 0.1, yc, z + 0.15), (x1 + 0.1, yc, z + 0.15), 0.055, 0.055, segs=8), shade(col, 0.85), True, 1.0)
    else:
        xc = x0; ya, yb = -x1 * K, -row * K     # (x0 = column, x1/row = the rows from/to)
        add(name + "cap", bx(xc - deep / 2, xc + deep / 2, min(ya, yb) - 0.1, max(ya, yb) + 0.1, z, z + 0.1), col, True, 1.2)
        y = min(ya, yb)
        while y < max(ya, yb):
            add(name + "ct", tube((xc - deep / 2 - 0.02, y, z + 0.1), (xc + deep / 2 + 0.02, y, z + 0.1), 0.04, 0.04, segs=6), shade(col, 1.12), False)
            y += 0.2
        add(name + "cr", tube((xc, min(ya, yb) - 0.1, z + 0.15), (xc, max(ya, yb) + 0.1, z + 0.15), 0.055, 0.055, segs=8), shade(col, 0.85), True, 1.0)

def plaster_wall(name, x0, x1, row, h, deep, post_every=3.2):
    """a garden wall: stone footing, plaster, wooden posts, tiled cap"""
    yc = -row * K
    add(name + "base", bx(x0, x1, yc - deep / 2 - 0.05, yc + deep / 2, 0.0, 0.16), "#a9adc4", True, 1.0)
    add(name + "wall", bx(x0, x1, yc - deep / 2, yc + deep / 2, 0.16, h), "#efe3c6", True, 1.2)
    n = max(1, round((x1 - x0) / post_every))
    for k in range(n + 1):
        xx = x0 + 0.1 + k * (x1 - x0 - 0.2) / n
        add(name + "post", bx(xx - 0.07, xx + 0.07, yc - deep / 2 - 0.05, yc + deep / 2, 0.16, h), "#7a5232", True, 1.0)
    wall_cap(name, x0, x1, row, h, deep + 0.25)
    contact_line(x0, x1, row + deep / 2 / K + 0.03, 0.2)

# ===================================================================================== GROUND (never stands up)
ground()
rnd = random.Random(5)
LAWN = NOISE("lawn", ["#78b95f", "#80c066", "#88c66c", "#7dbd63", "#90cb74"], 0.16, fine_hex="#97d27b", fine_scale=3.5, fine_t=0.7)
LAWN_FAR = NOISE("lawnfar", ["#7bba62", "#84c269", "#8cc770"], 0.12)
add("grass", box(G(COLS / 2, ROWS / 2, -0.06), (COLS + 2, D(ROWS + 2), 0.1)), "", False, mk=LAWN)

# --- the back of town: a long plaster wall with a tiled cap and a gate to the Tower (the tree line is added further down)
GATE_C = 30.3
for k, (w0, w1) in enumerate(((-0.5, GATE_C - 1.55), (GATE_C + 1.55, COLS + 0.5))):
    plaster_wall(f"nwall{k}", w0, w1, 4.35, 0.9, D(0.3), 3.4)
for x in (-1.5, 1.5):
    add(f"gpost{x}", box(G(GATE_C + x, 4.35, 0.85), (0.24, D(0.24), 1.7)), "#4a3020")
    add(f"gpostbase{x}", box(G(GATE_C + x, 4.35, 0.1), (0.36, D(0.34), 0.2), bevel=0.02), "#a9adc4")
    add(f"glp{x}", tube(G(GATE_C + x * 1.25, 4.7, 0), G(GATE_C + x * 1.25, 4.7, 0.95), 0.04, 0.04), "#5f3f26")
    add(f"glanb{x}", ellipsoid(G(GATE_C + x * 1.25, 4.72, 1.12), (0.17, 0.17, 0.22), segs=12, rings=8), "#fff6c8")
    for zz in (0.9, 1.34): add(f"glcap{x}{zz}", tube(G(GATE_C + x * 1.25, 4.72, zz - 0.02), G(GATE_C + x * 1.25, 4.72, zz + 0.03), 0.1, 0.1, segs=10), "#2c2a33", False)
add("gbeam", box(G(GATE_C, 4.35, 1.62), (3.4, D(0.3), 0.16)), "#4a3020")
hip_roof("groof", GATE_C, 4.55, 4.0, 1.72, 3.2, 0.42, "#3a4057", ox=0.3, oy=0.18, inset=0.3, ridge="#d9a441")
for x in (-0.68, 0.68):
    add(f"gdoor{x}", box(G(GATE_C + x, 4.4, 0.75), (1.3, 0.08, 1.45)), "#8a5e38")
    for j in range(6):
        add(f"gplank{x}{j}", box(G(GATE_C + x - 0.54 + j * 0.216, 4.42, 0.75), (0.02, 0.02, 1.4)), "#6b4428", False)
    for zz in (0.35, 0.75, 1.15): add(f"gstud{x}{zz}", box(G(GATE_C + x, 4.45, zz), (1.2, 0.04, 0.07)), "#6b4428", True, 0.8)
    for zz in (0.35, 0.75, 1.15):
        for j in range(4): add(f"gnail{x}{zz}{j}", ellipsoid(G(GATE_C + x - 0.45 + j * 0.3, 4.48, zz), (0.025, 0.015, 0.025), segs=6, rings=4), "#d9a441", False)
add("gcrest", ellipsoid(G(GATE_C, 4.47, 1.05), (0.2, 0.03, 0.2), segs=16, rings=6), "#ffd36b")
# beyond the gate: a stone path up to the Tower
for k in range(9):
    add(f"tstep{k}", box(G(GATE_C, 4.1 - k * 0.42, 0.015), (1.4 - k * 0.04, D(0.34), 0.05), bevel=0.012), ("#d6cfc1", "#cfc8ba", "#dad3c6")[k % 3], True, 0.7)
add("backgrass", box(G(COLS / 2, 6.8, -0.04), (COLS + 1, D(4.6), 0.05)), "", False, mk=LAWN)
add("farlawn", box(G(COLS / 2, -1.5, -0.08), (COLS + 4, D(11), 0.1)), "", False, mk=LAWN_FAR)

# --- side walls (low; the hero never stands behind them)
for c in (0.35, COLS - 0.35):
    add(f"swall{c}", box(G(c, (4.5 + ROWS) / 2, 0.35), (0.3, D(ROWS - 4.5), 0.7)), "#efe3c6")
    add(f"swallb{c}", box(G(c, (4.5 + ROWS) / 2, 0.08), (0.36, D(ROWS - 4.5), 0.16)), "#a9adc4")
    wall_cap(f"swallcap{c}", c, 4.45, ROWS, 0.7, 0.5, along="y")

# ---------------------------------------------------------------- paving: stones of varied sizes and tones
GROUT = NOISE("grout", ["#8a8274", "#7f8a68", "#948b7c", "#6f8f58", "#8d8576"], 0.9, fine_hex="#5f8e4c", fine_scale=7.0, fine_t=0.7)
STONES = ["#d6cfc1", "#cfc8ba", "#dad3c6", "#c9c1b2", "#d2cbbd", "#c4bcae", "#ddd6c9"]
PLAZA = ["#e6dfcf", "#e0d8c6", "#ebe4d5", "#ddd5c3", "#e3dccb", "#d8d0bf"]
HOLE = []          # circles (c, r, radius) no square stone may enter (the plaza's round centre)
RHOLES = [(19.18, 26.82, 8.9, 9.95), (15.0, 31.0, 13.86, 14.14)]   # the Action Zone's pad, the plaza kerb

def rect_sub(a, b, r0, r1):
    """the parts of the stone rectangle [a, b] x [r0, r1] outside every rectangle hole"""
    parts = [(a, b, r0, r1)]
    for hx0, hx1, hr0, hr1 in RHOLES:
        out = []
        for (x0, x1, y0, y1) in parts:
            if x1 <= hx0 or x0 >= hx1 or y1 <= hr0 or y0 >= hr1: out.append((x0, x1, y0, y1)); continue
            if x0 < hx0: out.append((x0, hx0, y0, y1))
            if x1 > hx1: out.append((hx1, x1, y0, y1))
            mx0, mx1 = max(x0, hx0), min(x1, hx1)
            if y0 < hr0: out.append((mx0, mx1, y0, hr0))
            if y1 > hr1: out.append((mx0, mx1, hr1, y1))
        parts = out
    return [p for p in parts if p[1] - p[0] > 0.16 and p[3] - p[2] > 0.14]

def stone(pts_tile, h, tone, crack=False, moss=False, out_scale=1.0):
    """one paving stone: a darker body and a lighter top inset from it (worn edge), in tile coordinates"""
    P = [G(c, r) for c, r in pts_tile]
    cx = sum(p.x for p in P) / len(P); cyv = sum(p.y for p in P) / len(P)
    inset = []
    for p in P:
        d = Vector((cx - p.x, cyv - p.y, 0)); L_ = d.length
        inset.append(p + d * min(0.4, 0.028 / max(L_, 1e-6)))
    _acc(prism_z([(p.x, p.y) for p in P], 0.0, h - 0.012), C(shade(tone, 0.84)), 0, False)
    _acc(prism_z([(p.x, p.y) for p in inset], h - 0.013, h), C(tone), 0, False)
    if crack:
        q = rnd.randrange(len(P)); p0 = (P[q] * 0.8 + Vector((cx, cyv, 0)) * 0.2)
        pts = [p0]
        for j in range(3):
            pts.append(pts[-1] + (Vector((cx, cyv, 0)) - p0) * rnd.uniform(0.35, 0.55) + Vector((rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), 0)))
        for a_, b_ in zip(pts, pts[1:]):
            _acc(seg_box(a_ + Vector((0, 0, h + 0.002)), b_ + Vector((0, 0, h + 0.002)), 0.014, 0.003), C(shade(tone, 0.6)), 0, False)
    if moss:
        p = P[rnd.randrange(len(P))]
        _acc(ellipsoid(p + Vector((0, 0, 0.02)), (0.07, 0.06, 0.025), segs=7, rings=4), C(rnd.choice(("#6f9a4e", "#7aa858", "#5f8e4c"))), 0, False)

def corner_cut(c0, c1, r0, r1):
    """a rectangle in tile coordinates with small random corner cuts (worn, not machine-cut)"""
    pts = []
    for (cc, rr, dc, dr) in ((c0, r0, 1, 1), (c1, r0, -1, 1), (c1, r1, -1, -1), (c0, r1, 1, -1)):
        k1, k2 = rnd.uniform(0.0, 0.07), rnd.uniform(0.0, 0.07)
        if k1 < 0.015: pts.append((cc, rr)); continue
        if (dc, dr) in ((1, 1), (-1, -1)): pts += [(cc, rr + dr * k1), (cc + dc * k2, rr)]
        else: pts += [(cc + dc * k2, rr), (cc, rr + dr * k1)]
    return pts

def clip_hole(pts):
    """push the points of a stone outline that fall inside a round hole out to its edge (sampled outline)"""
    if not HOLE: return pts
    mc, mr = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for hc, hr, rad in HOLE:
        if math.hypot(mc - hc, mr - hr) < rad + 0.05: return []     # a stone mostly inside the round centre: none
    dense = []
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(c - a, d - b) / 0.08))
        for j in range(n): dense.append((a + (c - a) * j / n, b + (d - b) * j / n))
    out = []; moved = False
    for c, r in dense:
        for hc, hr, rad in HOLE:
            d = math.hypot(c - hc, r - hr)
            if d < rad:
                c, r = hc + (c - hc) * rad / max(d, 1e-6), hr + (r - hr) * rad / max(d, 1e-6); moved = True
        out.append((c, r))
    if not moved: return pts
    # remove near duplicates
    res = []
    for p in out:
        if not res or math.hypot(p[0] - res[-1][0], p[1] - res[-1][1]) > 0.01: res.append(p)
    return res

def poly_area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2

def paving(nm, c0, c1, r0, r1, tones=STONES, rows=(0.38, 0.58), lens=(0.45, 1.0), gap=0.032):
    _acc(bx(c0, c1, G(0, r1).y, G(0, r0).y, -0.03, 0.02), GROUT, 0, False)
    r = r0
    while r < r1 - 0.02:
        rh = rnd.uniform(*rows); re = min(r1, r + rh)
        if r1 - re < rows[0] * 0.6: re = r1
        c = c0 - rnd.uniform(0, lens[0])
        while c < c1 - 0.02:
            L_ = rnd.uniform(*lens); a, b = max(c, c0), min(c + L_, c1)
            if c1 - b < lens[0] * 0.5: b = c1
            if b - a > 0.12:
                for (a2, b2, q0, q1) in rect_sub(a, b, r, re):
                    pts = corner_cut(a2 + gap, b2 - gap, q0 + gap, q1 - gap)
                    pts = clip_hole(pts)
                    if len(pts) >= 3 and poly_area(pts) > 0.04:
                        tone = shade(rnd.choice(tones), rnd.uniform(0.93, 1.06))
                        stone(pts, rnd.uniform(0.042, 0.058), tone, crack=rnd.random() < 0.05, moss=rnd.random() < 0.1)
            c = b
        r = re

# main street (rows 9-14) across the whole town
paving("street", 0.7, COLS - 0.7, 9.0, 14.0)
paving("tpath", 28.8, 31.8, 4.5, 9.0)   # the path north to the Tower gate
# the plaza (big, light stone) with its round centre: rings of curved stones round the statue
HOLE.append((23.0, 19.0, 3.72))
paving("plaza", 15.0, 31.0, 14.14, 25.0, tones=PLAZA, rows=(0.55, 0.85), lens=(0.7, 1.35))
HOLE.clear()
def arc_stone(rc, r0, r1, a0, a1, tone, h):
    pts = []
    n = max(2, int((a1 - a0) * r1 / 0.12))
    for j in range(n + 1): a = a0 + (a1 - a0) * j / n; pts.append((23 + r1 * math.cos(a), 19.0 + r1 * math.sin(a)))
    for j in range(n + 1): a = a1 - (a1 - a0) * j / n; pts.append((23 + r0 * math.cos(a), 19.0 + r0 * math.sin(a)))
    stone(pts, h, tone, crack=rnd.random() < 0.04)
for (r0, r1, tones, arc) in ((1.2, 1.75, PLAZA, 0.55), (1.79, 2.38, ["#cfc8ba", "#d6cfc1", "#c9c1b2"], 0.6), (2.42, 2.73, PLAZA, 0.45),
                             (2.77, 2.93, ["#a99f8a", "#b0a690"], 0.5), (2.97, 3.28, PLAZA, 0.45), (3.32, 3.7, ["#bfb59f", "#c6bca6", "#b8ae98"], 0.55)):
    n = max(6, int(2 * math.pi * (r0 + r1) / 2 / arc)); off = rnd.uniform(0, 1)
    for j in range(n):
        a0 = 2 * math.pi * (j + off) / n + 0.016 / ((r0 + r1) / 2); a1 = 2 * math.pi * (j + 1 + off) / n - 0.016 / ((r0 + r1) / 2)
        arc_stone(0, r0 + 0.02, r1 - 0.02, a0, a1, shade(rnd.choice(tones), rnd.uniform(0.97, 1.03)), 0.052)
# a kerb of long darker stones where the plaza meets the street
for k in range(16):
    stone(corner_cut(15.0 + k + 0.02, 16.0 + k - 0.02, 13.88, 14.12), 0.06, shade("#bdb4a2", rnd.uniform(0.96, 1.04)))
# the way to My Dojo (east) and the west lawn path
paving("east", 31.0, COLS - 0.7, 14.0, 24.0)
paving("west", 0.7, 15.0, 14.0, 15.0)
def flat_stone(c, r, rx, ry, tone, h=0.06, n=9):
    pts = []
    for j in range(n):
        a = 2 * math.pi * j / n + rnd.uniform(-0.15, 0.15); q = rnd.uniform(0.85, 1.08)
        pts.append((c + rx * q * math.cos(a), r + ry * q * math.sin(a)))
    stone(pts[::-1], h, tone)
for k, (c, r) in enumerate(((13.3, 16.2), (12.6, 17.4), (13.4, 24.3), (12.8, 25.6), (2.2, 24.6), (3.4, 25.4))):
    flat_stone(c, r, 0.42, 0.3, ("#d6cfc1", "#cfc8ba")[k % 2])
# the garden path south through the gate (gravel) and the garden lawn
GRAV = NOISE("gravel", ["#e2d8bd", "#e9e0c8", "#efe7d2", "#e5dbc3"], 1.4, fine_hex="#cfc3a5", fine_scale=12.0, fine_t=0.68)
add("gravel", box(G(23, 27.2, -0.02), (5.6, D(4.4), 0.04)), "", False, mk=GRAV)
PEB = ["#cfc3a5", "#d9cfb7", "#bfb397", "#e8e0cc", "#b3a88e", "#f2ecdc"]
for k in range(520):
    c, r = rnd.uniform(20.3, 25.7), rnd.uniform(25.1, 29.3); s = rnd.uniform(0.022, 0.055)
    add("grv", ellipsoid(G(c, r, s * 0.2), (s, s * rnd.uniform(0.7, 1.1) * K * 0.6, s * 0.5), rot=(0, 0, rnd.uniform(0, 180)), segs=7, rings=4), rnd.choice(PEB), False)

def sand_ridges(x0, x1, rows, sand, ridge_w=0.07, ridge_h=0.03, skip=None, z0=0.02):
    """raked sand: real ridges (a lit south slope and a shaded north slope) along x, one per row in `rows`"""
    for rr in rows:
        y = -rr * K
        segs_ = [(x0, x1)]
        if skip:
            segs_ = []
            xs_ = [x0 + (x1 - x0) * j / 200 for j in range(201)]
            cur = None
            for x in xs_:
                ok = not skip(x, rr)
                if ok and cur is None: cur = x
                if not ok and cur is not None:
                    if x - cur > 0.08: segs_.append((cur, x))
                    cur = None
            if cur is not None and x1 - cur > 0.08: segs_.append((cur, x1))
        for a, b in segs_:
            _acc(prism_x([(y - ridge_w, z0), (y, z0 + ridge_h), (y, z0)], a, b), C(shade(sand, 1.03)), 0, False)
            _acc(prism_x([(y, z0), (y, z0 + ridge_h), (y + ridge_w, z0)], a, b), C(shade(sand, 0.9)), 0, False)

def ripple_ridges(cx, cr, rx, ry, sand, ridge_w=0.06, ridge_h=0.028, n=None, z0=0.02):
    """a raked ring (an ellipse in tile coordinates) as a ridge"""
    n = n or max(24, int((rx + ry) * 18))
    for j in range(n):
        a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        p0, p1 = G(cx + rx * math.cos(a0), cr + ry * math.sin(a0), z0), G(cx + rx * math.cos(a1), cr + ry * math.sin(a1), z0)
        d = (p1 - p0); d.z = 0; nrm = Vector((d.y, -d.x, 0)).normalized() * ridge_w
        o = G(cx, cr); outw = nrm if (p0 - o).dot(nrm) > 0 else -nrm
        for side, col in ((outw, shade(sand, 1.03) if outw.y < 0 else shade(sand, 0.9)), (-outw, shade(sand, 1.03) if -outw.y < 0 else shade(sand, 0.9))):
            bm = bmesh.new(); top0, top1 = p0 + Vector((0, 0, ridge_h)), p1 + Vector((0, 0, ridge_h))
            vs = [bm.verts.new(q) for q in (p0, p1, top1, top0)]
            vs2 = [bm.verts.new(q) for q in (p0 + side, p1 + side)]
            bm.faces.new((vs[3], vs[2], vs2[1], vs2[0])); bm.faces.new((vs2[0], vs2[1], vs[1], vs[0]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            for f in bm.faces:
                if f.normal.z < 0: f.normal_flip()
            _acc(bm, C(col), 0, False)

def rock(c, r, z, sx, sy, sz, col, seed, moss=True):
    """a faceted garden rock with a lighter top and a cap of moss"""
    rr = random.Random(seed)
    bm = ellipsoid(G(c, r, z), (sx, D(sy), sz), segs=8, rings=6, rot=(rr.uniform(-8, 8), rr.uniform(-8, 8), rr.uniform(0, 360)))
    for v in bm.verts: v.co += Vector((rr.uniform(-0.04, 0.04), rr.uniform(-0.04, 0.04), rr.uniform(-0.03, 0.03))) * max(sx, sz) * 2
    add("rock", bm, col, True, 1.3)
    if moss: add("rockmoss", ellipsoid(G(c + 0.1 * sx, r - 0.1 * sy, z + sz * 0.78), (sx * 0.5, D(sy * 0.4), sz * 0.18), segs=8, rings=4), "#6fae5a", False)

# zen sand bed with raked ridges and three rocks (west of the garden path), blocked
SAND = "#efe6cf"
add("zenrim", box(G(17.5, 27.3, -0.01), (3.9, D(2.5), 0.05)), "#a9adc4", False)
for k in range(10):   # rim of long stone curbs
    for (r_, c0_, c1_) in ((26.05, 15.55, 19.45), (28.55, 15.55, 19.45)):
        x0 = c0_ + k * (c1_ - c0_) / 10; x1 = x0 + (c1_ - c0_) / 10
        stone(corner_cut(x0 + 0.015, x1 - 0.015, r_ - 0.12, r_ + 0.12), 0.09, shade("#b7bacd", rnd.uniform(0.95, 1.05)))
for k in range(5):
    for c_ in (15.55, 19.45):
        r0_ = 26.17 + k * 2.26 / 5
        stone(corner_cut(c_ - 0.12, c_ + 0.12, r0_ + 0.015, r0_ + 2.26 / 5 - 0.015), 0.09, shade("#b7bacd", rnd.uniform(0.95, 1.05)))
add("zen", box(G(17.5, 27.3, 0.0), (3.6, D(2.2), 0.04)), SAND, False)
ZROCKS = ((16.6, 27.0, 0.38), (18.4, 27.8, 0.3), (17.9, 26.7, 0.22))
def zen_skip(x, rr):
    for c, r, s in ZROCKS:
        if ((x - c) / (s + 0.42)) ** 2 + ((rr - r) / (s * 0.7 + 0.3)) ** 2 < 1: return True
    return False
sand_ridges(15.8, 19.2, [26.35 + k * 0.17 for k in range(12)], SAND, skip=zen_skip)
for c, r, s in ZROCKS:
    for q in range(2): ripple_ridges(c, r, s + 0.3 + q * 0.14, s * 0.7 + 0.2 + q * 0.11, SAND)
for k, (c, r, s) in enumerate(ZROCKS):
    rock(c, r, 0.1, s, s * 0.7, s * 0.7, "#8e92ab", 40 + k)
GROUND_BLOCK.update(cells(16, 18, 26, 28))
# a moss garden east of the path
MOSS = NOISE("moss", ["#5f9e50", "#6fae5a", "#78b860", "#66a656"], 0.9, fine_hex="#86c46c", fine_scale=8, fine_t=0.7)
add("moss", box(G(28.5, 27.3, 0.0), (3.6, D(2.2), 0.05)), "", False, mk=MOSS)
for k in range(9):
    add(f"mossb{k}", ellipsoid(G(rnd.uniform(27, 30), rnd.uniform(26.5, 28.2), 0.06), (0.35, D(0.25), 0.15), segs=12, rings=6), rnd.choice(("#5f9e55", "#78b860", "#6aa85a")), True, 0.8)
for k in range(5):
    flat_stone(rnd.uniform(27, 30), rnd.uniform(26.4, 28.2), 0.22, 0.15, "#b7bacd", 0.07)
GROUND_BLOCK.update(cells(27, 29, 26, 28))

# the rock garden (Jay, Nov 19): raked pale gravel inside a low stone curb, ripples raked round three rock groups on
# moss islands, and a path of stepping stones across it. The gravel is walkable (the rocks and moss are not).
YC, YR = 7.5, 20.0
GX0, GX1, GY0, GY1 = 2.4, 12.6, 16.0, 24.0
RG_SAND = "#ece3cb"
add("rg_base", box(G(YC, YR, 0.0), (GX1 - GX0, D(GY1 - GY0), 0.05)), RG_SAND, False)
ROCKS = [(5.0, 18.2, 1.25), (10.0, 19.6, 1.0), (6.4, 22.3, 0.9)]
RG_STEPS = ((11.8, 16.6), (11.2, 17.3), (10.3, 17.6), (9.3, 18.1), (8.4, 18.9), (8.2, 19.9), (8.7, 20.8), (9.3, 21.6), (9.0, 22.6), (8.2, 23.3), (7.3, 23.6))
def rg_skip(x, rr):
    for rx, ry, sz in ROCKS:
        if ((x - rx) / (1.45 * sz + 0.75)) ** 2 + ((rr - ry) / ((1.45 * sz + 0.75) * 0.55)) ** 2 < 1: return True
    for sx, sy in RG_STEPS:
        if ((x - sx) / 0.42) ** 2 + ((rr - sy) / 0.32) ** 2 < 1: return True
    return False
sand_ridges(GX0 + 0.2, GX1 - 0.2, [GY0 + 0.2 + k * 0.25 for k in range(int((GY1 - GY0 - 0.35) / 0.25))], RG_SAND, skip=rg_skip, z0=0.025)
# the curb: rounded grey stones all round, with an opening on the east side (from the plaza) and the north (the street)
for side, (x0, x1, y0, y1) in enumerate(((GX0, GX1, GY0, GY0), (GX0, GX1, GY1, GY1), (GX0, GX0, GY0, GY1), (GX1, GX1, GY0, GY1))):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / 0.42)
    for k in range(n + 1):
        t = k / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        if side == 3 and 18.6 < y < 21.4: continue
        if side == 0 and 11.0 < x < 12.6: continue
        rock(x, y, 0.05, 0.25, 0.17, 0.1, ("#a9adc4", "#b7bacd", "#9fa3b8")[k % 3], 100 + side * 100 + k, moss=(k % 5 == 0))
for g, (rx, ry, sz) in enumerate(ROCKS):
    add(f"rg_moss{g}", ellipsoid(G(rx, ry, 0.02), (1.15 * sz, D(0.62 * sz), 0.09), segs=28, rings=6), "", True, 0.8, mk=MOSS)
    for k in range(9):
        a = k * 0.7 + g
        add(f"rg_mossb{g}{k}", ellipsoid(G(rx + math.cos(a) * 0.85 * sz, ry + math.sin(a) * 0.42 * sz, 0.08), (0.2, D(0.14), 0.1), segs=10, rings=5), ("#5f9e55", "#78b860", "#6aa85a")[k % 3], True, 0.7)
    for ring_ in range(3):
        rr_ = 1.45 * sz + ring_ * 0.3
        ripple_ridges(rx, ry, rr_, rr_ * 0.55, RG_SAND, z0=0.025)
for k, (sx, sy) in enumerate(RG_STEPS):
    flat_stone(sx, sy, 0.34, 0.24, ("#d6cfc1", "#cfc8ba")[k % 2], 0.08)

# the koi pond (south-east), blocked: a rim of stones, a bed that gets deeper toward the middle, clear water
PC, PR, PRX, PRY = 39.5, 26.2, 4.2, 2.0
for k, (q, col) in enumerate(((1.08, "#6fb0d0"), (0.95, "#5b9fc4"), (0.78, "#4b8db6"), (0.6, "#3f7fa9"), (0.4, "#356f9a"))):
    add(f"pondbed{k}", ellipsoid(G(PC, PR, 0.0 + k * 0.002), (PRX * q + 0.1, D(PRY * q + 0.1), 0.003), segs=48, rings=6), col, False)
for k in range(14):   # pebbles on the bed
    a = rnd.uniform(0, 2 * math.pi); q = rnd.uniform(0.75, 0.97)
    add("pbp", ellipsoid(G(PC + PRX * q * math.cos(a), PR + PRY * q * math.sin(a), 0.012), (0.08, D(0.05), 0.006), segs=7, rings=4), "#6f9ab4", False)
add_a("water", ellipsoid(G(PC, PR, 0.02), (PRX + 0.12, D(PRY + 0.12), 0.002), segs=48, rings=4), "#9bd8f0", 0.38)
for k in range(16):   # soft light streaks on the water
    a = rnd.uniform(0, 2 * math.pi); q = rnd.uniform(0, 0.75)
    add_a("wsheen", box(G(PC + PRX * q * math.cos(a), PR + PRY * q * math.sin(a), 0.0235), (rnd.uniform(0.25, 0.55), D(0.03), 0.0005)), "#ffffff", 0.45)
k = 0; a = 0.0
while a < 2 * math.pi - 0.05:   # the rim: stones of different sizes, overlapping
    s = rnd.uniform(0.2, 0.36); da = s / ((PRX + PRY) / 2) * 1.5
    rock(PC + (PRX + 0.12) * math.cos(a), PR + (PRY + 0.12) * math.sin(a), 0.04, s, s * 0.62, s * 0.42,
         rnd.choice(("#cfc8ba", "#c6beaf", "#d6cfc1", "#b9b1a2", "#a9adc4")), 500 + k, moss=(k % 4 == 0))
    a += da; k += 1
for k, (a, q) in enumerate(((2.3, 1.0), (3.6, 1.0), (5.6, 1.0))):    # reeds at the edge
    for j in range(7):
        c = PC + (PRX + 0.05) * math.cos(a) * q + rnd.uniform(-0.25, 0.25); r = PR + (PRY + 0.05) * math.sin(a) * q + rnd.uniform(-0.1, 0.1)
        add("reed", tube(G(c, r, 0.0), G(c + rnd.uniform(-0.08, 0.08), r, rnd.uniform(0.35, 0.6)), 0.018, 0.004, segs=4), rnd.choice(("#5f9e55", "#6fae5a", "#4f8a4a")), True, 0.5)
for k, (x, rr) in enumerate(((-3.1, 0.5), (3.3, -0.4), (-0.6, 1.25))):   # a few lily pads from the start
    a0 = rnd.uniform(0, 6.28); pts = []
    for j in range(15):
        a = a0 + 0.45 + (2 * math.pi - 0.9) * j / 14
        pts.append(G(PC + x + 0.28 * math.cos(a), PR + rr + 0.2 * math.sin(a)))
    pts.append(G(PC + x, PR + rr))
    add("lilyg", prism_z([(p.x, p.y) for p in pts], 0.022, 0.03), "#5fa65a", True, 0.7)
for c in range(COLS):
    for r in range(ROWS):
        if ((c + 0.5 - PC) / (PRX + 0.45)) ** 2 + ((r + 0.5 - PR) / (PRY + 0.45)) ** 2 <= 1.0: GROUND_BLOCK.add((c, r))

# the Action Zone's concrete pad (slabs with joints, as at the entrance)
add("az_padsk", bx(19.18, 26.82, G(0, 9.95).y, G(0, 8.95).y, 0.0, 0.066), "#a9a395", False)
CONC = ["#dcd7cb", "#d4cfc2", "#e0dcd2", "#d8d3c6", "#d0cabd"]
xs_ = [19.2 + k * (7.6 / 6) for k in range(7)]
for k in range(6):
    for j, (r0, r1) in enumerate(((8.98, 9.44), (9.46, 9.9))):
        add("az_pad", bx(xs_[k] + 0.014, xs_[k + 1] - 0.014, G(0, r1).y, G(0, r0).y, 0.0, 0.08, bevel=0.012), CONC[(k * 2 + j) % 5], False)
# My Dojo's doorstep
add("md_step", box(G(38.5, 20.35, 0.04), (1.8, D(0.5), 0.08), bevel=0.015), "#cfc8ba", True, 1.0)

# grass: tufts and tiny flowers wherever there is lawn
PAVED = [(0.7, COLS - 0.7, 9.0, 14.0), (28.8, 31.8, 4.5, 9.0), (15.0, 31.0, 14.0, 25.0), (31.0, COLS - 0.7, 14.0, 24.0), (0.7, 15.0, 14.0, 15.0),
         (GX0 - 0.15, GX1 + 0.15, GY0 - 0.15, GY1 + 0.15), (15.4, 19.6, 25.9, 28.7), (26.6, 30.4, 26.1, 28.5), (20.1, 25.9, 24.9, 29.5),
         (19.0, 27.0, 5.0, 9.95), (3.1, 12.1, 5.2, 9.0)]
def lawn(c, r):
    if c < 0.55 or c > COLS - 0.55 or r > 29.3 or r < 4.62: return False
    for c0, c1, r0, r1 in PAVED:
        if c0 + 0.04 < c < c1 - 0.04 and r0 + 0.04 < r < r1 - 0.04: return False
    if ((c - PC) / (PRX + 0.45)) ** 2 + ((r - PR) / (PRY + 0.4)) ** 2 < 1: return False
    for sc_, sr_ in ((13.3, 16.2), (12.6, 17.4), (13.4, 24.3), (12.8, 25.6), (2.2, 24.6), (3.4, 25.4)):
        if ((c - sc_) / 0.45) ** 2 + ((r - sr_) / 0.33) ** 2 < 1: return False
    return True
GR = ["#5a9a4a", "#64a454", "#8cca78", "#96d282", "#6aac56", "#7cbc66"]
def tuft(c, r, hmul=1.0):
    col = rnd.choice(GR); hgt = rnd.uniform(0.08, 0.17) * hmul
    for b in range(rnd.randint(3, 5)):
        a = rnd.uniform(0, 2 * math.pi); lean = rnd.uniform(0.02, 0.06)
        p0 = G(c + 0.02 * math.cos(a), r, 0.0) + Vector((0, 0.02 * math.sin(a), 0))
        _acc(tube(p0, p0 + Vector((lean * math.cos(a), lean * math.sin(a), hgt * rnd.uniform(0.7, 1.0))), 0.016, 0.002, segs=3), C(col), 0, False)
n = 0
while n < 4200:
    c, r = rnd.uniform(0.55, COLS - 0.55), rnd.uniform(4.6, 29.3)
    if not lawn(c, r): continue
    n += 1; tuft(c, r)
for k in range(420):   # beyond the back wall
    tuft(rnd.uniform(-0.8, COLS + 0.8), rnd.uniform(-1.0, 4.1), 1.2)
FLC = ["#ffffff", "#ffe48a", "#f4b6d8", "#c9b6f2", "#ffffff", "#ffd36b"]
n = 0
while n < 330:
    c, r = rnd.uniform(0.6, COLS - 0.6), rnd.uniform(4.7, 29.2)
    if not lawn(c, r): continue
    n += 1; hgt = rnd.uniform(0.07, 0.12); p = G(c, r, 0.0)
    _acc(tube(p, p + Vector((0, 0, hgt)), 0.009, 0.006, segs=4), C("#4f8a3f"), 0, False)
    fc = rnd.choice(FLC)
    for q in range(5):
        a = q * 2 * math.pi / 5
        _acc(ellipsoid(p + Vector((0.024 * math.cos(a), 0.024 * math.sin(a), hgt)), (0.022, 0.022, 0.008), segs=6, rings=3), C(fc), 0, False)
    _acc(ellipsoid(p + Vector((0, 0, hgt + 0.006)), (0.013, 0.013, 0.008), segs=6, rings=3), C("#f0a030"), 0, False)
for k in range(60):   # clover / darker grass patches (low flat leaves)
    c, r = rnd.uniform(0.8, COLS - 0.8), rnd.uniform(5, 29)
    if not lawn(c, r): continue
    for q in range(rnd.randint(4, 8)):
        add("clov", ellipsoid(G(c + rnd.uniform(-0.25, 0.25), r + rnd.uniform(-0.15, 0.15), 0.01), (0.05, D(0.035), 0.012), segs=6, rings=3), rnd.choice(("#5f9e50", "#6aa85a")), False)

# ===================================================================================== STANDING PIECES
def lantern_pole(pid, c, r, stage=2):
    piece(pid, (c, r), stage=stage, block=[(c, r)])
    shadow(c, r, 0.3, 0.15)
    add("pbase", tube(G(c, r, 0), G(c, r, 0.12), 0.1, 0.08, segs=8), "#a9adc4", True, 1.0)
    add("pole", tube(G(c, r, 0), G(c, r, 2.1), 0.05, 0.045), "#5f3f26")
    add("arm", box(G(c, r, 2.05), (0.5, 0.06, 0.06)), "#5f3f26")
    add("brace", tube(G(c, r, 1.75), G(c + 0.18, r, 2.03), 0.022, 0.022, segs=6), "#5f3f26", False)
    add("lan", ellipsoid(G(c + 0.2, r + 0.02, 1.7), (0.2, 0.2, 0.28), segs=14, rings=8), "#b8322a")
    for j in range(5):   # the lantern's bamboo ribs
        zz = 1.5 + j * 0.1
        rr = 0.2 * math.sqrt(max(0.0, 1 - ((zz - 1.7) / 0.28) ** 2)) + 0.004
        add(f"lanrib{j}", tube(G(c + 0.2, r + 0.02, zz - 0.006), G(c + 0.2, r + 0.02, zz + 0.006), rr, rr, segs=14), "#8e2520", False)
    for zz in (1.45, 1.95): add(f"cap{zz}", tube(G(c + 0.2, r + 0.02, zz - 0.03), G(c + 0.2, r + 0.02, zz + 0.03), 0.12, 0.12), "#2c2a33", False)
    add("band", tube(G(c + 0.2, r + 0.02, 1.68), G(c + 0.2, r + 0.02, 1.74), 0.205, 0.205, segs=14), "#ffd36b", False)
    add("tassel", tube(G(c + 0.2, r + 0.02, 1.42), G(c + 0.2, r + 0.02, 1.28), 0.02, 0.035, segs=6), "#ffd36b", False)

def stone_lantern(pid, c, r, lit, stage=1, until=None, s=1.0):
    piece(pid, (c, r), stage=stage, until=until, block=[(c, r)])
    shadow(c, r, 0.45 * s, 0.22 * s)
    add("base", tube(G(c, r, 0), G(c, r, 0.14 * s), 0.34 * s, 0.3 * s, segs=6), "#a9adc4")
    add("post", tube(G(c, r, 0.14 * s), G(c, r, 0.75 * s), 0.12 * s, 0.1 * s, segs=8), "#b7bacd")
    add("postring", tube(G(c, r, 0.44 * s), G(c, r, 0.48 * s), 0.125 * s, 0.125 * s, segs=8), "#a9adc4", False)
    add("plat", tube(G(c, r, 0.75 * s), G(c, r, 0.86 * s), 0.3 * s, 0.3 * s, segs=6), "#a9adc4")
    add("box", box(G(c, r, 1.08 * s), (0.36 * s, 0.36 * s, 0.42 * s)), "#b7bacd")
    add("win" if lit else "winoff", box(G(c, r + 0.19 * s, 1.08 * s), (0.2 * s, 0.02, 0.22 * s)), "#ffe9a0" if lit else "#5d6177", False)
    add("roof", tube(G(c, r, 1.3 * s), G(c, r, 1.62 * s), 0.46 * s, 0.05 * s, segs=6), "#8e92ab")
    add("roofrim", tube(G(c, r, 1.28 * s), G(c, r, 1.33 * s), 0.47 * s, 0.47 * s, segs=6), "#9fa3b8", False)
    add("tip", ellipsoid(G(c, r, 1.7 * s), (0.08 * s, 0.08 * s, 0.1 * s), segs=8, rings=6), "#8e92ab")
    add("moss", ellipsoid(G(c - 0.12 * s, r, 1.42 * s), (0.14 * s, 0.1 * s, 0.05 * s), segs=8, rings=4), "#7aa858", False)
    if lit:
        add_a("glow", ellipsoid(G(c, r + 0.25 * s, 1.08 * s), (0.45 * s, 0.05, 0.4 * s), segs=16, rings=8), "#fff6c8", 0.35)

def tree(pid, c, r, s=1.0, stage=1, until=None):
    piece(pid, (c, r), stage=stage, until=until, block=[(c, r)])
    shadow(c, r, 0.9 * s, 0.45 * s)
    tree_geo(c, r, s)

def tree_geo(c, r, s=1.0):
    add("trunk", tube(G(c, r, 0), G(c, r, 1.0 * s), 0.14 * s, 0.1 * s), "#7a5232")
    add("leaf", ellipsoid(G(c, r, 1.55 * s), (0.95 * s, 0.65 * s, 0.8 * s), segs=16, rings=10), "#6fae5a")
    add("leaf2", ellipsoid(G(c + 0.35 * s, r + 0.15, 1.35 * s), (0.55 * s, 0.4 * s, 0.45 * s), segs=12, rings=8), "#5f9e55")
    add("leaf3", ellipsoid(G(c - 0.3 * s, r + 0.1, 1.95 * s), (0.5 * s, 0.38 * s, 0.42 * s), segs=12, rings=8), "#86c46c", False)

def sakura(pid, c, r, s=1.0, stage=1, until=None, planter=False, block=None):
    piece(pid, (c, r), stage=stage, until=until, block=block if block is not None else [(c, r)])
    shadow(c, r, 1.25 * s, 0.6 * s)
    sakura_geo(c, r, s, planter)

def sakura_geo(c, r, s=1.0, planter=False):
    if planter:
        add("planter", tube(G(c, r, 0), G(c, r, 0.32), 0.62, 0.66, segs=16, sy=1.0), "#b7bacd")
        add("planterlip", tube(G(c, r, 0.3), G(c, r, 0.36), 0.69, 0.69, segs=16), "#c6c8d8", True, 1.0)
        add("soil", tube(G(c, r, 0.33), G(c, r, 0.37), 0.6, 0.6, segs=16), "#6b4a32", False)
    z0 = 0.3 if planter else 0.0
    add("trunk", tube(G(c, r, z0), G(c - 0.12 * s, r, z0 + 0.8 * s), 0.15 * s, 0.11 * s), "#6b4428")
    add("br1", tube(G(c - 0.12 * s, r, z0 + 0.75 * s), G(c - 0.6 * s, r, z0 + 1.35 * s), 0.08 * s, 0.05 * s), "#6b4428")
    add("br2", tube(G(c - 0.12 * s, r, z0 + 0.75 * s), G(c + 0.55 * s, r, z0 + 1.3 * s), 0.08 * s, 0.05 * s), "#6b4428")
    blobs = ((0, 0, 1.6, 1.15, 0.85, "#f6c3d6"), (-0.65, 0.12, 1.4, 0.65, 0.55, "#f2b0c8"), (0.7, 0.12, 1.45, 0.65, 0.55, "#f2b0c8"),
             (-0.25, 0.2, 2.05, 0.6, 0.45, "#fbdbe6"), (0.35, 0.25, 1.95, 0.5, 0.4, "#fde7ef"), (0.05, 0.35, 1.25, 0.55, 0.35, "#eea3bf"))
    for k, (dx, dr, z, sx, sz, col) in enumerate(blobs):
        add(f"bl{k}", ellipsoid(G(c + dx * s, r + dr, z0 + z * s), (sx * s, 0.55 * s, sz * s), segs=16, rings=10), col, k < 3)
    for k in range(10):
        a = random.uniform(0, 2 * math.pi)
        add(f"dot{k}", ellipsoid(G(c + math.cos(a) * 0.95 * s, r + 0.4, z0 + (1.6 + math.sin(a) * 0.6) * s), (0.07, 0.04, 0.07), segs=6, rings=4), "#fff3f7", False)

def pine(pid, c, r, s=1.0, stage=1, until=None):
    piece(pid, (c, r), stage=stage, until=until, block=[(c, r)])
    shadow(c, r, 1.0 * s, 0.5 * s)
    pine_geo(c, r, s)

def pine_geo(c, r, s=1.0):
    add("trunk", tube(G(c, r, 0), G(c + 0.2 * s, r, 1.6 * s), 0.16 * s, 0.1 * s), "#6b4428")
    for k, (dx, z, sx) in enumerate(((0.0, 0.9, 1.05), (0.35, 1.45, 0.85), (-0.2, 1.95, 0.7), (0.25, 2.35, 0.45))):
        add(f"pad{k}", ellipsoid(G(c + dx * s, r + 0.05, z * s), (sx * s, 0.55 * s, 0.26 * s), segs=16, rings=6), ("#4f8a4a", "#5f9e55")[k % 2])

def bamboo(pid, c0, r0, n, stage=6, block=()):
    piece(pid, (c0, r0), stage=stage, block=block)
    for k in range(n):
        c = c0 + random.uniform(-1.4, 1.4); r = r0 - random.uniform(0, 1.2); h = random.uniform(2.3, 3.2)
        add(f"st{k}", tube(G(c, r, 0), G(c + random.uniform(-0.1, 0.1), r, h), 0.06, 0.05, segs=8), random.choice(("#7fae4f", "#8cbc5a", "#6f9e45")))
        for j in range(1, 5):
            add(f"nd{k}{j}", tube(G(c, r, h * j / 5 - 0.02), G(c, r, h * j / 5 + 0.02), 0.07, 0.07, segs=8), "#5f8a3a", False)
        add(f"lf{k}", ellipsoid(G(c, r + 0.05, h), (0.42, 0.2, 0.32), segs=10, rings=6), random.choice(("#6fae5a", "#86c46c")))
    shadow(c0, r0 - 0.5, 1.6, 0.8, 0.08)

def bench(pid, c, r, stage=1):
    piece(pid, (c, r), stage=stage, block=[(x, r) for x in range(int(c - 0.7), int(c + 0.7) + 1)])
    shadow(c, r, 0.85, 0.25)
    for k in range(3):
        add(f"seat{k}", bx(c - 0.7, c + 0.7, G(0, r - 0.17 + k * 0.12 + 0.105).y, G(0, r - 0.17 + k * 0.12).y, 0.34, 0.4, bevel=0.01), ("#c99a62", "#d1a46c", "#c19159")[k], True, 1.2)
    for k in range(2):
        add(f"back{k}", bx(c - 0.7, c + 0.7, G(0, r - 0.2).y - 0.03, G(0, r - 0.2).y + 0.03, 0.52 + k * 0.16, 0.64 + k * 0.16, bevel=0.01), "#c19159", True, 1.2)
    for x in (-0.6, 0.6):
        add(f"leg{x}", box(G(c + x, r, 0.19), (0.08, D(0.3), 0.38)), "#6b4428")
        add(f"bpost{x}", box(G(c + x, r - 0.2, 0.5), (0.07, 0.07, 0.36)), "#6b4428")

def nobori(pid, c, r, col, stage=3):
    piece(pid, (c, r), stage=stage, block=[(c, r)])
    shadow(c, r, 0.25, 0.12)
    add("pbase", box(G(c, r, 0.08), (0.24, 0.24, 0.16), bevel=0.02), "#a9adc4", True, 1.0)
    add("pole", tube(G(c, r, 0), G(c, r, 2.4), 0.04, 0.04), "#6b4428")
    add("bar", box(G(c + 0.22, r, 2.3), (0.5, 0.04, 0.04)), "#6b4428", False)
    # the cloth hangs in soft folds
    for j in range(4):
        add("cloth", box(G(c + 0.07 + j * 0.1, r - 0.004 * (j % 2) + 0.004, 1.55), (0.1, 0.04, 1.4)), shade(col, (1.04, 0.94, 1.02, 0.96)[j]))
    add("edge", box(G(c + 0.22, r + 0.025, 2.2), (0.38, 0.02, 0.1)), "#fbf3df", False)
    add("mark", ellipsoid(G(c + 0.22, r + 0.03, 1.75), (0.11, 0.02, 0.11), segs=12, rings=4), "#fbf3df", False)

# ---------------------------------------------------------------- the back tree line, the hills and the Tower (ground)
ground()
rng = random.Random(23)
x = -0.8
while x < COLS + 1:
    if GATE_C - 2.6 < x < GATE_C + 2.6:
        x = GATE_C + 2.6
    kind = rng.random(); r = rng.uniform(2.3, 3.7); s_ = rng.uniform(0.85, 1.3)
    if kind < 0.3: sakura_geo(x, r, s_ * 1.05)
    elif kind < 0.55: pine_geo(x, r, s_)
    else: tree_geo(x, r, s_ * 1.1)
    x += rng.uniform(1.4, 2.3) * s_
for k in range(14):
    c = -1 + k * 3.6 + rng.uniform(-0.6, 0.6)
    if GATE_C - 3.2 < c < GATE_C + 3.2: continue
    (sakura_geo if k % 3 == 0 else tree_geo)(c, rng.uniform(0.6, 1.6), rng.uniform(0.75, 1.0))
for k, (c, sx, h, col) in enumerate(((-4, 9, 3.4, "#a3c8c0"), (9, 10, 4.1, "#b0d1c8"), (22, 9, 3.6, "#a3c8c0"), (37, 10, 4.3, "#b0d1c8"), (50, 9, 3.5, "#a3c8c0"))):
    add(f"mtn{k}", ellipsoid(G(c, -4.5, -0.5), (sx, D(1.2), h), segs=32, rings=14), col, False, mk=T0(col))
for k, (c, sx, h, col) in enumerate(((2, 7, 3.0, "#86c47e"), (14, 7.5, 3.6, "#93cf88"), (26, 6, 2.6, "#86c47e"), (40, 8, 3.4, "#93cf88"))):
    add(f"hill{k}", ellipsoid(G(c, -2.6, -0.4), (sx, D(1.0), h), segs=28, rings=12), col, False, mk=T0(col))
# THE TOWER the students climb: the shared model (the title screen's and the Path screen's), at the old Tower's place
# and size (plinth radius 2.5, light at the top about 11 above the ground)
TC, TR = GATE_C, 0.4
def tower_add(name, bm, hexc, outline=True, glow=False):
    add("tw_" + name, bm, hexc, outline, 1.1)
TOWER = build_tower(tower_add, center=tuple(G(TC, TR, 0.0)), s=0.5)
add_a("twhalo", ellipsoid(Vector(TOWER["light"]) + Vector((0, -0.4, 0)), (0.75, 0.08, 0.75), segs=24, rings=8), "#fff6c8", 0.4)

# ---------------------------------------------------------------- the Action Zone (centre of the north side)
# The real building, as rebuilt in Blender for the entrance tonight (Jay OK, Dec 12; incoming-art/claude-az-outside):
# tan ribbed metal, a brown standing-seam roof with gutters and downspouts, the red CMA MARTIAL ARTS letters, brown
# double glass doors (closed here, the warm lobby behind the glass), white windows with blinds, info boards, lamps.
AZC, AZF = 23.0, 9.0
X0, X1, RF, RB, ZE, ZR = 19.0, 27.0, 9.0, 5.0, 2.4, 4.3
TAN, TANL, TAND, BROWN, BROWN2, BROWND, TRIM, DOOR, RED = "#cdb088", "#dcc39d", "#b0916b", "#5b4234", "#4f3a2d", "#4c372b", "#46332a", "#6a4a3c", "#d92b25"
xm = (X0 + X1) / 2; half = (X1 - X0) / 2
piece("az", (AZC, AZF), sort=AZF, block=[])
shadow(AZC, AZF + 0.1, 4.6, 0.35, 0.16)
CX = AZC
YF = -RF * K
def W(x, off, z): return Vector((x, YF - off, z))
def gable_h(x): return ZE + (ZR - ZE) * max(0.0, 1 - abs(x - xm) / half)
OT, OX0, OX1 = 1.62, CX - 0.72, CX + 0.72
WINS = (CX - 2.05, CX + 2.05); GX, GZ0, GZ1 = 0.43, 0.74, 1.62
LAMPS = (X0 + 0.5, X1 - 0.5)
BL = "building"
for x0, x1, z0, z1 in ((X0, OX0, 0.0, ZE), (OX1, X1, 0.0, ZE), (OX0, OX1, OT, ZE)):
    put(BL, bx(x0, x1, YF, YF + 0.14, z0, z1), C(TAN), 0)
put(BL, prism_y([(X0, ZE - 0.01), (X1, ZE - 0.01), (xm, ZR)], YF, YF + 0.14), C(TAN), 0)
put(BL, bx(X0, X0 + 0.14, YF, -RB * K, 0.0, ZE), C(TAN), 0)
put(BL, bx(X1 - 0.14, X1, YF, -RB * K, 0.0, ZE), C(TAN), 0)
put(BL, prism_y([(X0, 0), (X1, 0), (X1, ZE), (xm, ZR), (X0, ZE)], -RB * K - 0.14, -RB * K), C(TAN), 0)
HOLES = [(OX0 - 0.16, OX1 + 0.16, 0.0, OT + 0.16)] + [(wx - GX - 0.16, wx + GX + 0.16, GZ0 - 0.24, GZ1 + 0.13) for wx in WINS]
def rib_segments(x, z0, z1):
    segs = [(z0, z1)]
    for hx0, hx1, hz0, hz1 in HOLES:
        if hx0 < x < hx1:
            out = []
            for a, b in segs:
                if b <= hz0 or a >= hz1: out.append((a, b)); continue
                if a < hz0: out.append((a, hz0))
                if b > hz1: out.append((hz1, b))
            segs = out
    return [(a, b) for a, b in segs if b - a > 0.05]
x = X0 + 0.2
while x < X1 - 0.12:
    top = gable_h(x) - 0.2
    for a, b in rib_segments(x, 0.16, top):
        put(BL, prism_z([(x - 0.032, YF), (x + 0.032, YF), (x + 0.021, YF - 0.036), (x - 0.021, YF - 0.036)], a, b), C(TANL), 0)
    xh = x + 0.135
    if xh < X1 - 0.12:
        for a, b in rib_segments(xh, 0.16, gable_h(xh) - 0.2):
            put(BL, prism_z([(xh - 0.012, YF), (xh + 0.012, YF), (xh + 0.008, YF - 0.012), (xh - 0.008, YF - 0.012)], a, b), C(TAN), 0)
    x += 0.27
for x0, x1 in ((X0 - 0.06, OX0), (OX1, X1 + 0.06)):
    put(BL, bx(x0, x1, YF - 0.06, YF + 0.1, 0.0, 0.15, bevel=0.01), C("#a39b8a"), 1.0)
    put(BL, bx(x0, x1, YF - 0.075, YF, 0.15, 0.2), C(TRIM), 0)
for xc in (X0 + 0.085, X1 - 0.085):
    put(BL, bx(xc - 0.09, xc + 0.09, YF - 0.06, YF + 0.04, 0.0, ZE), C(TRIM), 1.2)
slope = math.degrees(math.atan((ZR - ZE) / half)); Ls = math.hypot(half, ZR - ZE) + 0.45
yR0, yR1 = YF - 0.5, -RB * K + 0.5
cyR = (yR0 + yR1) / 2; dep = yR1 - yR0
for sgn in (-1, 1):
    ry = sgn * slope; R3 = Matrix.Rotation(math.radians(ry), 3, "Y")
    cxr = xm + sgn * (half / 2 + 0.12); czr = (ZE + ZR) / 2 + 0.08
    col = BROWN if sgn < 0 else BROWN2
    put(BL, slab_rot((cxr, cyR, czr), (Ls, dep, 0.12), ry), C(col), 1.6)
    nseam = 26
    for j in range(nseam + 1):
        yy = yR0 + 0.12 + j * (dep - 0.24) / nseam
        off = R3 @ Vector((0, 0, 0.078))
        put(BL, slab_rot((cxr + off.x, yy, czr + off.z), (Ls - 0.06, 0.036, 0.04), ry), C(shade(col, 1.22)), 0)
        if j < nseam and j % 2 == 0:
            off2 = R3 @ Vector((0, 0, 0.0605))
            put(BL, slab_rot((cxr + off2.x, yy + (dep - 0.24) / nseam / 2, czr + off2.z), (Ls - 0.08, (dep - 0.24) / nseam - 0.05, 0.002), ry), C(shade(col, 1.07)), 0)
    for yy, nm in ((yR0 - 0.04, "f"), (yR1 + 0.04, "b")):
        off = R3 @ Vector((0, 0, -0.03))
        put(BL, slab_rot((cxr + off.x, yy, czr + off.z), (Ls + 0.02, 0.09, 0.22), ry), C(TRIM), 1.4)
        off = R3 @ Vector((0, 0, 0.07))
        put(BL, slab_rot((cxr + off.x, yy - (0.05 if nm == "f" else -0.05), czr + off.z), (Ls + 0.04, 0.03, 0.04), ry), C("#3b2b22"), 0)
    ex = cxr + sgn * (Ls / 2) * math.cos(math.radians(slope)); ez = czr - (Ls / 2) * math.sin(math.radians(slope))
    put(BL, tube((ex + sgn * 0.06, yR0 - 0.02, ez - 0.06), (ex + sgn * 0.06, yR1 + 0.02, ez - 0.06), 0.075, 0.075, segs=10), C("#5a463a"), 1.3)
    put(BL, bx(ex + sgn * 0.06 - 0.08, ex + sgn * 0.06 + 0.08, yR0 - 0.04, yR0 - 0.0, ez - 0.14, ez + 0.0), C("#4a3a30"), 1.0)
    dx_ = X0 - 0.13 if sgn < 0 else X1 + 0.13
    put(BL, tube((ex + sgn * 0.06, yR0 + 0.1, ez - 0.1), (dx_, YF + 0.12, ez - 0.45), 0.045, 0.045, segs=8), C("#6b5545"), 1.1)
    put(BL, tube((dx_, YF + 0.12, ez - 0.45), (dx_, YF + 0.12, 0.16), 0.05, 0.05, segs=8), C("#6b5545"), 1.1)
    put(BL, tube((dx_, YF + 0.12, 0.2), (dx_ + sgn * 0.02, YF - 0.12, 0.06), 0.05, 0.05, segs=8), C("#6b5545"), 1.1)
    put(BL, bx(dx_ - 0.1, dx_ + 0.1, YF - 0.5, YF - 0.08, 0.0, 0.05, bevel=0.01), C("#b5afa2"), 1.0)
put(BL, tube((xm, yR0 - 0.08, ZR + 0.16), (xm, yR1 + 0.08, ZR + 0.16), 0.11, 0.11, segs=12), C(BROWND), 1.4)
put(BL, bx(xm - 0.17, xm + 0.17, yR0 + 0.6, yR1 - 0.6, ZR + 0.22, ZR + 0.32), C("#3f2e25"), 1.0)
for j in range(16):
    yy = yR0 + 0.7 + j * (dep - 1.4) / 15
    put(BL, bx(xm - 0.18, xm + 0.18, yy - 0.02, yy + 0.02, ZR + 0.32, ZR + 0.345), C("#5b4234"), 0)
# the door frame, threshold, step and mat
put(BL, bx(OX0 - 0.11, OX0, YF - 0.08, YF + 0.06, 0.12, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX1, OX1 + 0.11, YF - 0.08, YF + 0.06, 0.12, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX0 - 0.11, OX1 + 0.11, YF - 0.08, YF + 0.06, OT, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX0 - 0.16, OX1 + 0.16, YF - 0.12, YF + 0.0, OT + 0.11, OT + 0.16, bevel=0.01), C("#3b2b22"), 1.0)
put(BL, bx(OX0, OX1, YF - 0.03, YF + 0.12, 0.12, 0.14), C("#b9bec8"), 0)
put(BL, bx(CX - 0.88, CX + 0.88, G(0, 9.34).y, YF + 0.05, 0.0, 0.12, bevel=0.015), C("#e3dfd6"), 1.0)
put(BL, bx(CX - 0.58, CX + 0.58, G(0, 9.28).y, G(0, 9.05).y, 0.12, 0.138, bevel=0.006), C("#4b4038"), 0.8)
for k in range(5):
    put(BL, bx(CX - 0.53, CX + 0.53, G(0, 9.08 + k * 0.042).y - 0.01, G(0, 9.08 + k * 0.042).y + 0.01, 0.138, 0.141), C("#3d342d"), 0)
# the warm-lit lobby behind the door glass
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 0.06, YF + 2.6, 0.0, 0.12), F("#f2cc93"), 0, None, False, lit=True)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 1.0, YF + 2.6, 0.12, 0.13), F("#5b93cf"), 0, None, False, lit=True)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 1.75, YF + 1.85, 0.0, 2.0), F("#fff2d2"), 0, None, False, lit=True)
put(BL, bx(OX0 + 0.05, OX1 - 0.05, YF + 1.6, YF + 1.75, 0.12, 0.62), F("#d79a5c"), 0, None, False, lit=True)
for i in range(4):
    for j in range(2):
        cx_ = OX0 + 0.25 + i * 0.31; cz_ = 0.24 + j * 0.2
        put(BL, bx(cx_ - 0.12, cx_ + 0.12, YF + 1.595, YF + 1.6, cz_ - 0.07, cz_ + 0.07), F("#a8693a"), 0, None, False, lit=True)
for xx in (OX0 - 0.1, OX1 + 0.1):
    put(BL, bx(xx - 0.02, xx + 0.02, YF + 0.06, YF + 1.8, 0.0, 2.0), F("#f6dfb0"), 0, None, False, lit=True)
# the closed double doors (the entrance's leaves at frame 1)
LW = 0.72
def leaf(sgn):
    parts = []
    def P(x0, x1, z0, z1, y0, y1, mk, ol=0, sh=True, bev=0.0, lit=False):
        a, b = sorted((x0 * sgn, x1 * sgn)); parts.append((bx(a, b, y0, y1, z0, z1, bev), mk, ol, sh, lit))
    for x0, x1, z0, z1 in ((0.0, 0.08, 0.12, OT), (LW - 0.08, LW, 0.12, OT), (0.08, LW - 0.08, OT - 0.09, OT), (0.08, LW - 0.08, 0.5, 0.6), (0.08, LW - 0.08, 0.12, 0.3)):
        P(x0, x1, z0, z1, 0.0, 0.05, C(DOOR), 1.1)
    P(0.08, LW - 0.08, 0.6, OT - 0.09, 0.02, 0.03, Aph("#8fb6cc", 0.42), 0, False, lit=True)
    P(0.08, LW - 0.08, 0.3, 0.5, 0.012, 0.04, C("#5c4033"), 0)
    P(0.1, LW - 0.1, 0.14, 0.27, -0.006, 0.0, C("#b9bec8"), 0)
    P(0.14, 0.3, 1.18, 1.38, 0.016, 0.019, C("#f6f3ec"), 0, False)
    for gx, gw, gh in ((0.24, 0.06, 0.62), (0.4, 0.03, 0.4)):
        m = Matrix.Translation((gx * sgn, 0.012, 1.08)) @ Matrix.Rotation(math.radians(-30 * sgn), 4, "Y")
        parts.append((xform(box((0, 0, 0), (gw, 0.004, gh)), m), F("#d8ecf6"), 0, False, True))
    P(0.12, LW - 0.06, 0.9, 0.94, -0.06, -0.03, C("#c8ccd4"), 0.8)
    for xx in (0.14, LW - 0.08):
        P(xx - 0.012, xx + 0.012, 0.9, 0.94, -0.03, 0.0, C("#9aa0aa"), 0)
    parts.append((tube((sgn * (LW - 0.12), -0.07, 0.72), (sgn * (LW - 0.12), -0.07, 1.12), 0.018, 0.018, segs=8), C("#d5d9e0"), 0.8, True, False))
    for zz in (0.75, 1.09):
        P(LW - 0.13, LW - 0.11, zz - 0.01, zz + 0.01, -0.07, 0.0, C("#9aa0aa"), 0)
    return parts
for sgn, hx in ((1, OX0), (-1, OX1)):
    Mx = Matrix.Translation((hx, YF + 0.035, 0.0))
    for bm, mk, ol, sh, lt in leaf(sgn):
        put(BL, xform(bm, Mx), mk, ol, None, sh, lit=lt)
# windows: frames with depth, recessed two-tone glass with blinds, mullions, glints and a deep sill
for wx in WINS:
    g0, g1 = wx - GX, wx + GX
    put(BL, bx(g0, g1, YF - 0.012, YF + 0.01, GZ0, GZ1), C("#6f93ad"), 0, lit=True)
    put(BL, bx(g0, g1, YF - 0.016, YF - 0.012, GZ0, GZ0 + 0.3), C("#5b7f99"), 0, lit=True)
    put(BL, bx(g0, g1, YF - 0.02, YF - 0.016, GZ1 - 0.24, GZ1), C("#ebe8df"), 0, lit=True)
    for j in range(4):
        zz = GZ1 - 0.05 - j * 0.055
        put(BL, bx(g0, g1, YF - 0.026, YF - 0.02, zz - 0.006, zz + 0.006), C("#c9c5ba"), 0, lit=True)
    for sx, gz in ((-0.24, 1.05), (0.2, 0.98)):
        put(BL, xform(box((0, 0, 0), (0.07 if sx < 0 else 0.035, 0.004, 0.42)), Matrix.Translation(W(wx + sx, 0.022, gz)) @ Matrix.Rotation(math.radians(-32), 4, "Y")), F("#b9d6e6"), 0, None, False, lit=True)
    FW = 0.09
    for x0, x1, z0, z1 in ((g0 - FW, g0, GZ0 - FW, GZ1 + FW), (g1, g1 + FW, GZ0 - FW, GZ1 + FW), (g0, g1, GZ1, GZ1 + FW), (g0, g1, GZ0 - FW, GZ0)):
        put(BL, bx(x0, x1, YF - 0.1, YF + 0.02, z0, z1), C("#f1efe8"), 1.2)
    put(BL, bx(wx - 0.025, wx + 0.025, YF - 0.05, YF, GZ0, GZ1), C("#f1efe8"), 0.8)
    put(BL, bx(g0, g1, YF - 0.05, YF, (GZ0 + GZ1) / 2 - 0.08, (GZ0 + GZ1) / 2 - 0.03), C("#f1efe8"), 0.8)
    put(BL, bx(g0 - 0.17, g1 + 0.17, YF - 0.2, YF + 0.02, GZ0 - FW - 0.075, GZ0 - FW, bevel=0.012), C("#e7e4dc"), 1.2)
    put(BL, bx(g0 - 0.13, g1 + 0.13, YF - 0.05, YF, GZ0 - FW - 0.13, GZ0 - FW - 0.075), C("#cfcbc0"), 0)
for wx, red in ((WINS[0], True), (WINS[1], False)):
    bw = 1.4 if red else 1.2
    put(BL, bx(wx - bw / 2, wx + bw / 2, YF - 0.1, YF - 0.05, 1.76, 2.18, bevel=0.008), C("#f6f3ec"), 1.3)
    for sx in (-1, 1):
        put(BL, bx(wx + sx * (bw / 2 - 0.12) - 0.03, wx + sx * (bw / 2 - 0.12) + 0.03, YF - 0.05, YF, 1.88, 2.06), C("#8c8ea0"), 0)
        for gz in (1.82, 2.12):
            put(BL, ellipsoid(W(wx + sx * (bw / 2 - 0.06), 0.105, gz), (0.022, 0.008, 0.022), segs=8, rings=4), C("#8c8ea0"), 0)
    if red:
        put(BL, bx(wx - bw / 2 + 0.03, wx + bw / 2 - 0.03, YF - 0.106, YF - 0.1, 1.79, 1.92), C(RED), 0)
        put(BL, bx(wx - 0.48, wx + 0.48, YF - 0.106, YF - 0.1, 2.0, 2.08), C("#9a9aa8"), 0)
    else:
        for j in range(3):
            put(BL, bx(wx - 0.2, wx + 0.46, YF - 0.106, YF - 0.1, 2.06 - j * 0.1 - 0.018, 2.06 - j * 0.1 + 0.018), C("#8c8ea0"), 0)
        put(BL, bx(wx - 0.53, wx - 0.27, YF - 0.106, YF - 0.1, 1.86, 2.08), C("#a8adc2"), 0)
for ax_ in (X0 + 0.75, X1 - 0.75):
    put(BL, bx(ax_ - 0.12, ax_ + 0.12, YF - 0.05, YF, 1.0, 1.3, bevel=0.006), C("#2f6fd6"), 1.1)
    put(BL, ellipsoid(W(ax_, 0.055, 1.17), (0.05, 0.006, 0.05), segs=10, rings=4), C("#ffffff"), 0)
put(BL, bx(X0 + 0.31, X0 + 0.49, YF - 0.03, YF, 1.24, 1.46), C("#f6f3ec"), 0.8)
put(BL, bx(X1 - 0.52, X1 - 0.38, YF - 0.03, YF, 1.2, 1.4), C("#f6f3ec"), 0.8)
put(BL, bx(CX + 1.12, CX + 1.28, YF - 0.06, YF, 0.95, 1.15, bevel=0.006), C("#7b8a5a"), 1.1)
put(BL, bx(CX + 0.95, CX + 1.35, YF - 0.05, YF, 1.78, 1.96, bevel=0.006), C("#b8662e"), 1.1)
for lx in LAMPS:
    put(BL, bx(lx - 0.06, lx + 0.06, YF - 0.03, YF, 1.8, 2.12, bevel=0.008), C("#3b3430"), 1.1)
    put(BL, bx(lx - 0.02, lx + 0.02, YF - 0.09, YF - 0.03, 2.02, 2.06), C("#3b3430"), 0.9)
    put(BL, bx(lx - 0.085, lx + 0.085, YF - 0.25, YF - 0.09, 1.84, 1.87, bevel=0.006), C("#3b3430"), 1.0)
    for sx in (-1, 1):
        for yo in (0.09, 0.25):
            put(BL, bx(lx + sx * 0.075 - 0.012, lx + sx * 0.075 + 0.012, YF - yo - 0.012, YF - yo + 0.012, 1.87, 2.07), C("#3b3430"), 0)
    put(BL, bx(lx - 0.07, lx + 0.07, YF - 0.24, YF - 0.1, 1.87, 2.07), F("#ffe2a0"), 0, None, False, lit=True)
    put(BL, bx(lx - 0.04, lx + 0.04, YF - 0.245, YF - 0.2, 1.9, 2.03), F("#fff6d8"), 0, None, False, lit=True)
    put(BL, prism_z([(lx - 0.1, YF - 0.07), (lx + 0.1, YF - 0.07), (lx + 0.1, YF - 0.27), (lx - 0.1, YF - 0.27)], 2.07, 2.1), C("#3b3430"), 1.1)
    put(BL, tube(W(lx, 0.17, 2.1), W(lx, 0.17, 2.18), 0.1, 0.015, segs=4), C("#3b3430"), 1.1)
for s, z, h, w, e in (("CMA", 3.1, 0.48, 1.6, 0.035), ("MARTIAL ARTS", 2.62, 0.3, 4.1, 0.028)):
    bm = text_bm(s, h, w, e, 0.008)
    put(BL, xform(bm, Matrix.Translation(W(CX, 0.1 + e, z))), C(RED), 1.0)

# what stands in front of the real dojo: a bench, the two red chairs and the flower beds beside the door (as the entrance)
def az_bench(pid, cx, w, col, slats):
    piece(pid, (cx, 9.45), block=[(int(cx - w / 2 + 0.05), 9), (int(cx + w / 2 - 0.05), 9)])
    rr = 9.45; seat_z = 0.36; d = 0.36
    for k in range(3):
        r0 = rr - d / 2 + k * d / 3
        put(0, bx(cx - w / 2, cx + w / 2, G(0, r0 + d / 3 - 0.02).y, G(0, r0 + 0.02).y, seat_z - 0.05, seat_z, bevel=0.01), C(col), 1.2)
    for k in range(3):
        z = 0.5 + k * 0.13
        put(0, xform(bx(-w / 2, w / 2, -0.025, 0.025, -0.045, 0.045, bevel=0.01), Matrix.Translation(G(cx, rr - d / 2 - 0.03, z)) @ Matrix.Rotation(math.radians(-10), 4, "X")), C(shade(col, 1.08)), 1.2)
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        for dr in (-d / 2 + 0.04, d / 2 - 0.04):
            put(0, bx(cx + x - 0.03, cx + x + 0.03, G(0, rr + dr).y - 0.03, G(0, rr + dr).y + 0.03, 0.0, seat_z - 0.05), C("#2f2620"), 1.0)
        put(0, bx(cx + x - 0.03, cx + x + 0.03, G(0, rr - d / 2 - 0.02).y - 0.03, G(0, rr - d / 2 - 0.02).y + 0.03, 0.0, 0.8), C("#2f2620"), 1.0)
        put(0, bx(cx + x - 0.035, cx + x + 0.035, G(0, rr + d / 2).y, G(0, rr - d / 2 - 0.03).y, 0.5, 0.54, bevel=0.008), C("#2f2620"), 1.0)
    put(0, bx(cx - w / 2 + 0.1, cx + w / 2 - 0.1, G(0, rr).y - 0.02, G(0, rr).y + 0.02, 0.12, 0.15), C("#2f2620"), 0.8)
    blob(cx + 0.05, rr + 0.02, w * 0.55, 0.26, 0.2)
az_bench("az-bench-a", 19.95, 1.6, "#4d3a2f", 7)
piece("az-chairs", (26.1, 9.5), block=[(25, 9), (26, 9)])
for cxr in (25.7, 26.35):
    rr = 9.4; RD = "#b8241f"
    for dx, dr in ((-0.19, -0.16), (0.19, -0.16), (-0.19, 0.16), (0.19, 0.16)):
        put(0, tube(G(cxr + dx * 1.08, rr + dr * 1.08, 0), G(cxr + dx, rr + dr, 0.37), 0.02, 0.02, segs=8), C(RD), 1.0)
    for dr in (-0.17, 0.17):
        put(0, bx(cxr - 0.23, cxr + 0.23, G(0, rr + dr).y - 0.02, G(0, rr + dr).y + 0.02, 0.33, 0.37), C(RD), 1.0)
    for sx in (-0.21, 0.21):
        put(0, bx(cxr + sx - 0.02, cxr + sx + 0.02, G(0, rr + 0.19).y, G(0, rr - 0.19).y, 0.33, 0.37), C(RD), 1.0)
    for q in range(4):
        r0 = rr - 0.19 + q * 0.1
        put(0, bx(cxr - 0.23, cxr + 0.23, G(0, r0 + 0.075).y, G(0, r0).y, 0.37, 0.4, bevel=0.008), C("#e2423a"), 1.0)
    for sx in (-0.21, 0.21):
        put(0, tube(G(cxr + sx, rr - 0.19, 0.35), G(cxr + sx, rr - 0.25, 0.92), 0.022, 0.022, segs=8), C(RD), 1.0)
    for j, z in enumerate((0.56, 0.68, 0.8)):
        put(0, xform(bx(-0.23, 0.23, -0.018, 0.018, -0.04, 0.04, bevel=0.008), Matrix.Translation(G(cxr, rr - 0.2 - 0.05 * (z - 0.35) / 0.57, z)) @ Matrix.Rotation(math.radians(-8), 4, "X")), C(RED), 1.1)
    put(0, xform(bx(-0.25, 0.25, -0.02, 0.02, -0.03, 0.03, bevel=0.01), Matrix.Translation(G(cxr, rr - 0.25, 0.92)) @ Matrix.Rotation(math.radians(-8), 4, "X")), C(RD), 1.1)
    blob(cxr + 0.04, rr + 0.04, 0.3, 0.22, 0.22)
FLW = ["#ffd36b", "#f0a030", "#ffe48a", "#f5c542", "#fff0b0", "#f47a5a", "#ffffff"]
for j, bxc in enumerate((21.55, 24.45)):
    piece(f"az-bed-{j}", (bxc, 9.55), block=[(int(bxc), 9)])
    rb_ = random.Random(21 + j * 13); w = 0.6; dr_ = 0.36; rr = 9.55
    put(0, ring(bxc, -rr * K, w + 0.03, D(dr_ + 0.03), 0.05, 0.05, n=32), C("#3a3a40"), 1.2)
    put(0, ellipsoid(G(bxc, rr, 0.02), (w, D(dr_), 0.06), segs=28, rings=6), C("#7a4a30"), 0)
    for k in range(60):
        a, q = rb_.uniform(0, 2 * math.pi), math.sqrt(rb_.uniform(0, 1)) * 0.92
        p = G(bxc + w * q * math.cos(a), rr + dr_ * q * math.sin(a), 0.024 + 0.06 * math.sqrt(max(0.0, 1 - q * q)))
        put(0, xform(box((0, 0, 0), (0.05, 0.03, 0.012)), Matrix.Translation(p) @ Matrix.Rotation(rb_.uniform(0, 3.14), 4, "Z")), C(rb_.choice(("#6a3e26", "#8a5536", "#74452b"))), 0)
    bushes = [(bxc - w * 0.6 + k * w * 0.4, rr - 0.12, 0.9) for k in range(4)] + [(bxc - w * 0.42 + k * w * 0.42, rr + 0.1, 1.0) for k in range(3)]
    for bxx, brr, s_ in bushes:
        for q in range(9):
            a = q * 2 * math.pi / 7 + rb_.uniform(-0.3, 0.3)
            off = (rb_.uniform(-0.03, 0.03), 0, 0.25 * s_) if q >= 7 else (0.13 * s_ * math.cos(a), 0.1 * s_ * math.sin(a), 0.15 * s_ + rb_.uniform(-0.02, 0.03))
            rad = rb_.uniform(0.09, 0.12) * s_
            put(0, ellipsoid(G(bxx, brr) + Vector(off), (rad, rad * 0.9, rad * 0.85), segs=10, rings=6), C(rb_.choice(("#4f8a4a", "#5f9e55", "#6aa95a", "#579448", "#67a657"))), 1.1)
    for k in range(20):
        a = k * 2.399; q = ((k * 7) % 11) / 11 * 0.75 + 0.15
        p = G(bxc + w * 0.88 * q * math.cos(a), rr + dr_ * 0.8 * q * math.sin(a), 0.0)
        hgt = rb_.uniform(0.3, 0.42); col = FLW[k % len(FLW)]; ph = rb_.uniform(0, 6.28)
        top = p + Vector((0, 0, hgt))
        put(0, tube(p + Vector((0, 0, 0.08)), top, 0.01, 0.008, segs=4), C("#3f7a35"), 0)
        for q2 in range(5):
            a2 = q2 * 2 * math.pi / 5 + ph
            put(0, ellipsoid(top + Vector((0.038 * math.cos(a2), 0.038 * math.sin(a2), 0.004)), (0.036, 0.026, 0.014), rot=(0, 0, math.degrees(a2)), segs=6, rings=3), C(col), 0.7)
        put(0, ellipsoid(top + Vector((0, 0, 0.014)), (0.021, 0.021, 0.014), segs=6, rings=3), C("#c06a1a" if col != "#ffffff" else "#f5c542"), 0)
    blob(bxc + 0.06, rr + 0.04, w * 1.05, 0.45, 0.18)

# ---------------------------------------------------------------- the market (west of the Action Zone)
MC, MF, MW = 7.6, 9.0, 8.4
piece("market", (MC, MF))
shadow(MC, MF + 0.1, 4.6, 0.35, 0.18)
walls("mk", MC, MF, 3.6, MW, 1.55, plaster="#f3e7cd", wains=0.0)
add("mkinside", box(G(MC, MF + 0.02, 0.16 + 0.75), (MW - 0.9, 0.05, 1.05)), "#ffe9a0", False)
add("mkshelf", box(G(MC, MF + 0.05, 0.16 + 1.0), (MW - 1.0, 0.08, 0.06)), "#8a5e38")
add("mkshelf2", box(G(MC, MF + 0.05, 0.16 + 0.62), (MW - 1.0, 0.08, 0.05)), "#8a5e38", False)
for k in range(9):
    add(f"jar{k}", ellipsoid(G(MC - (MW - 1.6) / 2 + k * (MW - 1.6) / 8, MF + 0.08, 0.16 + 1.13), (0.12, 0.08, 0.14), segs=10, rings=6),
        ("#6f9fd2", "#ffd36b", "#86c46c", "#b78ae0", "#f7f2e8")[k % 5])
for k in range(12):
    add(f"box{k}", box(G(MC - (MW - 1.6) / 2 + k * (MW - 1.6) / 11, MF + 0.08, 0.16 + 0.72), (0.18, 0.06, 0.16)), ("#c99a62", "#e8d3a6", "#b98a55")[k % 3], True, 0.8)
add("mkcounter", box(G(MC, MF + 0.25, 0.16 + 0.32), (MW - 0.8, D(0.35), 0.64)), "#a8743f")
for k in range(int((MW - 0.8) / 0.2)):
    add("mkcb", box(G(MC - (MW - 0.8) / 2 + 0.1 + k * 0.2, MF + 0.25 + 0.175 + 0.01, 0.16 + 0.32), (0.016, 0.02, 0.6)), "#8a5e38", False)
add("mkctop", box(G(MC, MF + 0.25, 0.16 + 0.66), (MW - 0.6, D(0.4), 0.06)), "#c99a62")
for k, gc in enumerate(("#86c46c", "#ffd36b", "#6f9fd2", "#f7f2e8", "#b78ae0", "#f59a3c", "#86c46c")):
    x = -2.7 + k * 0.9
    add(f"bk{k}", tube(G(MC + x, MF + 0.25, 0.16 + 0.69), G(MC + x, MF + 0.25, 0.16 + 0.84), 0.22, 0.25, segs=12), "#c19159")
    for j in range(3):
        add(f"bkw{k}", tube(G(MC + x, MF + 0.25, 0.16 + 0.71 + j * 0.05), G(MC + x, MF + 0.25, 0.16 + 0.725 + j * 0.05), 0.226 + j * 0.01, 0.226 + j * 0.01, segs=12), "#a8743f", False)
    for j in range(5):
        a = j * 1.3
        add(f"gd{k}", ellipsoid(G(MC + x + 0.09 * math.cos(a), MF + 0.25 + 0.05 * math.sin(a), 0.16 + 0.9 + 0.02 * (j % 2)), (0.08, 0.07, 0.07), segs=8, rings=5), shade(gc, (1.0, 0.92, 1.06)[j % 3]), j == 0)
n = 10; aw = (MW + 0.2) / n
for k in range(n):
    add(f"aw{k}", box(G(MC - (MW + 0.2) / 2 + aw * (k + 0.5), MF + 0.35, 0.16 + 1.55 - 0.05), (aw, D(0.6), 0.06), rot=(-22, 0, 0)), "#3f9a7a" if k % 2 == 0 else "#fbf3df")
    add(f"awsc{k}", ellipsoid(G(MC - (MW + 0.2) / 2 + aw * (k + 0.5), MF + 0.62, 0.16 + 1.33), (aw / 2 - 0.02, 0.04, 0.08), segs=12, rings=4), "#3f9a7a" if k % 2 == 0 else "#fbf3df", False)
add("awedge", box(G(MC, MF + 0.6, 0.16 + 1.35), (MW + 0.2, 0.05, 0.12)), "#2f7a60")
hip_roof("mkroof", MC, MF, MF - 3.6, 1.73, MW, 0.85, "#6f8f6a", ox=0.35, oy=0.3, inset=0.7)
for x, s in ((-MW / 2 - 0.15, 0.45), (-MW / 2 + 0.35, 0.35), (MW / 2 + 0.1, 0.42)):
    add(f"cr{x}", box(G(MC + x, MF + 0.55, s / 2), (s, D(s), s), bevel=0.015), "#b98a55")
    for j in range(3): add(f"crs{x}", box(G(MC + x, MF + 0.55 + s / 2 / K * 1.0 + 0.0, 0.06 + j * s / 3), (s + 0.01, 0.02, 0.02)), "#8a5e38", False)
noren("mknoren", MC, MF - 0.05, 1.5, 1.6, "#3f9a7a", n=3)
META["market"]["block"] = sorted({(int(MC + x), 9) for x in (-MW / 2 - 0.15, -MW / 2 + 0.35, MW / 2 + 0.1)})

# ---------------------------------------------------------------- the empty lot (stages 1-4) and the Hall of Masters (stage 5+)
LC, LF = 38.0, 8.85
piece("lot", (LC, LF), until=5)
for k in range(37):
    x = LC - 4.5 + k * 0.25
    add(f"fen{k}", tube(G(x, LF, 0), G(x, LF, 0.75), 0.05, 0.05, segs=8), ("#a8b86a", "#97a85c")[k % 2], k % 3 == 0)
    if k % 4 == 0:
        for zz in (0.3, 0.62): add("tie", tube(G(x - 0.02, LF + 0.03, zz - 0.012), G(x + 0.27, LF + 0.03, zz + 0.012), 0.012, 0.012, segs=4), "#c9a86a", False)
for zz in (0.25, 0.6): add(f"fenr{zz}", box(G(LC, LF + 0.04, zz), (9.2, 0.05, 0.06)), "#6b4428")
for k in range(5):
    add(f"lum{k}", box(G(LC - 2.5, LF - 1.5, 0.12 + k * 0.2), (2.0 - k * 0.15, D(0.8), 0.18), bevel=0.012), ("#c99a62", "#b98a55")[k % 2])
for k in range(3):
    add(f"stn{k}", box(G(LC + 1.5 + k * 0.7, LF - 1.8, 0.2), (0.6, D(0.5), 0.4), bevel=0.05), "#b7bacd")
add("signp", tube(G(LC + 3.0, LF + 0.15, 0), G(LC + 3.0, LF + 0.15, 1.1), 0.05, 0.05), "#6b4428")
add("signb", box(G(LC + 3.0, LF + 0.2, 1.05), (0.9, 0.05, 0.5), bevel=0.01), "#e8d3a6")
add("signmark", ellipsoid(G(LC + 3.0, LF + 0.24, 1.05), (0.12, 0.02, 0.12), segs=10, rings=4), "#d9a441", False)

piece("hall", (LC, 9.0), stage=5)
shadow(LC, 9.1, 5.0, 0.35, 0.18)
add("hbase", box(G(LC, 7.0, 0.2), (9.0, D(4.2), 0.4)), "#a9adc4")
for k in range(18):   # the platform's stone face: blocks in two courses
    for j in range(2):
        x0 = LC - 4.5 + k * 0.5 + (0.25 if j else 0)
        if x0 + 0.5 > LC + 4.5 + 0.01: continue
        add("hblk", bx(x0 + 0.015, min(x0 + 0.5, LC + 4.5) - 0.015, -(9.1) * K - 0.03, -(9.1) * K + 0.02, 0.01 + j * 0.2, 0.19 + j * 0.2, bevel=0.01), ("#a9adc4", "#b4b7cc", "#9ea2b8")[(k + j) % 3], False)
for k in range(12):   # slabs on the platform in front of the wall
    for j, (q0, q1) in enumerate(((8.42, 8.76), (8.77, 9.08))):
        x0 = LC - 4.45 + k * 0.74 + (0.37 if j else 0); x1 = min(x0 + 0.74, LC + 4.45)
        if x0 < LC + 4.45 - 0.1: stone(corner_cut(max(x0, LC - 4.45) + 0.015, x1 - 0.015, q0, q1), 0.03, shade("#c4c7d6", rnd.uniform(0.94, 1.05)))
add("hstep", box(G(LC, 9.0, 0.1), (3.0, D(0.5), 0.2), bevel=0.015), "#cfc8ba", False)
add("hstep2", box(G(LC, 8.85, 0.3), (2.6, D(0.3), 0.2), bevel=0.015), "#d6cfc1", False)
add("hwall", box(G(LC, 6.8, 0.4 + 0.85), (7.4, D(3.2), 1.7)), "#f3ead6")
for x in (-2.8, -1.4, 0.0, 1.4, 2.8):   # plaster panels with wood frames between the pillars
    pass
add("hrail", bx(LC - 3.7, LC + 3.7, -8.4 * K - 0.06, -8.4 * K, 1.0, 1.06), "#6b4428", True, 0.8)
add("hwain", bx(LC - 3.7, LC + 3.7, -8.4 * K - 0.03, -8.4 * K, 0.4, 0.7), "#7a5232", False)
for k in range(37):
    add("hwb", bx(LC - 3.7 + k * 0.2, LC - 3.7 + k * 0.2 + 0.015, -8.4 * K - 0.04, -8.4 * K, 0.4, 0.7), "#5f3f26", False)
for x in (-3.5, -2.1, -0.7, 0.7, 2.1, 3.5):
    add(f"hpil{x}", tube(G(LC + x, 8.6, 0.4), G(LC + x, 8.6, 2.15), 0.11, 0.11), "#b8322a")
    add(f"hpilb{x}", tube(G(LC + x, 8.6, 0.4), G(LC + x, 8.6, 0.52), 0.15, 0.14, segs=10), "#2c2a33", True, 1.0)
    add(f"hpilc{x}", box(G(LC + x, 8.6, 2.08), (0.3, 0.3, 0.1)), "#2c2a33", True, 1.0)
add("hdoor", box(G(LC, 8.42, 0.4 + 0.65), (1.4, 0.05, 1.3)), "#4a3020")
for j in range(6): add("hdoorp", box(G(LC - 0.58 + j * 0.233, 8.44, 0.4 + 0.65), (0.02, 0.02, 1.25)), "#2e1d12", False)
add("hdoorring", ellipsoid(G(LC, 8.46, 1.05), (0.08, 0.02, 0.08), segs=10, rings=4), "#ffd36b", False)
for x in (-2.8, -1.4, 1.4, 2.8):
    add(f"hwin{x}", box(G(LC + x, 8.425, 1.2), (0.7, 0.04, 0.6)), "#ffe9a0", False)
    add(f"hwframe{x}", bx(LC + x - 0.4, LC + x + 0.4, -8.42 * K - 0.02, -8.4 * K, 0.85, 1.55), "#6b4428", True, 0.9)
    for j in range(4): add(f"hwbar{x}", box(G(LC + x - 0.27 + j * 0.18, 8.45, 1.2), (0.025, 0.02, 0.6)), "#6b4428", False)
add("hbeam", box(G(LC, 8.6, 2.15), (7.8, 0.16, 0.16)), "#2c2a33")
for j in range(12): add("hbrk", box(G(LC - 3.6 + j * 0.655, 8.6, 2.28), (0.16, 0.2, 0.12)), "#b8322a", True, 0.9)
hip_roof("hroof", LC, 8.9, 4.9, 2.2, 8.6, 1.3, "#3d4766", ox=0.6, oy=0.3, inset=1.2, ridge="#ffd36b")
add("hplaque", box(G(LC, 8.75, 1.9), (1.3, 0.06, 0.32)), "#2c2a33")
add("hplaquerim", box(G(LC, 8.72, 1.9), (1.45, 0.04, 0.44)), "#ffd36b", False)

# ---------------------------------------------------------------- My Dojo (the student's own home dojo, east side)
HC, HF, HW = 38.5, 20.0, 7.0
piece("my-dojo", (HC, HF))
shadow(HC, HF + 0.1, 3.9, 0.35, 0.18)
walls("md", HC, HF, 4.4, HW, 1.6, posts=[-3.42, -1.75, -0.62, 0.62, 1.75, 3.42], wains=0.18, gaps=[(HC - 0.62, HC + 0.62)])
for x in (-2.6, 2.6): shoji(f"mds{x}", HC + x, HF, 0.45, 1.3, 1.05, n=2)
add("mddoor", box(G(HC, HF + 0.02, 0.16 + 0.62), (1.15, 0.06, 1.24)), "#4a3020")
add("mdshoji", box(G(HC - 0.28, HF + 0.05, 0.16 + 0.6), (0.48, 0.04, 1.12)), "#fbf3df")
for j in range(1, 4): add("mdshojil", box(G(HC - 0.28, HF + 0.07, 0.16 + 0.6 - 0.56 + j * 0.28), (0.48, 0.02, 0.02)), "#8a5e38", False)
add("mdshojiv", box(G(HC - 0.28, HF + 0.07, 0.16 + 0.6), (0.02, 0.02, 1.12)), "#8a5e38", False)
add("mdglow", box(G(HC + 0.26, HF + 0.04, 0.16 + 0.6), (0.52, 0.03, 1.12)), "#ffe9a0", False)
noren("mdnoren", HC, HF, 1.3, 1.25, "#3f9a7a", n=3)
hip_roof("mdroof", HC, HF + 0.05, HF - 4.4, 1.78, HW, 1.0, "#5f6f92", ox=0.45, oy=0.4, inset=0.9)
for x in (-0.95, 0.95):
    add(f"mdlp{x}", tube(G(HC + x, HF + 0.3, 0), G(HC + x, HF + 0.3, 0.8), 0.04, 0.04), "#6b4428")
    add(f"mdln{x}", ellipsoid(G(HC + x, HF + 0.3, 0.98), (0.16, 0.16, 0.21), segs=12, rings=8), "#fff6c8")
    for zz in (0.8, 1.17): add(f"mdlc{x}", tube(G(HC + x, HF + 0.3, zz - 0.02), G(HC + x, HF + 0.3, zz + 0.02), 0.09, 0.09, segs=10), "#2c2a33", False)
META["my-dojo"]["block"] = cells(35, 41, 15, 19)

# shrubs by the door (stage 1) that become flower planters (stage 2)
for k, c in enumerate((35.8, 41.2)):
    piece(f"shrub-{k}", (c, 20.7), until=2, block=[(c, 20.7)])
    shadow(c, 20.7, 0.55, 0.25)
    rs = random.Random(70 + k)
    for q in range(9):
        a = q * 2 * math.pi / 7
        off = (0, 0, 0.5) if q >= 7 else (0.3 * math.cos(a), 0.18 * math.sin(a), 0.3)
        add("sh", ellipsoid(G(c, 20.7) + Vector(off), (0.26, 0.22, 0.22), segs=10, rings=6), rs.choice(("#5f9e55", "#4f8a4a", "#6aa95a")), True, 1.1)
    piece(f"flowers-{k}", (c, 20.7), stage=2, block=[(c, 20.7)])
    shadow(c, 20.7, 0.7, 0.3)
    add("box", box(G(c, 20.7, 0.17), (1.3, D(0.55), 0.34), bevel=0.04), "#7a5232")
    for j in range(7): add("boxb", box(G(c - 0.6 + j * 0.2, 20.7 + 0.28, 0.17), (0.015, 0.02, 0.3)), "#5f3f26", False)
    add("soil", box(G(c, 20.7, 0.35), (1.15, D(0.45), 0.04)), "#4f8a4a", False)
    for j, fc in enumerate(("#ffd36b", "#f6c3d6", "#6f9fd2", "#fbf3df", "#ffd36b", "#f6c3d6")):
        p = G(c - 0.45 + j * 0.18, 20.7 + (0.1 if j % 2 else -0.1), 0.45)
        add("lf", ellipsoid(p - Vector((0, 0, 0.06)), (0.1, 0.08, 0.05), segs=8, rings=4), "#5f9e55", False)
        for q in range(5):
            a = q * 2 * math.pi / 5
            add(f"fl{j}", ellipsoid(p + Vector((0.04 * math.cos(a), 0.04 * math.sin(a), 0)), (0.04, 0.03, 0.018), segs=6, rings=3), fc, False)
        add("flc", ellipsoid(p + Vector((0, 0, 0.012)), (0.022, 0.022, 0.015), segs=6, rings=3), "#f0a030", False)

# ---------------------------------------------------------------- the plaza: statue, sakura in stone planters, benches, gate
SC, SR = 23.0, 19.0
def statue(pid, gold, stage=1, until=None):
    piece(pid, (SC, SR + 1.2), stage=stage, until=until, sort=SR + 1.0, block=cells(22, 23, 18, 19))
    shadow(SC, SR, 1.5, 0.75, 0.2)
    add("pl0", tube(G(SC, SR, 0), G(SC, SR, 0.22), 1.25, 1.25, segs=28, sy=K * 0.85), "#a9adc4")
    add("pl0b", tube(G(SC, SR, 0.2), G(SC, SR, 0.26), 1.29, 1.29, segs=28, sy=K * 0.85), "#b7bacd", True, 1.0)
    add("pl1", tube(G(SC, SR, 0.22), G(SC, SR, 0.85), 0.8, 0.72, segs=24, sy=K * 0.85), "#cfc8ba")
    for j in range(12):   # carved panels round the pedestal
        a = -math.pi / 2 + (j - 5.5) * 0.2
        if math.sin(a) > -0.3: continue
        add("plpanel", box(G(SC + 0.77 * math.cos(a), SR - 0.77 * math.sin(a) * 0.85, 0.54), (0.1, 0.02, 0.44), rot=(0, 0, math.degrees(a) + 90)), "#bdb6a6", False)
    add("pl2", tube(G(SC, SR, 0.85), G(SC, SR, 0.98), 0.86, 0.86, segs=24, sy=K * 0.85), "#ffd36b" if gold else "#e6dfcf")
    add("star", ellipsoid(G(SC, SR + 0.66, 0.55), (0.17, 0.04, 0.17), segs=5, rings=2, rot=(90, 0, 0)), "#ffd36b")
    BR = "#f2c94c" if gold else "#d9b864"; zf = 0.98; S_ = 1.55
    def P(x, rr, zz): return G(SC + x * S_, SR + rr * S_, zf + zz * S_)
    add("s_legL", tube(P(-0.14, 0, 0.02), P(-0.13, 0, 0.62), 0.09 * S_, 0.1 * S_), BR)
    add("s_legR", tube(P(0.14, 0, 0.02), P(0.13, 0, 0.62), 0.09 * S_, 0.1 * S_), BR)
    add("s_feet", box(P(0, -0.04, 0.03), (0.6 * S_, 0.22 * S_ * K, 0.06 * S_)), BR)
    add("s_body", ellipsoid(P(0, 0, 0.92), (0.27 * S_, 0.18 * S_ * K, 0.36 * S_), segs=16, rings=10), BR)
    add("s_belt", tube(P(0, 0, 0.66), P(0, 0, 0.72), 0.25 * S_, 0.25 * S_, segs=16, sy=0.7 * K), "#2c2a33" if gold else "#f2e6b8")
    add("s_head", ellipsoid(P(0, 0, 1.42), (0.17 * S_, 0.15 * S_ * K, 0.18 * S_), segs=16, rings=10), BR)
    for sx in (-1, 1):
        add(f"s_arm{sx}", tube(P(sx * 0.27, 0, 1.12), P(sx * 0.2, -0.12, 0.72), 0.06 * S_, 0.06 * S_), BR)
        add(f"s_fist{sx}", ellipsoid(P(sx * 0.17, -0.16, 0.7), (0.07 * S_, 0.07 * S_, 0.07 * S_)), BR)
    add("s_shine", ellipsoid(P(-0.12, -0.14, 1.05), (0.05 * S_, 0.02, 0.12 * S_)), "#fff1c4", False)
    if gold:
        add_a("halo", ellipsoid(P(0, 0.2, 1.0), (0.62 * S_, 0.05, 0.8 * S_), segs=24, rings=10), "#fff6c8", 0.18)
        for k in range(8):
            a = 2 * math.pi * k / 8
            add(f"spk{k}", ellipsoid(P(math.cos(a) * 0.75, 0.3, 1.0 + math.sin(a) * 0.85), (0.06, 0.02, 0.06), segs=6, rings=4), "#fff6c8", False)
statue("statue", False, until=10)
statue("statue-gold", True, stage=10)

for k, (c, r) in enumerate(((17.5, 16.5), (28.5, 16.5), (17.5, 22.5), (28.5, 22.5))):
    sakura(f"plaza-sakura-{k}", c, r, s=1.25, planter=True)
for k, (c, r) in enumerate(((17.5, 24.4), (28.5, 24.4))):
    bench(f"plaza-bench-{k}", c, r)

def torii(pid, red, stage=1, until=None):
    TC_, TR_ = 23.0, 25.5
    piece(pid, (TC_, TR_), stage=stage, until=until, block=[(20, 25), (25, 25)])
    post = "#c8553d" if red else "#9a6a40"; top = "#2c2a33" if red else "#6b4428"
    for x in (-2.45, 2.45):
        shadow(TC_ + x, TR_, 0.35, 0.18)
        add(f"post{x}", tube(G(TC_ + x, TR_, 0), G(TC_ + x * 0.96, TR_, 2.6), 0.16, 0.13, segs=14), post)
        add(f"foot{x}", tube(G(TC_ + x, TR_, 0), G(TC_ + x, TR_, 0.3), 0.21, 0.21, segs=14), top)
        add(f"footb{x}", tube(G(TC_ + x, TR_, 0), G(TC_ + x, TR_, 0.06), 0.26, 0.26, segs=14), "#a9adc4", True, 1.0)
    add("nuki", box(G(TC_, TR_, 2.05), (5.6, 0.18, 0.18)), post)
    add("shimaki", box(G(TC_, TR_, 2.62), (6.0, 0.22, 0.2)), post)
    for k in range(9):
        t = (k - 4) / 4
        add(f"kasa{k}", box(G(TC_ + t * 3.3, TR_, 2.84 + 0.18 * t * t), (0.78, 0.3, 0.16), rot=(0, -math.degrees(math.atan(0.36 * t / 3.3 * 4)) * 0.6, 0)), top)
    add("gaku", box(G(TC_, TR_ + 0.1, 2.33), (0.42, 0.06, 0.5)), top)
    add("gakurim", box(G(TC_, TR_ + 0.08, 2.33), (0.52, 0.04, 0.6)), "#ffd36b" if red else "#c99a62", False)
torii("torii", False, until=4)
torii("torii-red", True, stage=4)

for k, (c, r) in enumerate(((20.5, 27.6), (25.5, 27.6), (14.3, 9.5), (32.3, 9.5), (44.2, 9.5))):
    stone_lantern(f"toro-{k}", c, r, False, until=7)
    stone_lantern(f"toro-lit-{k}", c, r, True, stage=7)
stone_lantern("pond-lantern", 34.6, 25.4, True, stage=7, s=0.85)

for k, c in enumerate((3.0, 12.2, 17.6, 28.4, 33.4, 42.6)):
    lantern_pole(f"lantern-{k}", c, 9.4)

def rock_group(pid, rx, ry, sz):
    blk = [(c, r) for c in range(int(rx - 0.9 * sz), int(rx + 0.9 * sz) + 1) for r in range(int(ry - 0.45 * sz), int(ry + 0.45 * sz) + 1)]
    piece(pid, (rx, ry + 0.3 * sz), sort=ry + 0.3 * sz, block=blk)
    shadow(rx, ry + 0.15, 0.9 * sz, 0.4 * sz)
    for k, (dx, dy, w, h, col) in enumerate(((0.0, 0.0, 0.62, 0.95, "#8e92ab"), (-0.62, 0.18, 0.38, 0.5, "#a3a7bd"), (0.55, 0.22, 0.32, 0.38, "#7d8199"))):
        rr = random.Random(900 + k + int(rx * 10))
        bm = ellipsoid(G(rx + dx * sz, ry + dy * sz, h * sz * 0.45), (w * sz, D(w * sz * 0.55), h * sz * 0.55), segs=9, rings=6, rot=(0, 8 * (k - 1), 18 * k))
        for v in bm.verts: v.co += Vector((rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), rr.uniform(-0.04, 0.04))) * sz
        add(f"rock{k}", bm, col)
        add(f"rockhi{k}", ellipsoid(G(rx + dx * sz - 0.12 * w * sz, ry + dy * sz + 0.05, h * sz * 0.72), (w * sz * 0.5, D(w * sz * 0.25), h * sz * 0.18), segs=8, rings=4), "#b7bacd", False)
        add(f"rockmoss{k}", ellipsoid(G(rx + dx * sz + 0.1 * w * sz, ry + dy * sz, h * sz * 0.95), (w * sz * 0.45, D(w * sz * 0.3), 0.06), segs=8, rings=4), "#6fae5a", False)
for g, (rx, ry, sz) in enumerate(ROCKS):
    rock_group(f"rock-{g}", rx, ry, sz)
piece("basin", (11.4, 23.2), stage=3, block=[(11, 23), (11, 22)])
shadow(11.4, 23.2, 0.55, 0.28)
add("bowl", tube(G(11.4, 23.2, 0), G(11.4, 23.2, 0.38), 0.42, 0.36, segs=14, sy=0.7), "#a9adc4")
add("bowlrim", tube(G(11.4, 23.2, 0.34), G(11.4, 23.2, 0.4), 0.37, 0.37, segs=14, sy=0.7), "#b7bacd", True, 1.0)
add("water", tube(G(11.4, 23.2, 0.36), G(11.4, 23.2, 0.405), 0.27, 0.27, segs=14, sy=0.7), "#7cc4e4", False)
add("spout", tube(G(11.95, 22.75, 0.75), G(11.55, 23.1, 0.5), 0.05, 0.05, segs=8), "#8cbc5a")
add("spoutpost", tube(G(12.0, 22.7, 0), G(12.0, 22.7, 0.8), 0.07, 0.07, segs=8), "#7fae4f")
add("ladle", tube(G(11.15, 23.15, 0.4), G(11.65, 23.0, 0.42), 0.02, 0.02, segs=6), "#c99a62", False)
for k in range(3): add(f"bstone{k}", ellipsoid(G(10.8 + k * 0.55, 23.75, 0.06), (0.25, D(0.16), 0.08), segs=8, rings=4), "#b7bacd")
stone_lantern("toro-5", 3.1, 21.2, False, until=7)
stone_lantern("toro-lit-5", 3.1, 21.2, True, stage=7)
piece("maple", (3.3, 16.9), stage=6, block=[(3, 16)])
shadow(3.3, 16.9, 1.0, 0.5)
add("trunk", tube(G(3.3, 16.9, 0), G(3.2, 16.9, 1.0), 0.13, 0.08), "#6b4428")
for k, (dx, dr, z, sx, sz_, col) in enumerate(((0, 0, 1.5, 0.95, 0.65, "#d9532b"), (-0.5, 0.1, 1.3, 0.55, 0.45, "#e8772e"), (0.55, 0.12, 1.35, 0.55, 0.45, "#c8402a"), (-0.1, 0.25, 1.9, 0.55, 0.4, "#f0a030"))):
    add(f"leaf{k}", ellipsoid(G(3.3 + dx, 16.9 + dr, z), (sx, 0.5, sz_), segs=14, rings=8), col, k < 3)
piece("mook-jong", (5.5, 25.6), stage=9, block=[(5, 25)])
shadow(5.5, 25.6, 0.5, 0.22)
for x in (-0.55, 0.55): add(f"frame{x}", tube(G(5.5 + x, 25.6, 0), G(5.5 + x, 25.6, 1.4), 0.05, 0.05), "#6b4428")
add("rail", box(G(5.5, 25.6, 1.15), (1.2, 0.07, 0.07)), "#6b4428")
add("body", tube(G(5.5, 25.5, 0.2), G(5.5, 25.5, 1.55), 0.17, 0.17, segs=14), "#a8743f")
for j in range(5): add("bodyring", tube(G(5.5, 25.5, 0.3 + j * 0.28), G(5.5, 25.5, 0.31 + j * 0.28), 0.172, 0.172, segs=14), "#8a5e38", False)
for k, (zz, ang) in enumerate(((1.25, 20), (1.25, -20), (0.85, 0))):
    add(f"arm{k}", box(G(5.5 + math.sin(math.radians(ang)) * 0.2, 25.75, zz), (0.07, D(0.45), 0.07), rot=(0, 0, ang)), "#8a5e38")
add("leg", box(G(5.5, 25.75, 0.4), (0.08, D(0.5), 0.08), rot=(25, 0, 0)), "#8a5e38")

for k, (c, r) in enumerate(((15.4, 18.0), (15.4, 21.0), (30.6, 18.0), (30.6, 21.0))):
    nobori(f"plaza-banner-{k}", c, r, ("#3a6ea5", "#3f9a7a", "#7b5cc4", "#d9a441")[k], stage=4)

GREEN = [(1.6, 15.6, 1.1), (13.6, 23.6, 1.0), (31.6, 27.4, 1.1), (14.4, 27.6, 1.0), (44.0, 23.4, 1.0), (32.6, 15.4, 0.9)]
for k, (c, r, s) in enumerate(GREEN):
    tree(f"tree-{k}", c, r, s, until=6)
    sakura(f"tree-sakura-{k}", c, r, s * 1.2, stage=6)
pine("pine-0", 2.4, 27.2, 1.15)
pine("pine-1", 44.0, 28.2, 1.0)
pine("pine-2", 11.6, 28.0, 0.9)
bamboo("bamboo-sw", 8.6, 28.4, 14, block=cells(7, 10, 27, 28))
bamboo("bamboo-md", 43.7, 19.6, 8, block=[(43, 18), (43, 19), (44, 18), (44, 19)])

piece("taiko", (23.0, 28.6), stage=8, block=cells(22, 24, 28, 28))
shadow(23.0, 28.6, 1.6, 0.4)
add("deck", box(G(23.0, 28.3, 0.1), (2.8, D(0.9), 0.2)), "#c99a62")
for j in range(14): add("deckb", box(G(23.0 - 1.35 + j * 0.2, 28.3 + 0.45, 0.1), (0.015, 0.02, 0.18)), "#a8743f", False)
for x in (-1.25, 1.25):
    add(f"post{x}", box(G(23 + x, 28.55, 1.1), (0.14, 0.14, 2.0)), "#b8322a")
    add(f"postb{x}", box(G(23 + x, 28.55, 0.25), (0.2, 0.2, 0.1)), "#2c2a33", True, 0.9)
add("tbeam", box(G(23.0, 28.6, 1.98), (2.7, 0.12, 0.12)), "#8a2a22", True, 1.0)
hip_roof("troof", 23.0, 28.75, 27.9, 2.05, 2.7, 0.55, "#2f3447", ox=0.35, oy=0.2, inset=0.4, ridge="#d9a441")
add("stand", box(G(23.0, 28.4, 0.45), (0.9, D(0.4), 0.5)), "#6b4428")
add("drum", tube(G(23.0, 28.45, 0.7), G(23.0, 28.45, 1.5), 0.48, 0.48, segs=24, sy=0.75), "#a8743f")
for zz in (0.78, 1.42):
    for j in range(10):
        a = -math.pi / 2 + (j - 4.5) * 0.25
        add("tack", ellipsoid((23.0 + 0.49 * math.cos(a), -28.45 * K + 0.49 * 0.75 * math.sin(a), zz), (0.025, 0.025, 0.025), segs=6, rings=4), "#ffd36b", False)
add("skin", tube(G(23.0, 28.62, 0.7), G(23.0, 28.62, 1.5), 0.42, 0.42, segs=24, sy=0.05), "#f3e7cd", False)
add("tomoe", ellipsoid(G(23.0, 28.66, 1.1), (0.16, 0.02, 0.16), segs=12, rings=4), "#b8322a", False)

# koi and lily pads (stage 3, flat on the water)
piece("koi", (PC, PR), stage=3, flat=True)
for k, (x, rr) in enumerate(((-2.6, -0.6), (-1.0, 0.7), (1.4, -0.9), (2.7, 0.4), (0.2, 1.1))):
    a0 = k * 1.7; pts = []
    for j in range(15):
        a = a0 + 0.45 + (2 * math.pi - 0.9) * j / 14
        pts.append(G(PC + x + 0.32 * math.cos(a), PR + rr + 0.24 * math.sin(a)))
    pts.append(G(PC + x, PR + rr))
    add(f"lily{k}", prism_z([(p.x, p.y) for p in pts], 0.024, 0.034), "#5fa65a", True, 0.7)
    for j in range(4):
        a = a0 + 0.9 + j * 1.3
        add("lilyv", seg_box(G(PC + x, PR + rr, 0.035), G(PC + x + 0.26 * math.cos(a), PR + rr + 0.19 * math.sin(a), 0.035), 0.012, 0.004), "#4f8a4a", False)
    fc = ("#fbf3df", "#f6c3d6")[k % 2]
    for j in range(7):
        a = j * 2 * math.pi / 7
        add(f"lilyf{k}", ellipsoid(G(PC + x + 0.06 + 0.06 * math.cos(a), PR + rr + 0.04 * math.sin(a), 0.08), (0.06, 0.03, 0.03), rot=(0, -40, math.degrees(a)), segs=6, rings=3), fc, False)
    add(f"lilyc{k}", ellipsoid(G(PC + x + 0.06, PR + rr, 0.08), (0.03, 0.03, 0.025), segs=6, rings=3), "#ffd36b", False)
for k, (x, rr, col) in enumerate(((-1.8, 0.2, "#f59a3c"), (-0.6, -0.5, "#fbf3df"), (0.9, 0.3, "#f59a3c"), (2.0, -0.2, "#ffd36b"), (-0.2, 0.8, "#f59a3c"))):
    add(f"koi{k}", ellipsoid(G(PC + x, PR + rr, 0.015), (0.22, D(0.08), 0.003), segs=10, rings=4), col, False)
    add(f"koit{k}", ellipsoid(G(PC + x - 0.26, PR + rr, 0.015), (0.08, D(0.07), 0.002), segs=6, rings=3), col, False)
    if k % 2 == 0: add(f"koisp{k}", ellipsoid(G(PC + x + 0.06, PR + rr, 0.0175), (0.06, D(0.04), 0.001), segs=6, rings=3), "#e0402a", False)
    add_a(f"koiw{k}", ellipsoid(G(PC + x - 0.1, PR + rr, 0.0225), (0.3, D(0.1), 0.0004), segs=10, rings=3), "#9bd8f0", 0.3)

# fallen petals (stage 6, flat) on the plaza and the garden
piece("petals", (23.0, 20.0), stage=6, flat=True)
for k in range(160):
    c, r = random.choice(((random.uniform(15.5, 30.5), random.uniform(14.3, 25)), (random.uniform(20.3, 25.7), random.uniform(25.5, 29))))
    add(f"p{k}", ellipsoid(G(c, r, 0.07), (0.07, D(0.045), 0.01), segs=6, rings=3, rot=(0, 0, random.uniform(0, 180))), random.choice(("#f6c3d6", "#fbdbe6", "#f2b0c8")), False)

# the plaza's gold inlay ring (stage 10, flat): set into the dark band of the round centre
piece("gold-ring", (23.0, 19.0), stage=10, flat=True)
for k in range(48):
    a = 2 * math.pi * k / 48
    add(f"g{k}", box(G(23 + 2.85 * math.cos(a), 19.0 + 2.85 * math.sin(a), 0.06), (0.36, D(0.12), 0.02), rot=(0, 0, -math.degrees(a) + 90)), "#ffd36b", False)

# the south wall, in three pieces so the hero walks behind it
for k in range(3):
    c0 = k * COLS / 3; c1 = (k + 1) * COLS / 3
    piece(f"swall-{k}", ((c0 + c1) / 2, 29.6), sort=29.2)
    yc = -29.65 * K; dp = D(0.3)
    add("base", bx(c0 - 0.01, c1 + 0.01, yc - dp / 2 - 0.05, yc + dp / 2, 0.0, 0.14), "#a9adc4", True, 1.0)
    add("wall", bx(c0 - 0.01, c1 + 0.01, yc - dp / 2, yc + dp / 2, 0.14, 0.8), "#efe3c6", True, 1.2)
    for j in range(5):
        xx = c0 + 0.1 + j * (c1 - c0 - 0.2) / 4
        add("post", bx(xx - 0.07, xx + 0.07, yc - dp / 2 - 0.05, yc + dp / 2, 0.14, 0.8), "#7a5232", True, 1.0)
    wall_cap("cap", c0 - 0.04, c1 + 0.04, 29.65, 0.8, 0.5)

# ---------------------------------------------------------------- the palm beside the real dojo (entrance scene only)
# Rendered with the town's Action Zone pieces but not part of the town itself: place "outside" keeps it out of the
# town's walk file and drawing (the entrance has its own animated palm now, azo-palm).
PX, PY = 28.4, 9.4
piece("az-palm", (PX, PY), sort=PY, block=[])
META["az-palm"]["place"] = "outside"
shadow(PX + 0.3, PY, 0.9, 0.35)
add("mound", ellipsoid(G(PX, PY, 0.0), (0.42, D(0.24), 0.1), segs=16, rings=5), "#7a5a3a")
segs_ = 16; H_ = 2.55; bend = 0.45
def trunk_pt(t): return (PX + bend * t * t, PY, H_ * t)
for k in range(segs_):
    t0, t1 = k / segs_, (k + 1) / segs_
    x0, _, z0 = trunk_pt(t0); x1, _, z1 = trunk_pt(t1)
    r0 = 0.17 - 0.06 * t0; r1 = 0.17 - 0.06 * t1
    add(f"tr{k}", tube(G(x0, PY, z0), G(x1, PY, z1), r0, r1 * 0.92, segs=12), ("#8a6440", "#7a5634")[k % 2])
    add(f"trr{k}", tube(G(x1, PY + 0.01, z1 - 0.03), G(x1, PY + 0.01, z1 + 0.01), r1 + 0.02, r1 + 0.02, segs=12), "#a07a50", False)
cx_, _, cz_ = trunk_pt(1.0)
for k, (dx, dz) in enumerate(((-0.1, -0.12), (0.1, -0.14), (0.0, -0.22), (0.16, -0.05))):
    add(f"nut{k}", ellipsoid(G(cx_ + dx, PY + 0.12, cz_ + dz), (0.1, 0.1, 0.11), segs=12, rings=8), ("#6b4a2a", "#7a5634")[k % 2])
add("crown", ellipsoid(G(cx_, PY, cz_ + 0.05), (0.2, 0.2, 0.16), segs=12, rings=8), "#5f8a3a")
FR = 11
for f in range(FR):
    a = 2 * math.pi * f / FR + 0.2
    dx, dy = math.cos(a), math.sin(a) * 0.55
    L_ = 1.35 + 0.15 * ((f * 7) % 3) / 2
    back = dy < -0.2
    col_rib = "#4f7a30" if back else "#5f8a3a"
    cols = ("#4f8a4a", "#5f9e55") if back else ("#6fae5a", "#86c46c")
    pts = []
    for k in range(9):
        t = k / 8
        pts.append((cx_ + dx * L_ * t, PY - dy * L_ * t, cz_ + 0.18 + 0.45 * t - 1.05 * t * t))
    for k in range(8):
        (x0, y0, z0), (x1, y1, z1) = pts[k], pts[k + 1]
        add(f"rib{f}_{k}", tube(G(x0, y0, z0), G(x1, y1, z1), 0.03 - 0.0025 * k, 0.027 - 0.0025 * k, segs=6), col_rib, k < 4, 0.8)
        for side in (-1, 1):
            for h in (0.3, 0.75):
                ln = 0.42 * (1 - 0.55 * (k + h) / 8)
                mx = x0 + (x1 - x0) * h; my = y0 + (y1 - y0) * h; mz = z0 + (z1 - z0) * h
                tx = mx + side * dy * ln + dx * ln * 0.3; ty = my - side * dx * ln * 0.55 - dy * ln * 0.3; tz = mz - ln * 0.55
                add(f"lf{f}_{k}{side}{h}", tube(G(mx, my, mz), G(tx, ty, tz), 0.045, 0.004, segs=5, sy=0.35), cols[(k + (side > 0)) % 2], True, 0.6)

# ===================================================================================== the walk grid (unchanged)
PATH = set(cells(29, 31, 5, 8))
base = [["#" if ((r <= 8 and (c, r) not in PATH) or r >= 29 or c == 0 or c == COLS - 1 or (c, r) in GROUND_BLOCK) else "." for c in range(COLS)] for r in range(ROWS)]
meta = {
    "cols": COLS, "rows": ROWS, "top": TOP, "ppt": A.ppt,
    "tiles": ["".join(row) for row in base],
    "pieces": [META[k] for k in META],
}
PERM = {pid for pid, m in META.items() if m["stage"] == 1 and m["until"] is None and not m["flat"] and m.get("place") != "outside"}
STAGED = [pid for pid, m in META.items() if (m["stage"] > 1 or m["until"]) and not m["flat"] and m.get("place") != "outside"]
meta["shadowPieces"] = STAGED
json.dump(meta, open(os.path.join(A.out, "town_meta.json"), "w"), indent=1)
if MODES == ["meta"]:
    sys.exit(0)

# ===================================================================================== objects, catcher, sun, camera
flush()
ZC = 0.06
cm = bpy.data.meshes.new("catcher"); bmc = bx(-2, COLS + 2, G(0, ROWS + 2).y, G(0, -10).y, ZC - 0.01, ZC); bmc.to_mesh(cm); bmc.free()
cm.materials.append(MATS[C("#ffffff")])
CATCH = bpy.data.objects.new("catcher", cm); coll.objects.link(CATCH); vis(CATCH, False); CATCH["grp"] = "__catcher"; CATCH["kind"] = "catcher"; CATCH["lit"] = 0
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = SUN; sun_d.angle = math.radians(1.2)
SUNOB = bpy.data.objects.new("Sun", sun_d); coll.objects.link(SUNOB)
SUNOB.rotation_euler = LD.to_track_quat("Z", "Y").to_euler()
sc.world = None

if "blend" in MODES:
    for o in OBJS + [CATCH]: o.hide_render = False
    CATCH.hide_render = True

r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.samples = A.samples; sc.cycles.use_denoising = False
sc.cycles.device = "CPU"
if A.gpu:
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = t; pr.get_devices()
                if any(d.type == t for d in pr.devices):
                    for d in pr.devices: d.use = d.type == t
                    sc.cycles.device = "GPU"; break
            except Exception: pass
    except Exception as e: print("GPU setup failed", e)
print("DEVICE", sc.cycles.device)
r_.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
RW, RH = COLS * A.ppt, (ROWS + TOP) * A.ppt
r_.resolution_x, r_.resolution_y = RW, RH; r_.resolution_percentage = 100
r_.image_settings.file_format = "PNG"; r_.image_settings.color_mode = "RGBA"
cd = bpy.data.cameras.new("Cam"); cd.type = "ORTHO"; cd.sensor_fit = "HORIZONTAL"; cd.ortho_scale = COLS; cd.clip_end = 300
cam = bpy.data.objects.new("Cam", cd); coll.objects.link(cam); sc.camera = cam
cam.rotation_euler = (math.radians(90 - EL), 0, 0)
d = Euler(cam.rotation_euler).to_matrix() @ Vector((0, 0, -1))
cam.location = Vector((COLS / 2, -((ROWS - TOP) / 2) * K, 0)) - d * 60
bpy.context.view_layer.update()

if "blend" in MODES:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "town_v2.blend"), compress=True)
    print("saved blend")

from bpy_extras.object_utils import world_to_camera_view
def setvis(cam_grps=(), cast_grps=(), catcher=False, holdout_unlit=None, shadows=True):
    """(the sun always shines: with shadows=False nothing throws a shadow, so every colour is its lit toon colour)"""
    """cam_grps are seen by the camera; cast_grps only throw shadows; holdout_unlit = a piece whose unlit parts cut out"""
    for o in OBJS:
        g = o["grp"]; k_ = o["kind"]
        seen = g in cam_grps
        cast = shadows and k_ == "main" and (g in cam_grps or g in cast_grps)
        o.hide_render = not (seen or cast)
        o.visible_camera = seen
        o.visible_shadow = cast
        o.is_holdout = bool(holdout_unlit) and g == holdout_unlit and not o["lit"]
    CATCH.hide_render = not catcher; CATCH.visible_camera = catcher
    SUNOB.hide_render = False

def border_of(pts, pad=8):
    xs, ys = [], []
    for p in pts:
        q = world_to_camera_view(sc, cam, p); xs.append(q.x); ys.append(q.y)
    return max(0, min(xs) - pad / RW), min(1, max(xs) + pad / RW), max(0, min(ys) - pad / RH), min(1, max(ys) + pad / RH)

def grp_pts(gid, lit_only=False, kinds=None):
    out = []
    for o in OBJS:
        if o["grp"] != gid or (lit_only and not o["lit"]) or (kinds and o["kind"] not in kinds): continue
        mw = o.matrix_world
        out += [mw @ v.co for v in o.data.vertices]
    return out

def render(path, border=None):
    if border:
        r_.use_border = True; r_.use_crop_to_border = False
        r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = border
    else:
        r_.use_border = False
    r_.filepath = path; bpy.ops.render.render(write_still=True)

only = [s for s in A.only.split(",") if s]
if "ground" in MODES:
    setvis(cam_grps={"ground"}, cast_grps=PERM)
    render(os.path.join(A.out, "ground.png"))
if "props" in MODES:
    for pid in META:
        if only and pid not in only: continue
        setvis(cam_grps={pid}, cast_grps=PERM - {pid})
        render(os.path.join(A.out, f"piece_{pid}.png"), border_of(grp_pts(pid)))
if "lights" in MODES:
    # every piece (and the ground) with lit parts: only its lit parts, the rest of the same piece a holdout, so a window
    # half behind a post is cut the same way. The game lays these over the night-tinted town, untinted. No sun shadows
    # (the lit parts are at full colour).
    for gid in ["ground"] + list(META):
        if only and gid not in only: continue
        lp = grp_pts(gid, lit_only=True)
        if not lp: continue
        setvis(cam_grps={gid}, holdout_unlit=gid, shadows=False)
        render(os.path.join(A.out, ("ground" if gid == "ground" else f"piece_{gid}") + ".lit.png"), border_of(lp))
    for o in OBJS: o.is_holdout = False
if "shadows" in MODES:
    # the shadow catcher: a white toon + sun plane. shadowbase.png = the shadows already baked into the ground (the
    # ground's own walls and trees and the always-there pieces); piece_<id>.shadow.png = one staged piece's shadow.
    setvis(cast_grps=PERM | {"ground"}, catcher=True)
    render(os.path.join(A.out, "shadowbase.png"))
    for pid in STAGED:
        if only and pid not in only: continue
        P = grp_pts(pid, kinds=("main",))
        proj = [p - LD * ((p.z - ZC) / LD.z) for p in P if p.z > ZC] + P
        setvis(cast_grps={pid}, catcher=True)
        render(os.path.join(A.out, f"piece_{pid}.shadow.png"), border_of(proj))
print("DONE", MODES)
