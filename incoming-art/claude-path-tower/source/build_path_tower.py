"""
Dojo Ascent - art audit batch B3 (Claude Code, Dec 12, 2026): the Path screen's Tower.
Replaces the Tower drawn in code on the Path screen (HomeScene.renderTower) and the small Tower icon on the
"Next in the game" card. Same identity as the shared Tower model (incoming-art/tools/tower_model.py): lavender
stone, corner pillars, gold eaves with upturned tips and bells, arched warm windows, slate pagoda roofs.

The Path shows one tier per belt, stacked. So the pieces are built to stack:
  path-tier        one tier: stone body and gold eaves (layer "stone"), the roof plus a sash round the body's foot
                   in light grey (layer "tint": the game multiplies it by the belt colour, like the belt layer),
                   and the windows (layer "glow": lit for cleared tiers, tinted dark for tiers not reached).
  path-tier-first  the bottom tier: the big door with banners and two stone lanterns instead of side windows.
  path-spire       the top: the light in its gold cage on a spire (shown above the last tier).
  path-mist        a soft bank of cloud the game drifts across the next tier.
  path-tower-icon  the whole Tower, small (the "Next in the game" card).

Seen a little more from the front than the game camera (the pivot is tilted) so tiers stack like a pagoda.

    blender -b -P incoming-art/claude-path-tower/source/build_path_tower.py -- --out <abs>/incoming-art/claude-path-tower/source/path_tower.blend
    blender -b <abs>/.../path_tower.blend -P incoming-art/tools/render_static.py -- --out <abs>/incoming-art/claude-path-tower/sprites --ppt 120
"""
import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, add_hull, ellipsoid, tube, box
import tower_model

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.name = "PathTower"
scene.frame_start, scene.frame_end = 1, 1
K = 1 / math.sin(math.radians(35))
OUT_W = 0.02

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

STONE, STONE_B, STONE_DK, STONE_LT = "#a7afd6", "#b6bde0", "#8389b8", "#cdd1ea"
GOLD, GOLD_LT, WOOD, RED, WARM = "#d9a441", "#f2c96a", "#4a3020", "#c23b30", "#ffe39a"
SOFFIT, BRACKET = "#6a3f2c", "#8a3a2c"
TINT, TINT_DK = "#ececec", "#c9c9c9"     # multiplied by the belt colour in the game

def oct_pts(r, a0=math.pi / 8):
    return [(r * math.cos(a0 + k * math.pi / 4), r * math.sin(a0 + k * math.pi / 4)) for k in range(8)]

TARGETS = []
class Piece:
    """One sprite: a pivot at its own spot on the ground, tilted towards the camera."""
    def __init__(self, name, idx, half_w, half_h, tilt=-29.0, scale=1.0, ow=OUT_W):
        self.name, self.ow, self.hw, self.hh = name, ow, half_w, half_h
        self.c = Vector((3.0 + idx * 8.0, -3.0 * K, 0.0))
        self.piv = bpy.data.objects.new(name + "_pivot", None); scene.collection.objects.link(self.piv)
        self.piv.matrix_world = Matrix.Translation(self.c) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(scale, 4)
        self.layers = []; self.top = 0.0
    def add(self, lay, part, bm, color, outline=True, flat=False):
        lname = f"{self.name}-{lay}"
        if lname not in self.layers: self.layers.append(lname)
        me = bpy.data.meshes.new(f"{self.name}_{part}")
        for f in bm.faces: f.smooth = not flat
        bm.to_mesh(me); bm.free(); me.materials.append(M(color, flat))
        ob = bpy.data.objects.new(me.name, me); layer(lname).objects.link(ob)
        obs = [ob] + ([add_hull(ob, layer(lname), OUTLINE, self.ow)] if outline else [])
        for o in obs: o.parent = self.piv; o.matrix_parent_inverse = Matrix.Identity(4)
        return ob
    def target(self, note, order=None):
        row = -self.c.y / K
        TARGETS.append(dict(name=self.name, layers=order or self.layers, group="path",
                            rect=[self.c.x - self.hw, row - self.hh, self.c.x + self.hw, row + self.hh], top=self.top,
                            anchor=[self.c.x, row], note=note))

# ------------------------------------------------------------------ one tier (body z 0..H, roof above it)
R, R_TOP, H = 1.0, 0.94, 0.95
EAVE = 1.42
def tier(p, first=False):
    S = lambda lay, part, bm, col, **kw: p.add(lay, part, bm, col, **kw)
    S("stone", "body", tube((0, 0, 0), (0, 0, H), R, R_TOP, segs=8), STONE)
    for j in (1, 2):
        zz = H * j / 3.0; rr = R + (R_TOP - R) * j / 3.0
        S("stone", f"course{j}", tube((0, 0, zz - 0.012), (0, 0, zz + 0.012), rr + 0.008, rr + 0.008, segs=8), STONE_DK, outline=False)
    for k, (px, py) in enumerate(oct_pts(1.0)):
        if py < 0.5:
            S("stone", f"pillar{k}", tube((px * (R + 0.01), py * (R + 0.01), 0), (px * (R_TOP + 0.01), py * (R_TOP + 0.01), H), 0.06, 0.055, segs=6), STONE_DK, outline=False)
    # the belt sash round the foot of the tier (tinted)
    S("tint", "sash", tube((0, 0, 0.0), (0, 0, 0.11), R + 0.04, R + 0.035, segs=8), TINT)
    S("tint", "sashknot", box((0.3, -(R + 0.05) * math.cos(math.pi / 8), 0.06), (0.13, 0.04, 0.11), bevel=0.015), TINT_DK)
    ap_ = (R + R_TOP) / 2 * math.cos(math.pi / 8)
    faces = [(-math.pi / 2, 0.0), (-math.pi / 2 - math.pi / 4, 0.0), (-math.pi / 2 + math.pi / 4, 0.0)]
    if first: faces = faces[1:]
    for k, (a, _) in enumerate(faces):
        wx, wy = math.cos(a) * ap_, math.sin(a) * ap_
        rot = (0, 0, math.degrees(a) + 90)
        on = lambda d: (wx + math.cos(a) * d, wy + math.sin(a) * d)
        ww, wh, wz = 0.24, 0.36, H * 0.55
        fx, fy = on(-0.01)
        S("stone", f"winframe{k}", box((fx, fy, wz + 0.01), (ww * 1.4, 0.04, wh * 1.22), rot, bevel=0.01), STONE_DK, outline=False)
        S("stone", f"winframearch{k}", ellipsoid((fx, fy, wz + wh / 2 + 0.01), (ww * 0.7, 0.02, ww * 0.7), rot, segs=12, rings=6), STONE_DK, outline=False)
        gx, gy = on(0.045)
        S("glow", f"win{k}", box((gx, gy, wz - 0.02), (ww, 0.015, wh), rot), WARM, outline=False, flat=True)
        S("glow", f"winarch{k}", ellipsoid((gx, gy, wz + wh / 2 - 0.02), (ww / 2, 0.01, ww / 2), rot, segs=12, rings=6), WARM, outline=False, flat=True)
        mx, my = on(0.06)
        S("stone", f"winbar{k}", box((mx, my, wz + 0.02), (0.016, 0.008, wh + ww / 2), rot), STONE_DK, outline=False)
        S("stone", f"winbarh{k}", box((mx, my, wz + 0.02), (ww, 0.008, 0.016), rot), STONE_DK, outline=False)
        sx, sy = on(0.07)
        S("stone", f"winsill{k}", box((sx, sy, wz - wh / 2 - 0.04), (ww * 1.6, 0.08, 0.035), rot), STONE_LT, outline=False)
    if first:
        dz = 0.33
        S("stone", "doorrim", box((0, -ap_ - 0.01, dz), (0.5, 0.05, 0.58)), GOLD)
        S("stone", "doorrimarch", ellipsoid((0, -ap_ - 0.01, dz + 0.29), (0.25, 0.045, 0.19), segs=16, rings=6), GOLD)
        S("stone", "door", box((0, -ap_ - 0.06, dz - 0.01), (0.4, 0.04, 0.54)), WOOD)
        S("stone", "doorarch", ellipsoid((0, -ap_ - 0.06, dz + 0.26), (0.2, 0.035, 0.14), segs=16, rings=6), WOOD, outline=False)
        S("stone", "doorseam", box((0, -ap_ - 0.09, dz + 0.02), (0.018, 0.012, 0.56)), "#2e1d12", outline=False)
        S("glow", "doorgap", box((0, -ap_ - 0.095, 0.06), (0.32, 0.012, 0.03)), WARM, outline=False, flat=True)
        for side in (-1, 1):
            bx = side * 0.42
            S("stone", f"banner{side}", box((bx, -ap_ - 0.075, 0.48), (0.16, 0.02, 0.62)), RED)
            S("stone", f"bannercrest{side}", ellipsoid((bx, -ap_ - 0.085, 0.64), (0.05, 0.012, 0.05), segs=10, rings=4), GOLD_LT, outline=False)
            S("stone", f"bannerpole{side}", tube((bx - 0.11, -ap_ - 0.08, 0.8), (bx + 0.11, -ap_ - 0.08, 0.8), 0.015, 0.015, segs=6), GOLD, outline=False)
            lx = side * 1.32
            S("stone", f"lanbase{side}", box((lx, -0.9, 0.06), (0.17, 0.17, 0.12)), "#b9b4c8")
            S("stone", f"lanpost{side}", tube((lx, -0.9, 0.12), (lx, -0.9, 0.34), 0.04, 0.035, segs=8), "#cfc8ba")
            S("stone", f"lanbox{side}", box((lx, -0.9, 0.42), (0.15, 0.15, 0.14)), "#a9a4bc")
            S("glow", f"lanpane{side}", box((lx, -0.98, 0.42), (0.09, 0.01, 0.085)), WARM, outline=False, flat=True)
            S("stone", f"lanroof{side}", tube((lx, -0.9, 0.49), (lx, -0.9, 0.6), 0.14, 0.015, segs=4), "#4f5d8f")
        S("stone", "step", box((0, -1.0, 0.03), (0.62, 0.22, 0.06), bevel=0.01), STONE_LT)
    # eaves: soffit, brackets, gold rim, slate roof (tinted), gold tips and bells
    z = H
    S("stone", "soffit", tube((0, 0, z - 0.1), (0, 0, z + 0.005), R_TOP * 1.01, EAVE, segs=8), SOFFIT, outline=False)
    for k, (px, py) in enumerate(oct_pts(1.0)):
        if py < 0.3:
            S("stone", f"bracket{k}", box((px * (R_TOP + 0.1), py * (R_TOP + 0.1), z - 0.055), (0.07, 0.07, 0.08), (0, 0, math.degrees(math.atan2(py, px)))), BRACKET, outline=False)
    S("stone", "eave", tube((0, 0, z - 0.005), (0, 0, z + 0.05), EAVE + 0.02, EAVE + 0.02, segs=8), GOLD)
    S("tint", "roof", tube((0, 0, z + 0.045), (0, 0, z + 0.2), EAVE, R_TOP * 1.0, segs=8), TINT)
    S("tint", "roof2", tube((0, 0, z + 0.195), (0, 0, z + 0.3), R_TOP * 1.0, R_TOP * 0.82, segs=8), TINT)
    S("tint", "ridge", tube((0, 0, z + 0.28), (0, 0, z + 0.32), R_TOP * 0.85, R_TOP * 0.8, segs=8), TINT_DK, outline=False)
    # roof ribs: one line from each corner, so the slate reads as eight sloped faces
    for k, (px, py) in enumerate(oct_pts(1.0)):
        if py < 0.4:
            a = Vector((px * EAVE, py * EAVE, z + 0.06)); b = Vector((px * R_TOP * 0.84, py * R_TOP * 0.84, z + 0.3))
            mid = (a + b) / 2; d = b - a
            ob = S("tint", f"rib{k}", box((0, 0, 0), (0.035, 0.035, d.length)), TINT_DK, outline=False)
            ob.matrix_basis = Matrix.Translation(mid) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for k, (px, py) in enumerate(oct_pts(1.0)):
        ex, ey = px * (EAVE + 0.01), py * (EAVE + 0.01)
        S("stone", f"tip{k}", tube((ex, ey, z + 0.02), (px * (EAVE + 0.13), py * (EAVE + 0.13), z + 0.15), 0.04, 0.01, segs=5), GOLD_LT)
        if py < 0.2:
            S("stone", f"bell{k}", ellipsoid((px * (EAVE - 0.02), py * (EAVE - 0.02), z - 0.09), (0.035, 0.035, 0.05), segs=10, rings=6), GOLD, outline=False)

p = Piece("path-tier", 0, 1.9, 1.3); p.top = 0.5
tier(p)
p.target("One Path tier (one belt). Stack: tint = roof and foot sash, multiply by the belt colour; glow = windows "
         "(lit for cleared and current tiers, tinted dark otherwise). The body's foot is the anchor; the roof overhangs the tier above. "
         "Draw higher tiers first", order=["path-tier-stone", "path-tier-tint", "path-tier-glow"])

p = Piece("path-tier-first", 1, 1.9, 1.3); p.top = 0.5
tier(p, first=True)
p.target("The bottom Path tier (White Belt): the big door, banners and stone lanterns. Same layers and anchor as path-tier",
         order=["path-tier-first-stone", "path-tier-first-tint", "path-tier-first-glow"])

# ------------------------------------------------------------------ the spire and the light
p = Piece("path-spire", 2, 1.2, 1.4)
p.add("stone", "base", tube((0, 0, 0), (0, 0, 0.16), 0.62, 0.5, segs=8), STONE_B)
p.add("stone", "spire", tube((0, 0, 0.16), (0, 0, 0.7), 0.46, 0.06, segs=8), "#4f5d8f")
p.add("stone", "ring", tube((0, 0, 0.18), (0, 0, 0.24), 0.49, 0.47, segs=8), GOLD)
p.add("stone", "mast", tube((0, 0, 0.6), (0, 0, 1.25), 0.035, 0.03, segs=8), GOLD)
for k in range(6):
    a = k * math.pi / 3
    p.add("stone", f"cage{k}", tube((math.cos(a) * 0.17, math.sin(a) * 0.17, 0.82), (math.cos(a) * 0.2, math.sin(a) * 0.2, 1.12), 0.015, 0.015, segs=5), GOLD_LT, outline=False)
p.add("stone", "cagetop", tube((0, 0, 1.12), (0, 0, 1.2), 0.22, 0.06, segs=8), GOLD)
p.add("stone", "cagebot", tube((0, 0, 0.78), (0, 0, 0.83), 0.2, 0.22, segs=8), GOLD)
p.add("glow", "light", ellipsoid((0, 0, 0.97), (0.14, 0.14, 0.16), segs=16, rings=10), "#fff3c4", outline=False, flat=True)
p.target("Top of the Path Tower: the light in its gold cage on the spire. Glow = the light (the game pulses it). Anchor = the spire's foot",
         order=["path-spire-stone", "path-spire-glow"])

# ------------------------------------------------------------------ mist
p = Piece("path-mist", 3, 2.2, 0.8, tilt=-35)
for k, (x, z, rx, rz) in enumerate(((-1.35, 0.0, 0.6, 0.26), (-0.65, 0.08, 0.7, 0.34), (0.15, 0.02, 0.8, 0.3), (0.95, 0.1, 0.7, 0.34), (1.6, 0.0, 0.5, 0.24),
                                     (-1.0, -0.12, 0.6, 0.2), (0.5, -0.14, 0.9, 0.2))):
    p.add("cloud", f"puff{k}", ellipsoid((x, 0.02 * k, z), (rx, 0.2, rz), segs=20, rings=10), "#eeeaf8" if k < 5 else "#dcd6ee", outline=False)
p.target("Soft mist bank for the next tier (the game drifts it slowly and fades it)", order=["path-mist-cloud"])

# ------------------------------------------------------------------ the whole Tower, small (menu icon)
ic = Piece("path-tower-icon", 4, 0.8, 0.8, tilt=-25, scale=0.08, ow=0.25)
def add_tower(name, bm, hexc, outline=True, glow=False):
    ic.add("icon", name, bm, hexc, outline=outline)
tower_model.build_tower(add_tower, center=(0, 0, -9.0), s=1.0, tiers=4)
ic.target("The Tower, small (the 'Next in the game' card on the Path). 128 x 128 at 80 px per tile; anchor = centre", order=["path-tower-icon-icon"])

scene.frame_set(1)
scene["static_targets"] = json.dumps(TARGETS)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out))
print("saved", A.out, len(TARGETS), "targets")
