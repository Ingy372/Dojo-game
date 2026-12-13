"""
Dojo Ascent - shared helpers for the Tower floor kits v2 (Claude Code, Dec 12, 2026).

Same house look as every room kit (incoming-art/tools/toon_kit.py: flat toon steps from the fixed upper-left light,
the 35-degree game camera of incoming-art/tools/render_static.py, 80 px per tile) plus the "toon + sun" material of
the approved Action Zone entrance rebuild (incoming-art/claude-az-outside): emission = the toon shadow step, and a
sun from exactly the toon light direction adds the rest only where nothing blocks it, so things cast real shadows.

What is new here is how the ground is made, so that tiles join with NO visible grid:
- Ground, wall faces and hedge faces are "sheets": a fine grid mesh (128 points per tile) whose height and colour
  come from numpy rasters (stones from a Voronoi layout, bevels from the distance to the grout, colour patches from
  periodic noise). Everything is a function of WORLD position and periodic with the tile, so a tile's right edge
  is computed from exactly the same numbers as the next tile's left edge.
- Variants share their border: every stone, tuft or brick that comes within BAND of a tile edge is generated once
  ("shared") and appears in every variant (wrapped to the opposite edge); only the inside differs per variant.
  So ANY variant can sit next to ANY other in any order, and the game can keep picking tiles by its hash.
- Sheets get no outline (an outline would draw a dark line at every tile edge); props keep the house outline.
"""
import bpy, bmesh, math, os, sys, random, json, zlib
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from toon_kit import srgb, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W, LIGHT_DIR  # noqa: E402

K = 1 / math.sin(math.radians(35))
COS35 = math.cos(math.radians(35))
L = LIGHT_DIR
SUN = 3.284          # a white diffuse face pointed at a sun of this strength renders 1.0 (Standard view)
RES = 128            # raster points per tile for sheets
MARG = 16            # raster points drawn beyond each tile edge (the pixel filter sees real ground, and edge distances
                     # near the tile edge never see the raster's own wrap-around)
BAND = 0.10          # tiles: anything within this distance of a tile edge is shared by all variants
STONE_BAND = 0.075   # tiles: stones (and bricks) reaching this close to a tile edge are shared (a bevel or a gap
                     # never looks further than ~8 raster points, 0.06 tile, so this is enough for the sheets)

def sid(*args):
    """a stable seed from any values (Python's hash() changes every run)"""
    return zlib.crc32(repr(args).encode()) & 0x7fffffff

def G(c, r, z=0.0): return Vector((c, -r * K, z))

def init_scene(name, frames=1, fps=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.name = name
    sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = fps; sc.frame_current = 1
    cy = sc.cycles
    for k, v in (("max_bounces", 0), ("diffuse_bounces", 0), ("glossy_bounces", 0), ("transmission_bounces", 0),
                 ("volume_bounces", 0), ("transparent_max_bounces", 24)):
        try: setattr(cy, k, v)
        except Exception: pass
    # other Blender jobs share this machine: keep to a few threads
    sc.render.threads_mode = "FIXED"; sc.render.threads = 6
    return sc

# ===================================================================================== materials
MATS = {}
def _rgb(nt, h):
    n = nt.nodes.new("ShaderNodeRGB"); n.outputs[0].default_value = srgb(h); return n.outputs[0]
def _ramp(nt, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (stops[0][1],) * 3 + (1,)
    els[1].position, els[1].color = stops[1][0], (stops[1][1],) * 3 + (1,)
    for p, c in stops[2:]:
        e = els.new(p); e.color = (c,) * 3 + (1,)
    return r
def _mult(nt, a, b):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs["Factor"].default_value = 1.0
    nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7]); return m.outputs[2]

def _material(key, color_fn, flat=False, alpha_fn=None, hl=True):
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    out = nt.nodes.new("ShaderNodeOutputMaterial"); col = color_fn(nt)
    em = nt.nodes.new("ShaderNodeEmission")
    if flat:
        nt.links.new(col, em.inputs["Color"]); surf = em.outputs[0]
    else:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        lv = nt.nodes.new("ShaderNodeCombineXYZ")
        lv.inputs[0].default_value, lv.inputs[1].default_value, lv.inputs[2].default_value = L
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(lv.outputs[0], dot.inputs[1])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["From Min"].default_value = -1.0; rm.inputs["From Max"].default_value = 1.0
        nt.links.new(dot.outputs["Value"], rm.inputs["Value"])
        hi = 0.93 if hl else 0.999
        rE = _ramp(nt, [(0.0, 0.66), (hi, 0.726)]); rD = _ramp(nt, [(0.0, 0.0), (0.47, 0.34), (hi, 0.374)])
        nt.links.new(rm.outputs["Result"], rE.inputs["Fac"]); nt.links.new(rm.outputs["Result"], rD.inputs["Fac"])
        nt.links.new(_mult(nt, col, rE.outputs["Color"]), em.inputs["Color"])
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(_mult(nt, col, rD.outputs["Color"]), df.inputs["Color"]); nt.links.new(lv.outputs[0], df.inputs["Normal"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(df.outputs[0], add.inputs[1]); surf = add.outputs[0]
    if alpha_fn:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(alpha_fn(nt), mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(surf, mx.inputs[2])
        surf = mx.outputs[0]
    nt.links.new(surf, out.inputs["Surface"])
    MATS[key] = m
    return key

def C(h):
    """toon + sun (receives and casts shadows)"""
    k = "T" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h))
def F(h):
    """flat colour (flames, glints, warm light)"""
    k = "F" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h), flat=True)
def Aph(h, a):
    """flat colour at an opacity (soft contact shadows)"""
    k = f"A{h}{a:.3f}"
    if k in MATS: return k
    def af(nt):
        v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = a; return v.outputs[0]
    return _material(k, lambda nt: _rgb(nt, h), flat=True, alpha_fn=af)
def _attr(nt, out="Color"):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "GEOMETRY"; a.attribute_name = "col"; return a.outputs[out]
def VC(hl=True):
    """toon + sun, colour from the sheet's per-point colour attribute (hl=False: no highlight step)"""
    k = "VC" if hl else "VCnh"
    return k if k in MATS else _material(k, lambda nt: _attr(nt), hl=hl)
def VCA():
    """flat colour and opacity from the per-point colour attribute (shadow and light decals)"""
    return "VCA" if "VCA" in MATS else _material("VCA", lambda nt: _attr(nt), flat=True, alpha_fn=lambda nt: _attr(nt, "Alpha"))
def HOLD():
    if "HOLD" not in MATS:
        m = bpy.data.materials.new("HOLD"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        h = nt.nodes.new("ShaderNodeHoldout"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(h.outputs[0], o.inputs["Surface"])
        MATS["HOLD"] = m
    return "HOLD"
def GLOW(hexc="#ffd98a", power=1.8, gain=0.85):
    """soft round glow facing the camera (spherical gradient), for flames and lit windows"""
    key = f"GLOW{hexc}{power}{gain}"
    if key in MATS: return key
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = gain
    nt.links.new(gr.outputs["Fac"], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(hexc)
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mu.outputs[0], mx.inputs["Fac"]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    MATS[key] = m; return key

OUT_M = None
def outline_mat():
    global OUT_M
    if OUT_M is None: OUT_M = outline_material()
    return OUT_M

# ===================================================================================== geometry accumulator
COLLS = {}
def coll(n):
    if n not in COLLS:
        c = bpy.data.collections.new("L_" + n); bpy.context.scene.collection.children.link(c); COLLS[n] = c
    return COLLS[n]
ACC = {}
FRAMES = {}          # layer -> number of frames (animated layers)
def merge(dst, src):
    vm = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass
    src.free()
def put(layer, bm, mk, ol=0.0, frame=None, shadow=True, smooth=False):
    key = (layer, mk, ol, frame, shadow, smooth)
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
def flush():
    for (layer, mk, ol, frame, shadow, smooth), bm in ACC.items():
        nm = f"{layer}:{mk}:{ol}:{frame}"
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(MATS[mk])
        for p in me.polygons: p.use_smooth = smooth
        ob = bpy.data.objects.new(nm, me); coll(layer).objects.link(ob); vis(ob, shadow)
        obs = [ob]
        if ol:
            h = add_hull(ob, coll(layer), outline_mat(), OUTLINE_W * ol); vis(h, False); obs.append(h)
        if frame is not None:
            for o in obs: anim_vis(o, frame, FRAMES[layer])
    ACC.clear()

def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return bm
def bx(x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), bevel=bevel)
def gbx(c0, c1, r0, r1, z0, z1, bevel=0.0):
    """box over ground tiles c0..c1, rows r0..r1"""
    return bx(c0, c1, -r1 * K, -r0 * K, z0, z1, bevel)

# ===================================================================================== sheets (raster-driven meshes)
def hexlin(h):
    return np.array(srgb(h)[:3], dtype=np.float64)
def sheet(layer, name, P, COL, alpha=None, mat=None, shadow=True, frame=None):
    """P: (n, m, 3) world positions on a grid, COL: (n, m, 3) LINEAR colours. Flat-shaded quads, no outline."""
    n, m = P.shape[:2]
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * m); me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32))
    ii, jj = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (ii * m + jj).ravel()
    quads = np.stack([a, a + m, a + m + 1, a + 1], 1)     # rows go down the raster
    nq = len(quads)
    me.loops.add(nq * 4); me.loops.foreach_set("vertex_index", quads.reshape(-1).astype(np.int32))
    me.polygons.add(nq); me.polygons.foreach_set("loop_start", (np.arange(nq) * 4).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(nq, 4, np.int32))
    me.update(calc_edges=True); me.validate()
    rgba = np.concatenate([COL.reshape(-1, 3), (np.ones((n * m, 1)) if alpha is None else alpha.reshape(-1, 1))], 1)
    at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", rgba.reshape(-1).astype(np.float32))
    # make the normals face the camera side / up
    bm = bmesh.new(); bm.from_mesh(me)
    cam_dir = Vector((0, -math.sin(math.radians(55)), math.cos(math.radians(55))))
    flip = [f for f in bm.faces if f.normal.dot(cam_dir) < 0]
    if len(flip) > len(bm.faces) / 2: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    me.materials.append(MATS[mat or (VC() if alpha is None else VCA())])
    ob = bpy.data.objects.new(name, me); coll(layer).objects.link(ob); vis(ob, shadow)
    if frame is not None: anim_vis(ob, frame, FRAMES[layer])
    return ob

def ground_grid(c0, r0, w=1.0, h=1.0, res=RES, marg=MARG):
    """world tile coords of the sheet points over [c0, c0+w] x [r0, r0+h] plus the margin"""
    nx = int(round(w * res)) + 2 * marg + 1; ny = int(round(h * res)) + 2 * marg + 1
    xs = c0 + (np.arange(nx) - marg) / res; ys = r0 + (np.arange(ny) - marg) / res
    X, Y = np.meshgrid(xs, ys)          # [row, col]
    return X, Y
def ground_P(X, Y, Z):
    return np.stack([X, -Y * K, Z], -1)

# ===================================================================================== raster helpers
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def pnoise(X, Y, seed, maxf=4, n=16, px=1.0, py=1.0):
    """smooth noise, periodic with px in X and py in Y; about N(0,1)"""
    rng = np.random.default_rng(seed); out = np.zeros_like(X); tot = 0.0
    for _ in range(n):
        fx = int(rng.integers(-maxf, maxf + 1)); fy = int(rng.integers(0, maxf + 1))
        if fx == 0 and fy == 0: continue
        a = 1.0 / math.hypot(fx, fy); ph = rng.uniform(0, 2 * math.pi)
        out += a * np.cos(2 * math.pi * (fx * X / px + fy * Y / py) + ph); tot += a * a / 2
    return out / math.sqrt(max(tot, 1e-9))
def pnoise1(Y, seed, maxf=3, n=6):
    rng = np.random.default_rng(seed); out = np.zeros_like(Y); tot = 0.0
    for _ in range(n):
        f = int(rng.integers(1, maxf + 1)); a = 1.0 / f; ph = rng.uniform(0, 2 * math.pi)
        out += a * np.cos(2 * math.pi * f * Y + ph); tot += a * a / 2
    return out / math.sqrt(tot)
def wrapd(d, p):
    return d - p * np.round(d / p) if p else d
def nearest(X, Y, S, px=1.0, py=1.0, metric="l2", aspect=1.0):
    """index of the nearest seed (periodic distances where px/py are set) and that distance.
    metric "linf" gives rectangular cut-stone cells; aspect > 1 makes them wider than tall."""
    if len(S) == 0: return np.full(X.shape, -1), np.full(X.shape, 9.0)
    dx = wrapd(X[..., None] - S[:, 0], px) / aspect; dy = wrapd(Y[..., None] - S[:, 1], py)
    d2 = dx * dx + dy * dy if metric == "l2" else np.maximum(np.abs(dx), np.abs(dy)) ** 2
    i = np.argmin(d2, -1)
    return i, np.sqrt(np.take_along_axis(d2, i[..., None], -1)[..., 0])
def poisson(rng, x0, x1, y0, y1, r, tries=4000, px=None, py=None, keep=None, start=None):
    pts = list(start or [])
    base = len(pts)
    for _ in range(tries):
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        if keep and not keep(*p): continue
        ok = True
        for q in pts:
            dx = wrapd(p[0] - q[0], px) if px else p[0] - q[0]; dy = wrapd(p[1] - q[1], py) if py else p[1] - q[1]
            if dx * dx + dy * dy < r * r: ok = False; break
        if ok: pts.append(p)
    return pts[base:]
def edge_dist(lab, maxd=12):
    """raster distance (in raster points) to the nearest place where the label changes (both sides get ~0.5)"""
    b = np.zeros(lab.shape, bool)
    for ax in (0, 1):
        for s in (1, -1): b |= lab != np.roll(lab, s, axis=ax)
    d = np.where(b, 0.5, 1e9)
    steps = [((1, 0), 1.0), ((-1, 0), 1.0), ((0, 1), 1.0), ((0, -1), 1.0), ((1, 1), 1.414), ((1, -1), 1.414), ((-1, 1), 1.414), ((-1, -1), 1.414)]
    for _ in range(maxd):
        for (sy, sx), w in steps:
            d = np.minimum(d, np.roll(np.roll(d, sy, 0), sx, 1) + w)
    return d
def hash01(ids, salt=0):
    ids = np.asarray(ids, dtype=np.int64)
    h = (ids * 2654435761 + salt * 40503 + 12345) & 0xffffffff
    h = ((h ^ (h >> 15)) * 2246822519) & 0xffffffff
    h = h ^ (h >> 13)
    return (h & 0xffff) / 65535.0
def pick(pal, u):
    arr = np.stack([hexlin(h) for h in pal]); idx = np.minimum((u * len(pal)).astype(int), len(pal) - 1)
    return arr[idx]
def tile_inner(X, Y, c0, r0):
    """distance from each point to the nearest edge of tile (c0, r0) (negative outside)"""
    xl = X - c0; yl = Y - r0
    return np.minimum(np.minimum(xl, 1 - xl), np.minimum(yl, 1 - yl))
def line_dist(X, Y, xlines=None, ylines_periodic=True):
    """distance to the nearest tile edge line: x lines (list, or None = every integer), y lines every integer"""
    dy = np.abs(Y - np.round(Y)) if ylines_periodic else np.full(X.shape, 9.0)
    if xlines is None: dx = np.abs(X - np.round(X))
    else: dx = np.min(np.abs(X[..., None] - np.array(xlines, float)), -1) if len(xlines) else np.full(X.shape, 9.0)
    return np.minimum(dx, dy)

# ===================================================================================== decals (shadows / light pools on the ground)
def decal(layer, name, X, Y, alpha, hexc="#1d2418", z=0.002, frame=None):
    COL = np.broadcast_to(hexlin(hexc), X.shape + (3,)).copy()
    return sheet(layer, name, ground_P(X, Y, np.full(X.shape, z)), COL, alpha=np.clip(alpha, 0, 1), shadow=False, frame=frame)
def wall_shadow_alpha(X, Y, c0, r0, H, cast=0.30, contact=0.26, south=0.16, east=0.13):
    """soft shadow of a solid 1x1 block of height H standing on tile (c0, r0): the sun's cast shadow to the
    east (a sheared band that joins seamlessly with the block above and below), and a soft contact band along
    the south and east feet. Only east and south: those are drawn over the floor and never over a neighbour."""
    sx = H * (-L.x) / L.z                    # world x shift of the top edge
    sy = H * (-L.y) / L.z / K                 # rows the shadow moves north
    xl = X - c0; yl = Y - r0
    t = (xl - 1) / sx
    inside = (t >= 0) & (t <= 1) & (yl >= -sy * t) & (yl <= 1 - sy * t)
    a_cast = np.where(inside, cast * (1 - smooth(0.7, 1.0, t)), 0)
    a_e = contact * (1 - smooth(0, east, xl - 1)) * ((yl >= 0) & (yl <= 1)) * (xl >= 1)
    a_s = contact * (1 - smooth(0, south, yl - 1)) * ((xl >= 0) & (xl <= 1)) * (yl >= 1)
    return np.maximum(a_cast, np.maximum(a_e, a_s))

# ===================================================================================== sun + targets + save
def add_sun():
    sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = SUN; sun_d.angle = math.radians(1.2)
    sun = bpy.data.objects.new("Sun", sun_d); bpy.context.scene.collection.objects.link(sun)
    sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.world = None
TARGETS = []
def target(name, layers, rect, top, anchor, note, group, frames=None, fps=12, loop=False, info=None):
    t = {"name": name, "layers": layers, "rect": rect, "top": top, "anchor": list(anchor) if not isinstance(anchor, str) else anchor,
         "note": note, "group": group}
    if frames: t.update(frames=frames, fps=fps, loop=loop)
    if info: t["info"] = info
    TARGETS.append(t)
def save(out):
    bpy.context.scene["static_targets"] = json.dumps(TARGETS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("saved", out, "objects", len(bpy.data.objects))
