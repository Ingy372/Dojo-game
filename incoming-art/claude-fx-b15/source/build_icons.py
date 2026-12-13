"""
Dojo Ascent - art audit B15 part 3: Seal medallion stages, three missing Seal slot pictures, the two Fighting Style
card pictures and the elite rank star, modelled (Claude Code, Dec 12, 2026).

  seal-medallion-1..4  replaces the disc + drawStageRings() (ui/Celebrations.ts 325-340, art/stageRings.ts):
                       the dark medallion disc with 0 / 1 / 2 / 3 bronze rings (stage 4 adds 8 pearls), and a shine
                       sweeping round the rings (16 frames, 12 fps, loop: sweep, then a rest).
  seal-medallion-shine the same shine sweeping over the face of the disc, drawn OVER the family picture.
  slot escape / throw / advancing   the missing Seal family pictures (art/slotIcons.ts lines 2, 32), in the slot
                       medallion kit (incoming-art/icons-slots: paper rim, coloured ring, cream face, warm ink).
  style stance / virtue the Fighting Style card pictures (scenes/HomeScene.ts ~1606, glyphs in fighting-style.json).
  elite-star           the gold star over an elite's health bar (scenes/GameScene.ts ~1659, now 4 px circles).

Everything is drawn in pixels of the @2x file (unit = 1/160 world, rendered at 160 px per tile): icons are 256 x 256
(@2x) and the finishing step makes the 128 x 128 files; the star renders at 96 x 96 and is shrunk to 24 (@2x) and 12.

    blender -b -P build_icons.py -- --out <abs>/icons.blend
    blender -b <abs>/icons.blend -P incoming-art/tools/render_static.py -- --out <abs raw dir> --ppt 160 --samples 24
"""
import bpy, sys, os, math, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_b15 import *
from mathutils import Vector

U = 1 / 160
NS = 16                                   # shine loop frames
INK = "#3a2822"                           # the slot icons' warm ink
GI, SKIN, HAIR, BELT, SHOE = "#faf6ec", "#f2be92", "#46322e", "#3a528a", "#4a6296"
CREAM, PAPER = "#faf2de", "#e8debe"
ARROW = "#2c6caa"
LILAC = "#9a86d0"
GOLD = "#f6ba3a"

def rgb(c): return rgbhex(c)

# ================================================================== 1. Seal medallion stages + shine
DISC, DISC_RIM, BRONZE, PEARL = "#2a2238", "#6a5a80", "#c07a2c", "#f3ead8"
def band_mat(name, pivot, width=26, alpha=0.38):
    """See-through except a soft white diagonal band (pivot coords, px); returns (material, position value node)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = pivot
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = (0.7071, 0, 0.7071)
    pos = nt.nodes.new("ShaderNodeValue"); pos.outputs[0].default_value = -999
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = width / 2
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.use_clamp = True
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = alpha
    emit = nt.nodes.new("ShaderNodeEmission"); emit.inputs["Color"].default_value = (1, 0.98, 0.92, 1)
    clear = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(tc.outputs["Object"], dot.inputs[0]); L(dot.outputs["Value"], sub.inputs[0]); L(pos.outputs[0], sub.inputs[1]); L(sub.outputs[0], ab.inputs[0])
    L(ab.outputs[0], dv.inputs[0]); L(dv.outputs[0], inv.inputs[1]); L(inv.outputs[0], mul.inputs[0]); L(mul.outputs[0], mix.inputs["Fac"])
    L(clear.outputs[0], mix.inputs[1]); L(emit.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs["Surface"])
    return m, pos
def sweep_pos(f, span=150):
    """Shine position per frame: crosses in frames 1-7, then rests off the medallion."""
    k = (f - 1) / 6
    return -span + 2 * span * k if k <= 1 else 999

for st in (1, 2, 3, 4):
    sp = Spot(f"seal-medallion-{st}", 2.0 + (st - 1) * 2.0, 2.0, unit=U, outline=0.024)
    shines = []
    def shiny(hexc, shadow=None):
        m, v = shine_add(M(hexc, shadow=shadow), sp.piv, width=22, strength=0.7); shines.append(v); return m
    sp.put("disc", disc(88, 10, y=4, segs=72), M(DISC))
    sp.put("rim", annulus(80, 90, 8, y=-2, segs=72, bevel=2.5), shiny(DISC_RIM))
    for k in range(st - 1):
        sp.put(f"ring{k}", torus(95 + 8 * k, 3.8, segs=96, rsegs=12), shiny(BRONZE, 0.7))
    if st == 4:
        for k in range(8):
            a = k / 8 * 2 * math.pi + math.pi / 8
            sp.put(f"pearl{k}", ellipsoid((math.cos(a) * 111, -4, math.sin(a) * 111), (5.6, 5.6, 5.6), segs=14, rings=8), shiny(PEARL, 0.8))
    for f in range(1, NS + 1):
        for v in shines: key_value(v, f, sweep_pos(f, 140))
    sp.icon_target(f"seal-medallion-{st}", 0.8, f"Seal medallion, stage {st}: dark disc" + ("" if st == 1 else f" + {st - 1} bronze ring{'s' if st > 2 else ''}") +
                   (" + 8 pearls" if st == 4 else "") + ". Draw the family picture on top (disc radius 88 px @2x = 44 at 1x)",
                   frames=[1, NS], fps=12, loop=True, group="icons2x")
sp = Spot("seal-medallion-shine", 10.0, 2.0, unit=U, outline=0.0)
m, v = band_mat("medal_band", sp.piv)
sp.put("band", disc(88, 1, y=-40, segs=72), m, outline=False)
for f in range(1, NS + 1): key_value(v, f, sweep_pos(f, 120))
sp.icon_target("seal-medallion-shine", 0.8, "Shine sweeping over the medallion face, drawn OVER the family picture (same timing as the rings)",
               frames=[1, NS], fps=12, loop=True, group="icons2x")

# ================================================================== 2. slot medallion kit + figures
def slot_base(sp, rim):
    sp.put("paper", disc(112, 10, y=6, segs=80), M(PAPER, shadow=0.8))
    sp.put("paperlip", annulus(100, 111, 4, y=0, segs=80, bevel=1.5), M(lighten(PAPER, 0.35), shadow=0.85), outline=False)
    sp.put("rim", annulus(84, 100, 10, y=-2, segs=80, bevel=3), M(rim, shadow=0.72))
    sp.put("rimin", annulus(81, 85, 6, y=-1, segs=80), M(lighten(rim, 0.55), flat=True), outline=False)
    sp.put("face", disc(82, 4, y=1, segs=80), M(CREAM, flat=True), outline=False)
    # the face's soft dish shadow (top-left), as on the drawn set
    sp.put("dish", slab(circle_pts(82, 64, a0=95, a1=265) + circle_pts(76, 64, a0=265, a1=95, cx=5, cz=-5)[1:-1], 0.6, y=-1.2), M("#e9dbb8", flat=True), outline=False)

def clip(bm, keep):
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context="VERTS"); return bm

def kid(sp, J, fd=1, y=-30, eyes=True, scale=1.0):
    """A chibi student in a white gi (as the drawn slot set): J = joints in px (x right, z up). fd = facing (+1 right)."""
    P = lambda k, dy=0: Vector((J[k][0], y + dy, J[k][1]))
    put = sp.put
    # back limbs first (deeper)
    for side, dy in (("b", 14), ("f", -14)):
        put(f"thigh{side}", tube(P("hip", dy), P("kn_" + side, dy), 12, 10.5, segs=16), GI)
        put(f"shin{side}", tube(P("kn_" + side, dy), P("an_" + side, dy), 10.5, 9.5, segs=16), GI)
        put(f"knee{side}", ellipsoid(P("kn_" + side, dy), (10.5, 10.5, 10.5), segs=14, rings=8), GI, outline=False)
        a = P("an_" + side, dy); toe = J.get("toe_" + side, fd)
        put(f"shoe{side}", ellipsoid(a + Vector((toe * 6, 0, -4)), (13, 9, 8), segs=16, rings=8), SHOE)
    hip, neck = P("hip"), P("neck")
    put("torso", tube(hip, neck, 21, 23, segs=24), GI)
    put("shoulders", ellipsoid(neck, (23, 15, 10), segs=20, rings=10), GI, outline=False)
    put("lapel", slab([(-8, 0), (8, 0), (0, -14)], 1.5, y=0, ), M(SKIN, flat=True), outline=False,
        at=(neck.x, neck.y - 16, neck.z - 1))
    d = (neck - hip).normalized()
    put("belt", tube(hip + d * 2, hip + d * 11, 22.5, 22.5, segs=24), BELT)
    k = hip + d * 6.5 + Vector((fd * 6, -22, 0))
    put("knot", ellipsoid(k, (6, 4, 5), segs=12, rings=6), BELT)
    put("tail1", strip(k, k + Vector((fd * 5, -2, -15)), 5, 2.5), BELT)
    put("tail2", strip(k, k + Vector((-fd * 4, -2, -14)), 5, 2.5), BELT)
    for side, dy in (("b", 18), ("f", -26)):
        s, e, h = P("sh_" + side, dy), P("el_" + side, dy), P("ha_" + side, dy)
        put(f"upper{side}", tube(s, e, 10, 9, segs=14), GI)
        put(f"lower{side}", tube(e, h, 9, 8, segs=14), GI)
        put(f"elbow{side}", ellipsoid(e, (9, 9, 9), segs=12, rings=6), GI, outline=False)
        flat = J.get("palm_" + side)
        if flat: put(f"hand{side}", ellipsoid(h + (h - e).normalized() * 6, (6, 11, 12), segs=14, rings=8), SKIN)
        else: put(f"fist{side}", ellipsoid(h + (h - e).normalized() * 6, (11, 11, 10.5), segs=14, rings=8), SKIN)
    hd = P("head", -6)
    put("head", ellipsoid(hd, (23, 21, 22), segs=28, rings=16), SKIN)
    put("hairback", ellipsoid(hd + Vector((-fd * 3, 9, 4)), (25, 18, 23), segs=24, rings=12), HAIR)
    cap = clip(ellipsoid(hd + Vector((-fd * 1.5, 1, 3)), (24.5, 22.5, 22.5), segs=28, rings=16), lambda c: c.z > hd.z + 9 - 3 * fd * (c.x - hd.x) / 24 or c.y > hd.y + 4)
    put("hair", cap, HAIR)
    if eyes:
        for ex in (-6.5, 8.5):
            x_ = fd * 5 + ex; ey = -21 * math.sqrt(max(0.05, 1 - (x_ / 23) ** 2 - (2 / 22) ** 2)) - 1.0
            put(f"eye{ex}", ellipsoid(hd + Vector((x_, ey, -2)), (3.3, 1.8, 4.8), segs=10, rings=6), M("#2a1e1c", flat=True), outline=False)
        put("mouth", torus(4.5, 1.1, segs=12, rsegs=6, arc=(200, 340), center=(hd.x + fd * 6, hd.y - 21.5, hd.z - 9)), M("#8a3a2e", flat=True), outline=False)

def arrow(sp, name, path, w=13, head_w=34, head_l=26, y=-80, col=ARROW):
    sp.put(name, slab(arrow_pts(path, w, head_w, head_l), 5, bevel=1.2, y=y), M(col, shadow=0.75))

def burst(sp, name, x, z, r=13, y=-70):
    sp.put(name, star3d(r, 0.45, 4, n=8), M(GOLD, shadow=0.8), smooth=False, at=(x, y, z))

def creature_paw(sp, x, z, y=-50, dirx=1):
    """A shadow creature's arm and paw coming in from the side (lilac, 3 blunt claws), as in the Lock (wrist) picture."""
    sp.put("arm", tube((x - dirx * 52, y + 8, z - 6), (x - dirx * 10, y + 2, z), 11, 12.5, segs=16), M(darken(LILAC, 0.15)))
    sp.put("paw", ellipsoid((x, y, z), (19, 15, 17), segs=20, rings=10), M(LILAC))
    sp.put("thumb", ellipsoid((x - dirx * 2, y - 8, z + 13), (8, 6, 6), rot=(0, 30 * dirx, 0), segs=12, rings=6), M(LILAC))
    for k, dz in enumerate((-9, 0, 9)):
        sp.put(f"claw{k}", ellipsoid((x + dirx * 18, y - 4, z + dz), (6, 4, 3.6), segs=10, rings=6), M("#f3ead8"))
    for k, (dz, ln) in enumerate(((14, 22), (-2, 30), (-17, 18))):   # speed lines behind the paw
        sp.put(f"speed{k}", tube((x - dirx * (56 + ln), y - 6, z + dz), (x - dirx * 56, y - 6, z + dz), 2.6, 2.6, segs=8), M(ARROW, flat=True))

RIMS = {"escape": rgb((36, 172, 140)), "throw": rgb((224, 112, 172)), "advancing": rgb((48, 188, 212)), "style": rgb((255, 209, 102))}
col = 2.0
def slot_spot(name):
    global col
    # 0.9: the drawn set's outer ring is about 102 px (@2x) from the centre; the kit is drawn at 112
    sp = Spot("slot-" + name, col, 6.0, unit=U * 0.9, outline=0.022, ink=INK); col += 2.0; return sp

# ---- Escape: the student slips off the line; a shadow paw punches past where they were
sp = slot_spot("escape"); slot_base(sp, RIMS["escape"])
creature_paw(sp, -20, 40, y=-46)
kid(sp, dict(hip=(16, -16), neck=(28, 24), head=(36, 48), sh_f=(36, 20), el_f=(50, 6), ha_f=(52, 28), sh_b=(20, 22), el_b=(10, 8), ha_b=(16, 30),
             kn_f=(36, -42), an_f=(48, -64), kn_b=(-2, -42), an_b=(-14, -64)), fd=1, y=-36)
arrow(sp, "arrow", [(-44, -70), (-10, -80), (24, -80), (60, -66)], w=13, head_w=32, head_l=24, y=-84)
sp.icon_target("slot-escape", 0.8, "Seal family Escape: the student slips off the line as a shadow paw punches past (rim green-teal (36,172,140), the drawn set's Escape colour)", group="icons2x")

# ---- Throw: the student tumbles a shadow creature over the hip
sp = slot_spot("throw"); slot_base(sp, RIMS["throw"])
kid(sp, dict(hip=(-30, -26), neck=(-24, 16), head=(-24, 42), sh_f=(-14, 12), el_f=(2, 26), ha_f=(16, 38), sh_b=(-34, 12), el_b=(-48, 24), ha_b=(-40, 40),
             kn_f=(-4, -50), an_f=(4, -70), kn_b=(-54, -48), an_b=(-64, -68)), fd=1, y=-30)
cr = sp.group("creature", loc=(44, -40, 28)); cr.rotation_euler = (0, math.radians(150), 0)
sp.put("cbody", ellipsoid((0, 0, 0), (25, 20, 23), segs=24, rings=12), M(LILAC), parent=cr)
for k, ex in enumerate((-8, 8)):
    sp.put(f"ceye{k}", ellipsoid((ex, -18, 4), (5, 3, 6), segs=12, rings=6), M("#fff8ee", flat=True), outline=False, parent=cr)
    sp.put(f"cpup{k}", ellipsoid((ex + 1, -20.5, 3), (2.4, 1.5, 3), segs=8, rings=4), M("#2a1e1c", flat=True), outline=False, parent=cr)
    sp.put(f"cfoot{k}", ellipsoid((ex * 1.3, 0, -22), (7, 7, 6), segs=12, rings=6), M(darken(LILAC, 0.18)), parent=cr)
    sp.put(f"carm{k}", ellipsoid((ex * 3.2, -2, 4), (6, 6, 8), segs=12, rings=6), M(darken(LILAC, 0.1)), parent=cr)
arc = [(40 + 58 * math.cos(math.radians(a)), 22 + 52 * math.sin(math.radians(a))) for a in range(150, -36, -12)]
arrow(sp, "arrow", arc, w=13, head_w=32, head_l=24, y=-86)
burst(sp, "land", 52, -54, r=14, y=-60)
sp.icon_target("slot-throw", 0.8, "Seal family Throw: the student tumbles a shadow creature over (rim rose pink (224,112,172), the drawn set's Throw colour)", group="icons2x")

# ---- Advancing: the student steps in with a two-hand push
sp = slot_spot("advancing"); slot_base(sp, RIMS["advancing"])
kid(sp, dict(hip=(-8, -20), neck=(6, 22), head=(12, 46), sh_f=(14, 16), el_f=(34, 16), ha_f=(50, 20), sh_b=(0, 18), el_b=(22, 6), ha_b=(42, 4),
             kn_f=(26, -40), an_f=(32, -66), kn_b=(-28, -42), an_b=(-46, -64), palm_f=True, palm_b=True), fd=1, y=-30)
arrow(sp, "arrow", [(-80, 6), (-58, 7), (-34, 6)], w=13, head_w=32, head_l=22, y=-80)
for k, (z, x0) in enumerate(((26, -74), (-14, -78))):
    sp.put(f"speed{k}", tube((x0, -70, z), (x0 + 30, -70, z), 2.6, 2.6, segs=8), M(ARROW, flat=True))
burst(sp, "push", 68, 12, r=12, y=-70)
sp.icon_target("slot-advancing", 0.8, "Seal family Advancing: the student steps in with a two-hand push (rim cyan (48,188,212): PLACEHOLDER colour, Jay picks)", group="icons2x")

# ---- Fighting Style: Stance (two footprints) and Virtue (a four-point star), gold ring as the code's card stroke
sp = slot_spot("stance"); slot_base(sp, RIMS["style"])
def foot(sp, name, x, z, ang, mirror=1):
    g = sp.group(name, loc=(x, -6, z)); g.rotation_euler = (0, math.radians(ang), 0); g.scale = (1.3, 1.3, 1.3)
    sole = [(mirror * 11 * math.cos(math.radians(a)) * (1.0 if math.sin(math.radians(a)) > 0 else 0.86) + mirror * (3 if math.sin(math.radians(a)) > 0 else 0),
             24 * math.sin(math.radians(a)) - 2) for a in range(0, 360, 15)]
    sp.put(name + "sole", slab(sole, 5, bevel=2), M(ARROW, shadow=0.75), parent=g)
    for k, (tx, tz, r) in enumerate(((-7, 30, 5.2), (1, 33, 4.4), (8, 31, 3.9), (13, 27, 3.4), (16, 21, 3.0))):
        sp.put(f"{name}toe{k}", ellipsoid((mirror * (tx - 1), 0, tz), (r, 3, r), segs=12, rings=6), M(ARROW, shadow=0.75), parent=g)
foot(sp, "footL", -26, -30, 8, mirror=-1)
foot(sp, "footR", 26, 2, -8, mirror=1)
sp.icon_target("style-stance", 0.8, "Fighting Style card: Stance (two footprints, the 👣 glyph modelled; gold ring = the card's stroke colour)", group="icons2x")
sp = slot_spot("virtue"); slot_base(sp, RIMS["style"])
sp.put("star", star3d(62, 0.3, 16, n=4), M(GOLD, shadow=0.78), smooth=False, at=(0, -8, 0))
sp.put("core", star3d(26, 0.34, 20, n=4), M("#ffe08a", flat=True), outline=False, smooth=False, at=(0, -10, 0))
for k, (x, z, r) in enumerate(((44, 44, 15), (-46, -40, 12), (50, -34, 8))):
    sp.put(f"spark{k}", star3d(r, 0.32, 5, n=4), M("#fff1c4", shadow=0.85), smooth=False, at=(x, -8, z))
sp.icon_target("style-virtue", 0.8, "Fighting Style card: Virtue (a gold four-point star, the ✦ glyph modelled)", group="icons2x")

# ================================================================== 3. elite rank star (rendered at 96, shrunk to 24 and 12)
sp = Spot("elite-star", 2.0, 10.0, unit=U, outline=0.05, tilt=-35)
sp.put("star", star3d(40, 0.5, 11, n=5), M("#ffd23f", shadow=0.72), smooth=False)
sp.icon_target("elite-star", 0.3, "Elite rank star over the health bar (one per elite rank)", group="star")

save(A.out, NS)
