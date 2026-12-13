"""
Dojo Ascent - the Home Dojo room, v3 (Claude Code, Dec 12, 2026). Draft, waiting for Jay's OK.

The player's own dojo looked flat and empty: a plain plank floor, dark bars for walls and nothing alive. This
script rebuilds the ROOM ONLY (no decorations: every decoration is earned, and Jay turned the built-in tatami
floor down on Nov 18, "the floor stays bare or almost bare to start"). What is new is the architecture:

- the back wall as a real timber wall: posts, a dark baseboard, a board wainscot with a rail, framed plaster
  panels (one per wall slot, each with a small brass peg where an earned scroll or banner can hang), a tie beam,
  glowing shoji transom windows with a wooden lattice, a top beam and rafter ends under a dark ceiling;
- a small alcove (tokonoma) in the middle bay for the notice board, with a natural-wood post, a raised polished
  floor board and a round window above;
- a polished honey-wood floor: planks with colour variation, grain, a few knots, soft window reflections and a
  soft contact shade along the walls;
- low cut-away side and front walls with timber caps and posts, a veranda (engawa) of weathered boards outside
  them, a wooden threshold, a rush door mat and a stepping stone at the door to town;
- real cast shadows ("toon + sun", the same method as the approved Action Zone entrance, incoming-art/claude-az-
  outside): posts and beams shadow the wall, the low walls shadow the floor;
- moving parts as separate sprites for the game to loop: leaf shadows swaying on the shoji paper, and a patch
  of sunlight through the door with leaf dapples drifting in it.

Same frame and grid as the room in use (incoming-art/home-dojo, content/dojo/home-dojo.json): 15 x 10 tiles,
80 px per tile, tile (0,0) = the image's anchorPx, the notice board on top-wall column 8 (1-based), the door at the
bottom centre. Only the room picture is taller at the top (1.35 tiles above row 0 instead of 0.3) so the full
wall shows under the title bar; anchorPx moves with it, so the game places it with no code change.

    B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-home-dojo-v3
    "$B" -b -P $O/source/build_home_dojo_v3.py -- --out "$(pwd -W)/$O/source/home_dojo_v3.blend"
    "$B" -b $O/source/home_dojo_v3.blend -P incoming-art/tools/render_static.py -- --out "$(cd $O/sprites && pwd -W)" --samples 64
    python $O/source/pack_home_dojo_v3.py
"""
import bpy, bmesh, math, sys, os, argparse, json, random
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import srgb, outline_material, add_hull, ellipsoid, tube, box, OUTLINE_W, LIGHT_DIR

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
ROOM = json.load(open(os.path.join(REPO, "content", "dojo", "home-dojo.json")))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.name = "HomeDojoV3"
NF = 16
sc.frame_start, sc.frame_end = 1, NF; sc.render.fps = 8; sc.frame_current = 1
cy = sc.cycles
for k, v in (("max_bounces", 0), ("diffuse_bounces", 0), ("glossy_bounces", 0), ("transmission_bounces", 0),
             ("volume_bounces", 0), ("transparent_max_bounces", 24)):
    try: setattr(cy, k, v)
    except Exception: pass

K = 1 / math.sin(math.radians(35))
L = LIGHT_DIR
SUN = 3.284          # a white diffuse face pointed at a sun of this strength renders 1.0 (Standard view), see az-outside
def G(c, r, z=0.0): return Vector((c, -r * K, z))
def shade(h, f):
    h = h.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(h[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4))

# ===================================================================================== materials (as az-outside)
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
    """flat glowing colour (shoji paper, masks)"""
    k = "F" + h
    return k if k in MATS else _material(k, lambda nt: _rgb(nt, h), flat=True)
def Aph(h, a):
    """flat colour at an opacity (contact shade, reflections)"""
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
def NOISE(key, hexes, scale, detail=3.0):
    """toon + sun with soft colour patches (cork, plaster)"""
    if key in MATS: return key
    def fn(nt):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; els = r.color_ramp.elements
        n = len(hexes)
        for i, h in enumerate(hexes):
            p = 0.0 if i == 0 else 0.5 + (i - n / 2) * 0.06
            e = els[i] if i < 2 else els.new(p)
            e.position = p; e.color = srgb(h)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], r.inputs["Fac"])
        return r.outputs["Color"]
    return _material(key, fn)

OUT_M = outline_material()

def GRAD(key, h, amount, invert=False, power=1.6):
    """flat colour whose opacity follows a soft round gradient over the object (sheen in the middle, or a vignette)"""
    if key in MATS: return key
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    v = gr.outputs["Fac"]
    if invert:
        iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1.0
        nt.links.new(v, iv.inputs[1]); v = iv.outputs[0]
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power; nt.links.new(v, pw.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = amount; nt.links.new(pw.outputs[0], mu.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(h)
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mu.outputs[0], mx.inputs["Fac"]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    MATS[key] = m; return key
GRAD_OBJS = []

# ===================================================================================== geometry accumulator (as az-outside)
COLLS = {}
def coll(n):
    if n not in COLLS:
        c = bpy.data.collections.new("L_" + n); sc.collection.children.link(c); COLLS[n] = c
    return COLLS[n]
ACC = {}
FRAMES = {}
def merge(dst, src):
    vm = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass
    src.free()
def put(layer, bm, mk, ol=1.0, frame=None, shadow=True):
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
    ACC.clear()

def bx(x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), bevel=bevel)
def gb(c0, c1, r0, r1, z0, z1, bevel=0.0):
    """box on the grid: columns c0..c1, rows r0..r1, heights z0..z1 (tiles)"""
    return bx(c0, c1, G(0, r1).y, G(0, r0).y, z0, z1, bevel)
def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return bm
def disc(cx, cy_, cz, rx, rz, n=24, normal="y"):
    """flat ellipse standing in the XZ plane (facing -y) or lying in XY (normal 'z')"""
    bm = bmesh.new()
    if normal == "y":
        vs = [bm.verts.new((cx + rx * math.cos(2 * math.pi * i / n), cy_, cz + rz * math.sin(2 * math.pi * i / n))) for i in range(n)]
    else:
        vs = [bm.verts.new((cx + rx * math.cos(2 * math.pi * i / n), cy_ + rz * math.sin(2 * math.pi * i / n), cz)) for i in range(n)]
    bm.faces.new(vs); return bm
def quad_xy(pts, z):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts]); return bm

rnd = random.Random(31)
cols, rows = len(ROOM["tiles"][0]), len(ROOM["tiles"])          # 15 x 10
BC = ROOM["board"]["column"] - 1                                  # board column (0-based) = 7
DC = ROOM["tiles"][-1].index("D")                                 # door column = 7
FL, BD, FR_ = "floor", "notice-board", "wall-front"

# ----------------------------------------------------------------------------------- palette
PLANKS = ["#c99659", "#c48f53", "#cf9d61", "#c18b51", "#cc9a5e", "#c6924f", "#d2a266"]
PLASTER = "#f1e3c3"; PLASTER_DK = "#e6d3ad"
WAIN = ["#8d5c35", "#865731", "#93623a"]
BASEB = "#4e3220"; RAIL = "#6a4426"; POST = "#77492a"; BEAM = "#62401f"
TOKO = "#a8805a"; CEIL = "#3a2617"; RAFT = "#5c3b21"
PAPER = "#ffedc0"; LATT = "#5a3a20"
ENG = ["#9d6d42", "#956640", "#a3744a"]
CAP = "#5e3c22"; CAPL = "#7c5131"

# ===================================================================================== FLOOR (layer "floor")
put(FL, gb(0, cols, 0, rows, -0.06, -0.012), C("#5c3b22"), 0)                 # dark base, shows in the gaps
NB = 3                                                                        # planks: third-of-a-tile boards, rows 1..9
for j in range(NB, NB * (rows - 1)):
    r0, r1 = j / NB, (j + 1) / NB
    c = 1.0 - rnd.random() * 2.2
    while c < cols - 1:
        Lp = rnd.choice([1.4, 1.9, 2.4, 2.9, 3.4])
        c1 = min(c + Lp, cols - 1); a = max(c, 1.0)
        if c1 - a > 0.05:
            col = rnd.choice(PLANKS)
            put(FL, gb(a + 0.012, c1 - 0.012, r0 + 0.013, r1 - 0.013, -0.012, 0.0), C(col), 0)
            # grain: a few long thin streaks a little darker or lighter than the plank
            for g in range(rnd.randint(1, 3)):
                gr = rnd.uniform(r0 + 0.06, r1 - 0.06); g0 = rnd.uniform(a + 0.05, c1 - 0.4); g1 = min(c1 - 0.05, g0 + rnd.uniform(0.5, 1.6))
                if g1 - g0 > 0.2:
                    put(FL, gb(g0, g1, gr - 0.007, gr + 0.007, 0.0, 0.0008), C(shade(col, rnd.choice([0.9, 0.93, 1.05]))), 0)
            if rnd.random() < 0.07:                                           # a knot now and then
                kc, kr = rnd.uniform(a + 0.2, c1 - 0.2), (r0 + r1) / 2
                put(FL, disc(kc, G(0, kr).y, 0.0012, 0.05, 0.03 * K, n=14, normal="z"), C(shade(col, 0.72)), 0)
                put(FL, disc(kc, G(0, kr).y, 0.0016, 0.025, 0.014 * K, n=12, normal="z"), C(shade(col, 0.6)), 0)
        c = c1
# soft reflections in the polished floor: the glowing windows (light) and the posts (dark), fading toward the room
POSTS = [1, 4, BC, BC + 1, 11, 14]
BAYS = [(1, 4), (4, BC), (BC + 1, 11), (11, 14)]
for b0, b1 in BAYS:
    for k, (d0, d1, a) in enumerate(((1.0, 1.3, 0.075), (1.3, 1.7, 0.045), (1.7, 2.15, 0.022))):
        put(FL, gb(b0 + 0.18, b1 - 0.18, d0, d1, 0.0018, 0.002), Aph("#fff3d6", a), 0, None, False)
for x in POSTS[1:-1]:
    put(FL, gb(x - 0.07, x + 0.07, 1.0, 1.6, 0.0022, 0.0024), Aph("#3a2414", 0.055), 0, None, False)
# a soft warm sheen in the middle of the polished floor (the corners get their shade from the game code)
for key, mat_, z, sx, sy in (("sheen", GRAD("GSHEEN", "#fff1cf", 0.16), 0.0030, 7.2, 4.6),):
    GRAD_OBJS.append((key, mat_, z, sx, sy))
# soft contact shade where the floor meets the walls
for d0, d1, a in ((1.0, 1.08, 0.22), (1.08, 1.2, 0.12)):
    put(FL, gb(1, cols - 1, d0, d1, 0.0026, 0.0028), Aph("#2a170c", a), 0, None, False)
for x0, x1, a in ((1.0, 1.06, 0.2), (1.06, 1.16, 0.1)):
    put(FL, gb(x0, x1, 1, rows - 1, 0.0026, 0.0028), Aph("#2a170c", a), 0, None, False)
    put(FL, gb(cols - x1, cols - x0, 1, rows - 1, 0.0026, 0.0028), Aph("#2a170c", a), 0, None, False)

# ---------------------------------------------------------------- the back wall (face on the line between rows 0 and 1)
YW = G(0, 1).y                     # wall face (world y); things in front of it have y < YW
def wface(x0, x1, z0, z1, mk, d0=0.0, d1=0.1, layer=FL, ol=0.0, bevel=0.0):
    """a slab on the back wall: x0..x1, heights z0..z1, from d0 in front of the wall face to d1 behind it"""
    put(layer, bx(x0, x1, YW - d0, YW + d1, z0, z1, bevel), mk, ol)
H_BASE, H_WAIN, H_RAIL, H_PL, H_NAG, H_TR, H_KAM, H_TOP = 0.10, 0.46, 0.52, 1.97, 2.05, 2.60, 2.70, 3.1
for x0, x1 in ((0, BC), (BC + 1, cols)):                                  # the wall body and ceiling behind it
    wface(x0, x1, 0, H_TOP, C(CEIL), -0.08, 0.5)
wface(BC, BC + 1, H_NAG, H_TOP, C(CEIL), -0.08, 0.5)
wface(BC, BC + 1, 0, H_NAG, C(CEIL), -0.30, 0.5)
# plaster panels, one per bay; a little colour variation (hand-trowelled)
PL_M = NOISE("plaster", ["#eddebc", PLASTER, "#f3e6c8", PLASTER], 7.0, 2.0)
for b0, b1 in BAYS:
    wface(b0, b1, H_RAIL, H_PL, PL_M, 0.0, 0.05)
    # wainscot: vertical boards with tiny gaps
    n = int(round((b1 - b0) / 0.25)); w = (b1 - b0) / n
    for i in range(n):
        wface(b0 + i * w + 0.006, b0 + (i + 1) * w - 0.006, H_BASE, H_WAIN, C(WAIN[i % 3]), 0.012, 0.05)
    wface(b0, b1, H_BASE, H_WAIN, C("#4a2e1c"), 0.0, 0.05)
    # shoji transom: glowing paper, a frame and a lattice (kumiko)
    wface(b0, b1, H_NAG, H_TR, F(PAPER), -0.03, 0.06)
    nV = int(round((b1 - b0) / 0.5)); wV = (b1 - b0) / nV
    for i in range(1, nV):
        wface(b0 + i * wV - 0.012, b0 + i * wV + 0.012, H_NAG, H_TR, C(LATT), 0.0, 0.03, ol=0.6)
    for zz in (H_NAG + 0.62 * (H_TR - H_NAG),):
        wface(b0, b1, zz - 0.009, zz + 0.009, C(LATT), 0.0, 0.03, ol=0.5)
    # wall slots: thin battens between the slots and a small brass peg at the top of each slot
    for x in range(b0 + 1, b1):
        wface(x - 0.018, x + 0.018, H_RAIL, H_PL, C(RAIL), 0.018, 0.02, ol=0.6)
    for x in range(b0, b1):
        if x in (12, 13): continue                                      # behind the training station (no slot)
        put(FL, tube(Vector((x + 0.5, YW, 1.86)), Vector((x + 0.5, YW - 0.05, 1.865)), 0.016, 0.014, segs=8), C("#c9a24a"), 0.6)
for b0, b1 in ((0, 1), (cols - 1, cols)):
    wface(b0, b1, H_RAIL, H_TR, PL_M, 0.0, 0.05)
    for i in range(4):
        wface(b0 + i * 0.25 + 0.006, b0 + (i + 1) * 0.25 - 0.006, H_BASE, H_WAIN, C(WAIN[i % 3]), 0.012, 0.05)
    wface(b0, b1, H_BASE, H_WAIN, C("#4a2e1c"), 0.0, 0.05)
# horizontal timbers: baseboard, rail, tie beam (nageshi), top beam (kamoi), with their own little shadows
wface(0, cols, 0, H_BASE, C(BASEB), 0.035, 0.05, ol=0.8)
wface(0, cols, H_WAIN, H_RAIL, C(RAIL), 0.04, 0.05, ol=0.8)
wface(0, cols, H_PL, H_NAG, C(BEAM), 0.075, 0.05, ol=1.0)
wface(0, cols, H_TR, H_KAM, C(BEAM), 0.06, 0.05, ol=1.0)
# rafter ends and a dark ceiling above
for i in range(31):
    x = 0.25 + i * 0.5
    wface(x - 0.07, x + 0.07, H_KAM + 0.02, H_KAM + 0.16, C(RAFT), 0.10, 0.05, ol=0.8)
wface(0, cols, H_KAM + 0.16, H_KAM + 0.22, C(shade(BEAM, 0.85)), 0.13, 0.05, ol=0.8)
# posts (full height, standing out from the wall)
for x in POSTS:
    if x in (BC,):
        continue
    wface(x - 0.085, x + 0.085, 0, H_KAM, C(POST), 0.085, 0.05, ol=1.0)
# the alcove (tokonoma) in the board's bay: recessed, a natural-wood post, a raised floor board, a round window
AX0, AX1, AD = BC, BC + 1, 0.24
put(FL, bx(AX0, AX1, YW + AD - 0.02, YW + AD + 0.05, H_BASE, H_TOP), NOISE("plaster2", ["#e3cfa8", PLASTER_DK, "#e9d7b3"], 7.0, 2.0), 0)
put(FL, bx(AX0, AX0 + 0.06, YW, YW + AD, 0, H_NAG), C(PLASTER_DK), 0)                  # side walls of the alcove
put(FL, bx(AX1 - 0.06, AX1, YW, YW + AD, 0, H_NAG), C(PLASTER_DK), 0)
put(FL, bx(AX0, AX1, YW - 0.035, YW + AD, 0, 0.14), C("#7a4a2a"), 0.9)                 # raised floor board (toko-ita)
put(FL, bx(AX0, AX1, YW - 0.045, YW - 0.015, 0.0, 0.15), C("#2b1d16"), 0.9)            # its black lacquered front edge
for k in range(5):                                                                     # polished grain on the board
    put(FL, bx(AX0 + 0.08, AX1 - 0.08, YW + 0.02 + k * 0.045, YW + 0.03 + k * 0.045, 0.1405, 0.141), Aph("#ffe9c4", 0.18), 0, None, False)
put(FL, bx(AX0, AX1, YW - 0.03, YW + AD, H_PL, H_NAG), C(BEAM), 1.0)                   # the alcove's lintel
put(FL, tube(Vector((AX0 + 0.02, YW - 0.06, 0)), Vector((AX0 + 0.02, YW - 0.06, H_KAM)), 0.075, 0.068, segs=14), C(TOKO), 1.0)   # toko-bashira
for k in range(6):                                                                     # its bark streaks
    zz = 0.3 + k * 0.38
    put(FL, tube(Vector((AX0 - 0.05, YW - 0.12, zz)), Vector((AX0 - 0.05, YW - 0.12, zz + 0.16)), 0.012, 0.012, segs=5), C(shade(TOKO, 0.8)), 0)
wface(AX1 - 0.085, AX1 + 0.085, 0, H_KAM, C(POST), 0.085, 0.05, ol=1.0)               # the plain post on the right
# round window above the alcove, in the transom band
RX, RZ = (AX0 + AX1) / 2, (H_NAG + H_TR) / 2
wface(AX0 + 0.06, AX1 - 0.06, H_NAG, H_TR, C(PLASTER_DK), 0.0, 0.05)
put(FL, disc(RX, YW - 0.004, RZ, 0.2, 0.2, n=36), F(PAPER), 0)
for i in range(24):                                                                    # the round frame
    a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
    p0 = Vector((RX + 0.215 * math.cos(a0), YW - 0.02, RZ + 0.215 * math.sin(a0)))
    p1 = Vector((RX + 0.215 * math.cos(a1), YW - 0.02, RZ + 0.215 * math.sin(a1)))
    put(FL, tube(p0, p1, 0.025, 0.025, segs=6), C(BEAM), 0.8)
for dx in (-0.07, 0.07):                                                               # thin bamboo bars
    hh = math.sqrt(max(0.0, 0.2 ** 2 - dx ** 2))
    put(FL, tube(Vector((RX + dx, YW - 0.012, RZ - hh)), Vector((RX + dx, YW - 0.012, RZ + hh)), 0.009, 0.009, segs=6), C("#8b7a3c"), 0)
put(FL, tube(Vector((RX - 0.2, YW - 0.012, RZ)), Vector((RX + 0.2, YW - 0.012, RZ)), 0.009, 0.009, segs=6), C("#8b7a3c"), 0)

# ---------------------------------------------------------------- the notice board (layer "notice-board", in the alcove)
BY = YW + AD - 0.03
put(BD, bx(BC + 0.12, BC + 0.88, BY - 0.05, BY, 0.6, 1.36, bevel=0.01), C("#6a4426"), 1.0)
put(BD, bx(BC + 0.17, BC + 0.83, BY - 0.065, BY - 0.04, 0.65, 1.31), NOISE("cork", ["#b98149", "#c58c52", "#cf9a5f", "#bf874e"], 30.0, 2.0), 0)
for k, (x0, z0, w, h, col, rot) in enumerate(((0.21, 1.02, 0.25, 0.22, "#fffaf0", -4), (0.5, 1.06, 0.28, 0.19, "#bfe3ff", 3),
                                              (0.24, 0.72, 0.22, 0.2, "#ffe08a", 2), (0.52, 0.74, 0.26, 0.21, "#ffd0dc", -3))):
    cx_, cz_ = BC + x0 + w / 2, z0 + h / 2
    bm = bx(-w / 2, w / 2, -0.004, 0.004, -h / 2, h / 2)
    put(BD, xform(bm, Matrix.Translation((cx_, BY - 0.075, cz_)) @ Matrix.Rotation(math.radians(rot), 4, "Y")), C(col), 0.5)
    for q in range(2):                                                                 # a few written lines (no words)
        put(BD, xform(bx(-w * 0.35, w * (0.3 - q * 0.15), -0.002, 0.002, -0.006, 0.006),
                      Matrix.Translation((cx_, BY - 0.081, cz_ - 0.02 - q * 0.05)) @ Matrix.Rotation(math.radians(rot), 4, "Y")), C("#9a8f84"), 0)
    put(BD, ellipsoid(Vector((cx_, BY - 0.09, z0 + h - 0.03)), (0.022, 0.014, 0.022), segs=10, rings=6), C("#d8352a"), 0.6)

# ---------------------------------------------------------------- side walls: low cut-away walls with a veranda outside
SW_H = 0.45
for side in (0, 1):
    xi = 1.0 if side == 0 else cols - 1.0              # inner face
    xo = xi - 0.34 if side == 0 else xi + 0.34         # outer face
    a, b = min(xi, xo), max(xi, xo)
    put(FL, gb(a, b, 1.0, rows - 1 + 0.35, 0, SW_H - 0.05), C(PLASTER_DK), 0.9)
    put(FL, gb(a - 0.02, b + 0.02, 1.0, rows - 1 + 0.35, SW_H - 0.05, SW_H), C(CAP), 1.0)
    put(FL, gb(a + 0.05, b - 0.05, 1.0, rows - 1 + 0.35, SW_H, SW_H + 0.006), C(CAPL), 0)
    put(FL, gb(a - 0.015, b + 0.015, 1.0, rows - 1 + 0.35, 0, 0.08), C(BASEB), 0.8)
    for r in (1.0, 3.5, 6.0, rows - 1 + 0.17):           # posts poking up through the cap, end grain on top
        put(FL, gb(a - 0.03, b + 0.03, r - 0.09 if r > 1 else r, r + 0.09, 0, SW_H + 0.08), C(POST), 1.0)
        put(FL, gb(a, b, r - 0.06 if r > 1 else r, r + 0.06, SW_H + 0.08, SW_H + 0.085), C("#b48a5e"), 0)
    # the veranda (engawa): weathered boards running along the wall, an edge beam
    e0, e1 = (0.0, a) if side == 0 else (b, float(cols))
    n = 4; w = (e1 - e0) / n
    for i in range(n):
        put(FL, gb(e0 + i * w + 0.008, e0 + (i + 1) * w - 0.008, 1.0, rows - 1 + 0.35, -0.012, 0.0), C(ENG[i % 3]), 0)
    edge = (e0, e0 + 0.07) if side == 0 else (e1 - 0.07, e1)
    put(FL, gb(edge[0], edge[1], 1.0, rows - 1 + 0.35, -0.012, 0.01), C("#6e4a2c"), 0.6)
# veranda along the front, outside the front wall, and the door step
FW0, FW1 = rows - 1, rows - 1 + 0.35
for j in range(3):
    r0 = FW1 + j * (rows - FW1) / 3; r1 = FW1 + (j + 1) * (rows - FW1) / 3
    put(FL, gb(0, cols, r0 + 0.008, r1 - 0.008, -0.012, 0.0), C(ENG[j % 3]), 0)
for x in range(0, cols + 1, 3):                                       # board ends
    put(FL, gb(x + 0.4 - 0.006, x + 0.4 + 0.006, FW1, rows, 0.0, 0.0006), C("#5e3d24"), 0)
# the threshold (a wooden sill with its groove) and a rush door mat inside the door
put(FL, gb(DC + 0.02, DC + 0.98, FW0 - 0.02, FW1, 0.0, 0.03), C("#b88a58"), 0.8)
put(FL, gb(DC + 0.06, DC + 0.94, FW0 + 0.12, FW0 + 0.16, 0.03, 0.0305), C("#7a5232"), 0)
# a stepping stone outside the door, on the veranda
put(FL, ellipsoid(G(DC + 0.5, rows - 0.3, 0.0), (0.36, 0.2 * K, 0.06), segs=18, rings=6), NOISE("stone", ["#9c978c", "#a8a397", "#b1ac9f", "#a29d91"], 9.0), 1.0)

# ===================================================================================== FRONT WALL (layer "wall-front", drawn over the hero)
for c0, c1 in ((0, DC), (DC + 1, cols)):
    put(FR_, gb(c0, c1, FW0, FW1, 0, SW_H - 0.05), C(PLASTER_DK), 1.0)
    put(FR_, gb(c0, c1, FW0, FW1 + 0.015, 0, 0.09), C(BASEB), 0.8)
    n = int(round((c1 - c0) / 0.2)); w = (c1 - c0) / n
    for i in range(n):                                                 # vertical boards on its outer face
        put(FR_, gb(c0 + i * w + 0.006, c0 + (i + 1) * w - 0.006, FW1, FW1 + 0.012, 0.09, SW_H - 0.06), C(WAIN[i % 3]), 0)
    put(FR_, gb(c0 - (0.02 if c0 else 0), c1 + (0.02 if c1 < cols else 0), FW0 - 0.02, FW1 + 0.02, SW_H - 0.05, SW_H), C(CAP), 1.0)
    put(FR_, gb(c0 + 0.05, c1 - 0.05, FW0 + 0.05, FW1 - 0.05, SW_H, SW_H + 0.006), C(CAPL), 0)
    for x in ((c0 + 0.66, (c0 + c1) / 2) if c0 == 0 else ((c0 + c1) / 2, c1 - 0.66)):
        put(FR_, gb(x - 0.09, x + 0.09, FW0 - 0.03, FW1 + 0.03, 0, SW_H + 0.08), C(POST), 1.0)
        put(FR_, gb(x - 0.06, x + 0.06, FW0, FW1, SW_H + 0.08, SW_H + 0.085), C("#b48a5e"), 0)
for x in (DC, DC + 1):                                                 # door posts with caps
    put(FR_, gb(x - 0.1, x + 0.1, FW0 - 0.04, FW1 + 0.04, 0, 0.78), C(POST), 1.0)
    put(FR_, gb(x - 0.12, x + 0.12, FW0 - 0.06, FW1 + 0.06, 0.78, 0.84), C(CAP), 1.0)
    put(FR_, gb(x - 0.08, x + 0.08, FW0 - 0.02, FW1 + 0.02, 0.84, 0.845), C("#b48a5e"), 0)

# ===================================================================================== MOVING PARTS (separate sprites)
# leaf shadows on the shoji paper: two leafy branches outside, swaying (opaque silhouettes; the pack step turns
# them into soft shadow and masks them to the paper, using the "pmask" render)
LV = "leaves"; FRAMES[LV] = NF
def branch(root, ang0, length, seed, sway, f):
    rr = random.Random(seed)
    T = 2 * math.pi * (f - 1) / NF
    pts = [root]; a = ang0 + sway * math.sin(T); p = root
    for k in range(6):
        a += rr.uniform(-0.18, 0.18) + 0.02 * math.sin(T + k)
        q = p + Vector((math.cos(a), 0, math.sin(a))) * (length / 6)
        put(LV, tube(Vector((p.x, YW - 0.035, p.z)), Vector((q.x, YW - 0.035, q.z)), 0.02 - k * 0.002, 0.018 - k * 0.002, segs=5), F("#ffffff"), 0, f, False)
        pts.append(q); p = q
    for k in range(1, 7):
        base = pts[k]
        for s in (-1, 1):
            ta = a + s * rr.uniform(0.6, 1.1) + 0.12 * math.sin(T * 2 + k + s)
            tl = rr.uniform(0.12, 0.22)
            tip = base + Vector((math.cos(ta), 0, math.sin(ta))) * tl
            put(LV, tube(Vector((base.x, YW - 0.035, base.z)), Vector((tip.x, YW - 0.035, tip.z)), 0.008, 0.005, segs=4), F("#ffffff"), 0, f, False)
            for m in range(3):
                la = ta + rr.uniform(-0.9, 0.9) + 0.25 * math.sin(T * 2 + m + k)
                lc = base + (tip - base) * (0.45 + 0.3 * m) + Vector((math.cos(la), 0, math.sin(la))) * 0.05
                bm = disc(0, 0, 0, 0.06, 0.026, n=12)
                put(LV, xform(bm, Matrix.Translation((lc.x, YW - 0.036, lc.z)) @ Matrix.Rotation(-la, 4, "Y")), F("#ffffff"), 0, f, False)
for f in range(1, NF + 1):
    branch(Vector((0.6, 0, 2.62)), -0.28, 3.4, 5, 0.05, f)
    branch(Vector((2.2, 0, 2.05)), 0.15, 2.2, 9, 0.06, f)
    branch(Vector((14.4, 0, 2.6)), math.pi + 0.22, 3.6, 13, 0.05, f)
    branch(Vector((10.6, 0, 2.66)), math.pi - 0.1, 1.8, 17, 0.07, f)
# the paper mask (white where the transom paper shows, holes where the lattice is)
PM = "pmask"
for b0, b1 in BAYS:
    put(PM, bx(b0 + 0.085, b1 - 0.085, YW - 0.03, YW - 0.02, H_NAG, H_TR), F("#ffffff"), 0, None, False)
    nV = int(round((b1 - b0) / 0.5)); wV = (b1 - b0) / nV
    for i in range(1, nV):
        put(PM, bx(b0 + i * wV - 0.012, b0 + i * wV + 0.012, YW - 0.05, YW - 0.04, H_NAG, H_TR), HOLD(), 0, None, False)
    for zz in (H_NAG + 0.62 * (H_TR - H_NAG),):
        put(PM, bx(b0, b1, YW - 0.05, YW - 0.04, zz - 0.009, zz + 0.009), HOLD(), 0, None, False)

# sunlight through the door: a warm patch on the floor with leaf dapples drifting in it
DL = "doorlight"; FRAMES[DL] = NF
def door_patch():
    return quad_xy([(G(DC + 0.04, FW0).x, G(0, FW0).y), (G(DC + 0.96, FW0).x, G(0, FW0).y),
                    (DC + 1.55, G(0, FW0 - 1.9).y), (DC + 0.55, G(0, FW0 - 1.9).y)], 0.003)
DAP = [(rnd.uniform(-0.3, 1.6), rnd.uniform(0.0, 2.0), rnd.uniform(0.06, 0.14), rnd.uniform(0, 6.28)) for _ in range(16)]
for f in range(1, NF + 1):
    T = 2 * math.pi * (f - 1) / NF
    put(DL, door_patch(), F("#ffffff"), 0, f, False)
    for (dx, dr, rr_, ph) in DAP:
        cx_ = DC + dx + 0.08 * math.sin(T + ph); cr = FW0 - dr + 0.05 * math.cos(T + ph * 1.3)
        put(DL, disc(cx_, G(0, cr).y, 0.006, rr_, rr_ * 0.6 * K, n=14, normal="z"), HOLD(), 0, f, False)

# ===================================================================================== objects, sun
flush()
for key, mat_, z, sx, sy in GRAD_OBJS:
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free(); me.materials.append(MATS[mat_])
    ob = bpy.data.objects.new(key, me); coll(FL).objects.link(ob); vis(ob, False)
    ob.location = G(7.5, 5.0, z); ob.scale = (sx, sy * K, 1)
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = SUN; sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new("Sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
sc.world = None

# ===================================================================================== render targets (render_static.py)
TOP = 1.35
T = [
    {"name": "room", "layers": [FL, BD, FR_], "rect": [0, 0, cols, rows], "top": TOP, "anchor": [0, 0],
     "note": "HOME DOJO v3, the whole room (same 15 x 10 grid as the room in use; the picture reaches 1.35 tiles above row 0, "
             "anchorPx = the grid's top-left corner, tile (0,0)). Draw floor first (under everything: floor, back wall, side walls, veranda, "
             "door mat), then notice-board (the board in the alcove on top-wall column 8), then the decorations and the hero, then "
             "wall-front ABOVE them (the low front wall and the door posts).",
     "info": {"tiles": ROOM["tiles"], "board": ROOM["board"]}},
    {"name": "dojo3-leaves", "layers": [LV], "rect": [1, -1.2, 14, -0.65], "top": 0, "anchor": [0, 0], "frames": [1, NF], "fps": 8, "loop": True,
     "note": "Leaf shadows swaying on the shoji transom paper (seamless loop). Place it at the room's tile (0,0) like the room (anchorPx is "
             "that point), right after the room's floor layer. Already soft and see-through; with reduced motion show frame 0 still."},
    {"name": "dojo3-pmask", "layers": [PM], "rect": [1, -1.2, 14, -0.65], "top": 0, "anchor": [0, 0],
     "note": "build helper only (the paper mask for the leaves); the pack step removes it"},
    {"name": "dojo3-door-light", "layers": [DL], "rect": [DC - 0.5, FW0 - 2.1, DC + 2.0, FW0 + 0.1], "top": 0, "anchor": [0, 0], "frames": [1, NF],
     "fps": 8, "loop": True,
     "note": "Sunlight coming in through the door, with leaf dapples drifting in it (seamless loop). Place it at the room's tile (0,0) "
             "(anchorPx is that point), on the floor: after the room's floor layer, under mats, mess and the hero. Draw with ADD blend "
             "(or normal: it is already see-through). In the evening, hide it or tint it blue."},
]
sc["static_targets"] = json.dumps(T)
os.makedirs(os.path.dirname(A.out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=A.out, compress=True)
print("saved", A.out, "objects", len(bpy.data.objects))
