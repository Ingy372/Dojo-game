"""
Dojo Ascent - the Action Zone dojo entrance, rebuilt at entrance detail (Claude Code, Dec 12, 2026).

Jay (Dec 12) on the entrance screen: "this area ... looks very drawn still. it will need to be animated".
The entrance used the small town model blown up, on a flat green ground. This scene is built for the entrance
itself: modelled ribbed metal walls, a standing-seam roof with fascia and gutters, raised 3D sign letters, framed
windows and glass doors, concrete slabs with joints, grass with tufts and flowers, pebbles and wheel stops, and
REAL CAST SHADOWS (roof overhang on the wall, letters on the wall, benches, palm and trees on the ground).

Same house look as everything else (incoming-art/tools/toon_kit.py): flat toon steps from the fixed light at the
upper left, the dark outline, the 35-degree game camera (incoming-art/tools/render_static.py). The one addition:
every toon material here is "toon + sun". Its emission is the toon colour's shadow step (66 %), and a diffuse part,
lit by a sun from exactly the toon light direction with its normal pointed at the sun, adds the remaining 34 % only
where the sun is not blocked. Unshadowed, the colour is exactly the toon_kit colour; in a cast shadow it drops to
the toon shadow step. Things that are rendered as separate sprites cast their shadows on the ground and the wall
through camera-invisible copies ("shadow proxies") kept in the ground layer.

Layout = content/dojo/action-zone/outside-room.json (14 x 9 tiles, door front at (7, 6)), same frame as the old
outside-entrance-day (1120 x 712 at 80 px per tile, tile (0,0) at pixel (0,-8)).

    blender -b -P build_az_outside.py -- --out <abs path>/az_outside.blend
    blender -b <abs>/az_outside.blend -P incoming-art/tools/render_static.py -- --out <abs>/sprites
    python pack_az_outside.py          (trims, writes anchorTile/sortRow into static.json, makes the previews)
"""
import bpy, bmesh, math, sys, os, argparse, json, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import srgb, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W, LIGHT_DIR

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.name = "AZOutside"
sc.frame_start, sc.frame_end = 1, 16; sc.render.fps = 12; sc.frame_current = 1
cy = sc.cycles
for k, v in (("max_bounces", 0), ("diffuse_bounces", 0), ("glossy_bounces", 0), ("transmission_bounces", 0),
             ("volume_bounces", 0), ("transparent_max_bounces", 24)):
    try: setattr(cy, k, v)
    except Exception: pass

K = 1 / math.sin(math.radians(35))
L = LIGHT_DIR
SUN = 3.284          # measured: a white diffuse face pointed at a sun of this strength renders 1.0 (Standard view)
def G(c, r, z=0.0): return Vector((c, -r * K, z))
def D(rows): return rows * K
def shade(h, f):
    h = h.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(h[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4))

# ===================================================================================== materials
MATS = {}
def _rgb(nt, h):
    n = nt.nodes.new("ShaderNodeRGB"); n.outputs[0].default_value = srgb(h); return n.outputs[0]
def _ramp(nt, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*([stops[0][1]] * 3 if not isinstance(stops[0][1], tuple) else stops[0][1][:3]), 1)
    els[1].position, els[1].color = stops[1][0], (*([stops[1][1]] * 3 if not isinstance(stops[1][1], tuple) else stops[1][1][:3]), 1)
    for p, c in stops[2:]:
        e = els.new(p); e.color = (*([c] * 3 if not isinstance(c, tuple) else c[:3]), 1)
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
        lv.inputs[0].default_value, lv.inputs[1].default_value, lv.inputs[2].default_value = L
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(lv.outputs[0], dot.inputs[1])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["From Min"].default_value = -1.0; rm.inputs["From Max"].default_value = 1.0
        nt.links.new(dot.outputs["Value"], rm.inputs["Value"])
        rE = _ramp(nt, [(0.0, 0.66), (0.93, 0.726)]); rD = _ramp(nt, [(0.0, 0.0), (0.47, 0.34), (0.93, 0.374)])
        nt.links.new(rm.outputs["Result"], rE.inputs["Fac"]); nt.links.new(rm.outputs["Result"], rD.inputs["Fac"])
        nt.links.new(_mult(nt, col, rE.outputs["Color"]), em.inputs["Color"])
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(_mult(nt, col, rD.outputs["Color"]), df.inputs["Color"]); nt.links.new(lv.outputs[0], df.inputs["Normal"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(df.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], out.inputs["Surface"])
    MATS[key] = m
    return key

def C(h):
    """toon + sun (receives and casts shadows)"""
    k = "T" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h))
def F(h):
    """flat glowing colour (lenses, warm interior light, glints)"""
    k = "F" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h), flat=True)
def Aph(h, a):
    """flat colour at an opacity (soft contact shadows, glass, light spill)"""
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
def HOLD():
    if "HOLD" not in MATS:
        m = bpy.data.materials.new("HOLD"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        h = nt.nodes.new("ShaderNodeHoldout"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(h.outputs[0], o.inputs["Surface"])
        MATS["HOLD"] = m
    return "HOLD"
def NOISE(key, hexes, scale, fine_hex=None, fine_scale=9.0, fine_t=0.66):
    """toon + sun with a colour that varies in soft patches (lawn, gravel): world-space noise, constant colour steps"""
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

OUT_M = outline_material()

# ===================================================================================== geometry accumulator
COLLS = {}
def coll(n):
    if n not in COLLS:
        c = bpy.data.collections.new("L_" + n); sc.collection.children.link(c); COLLS[n] = c
    return COLLS[n]
ACC = {}
FRAMES = {}          # layer -> number of frames (animated layers)
def merge(dst, src):
    vm = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass
    src.free()
def put(layer, bm, mk, ol=1.3, frame=None, shadow=True):
    key = (layer, mk, ol, frame, shadow)
    if key not in ACC: ACC[key] = bmesh.new()
    merge(ACC[key], bm)
def vis(ob, shadow=True, camera=True):
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        try: setattr(ob, a, False)
        except Exception: pass
    ob.visible_shadow = shadow; ob.visible_camera = camera
def anim_vis(ob, frame, n):
    for k in range(1, n + 1):
        ob.hide_render = (k != frame); ob.keyframe_insert("hide_render", frame=k)
OBJS = []
def flush():
    for (layer, mk, ol, frame, shadow), bm in ACC.items():
        nm = f"{layer}:{mk}:{ol}:{frame}"
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(MATS[mk])
        for p in me.polygons: p.use_smooth = False
        ob = bpy.data.objects.new(nm, me); coll(layer).objects.link(ob); vis(ob, shadow)
        obs = [ob]
        if ol:
            h = add_hull(ob, coll(layer), OUT_M, OUTLINE_W * ol); vis(h, False); obs.append(h)
        if frame is not None:
            for o in obs: anim_vis(o, frame, FRAMES[layer])
        OBJS.append((layer, ob, frame, shadow))
    ACC.clear()
def proxies(src_layers, dst):
    """camera-invisible copies that only cast shadows (the ground and wall get the shadows of separate sprites)"""
    for layer, ob, frame, shadow in list(OBJS):
        if layer in src_layers and shadow and frame in (None, 1) and not ob.name.split(":")[1].startswith(("A", "F", "HOLD")):
            p = bpy.data.objects.new(ob.name + ":px", ob.data); coll(dst).objects.link(p); vis(p, True, camera=False)

# small mesh helpers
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
def bx(x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), bevel=bevel)
def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return bm
def slab_rot(center, size, ry):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    return xform(bm, Matrix.Translation(center) @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Diagonal((*size, 1)))
def ring(cx, cy_, rx, ry, z, r, n=28, segs=6):
    bm = bmesh.new()
    pts = [Vector((cx + rx * math.cos(2 * math.pi * i / n), cy_ + ry * math.sin(2 * math.pi * i / n), z)) for i in range(n + 1)]
    for i in range(n): merge(bm, tube(pts[i] - (pts[i + 1] - pts[i]) * 0.08, pts[i + 1] + (pts[i + 1] - pts[i]) * 0.08, r, r, segs=segs))
    return bm
def blob(layer, c, r, rx, ry, a=0.16, z=0.004, frame=None):
    """soft contact shadow on the ground (no outline)"""
    # three non-overlapping rings (one transparent layer per pixel keeps it smooth), darker toward the middle
    M_ = Matrix.Translation(G(c, r, z)) @ Matrix.Diagonal((rx, D(ry), 1, 1))
    for r0, r1, aa in ((0.0, 0.5, a), (0.5, 0.78, a * 0.7), (0.78, 1.0, a * 0.4)):
        bm = bmesh.new(); n = 32
        inner = [bm.verts.new((r0 * math.cos(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)] if r0 else None
        outer = [bm.verts.new((r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        if inner: [bm.faces.new((inner[i], outer[i], outer[(i + 1) % n], inner[(i + 1) % n])) for i in range(n)]
        else: bm.faces.new(outer)
        put(layer, xform(bm, M_), Aph("#1e2a1c", aa), 0, frame, False)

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
    for v in bm.verts: v.co = Vector(((v.co.x - mx_) * sx, -v.co.z, (v.co.y - my_) * sy))     # text up -> +z, front -> -y
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return bm

# ===================================================================================== the layout (room tiles)
CX = 7.0
X0, X1, RF, RB, ZE, ZR = 3.0, 11.0, 6.0, 3.9, 2.4, 4.3
YF = -RF * K                     # the front wall's face (world y)
def W(x, off, z): return Vector((x, YF - off, z))      # off > 0: standing out in front of the wall
TAN, TANL, TAND = "#cdb088", "#dcc39d", "#b0916b"
BROWN, BROWN2, TRIM, DOOR, RED = "#5b4234", "#4f3a2d", "#46332a", "#6a4a3c", "#d92b25"
xm, half = (X0 + X1) / 2, (X1 - X0) / 2
def gable_h(x): return ZE + (ZR - ZE) * max(0.0, 1 - abs(x - xm) / half)
OT, OX0, OX1 = 1.62, CX - 0.72, CX + 0.72          # door opening: top, left, right (bottom = step top 0.12)
WINS = (4.95, 9.05); GX, GZ0, GZ1 = 0.43, 0.74, 1.62
LAMPS = (X0 + 0.5, X1 - 0.5)
rnd = random.Random(12)

# ===================================================================================== GROUND
GL = "ground"
LAWN = NOISE("lawn", ["#71b260", "#77b765", "#7dbc6a", "#74b462"], 0.32, fine_hex="#86c473", fine_scale=6.0, fine_t=0.69)
GRAV = NOISE("gravel", ["#bdb8ab", "#c6c1b5", "#cfcabe", "#c2bdb0"], 1.6, fine_hex="#a9a397", fine_scale=14.0, fine_t=0.68)
put(GL, bx(-1.5, 15.5, G(0, 8.0).y, G(0, -0.8).y, -0.1, 0.0), LAWN, 0)
put(GL, bx(-1.5, 15.5, G(0, 10.2).y, G(0, 8.02).y, -0.1, 0.0), GRAV, 0)
# lawn edging between the lawn and the gravel (a low concrete band)
put(GL, bx(-1.5, 15.5, G(0, 8.07).y, G(0, 7.95).y, 0.0, 0.035), C("#c9c3b6"), 0)
# the concrete pad along the front: slabs with joints and a slightly darker skirt
CONC = ["#dcd7cb", "#d4cfc2", "#e0dcd2", "#d8d3c6", "#d0cabd"]
put(GL, bx(3.18, 10.82, G(0, 6.93).y, G(0, 5.95).y, 0.0, 0.05), C("#a9a395"), 0)
xs = [3.2 + k * (7.6 / 6) for k in range(7)]
for k in range(6):
    for j, (r0, r1) in enumerate(((5.98, 6.44), (6.46, 6.9))):
        put(GL, bx(xs[k] + 0.014, xs[k + 1] - 0.014, G(0, r1).y, G(0, r0).y, 0.0, 0.064, bevel=0.012), C(CONC[(k * 2 + j) % 5]), 0)
# the walk to the door (slabs) and its skirt
put(GL, bx(6.23, 7.77, G(0, 7.97).y, G(0, 6.9).y, 0.0, 0.05), C("#a9a395"), 0)
for j in range(3):
    r0 = 6.92 + j * 0.35
    for i, (a, b) in enumerate(((6.25, 7.0), (7.0, 7.75))):
        put(GL, bx(a + 0.014, b - 0.014, G(0, r0 + 0.336).y, G(0, r0).y, 0.0, 0.062, bevel=0.012), C(CONC[(j * 2 + i + 1) % 5]), 0)
# the door step with an edge, and the mat on it
put(GL, bx(6.12, 7.88, G(0, 6.34).y, YF + 0.05, 0.0, 0.12, bevel=0.015), C("#e3dfd6"), 1.0)
put(GL, bx(6.42, 7.58, G(0, 6.28).y, G(0, 6.05).y, 0.12, 0.138, bevel=0.006), C("#4b4038"), 0.8)
for k in range(5):
    put(GL, bx(6.47, 7.53, G(0, 6.08 + k * 0.042).y - 0.01, G(0, 6.08 + k * 0.042).y + 0.01, 0.138, 0.141), C("#3d342d"), 0)
# a soft dark line where the wall meets the pad (contact)
put(GL, bx(2.95, 11.05, YF - 0.12, YF + 0.02, 0.066, 0.067), Aph("#1e1a16", 0.22), 0, None, False)
# pebbles on the gravel
PEB = ["#a9a498", "#d9d4c8", "#b9b4a8", "#8f8a80", "#c8bfae", "#9c9488", "#e3ded3"]
for k in range(420):
    c, r = rnd.uniform(-0.6, 14.6), rnd.uniform(8.1, 9.25)
    s = rnd.uniform(0.022, 0.06)
    put(GL, ellipsoid(G(c, r, s * 0.25), (s, s * rnd.uniform(0.7, 1.1) * K * 0.6, s * 0.55), rot=(0, 0, rnd.uniform(0, 180)), segs=7, rings=4), C(rnd.choice(PEB)), 0)
# tire-worn darker streaks in the gravel
for c0 in (2.0, 3.3, 10.6, 11.9):
    put(GL, ellipsoid(G(c0, 8.85, 0.002), (0.16, D(0.55), 0.002), segs=20, rings=3), Aph("#6e685c", 0.12), 0, None, False)
# the two wheel stops (dark, bevelled, yellow bands wrapping the top and front)
for x0, x1 in ((0.2, 5.4), (8.6, 13.8)):
    put(GL, bx(x0, x1, G(0, 8.51).y, G(0, 8.29).y, 0.0, 0.16, bevel=0.035), C("#3a3a42"), 1.3)
    for j in range(4):
        xc = x0 + 0.3 + j * (x1 - x0 - 0.6) / 3
        put(GL, bx(xc - 0.17, xc + 0.17, G(0, 8.515).y, G(0, 8.285).y, 0.0, 0.165, bevel=0.035), C("#f5d22e"), 0)
    for xc in (x0 + 0.08, x1 - 0.08):   # steel pins
        put(GL, tube(G(xc, 8.4, 0.15), G(xc, 8.4, 0.18), 0.02, 0.02, segs=6), C("#8c8e98"), 0)
# grass tufts and a few small flowers on the lawn (not under the building, the pad, the walk or the beds)
def free(c, r):
    if r > 7.9 or r < -0.3: return False
    if 2.6 < c < 11.4 and r < 6.98: return False
    if 6.15 < c < 7.85 and r < 8.0: return False
    for bc in (5.7, 8.3):
        if ((c - bc) / 0.9) ** 2 + ((r - 7.35) / 0.62) ** 2 < 1: return False
    return True
GR = ["#5a9a4a", "#64a454", "#8cca78", "#96d282", "#538f44"]
n = 0
while n < 760:
    c, r = rnd.uniform(-0.6, 14.6), rnd.uniform(-0.3, 7.9)
    if not free(c, r): continue
    n += 1; col = rnd.choice(GR); hgt = rnd.uniform(0.08, 0.16)
    for b in range(rnd.randint(3, 5)):
        a = rnd.uniform(0, 2 * math.pi); lean = rnd.uniform(0.02, 0.06)
        p0 = G(c + 0.02 * math.cos(a), r, 0.0) + Vector((0, 0.02 * math.sin(a), 0))
        put(GL, tube(p0, p0 + Vector((lean * math.cos(a), lean * math.sin(a), hgt * rnd.uniform(0.7, 1.0))), 0.014, 0.002, segs=3), C(col), 0)
FLC = ["#ffffff", "#ffe48a", "#f4b6d8", "#c9b6f2", "#ffffff"]
n = 0
while n < 46:
    c, r = rnd.uniform(-0.5, 14.5), rnd.uniform(-0.2, 7.85)
    if not free(c, r): continue
    n += 1; hgt = rnd.uniform(0.07, 0.12); p = G(c, r, 0.0)
    put(GL, tube(p, p + Vector((0, 0, hgt)), 0.008, 0.006, segs=4), C("#4f8a3f"), 0)
    fc = rnd.choice(FLC)
    for q in range(5):
        a = q * 2 * math.pi / 5
        put(GL, ellipsoid(p + Vector((0.022 * math.cos(a), 0.022 * math.sin(a), hgt)), (0.02, 0.02, 0.008), segs=6, rings=3), C(fc), 0)
    put(GL, ellipsoid(p + Vector((0, 0, hgt + 0.006)), (0.012, 0.012, 0.008), segs=6, rings=3), C("#f0a030"), 0)

# ===================================================================================== BUILDING
BL = "building"
# front wall: pieces round the door opening, and the gable above the eave line (receives every shadow)
for x0, x1, z0, z1 in ((X0, OX0, 0.0, ZE), (OX1, X1, 0.0, ZE), (OX0, OX1, OT, ZE)):
    put(BL, bx(x0, x1, YF, YF + 0.14, z0, z1), C(TAN), 0)
put(BL, prism_y([(X0, ZE - 0.01), (X1, ZE - 0.01), (xm, ZR)], YF, YF + 0.14), C(TAN), 0)
# the rest of the body (side walls and back, under the roof)
put(BL, bx(X0, X0 + 0.14, YF, -RB * K, 0.0, ZE), C(TAN), 0)
put(BL, bx(X1 - 0.14, X1, YF, -RB * K, 0.0, ZE), C(TAN), 0)
put(BL, prism_y([(X0, 0), (X1, 0), (X1, ZE), (xm, ZR), (X0, ZE)], -RB * K - 0.14, -RB * K), C(TAN), 0)
# ribbed metal: a raised rib every 0.27 tile (lit left face, dark right face, its own cast shadow), a small rib between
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
# footing, base trim, corner trims
for x0, x1 in ((X0 - 0.06, OX0), (OX1, X1 + 0.06)):
    put(BL, bx(x0, x1, YF - 0.06, YF + 0.1, 0.0, 0.15, bevel=0.01), C("#a39b8a"), 1.0)
    put(BL, bx(x0, x1, YF - 0.075, YF, 0.15, 0.2), C(TRIM), 0)
for xc in (X0 + 0.085, X1 - 0.085):
    put(BL, bx(xc - 0.09, xc + 0.09, YF - 0.06, YF + 0.04, 0.0, ZE), C(TRIM), 1.2)
# roof: two thick slabs, standing seams running down the slope (each casts a thin shadow line), rake boards with a
# drip edge, gutters along both eaves, a ridge cap with a vent
slope = math.degrees(math.atan((ZR - ZE) / half)); Ls = math.hypot(half, ZR - ZE) + 0.45
yR0, yR1 = YF - 0.5, -RB * K + 0.5               # roof front and back edges (world y)
cyR = (yR0 + yR1) / 2; dep = yR1 - yR0
for sgn in (-1, 1):
    ry = sgn * slope; R3 = Matrix.Rotation(math.radians(ry), 3, "Y")
    cxr = xm + sgn * (half / 2 + 0.12); czr = (ZE + ZR) / 2 + 0.08
    col = BROWN if sgn < 0 else BROWN2
    put(BL, slab_rot((cxr, cyR, czr), (Ls, dep, 0.12), ry), C(col), 1.6)
    nseam = 14
    for j in range(nseam + 1):
        yy = yR0 + 0.12 + j * (dep - 0.24) / nseam
        off = R3 @ Vector((0, 0, 0.078))
        put(BL, slab_rot((cxr + off.x, yy, czr + off.z), (Ls - 0.06, 0.036, 0.04), ry), C(shade(col, 1.22)), 0)
        if j < nseam and j % 2 == 0:
            off2 = R3 @ Vector((0, 0, 0.0605))
            put(BL, slab_rot((cxr + off2.x, yy + (dep - 0.24) / nseam / 2, czr + off2.z), (Ls - 0.08, (dep - 0.24) / nseam - 0.05, 0.002), ry), C(shade(col, 1.07)), 0)
    for yy, nm in ((yR0 - 0.04, "f"), (yR1 + 0.04, "b")):     # rake boards (front and back) and a drip edge
        off = R3 @ Vector((0, 0, -0.03))
        put(BL, slab_rot((cxr + off.x, yy, czr + off.z), (Ls + 0.02, 0.09, 0.22), ry), C(TRIM), 1.4)
        off = R3 @ Vector((0, 0, 0.07))
        put(BL, slab_rot((cxr + off.x, yy - (0.05 if nm == "f" else -0.05), czr + off.z), (Ls + 0.04, 0.03, 0.04), ry), C("#3b2b22"), 0)
    ex = cxr + sgn * (Ls / 2) * math.cos(math.radians(slope)); ez = czr - (Ls / 2) * math.sin(math.radians(slope))
    put(BL, tube((ex + sgn * 0.06, yR0 - 0.02, ez - 0.06), (ex + sgn * 0.06, yR1 + 0.02, ez - 0.06), 0.075, 0.075, segs=10), C("#5a463a"), 1.3)
    put(BL, bx(ex + sgn * 0.06 - 0.08, ex + sgn * 0.06 + 0.08, yR0 - 0.04, yR0 - 0.0, ez - 0.14, ez + 0.0), C("#4a3a30"), 1.0)
    # downspout from the gutter's front end down the corner, with an elbow and a splash block
    dx_ = X0 - 0.13 if sgn < 0 else X1 + 0.13
    put(BL, tube((ex + sgn * 0.06, yR0 + 0.1, ez - 0.1), (dx_, YF + 0.12, ez - 0.45), 0.045, 0.045, segs=8), C("#6b5545"), 1.1)
    put(BL, tube((dx_, YF + 0.12, ez - 0.45), (dx_, YF + 0.12, 0.16), 0.05, 0.05, segs=8), C("#6b5545"), 1.1)
    put(BL, tube((dx_, YF + 0.12, 0.2), (dx_ + sgn * 0.02, YF - 0.12, 0.06), 0.05, 0.05, segs=8), C("#6b5545"), 1.1)
    put(BL, bx(dx_ - 0.1, dx_ + 0.1, YF - 0.5, YF - 0.08, 0.0, 0.05, bevel=0.01), C("#b5afa2"), 1.0)
put(BL, tube((xm, yR0 - 0.08, ZR + 0.16), (xm, yR1 + 0.08, ZR + 0.16), 0.11, 0.11, segs=12), C("#4c372b"), 1.4)
put(BL, bx(xm - 0.17, xm + 0.17, yR0 + 0.6, yR1 - 0.6, ZR + 0.22, ZR + 0.32), C("#3f2e25"), 1.0)
for j in range(10):
    yy = yR0 + 0.7 + j * (dep - 1.4) / 9
    put(BL, bx(xm - 0.18, xm + 0.18, yy - 0.02, yy + 0.02, ZR + 0.32, ZR + 0.345), C("#5b4234"), 0)
# the door: frame with depth, a metal threshold (the leaves are the azo-doors sprite)
put(BL, bx(OX0 - 0.11, OX0, YF - 0.08, YF + 0.06, 0.12, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX1, OX1 + 0.11, YF - 0.08, YF + 0.06, 0.12, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX0 - 0.11, OX1 + 0.11, YF - 0.08, YF + 0.06, OT, OT + 0.11), C(TRIM), 1.3)
put(BL, bx(OX0 - 0.16, OX1 + 0.16, YF - 0.12, YF + 0.0, OT + 0.11, OT + 0.16, bevel=0.01), C("#3b2b22"), 1.0)
put(BL, bx(OX0, OX1, YF - 0.03, YF + 0.12, 0.12, 0.14), C("#b9bec8"), 0)
# what you see through the open doors: the warm-lit lobby (floor, the blue mat's edge, a cream wall and shoe cubbies)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 0.06, YF + 2.6, 0.0, 0.12), F("#f2cc93"), 0, None, False)
for k in range(6):
    yy = YF + 0.3 + k * 0.32
    put(BL, bx(OX0 - 0.1, OX1 + 0.1, yy, yy + 0.015, 0.12, 0.121), F("#dcae72"), 0, None, False)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 1.0, YF + 2.6, 0.12, 0.13), F("#5b93cf"), 0, None, False)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 1.0, YF + 1.05, 0.12, 0.135), F("#7fb0e0"), 0, None, False)
put(BL, bx(OX0 - 0.1, OX1 + 0.1, YF + 1.75, YF + 1.85, 0.0, 2.0), F("#fff2d2"), 0, None, False)
put(BL, bx(OX0 + 0.05, OX1 - 0.05, YF + 1.6, YF + 1.75, 0.12, 0.62), F("#d79a5c"), 0, None, False)
for i in range(4):
    for j in range(2):
        cx_ = OX0 + 0.25 + i * 0.31; cz_ = 0.24 + j * 0.2
        put(BL, bx(cx_ - 0.12, cx_ + 0.12, YF + 1.595, YF + 1.6, cz_ - 0.07, cz_ + 0.07), F("#a8693a"), 0, None, False)
for xx in (OX0 - 0.1, OX1 + 0.1):
    put(BL, bx(xx - 0.02, xx + 0.02, YF + 0.06, YF + 1.8, 0.0, 2.0), F("#f6dfb0"), 0, None, False)
# windows: frames with real depth, recessed two-tone glass with blinds, mullions, glints, and a deep sill
for wx in WINS:
    g0, g1 = wx - GX, wx + GX
    put(BL, bx(g0, g1, YF - 0.012, YF + 0.01, GZ0, GZ1), C("#6f93ad"), 0)
    put(BL, bx(g0, g1, YF - 0.016, YF - 0.012, GZ0, GZ0 + 0.3), C("#5b7f99"), 0)
    put(BL, bx(g0, g1, YF - 0.02, YF - 0.016, GZ1 - 0.24, GZ1), C("#ebe8df"), 0)
    for j in range(4):
        zz = GZ1 - 0.05 - j * 0.055
        put(BL, bx(g0, g1, YF - 0.026, YF - 0.02, zz - 0.006, zz + 0.006), C("#c9c5ba"), 0)
    for sx, gz in ((-0.24, 1.05), (0.2, 0.98)):
        put(BL, xform(box((0, 0, 0), (0.07 if sx < 0 else 0.035, 0.004, 0.42)), Matrix.Translation(W(wx + sx, 0.022, gz)) @ Matrix.Rotation(math.radians(-32), 4, "Y")), F("#b9d6e6"), 0, None, False)
    FW = 0.09
    for x0, x1, z0, z1 in ((g0 - FW, g0, GZ0 - FW, GZ1 + FW), (g1, g1 + FW, GZ0 - FW, GZ1 + FW), (g0, g1, GZ1, GZ1 + FW), (g0, g1, GZ0 - FW, GZ0)):
        put(BL, bx(x0, x1, YF - 0.1, YF + 0.02, z0, z1), C("#f1efe8"), 1.2)
    put(BL, bx(wx - 0.025, wx + 0.025, YF - 0.05, YF, GZ0, GZ1), C("#f1efe8"), 0.8)
    put(BL, bx(g0, g1, YF - 0.05, YF, (GZ0 + GZ1) / 2 - 0.08, (GZ0 + GZ1) / 2 - 0.03), C("#f1efe8"), 0.8)
    put(BL, bx(g0 - 0.17, g1 + 0.17, YF - 0.2, YF + 0.02, GZ0 - FW - 0.075, GZ0 - FW, bevel=0.012), C("#e7e4dc"), 1.2)
    put(BL, bx(g0 - 0.13, g1 + 0.13, YF - 0.05, YF, GZ0 - FW - 0.13, GZ0 - FW - 0.075), C("#cfcbc0"), 0)
# info boards above the windows (blank): standing off the wall, with grommets; the left one has the red stripe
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
# small things on the wall: accessibility signs, blank notices, the light box, a blank house plate
for ax_ in (X0 + 0.75, X1 - 0.75):
    put(BL, bx(ax_ - 0.12, ax_ + 0.12, YF - 0.05, YF, 1.0, 1.3, bevel=0.006), C("#2f6fd6"), 1.1)
    put(BL, ellipsoid(W(ax_, 0.055, 1.17), (0.05, 0.006, 0.05), segs=10, rings=4), C("#ffffff"), 0)
put(BL, bx(X0 + 0.31, X0 + 0.49, YF - 0.03, YF, 1.24, 1.46), C("#f6f3ec"), 0.8)
put(BL, bx(X1 - 0.52, X1 - 0.38, YF - 0.03, YF, 1.2, 1.4), C("#f6f3ec"), 0.8)
put(BL, bx(CX + 1.12, CX + 1.28, YF - 0.06, YF, 0.95, 1.15, bevel=0.006), C("#7b8a5a"), 1.1)
put(BL, bx(CX + 0.95, CX + 1.35, YF - 0.05, YF, 1.78, 1.96, bevel=0.006), C("#b8662e"), 1.1)
# wall lamps: back plate, arm, a shade with a warm lens underneath (the glow is the azo-lamp-glow sprites)
for lx in LAMPS:
    put(BL, bx(lx - 0.06, lx + 0.06, YF - 0.03, YF, 1.8, 2.12, bevel=0.008), C("#3b3430"), 1.1)        # back plate
    put(BL, bx(lx - 0.02, lx + 0.02, YF - 0.09, YF - 0.03, 2.02, 2.06), C("#3b3430"), 0.9)            # arm
    put(BL, bx(lx - 0.085, lx + 0.085, YF - 0.25, YF - 0.09, 1.84, 1.87, bevel=0.006), C("#3b3430"), 1.0)   # base
    for sx in (-1, 1):                                                                              # corner posts
        for yo in (0.09, 0.25):
            put(BL, bx(lx + sx * 0.075 - 0.012, lx + sx * 0.075 + 0.012, YF - yo - 0.012, YF - yo + 0.012, 1.87, 2.07), C("#3b3430"), 0)
    put(BL, bx(lx - 0.07, lx + 0.07, YF - 0.24, YF - 0.1, 1.87, 2.07), F("#ffe2a0"), 0, None, False)  # lit glass
    put(BL, bx(lx - 0.04, lx + 0.04, YF - 0.245, YF - 0.2, 1.9, 2.03), F("#fff6d8"), 0, None, False)
    put(BL, prism_z([(lx - 0.1, YF - 0.07), (lx + 0.1, YF - 0.07), (lx + 0.1, YF - 0.27), (lx - 0.1, YF - 0.27)], 2.07, 2.1), C("#3b3430"), 1.1)
    put(BL, tube(W(lx, 0.17, 2.1), W(lx, 0.17, 2.18), 0.1, 0.015, segs=4), C("#3b3430"), 1.1)       # cap
# the sign: raised red 3D letters standing off the wall (each throws its own shadow)
for s, z, h, w, e in (("CMA", 3.1, 0.48, 1.6, 0.035), ("MARTIAL ARTS", 2.62, 0.3, 4.1, 0.028)):
    bm = text_bm(s, h, w, e, 0.008)
    put(BL, xform(bm, Matrix.Translation(W(CX, 0.1 + e, z))), C(RED), 1.0)

# ===================================================================================== DOORS (azo-doors, 10 frames, opens once)
DL = "doors"; FRAMES[DL] = 10
# what hides the leaves when they swing inside: the wall round the opening and the frame (holdout, casts shadows)
for x0, x1, z0, z1 in ((OX0 - 1.0, OX0, 0.0, 2.4), (OX1, OX1 + 1.0, 0.0, 2.4), (OX0, OX1, OT, 2.4)):
    put(DL, bx(x0, x1, YF, YF + 0.14, z0, z1), HOLD(), 0)
for b in ((OX0 - 0.11, OX0, YF - 0.08, YF + 0.06, 0.12, OT + 0.11), (OX1, OX1 + 0.11, YF - 0.08, YF + 0.06, 0.12, OT + 0.11),
          (OX0 - 0.11, OX1 + 0.11, YF - 0.08, YF + 0.06, OT, OT + 0.11), (OX0 - 0.16, OX1 + 0.16, YF - 0.12, YF, OT + 0.11, OT + 0.16)):
    put(DL, bx(*b), HOLD(), 0)
put(DL, bx(OX0 - 0.3, OX1 + 0.3, YF + 0.0, YF + 3.0, -0.2, 0.12), HOLD(), 0, None, False)   # the lobby floor
LW = 0.72
def leaf(sgn):
    """one leaf in its own frame: hinge at the origin, the leaf runs along +x (sgn=1) or -x (sgn=-1)"""
    parts = []
    def P(x0, x1, z0, z1, y0, y1, mk, ol=0, sh=True, bev=0.0):
        a, b = sorted((x0 * sgn, x1 * sgn)); parts.append((bx(a, b, y0, y1, z0, z1, bev), mk, ol, sh))
    for x0, x1, z0, z1 in ((0.0, 0.08, 0.12, OT), (LW - 0.08, LW, 0.12, OT), (0.08, LW - 0.08, OT - 0.09, OT), (0.08, LW - 0.08, 0.5, 0.6), (0.08, LW - 0.08, 0.12, 0.3)):
        P(x0, x1, z0, z1, 0.0, 0.05, C(DOOR), 1.1)
    P(0.08, LW - 0.08, 0.6, OT - 0.09, 0.02, 0.03, Aph("#8fb6cc", 0.42), 0, False)
    P(0.08, LW - 0.08, 0.3, 0.5, 0.012, 0.04, C("#5c4033"), 0)
    P(0.1, LW - 0.1, 0.14, 0.27, -0.006, 0.0, C("#b9bec8"), 0)
    P(0.14, 0.3, 1.18, 1.38, 0.016, 0.019, C("#f6f3ec"), 0, False)
    # glints on the glass
    for gx, gw, gh in ((0.24, 0.06, 0.62), (0.4, 0.03, 0.4)):
        m = Matrix.Translation((gx * sgn, 0.012, 1.08)) @ Matrix.Rotation(math.radians(-30 * sgn), 4, "Y")
        parts.append((xform(box((0, 0, 0), (gw, 0.004, gh)), m), F("#d8ecf6"), 0, False))
    # push bar and pull handle on the meeting side
    P(0.12, LW - 0.06, 0.9, 0.94, -0.06, -0.03, C("#c8ccd4"), 0.8)
    for xx in (0.14, LW - 0.08):
        P(xx - 0.012, xx + 0.012, 0.9, 0.94, -0.03, 0.0, C("#9aa0aa"), 0)
    parts.append((tube((sgn * (LW - 0.12), -0.07, 0.72), (sgn * (LW - 0.12), -0.07, 1.12), 0.018, 0.018, segs=8), C("#d5d9e0"), 0.8, True))
    for zz in (0.75, 1.09):
        P(LW - 0.13, LW - 0.11, zz - 0.01, zz + 0.01, -0.07, 0.0, C("#9aa0aa"), 0)
    return parts
for f in range(1, 11):
    t = (f - 1) / 9; ang = 84 * (1 - (1 - t) ** 2.4)
    for sgn, hx in ((1, OX0), (-1, OX1)):
        Mx = Matrix.Translation((hx, YF + 0.035, 0.0)) @ Matrix.Rotation(math.radians(ang * sgn), 4, "Z")
        for bm, mk, ol, sh in leaf(sgn):
            put(DL, xform(bm, Mx), mk, ol, f, sh)
    if f > 1:     # warm light spilling out over the step as the doors open
        a = 0.34 * t
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in (G(OX0 + 0.02, 6.0, 0.125), G(OX1 - 0.02, 6.0, 0.125), G(OX1 + 0.3, 6.75, 0.125), G(OX0 - 0.3, 6.75, 0.125))]
        bm.faces.new(vs); put(DL, bm, Aph("#ffd98a", a), 0, f, False)
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in (G(OX0 + 0.12, 6.0, 0.127), G(OX1 - 0.12, 6.0, 0.127), G(OX1 + 0.05, 6.45, 0.127), G(OX0 - 0.05, 6.45, 0.127))]
        bm.faces.new(vs); put(DL, bm, Aph("#ffe9b8", a * 0.8), 0, f, False)

# ===================================================================================== STANDING PROPS (each its own sprite)
def bench(layer, cx, rr, w, col, slats):
    seat_z = 0.36; d = 0.36
    for k in range(3):     # seat slats
        r0 = rr - d / 2 + k * d / 3
        put(layer, bx(cx - w / 2, cx + w / 2, G(0, r0 + d / 3 - 0.02).y, G(0, r0 + 0.02).y, seat_z - 0.05, seat_z, bevel=0.01), C(col), 1.2)
    for k in range(3):     # back slats
        z = 0.5 + k * 0.13
        put(layer, xform(bx(-w / 2, w / 2, -0.025, 0.025, -0.045, 0.045, bevel=0.01), Matrix.Translation(G(cx, rr - d / 2 - 0.03, z)) @ Matrix.Rotation(math.radians(-10), 4, "X")), C(shade(col, 1.08)), 1.2)
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        for dr in (-d / 2 + 0.04, d / 2 - 0.04):
            put(layer, bx(cx + x - 0.03, cx + x + 0.03, G(0, rr + dr).y - 0.03, G(0, rr + dr).y + 0.03, 0.0, seat_z - 0.05), C("#2f2620"), 1.0)
        put(layer, bx(cx + x - 0.03, cx + x + 0.03, G(0, rr - d / 2 - 0.02).y - 0.03, G(0, rr - d / 2 - 0.02).y + 0.03, 0.0, 0.8), C("#2f2620"), 1.0)
        put(layer, bx(cx + x - 0.035, cx + x + 0.035, G(0, rr + d / 2).y, G(0, rr - d / 2 - 0.03).y, 0.5, 0.54, bevel=0.008), C("#2f2620"), 1.0)
    put(layer, bx(cx - w / 2 + 0.1, cx + w / 2 - 0.1, G(0, rr).y - 0.02, G(0, rr).y + 0.02, 0.12, 0.15), C("#2f2620"), 0.8)
    blob(layer, cx + 0.05, rr + 0.02, w * 0.55, 0.26, 0.2)
bench("bench_a", 3.95, 6.45, 1.6, "#4d3a2f", 7)
bench("bench_b", 8.75, 6.4, 0.95, "#5a4338", 5)
# the two red chairs (straight, as Jay asked in the town): metal frame, slatted seat and back
for cxr in (9.7, 10.35):
    rr = 6.4; L_ = "chairs"; RD = "#b8241f"
    for dx, dr in ((-0.19, -0.16), (0.19, -0.16), (-0.19, 0.16), (0.19, 0.16)):
        put(L_, tube(G(cxr + dx * 1.08, rr + dr * 1.08, 0), G(cxr + dx, rr + dr, 0.37), 0.02, 0.02, segs=8), C(RD), 1.0)
    for dr in (-0.17, 0.17):      # seat side rails
        put(L_, bx(cxr - 0.23, cxr + 0.23, G(0, rr + dr).y - 0.02, G(0, rr + dr).y + 0.02, 0.33, 0.37), C(RD), 1.0)
    for sx in (-0.21, 0.21):
        put(L_, bx(cxr + sx - 0.02, cxr + sx + 0.02, G(0, rr + 0.19).y, G(0, rr - 0.19).y, 0.33, 0.37), C(RD), 1.0)
    for q in range(4):            # seat slats (gaps show the pad)
        r0 = rr - 0.19 + q * 0.1
        put(L_, bx(cxr - 0.23, cxr + 0.23, G(0, r0 + 0.075).y, G(0, r0).y, 0.37, 0.4, bevel=0.008), C("#e2423a"), 1.0)
    for sx in (-0.21, 0.21):      # back posts, leaning back a little
        put(L_, tube(G(cxr + sx, rr - 0.19, 0.35), G(cxr + sx, rr - 0.25, 0.92), 0.022, 0.022, segs=8), C(RD), 1.0)
    for j, z in enumerate((0.56, 0.68, 0.8)):   # back slats
        put(L_, xform(bx(-0.23, 0.23, -0.018, 0.018, -0.04, 0.04, bevel=0.008), Matrix.Translation(G(cxr, rr - 0.2 - 0.05 * (z - 0.35) / 0.57, z)) @ Matrix.Rotation(math.radians(-8), 4, "X")), C(RED), 1.1)
    put(L_, xform(bx(-0.25, 0.25, -0.02, 0.02, -0.03, 0.03, bevel=0.01), Matrix.Translation(G(cxr, rr - 0.25, 0.92)) @ Matrix.Rotation(math.radians(-8), 4, "X")), C(RD), 1.1)
    blob(L_, cxr + 0.04, rr + 0.04, 0.3, 0.22, 0.22)
# the blue bin
bl = "bin"; bc, brr = 11.9, 6.5
put(bl, bx(bc - 0.2, bc + 0.2, G(0, brr + 0.2).y, G(0, brr - 0.2).y, 0.0, 0.56, bevel=0.03), C("#4f6f8a"), 1.3)
for k in range(5):
    xx = bc - 0.14 + k * 0.07
    put(bl, bx(xx - 0.012, xx + 0.012, G(0, brr + 0.2).y - 0.012, G(0, brr + 0.2).y + 0.01, 0.06, 0.48), C("#5d7f9c"), 0)
put(bl, bx(bc - 0.235, bc + 0.235, G(0, brr + 0.235).y, G(0, brr - 0.235).y, 0.56, 0.62, bevel=0.02), C("#3b4f63"), 1.3)
put(bl, bx(bc - 0.1, bc + 0.1, G(0, brr + 0.25).y - 0.02, G(0, brr + 0.25).y + 0.02, 0.55, 0.6), C("#2f4052"), 0)
blob(bl, bc + 0.05, brr + 0.05, 0.3, 0.26, 0.2)
# round trees: a flared trunk with two branches and a crown of overlapping leaf clumps (they shade each other)
def tree(layer, x, rr, s, seed):
    rt = random.Random(seed)
    base = G(x, rr)
    put(layer, tube(base, base + Vector((0.02, 0, 0.95 * s)), 0.13 * s, 0.085 * s, segs=10), C("#7a5232"), 1.2)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        put(layer, tube(base + Vector((0.05 * math.cos(a) * s, 0.05 * math.sin(a) * s, 0.08 * s)), base + Vector((0.2 * math.cos(a) * s, 0.2 * math.sin(a) * s, 0.0)), 0.06 * s, 0.025 * s, segs=6), C("#6b4428"), 1.0)
    for sx in (-1, 1):
        put(layer, tube(base + Vector((0, 0, 0.7 * s)), base + Vector((sx * 0.32 * s, 0.05, 1.12 * s)), 0.06 * s, 0.035 * s, segs=6), C("#7a5232"), 1.0)
    cz = 1.42 * s
    GREENS = ["#5f9e55", "#6fae5f", "#7fbf6f", "#68a85a"]
    pts = [(0, 0, 0.12, 0.62)]
    for k in range(7):
        a = k * 2 * math.pi / 7 + rt.uniform(-0.2, 0.2)
        pts.append((0.5 * math.cos(a), 0.42 * math.sin(a), rt.uniform(-0.22, 0.05), rt.uniform(0.36, 0.44)))
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.5
        pts.append((0.3 * math.cos(a), 0.26 * math.sin(a), 0.34 + rt.uniform(-0.05, 0.05), rt.uniform(0.3, 0.36)))
    pts.append((-0.05, -0.05, 0.55, 0.26))
    for i, (dx, dy, dz, rad) in enumerate(pts):
        put(layer, ellipsoid(base + Vector((dx * s, dy * s, cz + dz * s)), (rad * s, rad * s * 0.95, rad * s * 0.88), segs=14, rings=9), C(GREENS[i % 4]), 1.4)
    blob(layer, x + 0.08, rr + 0.02, 0.55 * s, 0.32 * s, 0.18)
tree("tree_1", 1.2, 4.72, 1.0, 3)
tree("tree_2", 13.0, 4.52, 1.0, 5)
tree("tree_3", 0.6, 7.0, 0.8, 8)

# ===================================================================================== FLOWER BEDS (azo-bed-a / -b, 12-frame loops)
FL = ["#ffd36b", "#f0a030", "#ffe48a", "#f5c542", "#fff0b0", "#f47a5a", "#ffffff"]
def bed(layer, cx, rr, w, phase, seed):
    FRAMES[layer] = 12
    rb = random.Random(seed)
    put(layer, ring(cx, -rr * K, w + 0.03, D(0.56), 0.05, 0.05, n=32), C("#3a3a40"), 1.2)
    put(layer, ellipsoid(G(cx, rr, 0.02), (w, D(0.53), 0.06), segs=28, rings=6), C("#7a4a30"), 0)
    for k in range(90):     # mulch chips
        a, rr_ = rb.uniform(0, 2 * math.pi), math.sqrt(rb.uniform(0, 1)) * 0.92
        p = G(cx + w * rr_ * math.cos(a), rr + 0.5 * rr_ * math.sin(a), 0.024 + 0.06 * math.sqrt(max(0.0, 1 - rr_ * rr_)))
        put(layer, xform(box((0, 0, 0), (0.05, 0.03, 0.012)), Matrix.Translation(p) @ Matrix.Rotation(rb.uniform(0, 3.14), 4, "Z")), C(rb.choice(("#6a3e26", "#8a5536", "#74452b"))), 0)
    bushes = [(cx - w * 0.6 + k * w * 0.4, rr - 0.2, 1.0) for k in range(4)] + [(cx - w * 0.42 + k * w * 0.42, rr + 0.12, 1.1) for k in range(3)]
    blobs = []
    for bxc, brr, s_ in bushes:
        for q in range(9):
            a = q * 2 * math.pi / 7 + rb.uniform(-0.3, 0.3)
            off = (rb.uniform(-0.03, 0.03), 0, 0.25 * s_) if q >= 7 else (0.13 * s_ * math.cos(a), 0.1 * s_ * math.sin(a), 0.15 * s_ + rb.uniform(-0.02, 0.03))
            blobs.append((G(bxc, brr) + Vector(off), rb.uniform(0.09, 0.12) * s_, rb.choice(("#4f8a4a", "#5f9e55", "#6aa95a", "#579448", "#67a657")), rb.uniform(0, 6.28)))
    flowers = []
    for k in range(26):
        a = k * 2.399; rr_ = ((k * 7) % 11) / 11 * 0.75 + 0.15
        p = G(cx + w * 0.88 * rr_ * math.cos(a), rr + 0.42 * rr_ * math.sin(a), 0.0)
        flowers.append((p, rb.uniform(0.3, 0.42), FL[k % len(FL)], rb.uniform(0, 6.28)))
    for f in range(1, 13):
        t = 2 * math.pi * ((f - 1) / 12 + phase)
        for p, rad, col, ph in blobs:
            o = Vector((0.008 * math.sin(t + ph), 0.004 * math.cos(t + ph), 0.005 * math.sin(t + ph * 1.3)))
            put(layer, ellipsoid(p + o, (rad, rad * 0.9, rad * 0.85), segs=10, rings=6), C(col), 1.1, f)
        for p, hgt, col, ph in flowers:
            sw = Vector((0.022 * math.sin(t + ph), 0.01 * math.sin(t + ph + 1.1), 0.012 * math.sin(2 * t + ph)))
            top = p + Vector((0, 0, hgt)) + sw
            put(layer, tube(p + Vector((0, 0, 0.08)), top, 0.01, 0.008, segs=4), C("#3f7a35"), 0, f)
            for q in range(5):
                a = q * 2 * math.pi / 5 + ph
                put(layer, ellipsoid(top + Vector((0.038 * math.cos(a), 0.038 * math.sin(a), 0.004)), (0.036, 0.026, 0.014), rot=(0, 0, math.degrees(a)), segs=6, rings=3), C(col), 0.7, f)
            put(layer, ellipsoid(top + Vector((0, 0, 0.014)), (0.021, 0.021, 0.014), segs=6, rings=3), C("#c06a1a" if col != "#ffffff" else "#f5c542"), 0, f)
    blob(layer, cx + 0.06, rr + 0.04, w * 1.05, 0.6, 0.18)
bed("bed_a", 5.7, 7.35, 0.8, 0.0, 21)
bed("bed_b", 8.3, 7.35, 0.8, 0.45, 34)

# ===================================================================================== PALM (azo-palm, 16-frame loop)
PL = "palm"; FRAMES[PL] = 16
PX, PY = 12.4, 6.4
put(PL, ellipsoid(G(PX, PY, 0.0), (0.42, D(0.24), 0.09), segs=18, rings=5), C("#7a5a3a"), 1.0)
for k in range(10):
    a = k * 0.63
    put(PL, ellipsoid(G(PX + 0.33 * math.cos(a), PY + 0.18 * math.sin(a), 0.06), (0.06, 0.05, 0.04), segs=6, rings=4), C("#5e4630"), 0)
H, bend = 2.55, 0.45
def trunk_pt(t): return (PX + bend * t * t, H * t)
for k in range(16):
    t0, t1 = k / 16, (k + 1) / 16
    (x0, z0), (x1, z1) = trunk_pt(t0), trunk_pt(t1)
    r0, r1 = 0.17 - 0.06 * t0, 0.17 - 0.06 * t1
    put(PL, tube(G(x0, PY, z0), G(x1, PY, z1), r0, r1 * 0.9, segs=12), C(("#8a6440", "#7a5634")[k % 2]), 1.2)
    put(PL, tube(G(x1, PY, z1 - 0.035), G(x1, PY, z1 + 0.005), r1 + 0.022, r1 + 0.012, segs=12), C("#a07a50"), 0)
cxp, czp = trunk_pt(1.0)
for k, (dx, dz) in enumerate(((-0.1, -0.12), (0.1, -0.14), (0.0, -0.22), (0.16, -0.05))):
    put(PL, ellipsoid(G(cxp + dx, PY + 0.07, czp + dz), (0.1, 0.1, 0.11), segs=12, rings=8), C(("#6b4a2a", "#7a5634")[k % 2]), 1.1)
put(PL, ellipsoid(G(cxp, PY, czp + 0.05), (0.2, 0.2, 0.16), segs=12, rings=8), C("#5f8a3a"), 1.1)
FR = 11
for f in range(1, 17):
    T = 2 * math.pi * (f - 1) / 16
    for fr in range(FR):
        a = 2 * math.pi * fr / FR + 0.2
        ph = fr * 1.7
        a += 0.07 * math.sin(T + ph)                                   # each frond turns a little on its own rhythm
        dx, dy = math.cos(a), math.sin(a) * 0.55
        Lf = 1.35 + 0.15 * ((fr * 7) % 3) / 2
        back = dy < -0.2
        col_rib = "#4f7a30" if back else "#5f8a3a"
        cols = ("#4f8a4a", "#5f9e55") if back else ("#6fae5a", "#86c46c")
        droop = 1.05 + 0.12 * math.sin(T + ph + 0.8)                     # and lifts and droops
        wind = 0.1 * math.sin(T)                                       # the whole crown leans with the breeze
        pts = []
        for k in range(9):
            t = k / 8
            pts.append((cxp + dx * Lf * t + wind * t * t, PY - dy * Lf * t, czp + 0.18 + 0.45 * t - droop * t * t))
        for k in range(8):
            (x0, y0, z0), (x1, y1, z1) = pts[k], pts[k + 1]
            put(PL, tube(G(x0, y0, z0), G(x1, y1, z1), 0.03 - 0.0025 * k, 0.027 - 0.0025 * k, segs=6), C(col_rib), 0.8 if k < 4 else 0, f)
            for side in (-1, 1):
                for hh in (0.3, 0.75):
                    ln = 0.42 * (1 - 0.55 * (k + hh) / 8)
                    flut = 0.05 * math.sin(2 * T + k * 0.9 + side + ph) * (k / 8)
                    mx = x0 + (x1 - x0) * hh; my = y0 + (y1 - y0) * hh; mz = z0 + (z1 - z0) * hh
                    tx = mx + side * dy * ln + dx * ln * 0.3; ty = my - side * dx * ln * 0.55 - dy * ln * 0.3; tz = mz - ln * (0.55 + flut)
                    put(PL, tube(G(mx, my, mz), G(tx, ty, tz), 0.045, 0.004, segs=5, sy=0.35), C(cols[(k + (side > 0)) % 2]), 0.6, f)
blob(PL, PX + 0.1, PY + 0.02, 0.45, 0.24, 0.2)

# ===================================================================================== LAMP GLOWS (separate soft layers, the game pulses them)
def glow_mat():
    if "GLOW" in MATS: return MATS["GLOW"]
    m = bpy.data.materials.new("GLOW"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.8
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.85
    nt.links.new(gr.outputs["Fac"], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb("#ffd98a")
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mu.outputs[0], mx.inputs["Fac"]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    MATS["GLOW"] = m; return m
for nm, lx in (("glow_l", LAMPS[0]), ("glow_r", LAMPS[1])):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0)
    xform(bm, Matrix.Rotation(math.radians(90 - 35), 4, "X"))          # facing the camera
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(glow_mat())
    ob = bpy.data.objects.new(nm, me); coll(nm).objects.link(ob); vis(ob, False)
    ob.location = W(lx, 0.6, 1.93); ob.scale = (0.62, 0.62, 0.62)

# ===================================================================================== objects, shadow proxies, sun
flush()
PROPS = ["tree_1", "tree_2", "tree_3", "bench_a", "bench_b", "chairs", "bin", "bed_a", "bed_b", "palm"]
proxies(PROPS + [BL], GL)       # the ground gets the shadows of the building and of every prop sprite
proxies(PROPS, BL)              # the wall gets the shadows of the benches, chairs, bin and palm
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = SUN; sun_d.angle = math.radians(1.2)
sun = bpy.data.objects.new("Sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
sc.world = None

# ===================================================================================== render targets (render_static.py)
TARGETS = []
def target(name, layers, rect, top, anchor, place, note, sort=None, frames=None, loop=False, foot=None, extra=None):
    t = {"name": name, "layers": layers, "rect": rect, "top": top, "anchor": list(anchor), "place": place, "note": note,
         "info": {"anchorTile": list(anchor), "sortRow": anchor[1] if sort is None else sort, **({"footprintRect": foot} if foot else {}), **(extra or {})}}
    if frames: t.update(frames=frames, fps=12, loop=loop)
    TARGETS.append(t)
ENTRANCE_NOTE = (
       "ENTRANCE VIEW, DAY (replaces outside-entrance-day and the town-az building). Same frame: 1120 x 712 at 80 px per tile, tile (0,0) at pixel (0,-8). "
       "ground: lawn with tufts and flowers, concrete pad, walk and step with joints, gravel with pebbles, wheel stops; it carries the cast shadows of the building and of every prop sprite. "
       "building: the building with its open doorway (the lobby shows through); draw it after the trees behind (sortRow < 6) and before azo-doors.")
target("azo-ground", ["ground"], [0.0, 0.1, 14.0, 9.0], 0.0, (0.0, 0.0), "scene", ENTRANCE_NOTE, sort=0.0)
target("azo-building", ["building"], [0.0, 0.1, 14.0, 9.0], 0.0, (0.0, 0.0), "scene", "(packed into azo-entrance)", sort=0.0)
target("azo-doors", ["doors"], [5.9, 5.2, 8.1, 7.0], 0.6, (7.0, 6.0), "door",
       "The double doors. Frame 0 = closed (show it always); play 0-9 once when the hero goes in (hold the last frame). Draw right above the building layer, under everything that stands.",
       sort=6.0, frames=[1, 10], loop=False)
target("azo-palm", ["palm"], [10.8, 5.2, 14.4, 6.95], 2.2, (12.4, 6.4), "scenery", "Palm with fronds swaying (seamless loop). Replaces town-az-palm / outside-palm.",
       frames=[1, 16], loop=True, foot=[12.3, 12.5, 6.3, 6.51])
target("azo-bed-a", ["bed_a"], [4.7, 6.6, 6.7, 8.1], 0.55, (5.7, 7.9), "scenery", "Flower bed left of the walk, flowers and leaves bobbing (seamless loop). Replaces outside-bed-a.",
       frames=[1, 12], loop=True, foot=[4.9, 6.5, 6.8, 7.9])
target("azo-bed-b", ["bed_b"], [7.3, 6.6, 9.3, 8.1], 0.55, (8.3, 7.9), "scenery", "Flower bed right of the walk, its own rhythm (seamless loop). Replaces outside-bed-b.",
       frames=[1, 12], loop=True, foot=[7.5, 9.1, 6.8, 7.9])
target("azo-bench-a", ["bench_a"], [2.9, 5.9, 5.0, 6.75], 0.9, (3.95, 6.45), "scenery", "Long dark bench left of the door (town position). Replaces town-az-bench-a / outside-bench-a.", foot=[3.5, 5.2, 6.25, 6.65])
target("azo-bench-b", ["bench_b"], [8.1, 5.9, 9.4, 6.75], 0.9, (8.75, 6.6), "scenery", "Short dark bench under the right window. Replaces outside-bench-b.", foot=[8.27, 9.23, 6.2, 6.6])
target("azo-chairs", ["chairs"], [9.3, 5.9, 10.8, 6.75], 1.0, (10.1, 6.5), "scenery", "The two red chairs, straight. Replaces town-az-chairs / outside-chair-a, -b.", foot=[9.65, 10.8, 6.2, 6.78])
target("azo-bin", ["bin"], [11.5, 6.1, 12.4, 6.85], 0.7, (11.9, 6.7), "scenery", "Blue bin by the right corner. Replaces outside-bin.", foot=[11.7, 12.1, 6.3, 6.7])
target("azo-tree-1", ["tree_1"], [0.0, 4.0, 2.4, 5.1], 1.6, (1.2, 4.72), "scenery-tree", "Round tree behind-left of the building (sortRow < 6: draw before the building). Single picture: sway it in code. Replaces outside-tree-1.")
target("azo-tree-2", ["tree_2"], [11.8, 3.8, 14.2, 4.9], 1.6, (13.0, 4.52), "scenery-tree", "Round tree behind-right (sortRow < 6). Single picture: sway it in code. Replaces outside-tree-2.")
target("azo-tree-3", ["tree_3"], [-0.5, 6.4, 1.7, 7.3], 1.3, (0.6, 7.0), "scenery-tree", "Small round tree at the front-left edge. Single picture: sway it in code. Replaces outside-tree-3.")
for nm, lx, side in (("azo-lamp-glow-l", LAMPS[0], "left"), ("azo-lamp-glow-r", LAMPS[1], "right")):
    target(nm, ["glow_" + side[0]], [lx - 0.75, 5.4, lx + 0.75, 6.0], 1.7, (lx, 6.0), "glow",
           f"Soft warm halo round the {side} wall lamp. Draw ABOVE the building (additive or normal blend), pulse its alpha slowly in code; with reduce motion, show it still at about 70 %.", sort=6.0)
sc["static_targets"] = json.dumps(TARGETS)

os.makedirs(os.path.dirname(A.out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=A.out, compress=True)
print("saved", A.out, "objects", len(bpy.data.objects))
