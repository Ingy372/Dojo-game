"""
Dojo Ascent - White-belt Tower floor kit v2 (Claude Code, Dec 12, 2026): cut-stone floor that joins with no visible
grid, modelled stone walls with soft shadows, a new pillar, and dressing props (wall torch and standing lantern with
flame loops, a swaying banner, a lit-doorway light pool, floor cracks). Replaces the floor, wall and pillar pieces
of incoming-art/tower-rooms (same ids, same 80 px tile, same anchors); doors, chest and shrine stay as they are.

    B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-tower-floors-v2
    "$B" -b -P $O/source/build_t1_v2.py -- --out "$(pwd -W)/$O/source/t1_v2.blend"
    "$B" -b $O/source/t1_v2.blend -P incoming-art/tools/render_static.py -- --out "$(pwd -W)/$O/sprites/t1" --samples 48
    "$B" -b $O/source/t1_v2.blend -P incoming-art/tools/render_static.py -- --out "$(pwd -W)/$O/sprites/t1-2x" --samples 48 --ppt 160

Floor tiles are 1 x 1 windows of one periodic stone floor; everything within BAND of a tile edge is shared by
all variants (floors_lib.py), so floor-big / floor-quad / floor-worn and the extra variants mix in any order.
Walls are periodic along the wall and join their neighbours; their shadow on the floor is part of the picture
(to the east and south only, so it never falls on a neighbouring wall piece that is drawn earlier).
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floors_lib import *   # noqa

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
sc = init_scene("TowerT1V2", frames=12)

# ===================================================================================== palette (white belt: pale warm stone floor, lavender-grey walls)
FLOOR = ["#d0c8b7", "#cac1af", "#d4cdbd", "#c6bdab", "#d2cab9", "#ccc4b2", "#d6cfc0"]
FLOOR_SH = ["#cfc7b6", "#cbc3b1", "#d3cbba", "#c8c0ae", "#cdc5b4"]     # shared edge stones: a narrower range, so no one stone stands out as a repeat
F_GROUT = "#b8ae9d"; F_GROUT_D = "#b1a694"; F_WEAR = "#e0d9cb"; F_SPECK = "#bdb4a2"; F_CRACK = "#857a6a"
WALL = ["#aeb1c9", "#a7aac2", "#b4b7ce", "#a2a5bd", "#b0b3cb"]
W_MORTAR = "#878aa3"; W_PLINTH = "#8f92ab"; W_COPING = "#c4c6da"; W_CAP = ["#bfc2d6", "#b9bcd1", "#c5c8db"]
MOSS = "#8fa863"

# ===================================================================================== the floor: random ashlar (cut slabs in staggered rows)
ROWS = [0.17, 0.52, 0.84]          # row lines inside a tile (none on the tile edge, so no line marks the grid)
def ashlar(X, Y, c, vname, rows=ROWS, length=0.5, inner_len=None, split=False, salt=0):
    """labels for rows of slabs. The row that crosses the tile's top/bottom edge is fully shared; in the other rows the
    joints near the left/right edges are shared and the inner ones belong to the variant."""
    f = Y - np.floor(Y); xl = X - c
    lab = np.zeros(X.shape, dtype=np.int64)
    nr = len(rows)
    for k in range(nr):
        y0 = rows[k]; y1 = rows[(k + 1) % nr] + (1.0 if k == nr - 1 else 0.0)
        ff = np.where(f < rows[0], f + 1.0, f) if k == nr - 1 else f
        m = (ff >= y0) & (ff < y1)
        wrap_row = k == nr - 1
        J = np.array(joints(k + 10 * salt, "shared" if wrap_row else vname, length=length, inner_len=None if wrap_row else inner_len))
        xf = xl - np.floor(xl)
        b = np.searchsorted(J, xf[m]); b = np.where(b == len(J), 0, b)
        lb = (k + 1) * 1000 + salt * 100000 + b
        if split and not wrap_row:
            # quad: inner slabs cut in two along the row (smaller stones in the middle of the tile)
            mid = (y0 + y1) / 2
            # brick b spans J[b-1]..J[b]; brick 0 wraps over the tile edge and is never split
            Jl = np.where(np.arange(len(J)) > 0, np.concatenate([[0], J[:-1]]), 9.0); Jr = np.where(np.arange(len(J)) > 0, J, -9.0)
            inner = (Jl[b] > BAND + 0.02) & (Jr[b] < 1 - BAND - 0.02)
            lb = np.where(inner & (ff[m] >= mid), lb + 500, lb)
        lab[m] = lb
    return lab
# the floor itself: flagstones from a periodic Voronoi layout (organic shapes hide the tile repeat far better than
# rows of slabs, tried first); stones that touch a tile edge are shared, the inner ones are the variant's own
rng0 = np.random.default_rng(9)
S0 = np.array(poisson(rng0, 0, 1, 0, 1, 0.34, tries=6000, px=1.0, py=1.0))
_Xg, _Yg = np.meshgrid(np.linspace(0, 1, 321, endpoint=False), np.linspace(0, 1, 321, endpoint=False))
_lab, _ = nearest(_Xg, _Yg, S0)
R_SET = np.unique(_lab[line_dist(_Xg, _Yg) < STONE_BAND + 0.02])
def floor_tile(name, c, vname, r_in=0.3, worn=False, extra=None, note=""):
    X, Y = ground_grid(c, 0)
    rng = np.random.default_rng(sid("floor", vname))
    lab0, _ = nearest(X, Y, S0)
    inR = np.isin(lab0, R_SET)
    def keep(x, y):
        i, _ = nearest(np.array([[x - c]]), np.array([[y]]), S0)
        return int(i[0, 0]) not in R_SET
    Sv = np.array(poisson(rng, c + 0.07, c + 0.93, 0.07, 0.93, r_in, tries=1500, keep=keep)).reshape(-1, 2)
    lab = lab0.copy()
    if len(Sv):
        labv, _ = nearest(X, Y, Sv, px=None, py=None)
        lab = np.where(inR, lab0, 1000 + labv + 100 * (sid(vname) % 50))
    dist = edge_dist(lab, 12)
    g = 1.5
    stone = dist > g
    top = 0.012 + 0.006 * hash01(lab, 3)
    H = np.where(stone, top * smooth(g, g + 3.4, dist), 0.0)
    COL = np.where((lab >= 1000)[..., None], pick(FLOOR, hash01(lab, 1)), pick(FLOOR_SH, hash01(lab, 1)))
    sp = pnoise(X, Y, 41, maxf=26) > 1.9
    COL[sp] = COL[sp] * 0.7 + hexlin(F_SPECK) * 0.3
    gcol = np.where((pnoise(X, Y, 36, maxf=9) > 0.8)[..., None], hexlin(F_GROUT_D), hexlin(F_GROUT))
    COL[~stone] = gcol[~stone]
    win = smooth(BAND + 0.02, BAND + 0.14, tile_inner(X, Y, c, 0))
    if worn:
        # a pale worn patch where feet pass, a crack across an inner stone, a little moss in the gaps
        # one or two of this tile's own stones are worn pale and a little lower
        own = np.unique(lab[(lab >= 1000) & (win > 0.9)])
        for L_ in own[:2]:
            m = stone & (lab == L_)
            COL[m] = COL[m] * 0.7 + hexlin(F_WEAR) * 0.3; H = np.where(m, H * 0.55, H)
        mo = (~stone) & (win > 0.6) & (pnoise(X, Y, 52, maxf=7) > 1.1)
        COL[mo] = COL[mo] * 0.5 + hexlin(MOSS) * 0.5
    if extra: H, COL = extra(X, Y, H, COL, stone, win, rng, c)
    sheet(name, name + "_ground", ground_P(X, Y, H), COL)
    target(name, [name], [c, 0, c + 1, 1], 0, [c, 0],
           (note + " Floor tile, exactly 80 x 80 px; anchorPx = top-left corner of the cell. Joins seamlessly with every floor tile and variant, in any order.").strip(), "tiles")

def crack_lines(rng, x0, y0, n=1, length=0.35):
    segs = []
    for k in range(n):
        x, y = x0, y0; a = rng.uniform(0, 2 * math.pi)
        for s in range(6):
            a += rng.uniform(-0.7, 0.7); l = length / 6
            nx, ny = x + l * math.cos(a), y + l * math.sin(a); segs.append((x, y, nx, ny)); x, y = nx, ny
            if rng.uniform() < 0.3:
                b = a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2)
                segs.append((x, y, x + l * 0.6 * math.cos(b), y + l * 0.6 * math.sin(b)))
    return segs
def seg_dist(X, Y, segs):
    d = np.full(X.shape, 9.0)
    for (x0, y0, x1, y1) in segs:
        vx, vy = x1 - x0, y1 - y0; L2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - x0 - t * vx, Y - y0 - t * vy))
    return d
def cracked(X, Y, H, COL, stone, win, rng, c):
    segs = crack_lines(rng, c + 0.6, 0.62, n=1, length=0.16)
    d = seg_dist(X, Y, segs)
    m = (d < 0.005) & (win > 0.3) & stone
    COL[m] = hexlin(F_CRACK); H = np.where(m, H * 0.3, H)
    return H, COL


# ===================================================================================== masonry helpers (front faces)
def courses_labels(XL, Z, courses, joints_for, vname):
    """XL: x inside the tile (periodic 1), Z: height. courses: list of (z0, z1). joints_for(k) -> sorted joints in [0,1).
    Returns a label per point (course, brick) and the course index."""
    lab = np.full(XL.shape, -1, dtype=np.int64); ci = np.full(XL.shape, -1)
    for k, (z0, z1) in enumerate(courses):
        m = (Z >= z0) & (Z < z1)
        J = np.array(joints_for(k))
        xf = XL - np.floor(XL)
        b = np.searchsorted(J, xf[m])          # brick index in this course, wrapping: index len(J) == 0
        b = np.where(b == len(J), 0, b)
        lab[m] = k * 100 + b; ci[m] = k
    return lab, ci
def joints(k, vname, shared_n=2, length=0.5, inner_len=None):
    """running bond: the joints nearest the tile edges are shared (same in every variant), the inner ones vary"""
    rng = np.random.default_rng(sid("joints", k))
    off = (0.5 * (k % 2) + rng.uniform(-0.08, 0.08)) % length
    base = sorted(((off + i * length) % 1.0) for i in range(int(round(1 / length))))
    edge = [j for j in base if min(j, 1 - j) < 0.22]
    inner_lo = max([j for j in edge if j < 0.5], default=0.0); inner_hi = min([j for j in edge if j >= 0.5], default=1.0)
    rv = np.random.default_rng(sid("joints", k, vname))
    inner = []
    span = inner_hi - inner_lo
    if vname == "shared":
        inner = [j for j in base if j not in edge]
    elif span > 0.5:
        il = inner_len or length
        n = max(1, int(round(span / il)) - 1 + int(rv.integers(0, 2)))
        for i in range(n):
            inner.append(inner_lo + span * (i + 1) / (n + 1) + rv.uniform(-0.04, 0.04))
    return sorted(edge + inner) or [0.0]

def front_face(lay, c, row_line, z0, z1, courses, vname, protrude=0.025, plinth=None, coping=None, crack=False, moss=False, stain=False):
    xs = c + (np.arange(RES + 2 * MARG + 1) - MARG) / RES
    zs = np.linspace(z0, z1, int((z1 - z0) * RES) + 1)[::-1]
    XF, ZF = np.meshgrid(xs, zs)
    lab, ci = courses_labels(XF - c, ZF, courses, lambda k: joints(k, vname), vname)
    dist = edge_dist(lab, 10)
    g = 1.6
    brick = (lab >= 0) & (dist > g)
    D = np.where(brick, protrude * smooth(g, g + 3.0, dist), 0.0)
    COL = pick(WALL, hash01(lab + 7 * sid(round(c)), 2) * 0 + hash01(lab, 2))
    COL[~brick] = hexlin(W_MORTAR)
    sp = pnoise(XF, ZF, 61, maxf=22) > 1.8
    COL[sp & brick] = COL[sp & brick] * 0.93
    win = smooth(BAND, BAND + 0.12, np.minimum(XF - c, 1 - (XF - c)))
    if crack:
        rng = np.random.default_rng(sid("crack", lay))
        segs = crack_lines(rng, c + 0.5, (z0 + z1) * 0.55, n=1, length=0.35)
        d = seg_dist(XF, ZF, segs); m = (d < 0.006) & (win > 0.3)
        COL[m] = hexlin("#6d708a"); D = np.where(m, D * 0.2, D)
    if moss:
        m = (ZF < z0 + 0.2) & (win > 0.4) & (pnoise(XF, ZF, 62, maxf=8) + (z0 + 0.2 - ZF) * 6 > 1.2)
        COL[m] = hexlin(MOSS)
    if stain:
        m = (win > 0.5) & (np.abs(XF - c - 0.62 - 0.03 * np.sin(ZF * 9)) < 0.05 * (ZF - z0) / (z1 - z0 + 1e-9)) & (ZF > z0 + 0.25)
        COL[m] = COL[m] * 0.88
    # a little darker toward the floor (contact)
    COL = COL * (0.86 + 0.14 * smooth(z0, z0 + 0.12, ZF))[..., None]
    YF = -K * row_line - D
    sheet(lay, lay + "_front", np.stack([XF, YF, ZF], -1), COL, mat=VC(False))
    if plinth:
        pz0, pz1 = plinth
        put(lay, bx(c - 0.05, c + 1.05, -K * row_line - 0.04, -K * row_line + 0.02, pz0, pz1), C(W_PLINTH))
    if coping:
        cz0, cz1, back = coping
        put(lay, bx(c - 0.05, c + 1.05, -K * row_line - 0.05, -K * back, cz0, cz1), C(W_COPING))
        for xj in (0.27, 0.77):   # joints in the coping, off the tile line
            put(lay, bx(c + xj - 0.005, c + xj + 0.005, -K * row_line - 0.052, -K * back + 0.01, cz0 - 0.001, cz1 + 0.001), C("#9fa2ba"))

floor_tile("floor-big", 0, "fb1", r_in=0.3, note="Pale flagstone floor.")
floor_tile("floor-quad", 0, "fq1", r_in=0.19, note="Flagstones with smaller stones in the middle.")
floor_tile("floor-worn", 0, "fw1", r_in=0.25, worn=True, note="Worn stone: two pale, sunken stones and a little moss in the gaps (the game uses it about 1 tile in 12). Cracks are separate decals (crack-a, crack-b).")
floor_tile("floor-big-2", 0, "fb2", r_in=0.27, note="EXTRA variant of floor-big.")
floor_tile("floor-big-3", 0, "fb3", r_in=0.33, note="EXTRA variant of floor-big.")
floor_tile("floor-quad-2", 0, "fq2", r_in=0.2, note="EXTRA variant of floor-quad.")

# ===================================================================================== the top wall (front view)
WF_H = 1.42
def wall_face(name, c, vname, **kw):
    lay = name
    courses = [(0.16, 0.46), (0.46, 0.74), (0.74, 1.04), (1.04, 1.32)]
    front_face(lay, c, 1.0, 0.0, WF_H, courses, vname, plinth=(0.0, 0.16), coping=(1.32, 1.46, 0.55), **kw)
    XD, YD = ground_grid(c, 0.98, 1.0, 0.2, res=48, marg=0)
    a = 0.24 * (1 - smooth(0.0, 0.16, YD - 1.0)) * (YD >= 1.0)
    decal(lay, lay + "_shadow", XD, YD, a)
    target(name, [name], [c, 0, c + 1, 1.16], 0.3, [c, 0],
           "The outer top wall seen from the front: one per '#' cell in the top row (doors stand in front of it as before). "
           "Stone courses on a plinth under a coping; joins its neighbours with no seam. anchorPx = the cell's top-left corner "
           "(same spot as before); the picture now reaches 13 px below the cell: its soft contact shadow on the first floor row.", "walls")
wall_face("wall-face", 30, "wf1")
wall_face("wall-face-2", 32, "wf2", crack=True, moss=True)
wall_face("wall-face-3", 34, "wf3", stain=True)

# ===================================================================================== wall blocks (seen from above: cap stones on top, a short face)
WB_H = 0.525
def wall_block(name, c, vname, inner_len=None, **kw):
    lay = name
    X, Y = ground_grid(c, 0)
    lab = ashlar(X, Y, c, vname, rows=[0.3, 0.78], length=0.55, inner_len=inner_len, salt=3)
    dist = edge_dist(lab, 10)
    g = 1.6; cap = dist > g
    H = WB_H + np.where(cap, 0.018 * smooth(g, g + 3.0, dist), 0.0)
    COL = pick(W_CAP, hash01(lab, 4)); COL[~cap] = hexlin(W_MORTAR)
    sp = pnoise(X, Y, 71, maxf=24) > 1.8
    COL[sp & cap] = COL[sp & cap] * 0.94
    if kw.get("moss"):
        win = smooth(BAND, BAND + 0.12, tile_inner(X, Y, c, 0))
        m = (~cap) & (win > 0.4) & (pnoise(X, Y, 72, maxf=6) > 1.0); COL[m] = COL[m] * 0.4 + hexlin(MOSS) * 0.6
    sheet(lay, lay + "_top", ground_P(X, Y, H), COL, mat=VC(False))
    front_face(lay, c, 1.0, 0.0, WB_H, [(0.1, 0.31), (0.31, WB_H)], vname + "f", protrude=0.02, plinth=(0.0, 0.1), crack=kw.get("crack", False))
    XD, YD = ground_grid(c, -0.35, 1.45, 1.55, res=48, marg=0)
    decal(lay, lay + "_shadow", XD, YD, wall_shadow_alpha(XD, YD, c, 0, WB_H, cast=0.24, contact=0.24))
    target(name, [name], [c, 0, c + 1.4, 1.15], 0.43, [c, 0],
           "A wall tile seen from above (side, bottom and inner walls): cap stones on top, a short stone face with a plinth. "
           "Joins its neighbours in rows and columns with no seam. anchorPx = the cell's top-left corner (same spot as before); "
           "the extra right and bottom parts are its soft shadow on the floor (the next wall piece covers it where they touch).", "walls")
wall_block("wall-block", 40, "wb1")
wall_block("wall-block-2", 42, "wb2", inner_len=0.35, crack=True)
wall_block("wall-block-3", 44, "wb3", inner_len=0.7, moss=True)

# ===================================================================================== props (house outline)
def contact_blob(lay, cx, cy, rx, ry, a=0.22, frame=None, layer_z=0.003):
    XD, YD = ground_grid(cx - rx * 1.6, cy - ry * 1.6, rx * 3.2, ry * 3.2, res=64, marg=0)
    d = np.sqrt(((XD - cx) / rx) ** 2 + ((YD - cy) / ry) ** 2)
    decal(lay, lay + f"_blob{frame}", XD, YD, a * (1 - smooth(0.55, 1.0, d)), z=layer_z, frame=frame)

# ---- pillar (same size and anchor as before; outline; a soft shadow at its foot)
def pillar(name, c):
    lay = name; cx = c + 0.5; cy = 0.5
    put(lay, gbx(c + 0.1, c + 0.9, 0.12, 0.92, 0.0, 0.16, bevel=0.02), C(W_PLINTH), ol=1.0)
    put(lay, gbx(c + 0.16, c + 0.84, 0.18, 0.86, 0.16, 0.24, bevel=0.015), C(W_CAP[1]), ol=1.0)
    p = G(cx, cy)
    put(lay, tube(p + Vector((0, 0, 0.24)), p + Vector((0, 0, 0.33)), 0.34, 0.31, segs=20, sy=K * 0.0 + 1.0), C(W_COPING), ol=1.0, smooth=True)
    # shaft with flutes: a ring of thin raised strips, faceted so the light catches them
    put(lay, tube(p + Vector((0, 0, 0.33)), p + Vector((0, 0, 1.93)), 0.27, 0.245, segs=16), C(WALL[0]), ol=1.0)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        if math.sin(a) > 0.35: continue    # back flutes are hidden
        q0 = p + Vector((0.272 * math.cos(a), 0.272 * math.sin(a), 0.36)); q1 = p + Vector((0.247 * math.cos(a), 0.247 * math.sin(a), 1.9))
        put(lay, tube(q0, q1, 0.012, 0.011, segs=4), C(W_MORTAR))
    put(lay, tube(p + Vector((0, 0, 1.93)), p + Vector((0, 0, 2.0)), 0.27, 0.3, segs=20), C(W_COPING), ol=1.0, smooth=True)
    put(lay, bx(cx - 0.36, cx + 0.36, -cy * K - 0.36, -cy * K + 0.36, 2.0, 2.12, bevel=0.02), C(W_CAP[0]), ol=1.0)
    put(lay, bx(cx - 0.33, cx + 0.33, -cy * K - 0.33, -cy * K + 0.33, 2.12, 2.17, bevel=0.01), C(W_COPING), ol=0.8)
    contact_blob(lay, cx + 0.06, cy + 0.02, 0.52, 0.48, a=0.24)
    target(name, [name], [c - 0.05, 0, c + 1.3, 1.05], 1.75, [cx, 1.0],
           "Round stone pillar on a square base for a single wall spot inside a room (same anchor as before: bottom-centre of its cell); "
           "fluted shaft, capital and a soft shadow at its foot. Sort with the characters.", "walls")
pillar("pillar", 50)

# ---- wall torch: iron bracket on the wall face, flame loop, separate soft glow layer
NF = 8
def flame(lay, base, f, n, s=1.0, frame=None):
    ph = 2 * math.pi * f / n
    for (r, h, col, dz) in ((0.075, 0.24, "#ff9b3d", 0.0), (0.052, 0.17, "#ffd35c", 0.012), (0.03, 0.09, "#fff5c8", 0.02)):
        hh = h * s * (1 + 0.14 * math.sin(ph + r * 20)); sway = 0.022 * s * math.sin(ph + 1.3 + r * 9)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0)
        for v in bm.verts:
            t = (v.co.z + 1) / 2                         # 0 bottom .. 1 top
            w = r * s * (1 - t ** 1.6) ** 0.8 * (1.0 + 0.25 * (1 - t))
            v.co = Vector((v.co.x * w + sway * t * t, v.co.y * w * 0.5, t * hh))
        put(lay, xform(bm, Matrix.Translation(base + Vector((0, -dz, dz)))), F(col), 0, frame, False)
def glow_disc(lay, center, rad, frame, mk):
    """a soft round halo facing the camera; its own object (the glow shader reads the object's local position)"""
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0)
    xform(bm, Matrix.Rotation(math.radians(90 - 35), 4, "X"))
    me = bpy.data.meshes.new(f"{lay}_glow{frame}"); bm.to_mesh(me); bm.free(); me.materials.append(MATS[mk])
    ob = bpy.data.objects.new(f"{lay}_glow{frame}", me); coll(lay).objects.link(ob); vis(ob, False)
    ob.location = center; ob.scale = (rad, rad, rad)
    if frame is not None: anim_vis(ob, frame, FRAMES[lay])
def torch(name, c):
    lay, gl = name, name + "-glow"
    FRAMES[lay] = NF; FRAMES[gl] = NF
    wy = -K * 1.0                       # the wall face line
    zc = 0.86
    S = 1.35
    # back plate and arm (iron), a wooden handle in a ring, a bronze cup
    for f in range(1, NF + 1):
        put(lay, bx(c + 0.5 - 0.07 * S, c + 0.5 + 0.07 * S, wy - 0.02, wy + 0.0, zc - 0.16 * S, zc + 0.06 * S, bevel=0.01), C("#3d3944"), 1.0, f)
        put(lay, tube(Vector((c + 0.5, wy - 0.01, zc - 0.06 * S)), Vector((c + 0.5, wy - 0.16 * S, zc + 0.02 * S)), 0.018 * S, 0.016 * S, segs=6), C("#3d3944"), 1.0, f)
        put(lay, tube(Vector((c + 0.5, wy - 0.15 * S, zc - 0.12 * S)), Vector((c + 0.5, wy - 0.2 * S, zc + 0.16 * S)), 0.028 * S, 0.034 * S, segs=8), C("#8a5a32"), 1.0, f)
        put(lay, tube(Vector((c + 0.5, wy - 0.198 * S, zc + 0.14 * S)), Vector((c + 0.5, wy - 0.205 * S, zc + 0.21 * S)), 0.05 * S, 0.075 * S, segs=12), C("#a8783e"), 1.0, f)
        flame(lay, Vector((c + 0.5, wy - 0.205 * S, zc + 0.2 * S)), f - 1, NF, 1.3, f)
        k = 1 + 0.07 * math.sin(2 * math.pi * (f - 1) / NF + 0.6)
        glow_disc(gl, Vector((c + 0.5, wy - 0.01, zc + 0.42)), 0.46 * k, f, GLOW("#ffc56a", 1.4, 0.8))   # behind the torch: the torch is never cut by it
    target(name, [lay, gl], [c - 0.1, 0.55, c + 1.1, 1.0], 1.45, [c + 0.5, 1.0],
           "Wall torch for the top wall: anchor = bottom-centre of a top-row wall cell (the wall's foot line, like a door). "
           "8-frame flame loop at 12 fps (start each torch on a different frame). Layer 'torch-glow' is a soft warm halo "
           "(draw it above the wall; it already pulses with the flame). Draw at depth between the wall (0.5) and the doors (0.6).",
           "props", frames=[1, NF], fps=12, loop=True)
torch("torch", 60)

# ---- banner: white cloth on a rod, swaying (12-frame loop)
NB = 12
def banner(name, c):
    lay = name; FRAMES[lay] = NB
    wy = -K * 1.0; zt, zb = 1.28, 0.42; w = 0.42
    nu, nv = 7, 14
    for f in range(1, NB + 1):
        ph = 2 * math.pi * (f - 1) / NB
        def P(u, v):    # u 0..1 across, v 0..1 down
            sway = 0.035 * math.sin(ph) * v ** 1.5
            bulge = 0.022 * math.sin(ph + 2.2 * v + 1.0) * v + 0.008
            return Vector((c + 0.5 + (u - 0.5) * w * (1 + 0.04 * v) + sway, wy - 0.05 - bulge, zt - v * (zt - zb) + 0.01 * math.sin(ph + u * 3) * v))
        def quadmesh(u0, u1, v0, v1, mk, du=nu, dv=nv, off=0.0):
            bm = bmesh.new()
            vs = [[bm.verts.new(P(u0 + (u1 - u0) * i / du, v0 + (v1 - v0) * j / dv) + Vector((0, -off, 0))) for j in range(dv + 1)] for i in range(du + 1)]
            for i in range(du):
                for j in range(dv): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            return bm
        put(lay, quadmesh(0, 1, 0, 1, None), C("#f2eee4"), 1.0, f)
        put(lay, quadmesh(0, 1, 0.88, 1.0, None, dv=2, off=0.004), C("#2f3142"), 0, f)          # dark hem (the white belt's black tip)
        put(lay, quadmesh(0.06, 0.12, 0.0, 0.88, None, du=1, dv=10, off=0.004), C("#d9b45a"), 0, f)   # gold side stripes
        put(lay, quadmesh(0.88, 0.94, 0.0, 0.88, None, du=1, dv=10, off=0.004), C("#d9b45a"), 0, f)
        # a simple round emblem (no letters): a navy ring with a gold dot
        cu, cv = 0.5, 0.42
        bm = bmesh.new(); ring = []
        for k in range(24):
            a = 2 * math.pi * k / 24
            ring.append((cu + 0.24 * math.cos(a), cv + 0.13 * math.sin(a)))
        inner = [(cu + 0.15 * math.cos(2 * math.pi * k / 24), cv + 0.082 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        vo = [bm.verts.new(P(*q) + Vector((0, -0.006, 0))) for q in ring]; vi = [bm.verts.new(P(*q) + Vector((0, -0.006, 0))) for q in inner]
        for k in range(24): bm.faces.new((vo[k], vo[(k + 1) % 24], vi[(k + 1) % 24], vi[k]))
        put(lay, bm, C("#33406e"), 0, f)
        bm = bmesh.new(); vd = [bm.verts.new(P(cu + 0.07 * math.cos(2 * math.pi * k / 16), cv + 0.038 * math.sin(2 * math.pi * k / 16)) + Vector((0, -0.007, 0))) for k in range(16)]
        bm.faces.new(vd); put(lay, bm, C("#e6bd55"), 0, f)
        # rod with end knobs and two short cords to a peg
        put(lay, tube(Vector((c + 0.5 - w * 0.62, wy - 0.05, zt + 0.02)), Vector((c + 0.5 + w * 0.62, wy - 0.05, zt + 0.02)), 0.018, 0.018, segs=8), C("#7a4f2c"), 1.0, f)
        for sgn in (-1, 1):
            put(lay, ellipsoid(Vector((c + 0.5 + sgn * w * 0.64, wy - 0.05, zt + 0.02)), (0.03, 0.03, 0.03), segs=8, rings=5), C("#d9b45a"), 1.0, f)
            put(lay, tube(Vector((c + 0.5 + sgn * w * 0.4, wy - 0.05, zt + 0.03)), Vector((c + 0.5, wy - 0.02, zt + 0.16)), 0.006, 0.006, segs=4), C("#5a4030"), 0, f)
        put(lay, ellipsoid(Vector((c + 0.5, wy - 0.02, zt + 0.16)), (0.022, 0.02, 0.022), segs=8, rings=5), C("#3d3944"), 1.0, f)
    target(name, [lay], [c, 0.6, c + 1, 1.0], 1.35, [c + 0.5, 1.0],
           "A white banner with gold stripes, a black hem and a plain round emblem (no letters) hanging on the top wall. "
           "anchor = bottom-centre of a top-row wall cell (the wall's foot line). 12-frame sway loop at 10 fps. Depth like the torch.",
           "props", frames=[1, NB], fps=10, loop=True)
banner("banner", 70)

# ---- standing stone lantern (for room corners against a wall; never in the open floor)
def lantern(name, c):
    lay, gl = name, name + "-glow"
    FRAMES[lay] = NF; FRAMES[gl] = NF
    cx, cy = c + 0.5, 0.55; p = G(cx, cy)
    for f in range(1, NF + 1):
        ph = 2 * math.pi * (f - 1) / NF
        put(lay, bx(cx - 0.24, cx + 0.24, p.y - 0.24, p.y + 0.24, 0.0, 0.12, bevel=0.02), C(W_PLINTH), 1.0, f)
        put(lay, tube(p + Vector((0, 0, 0.12)), p + Vector((0, 0, 0.58)), 0.085, 0.07, segs=8), C(W_CAP[1]), 1.0, f)
        put(lay, bx(cx - 0.2, cx + 0.2, p.y - 0.2, p.y + 0.2, 0.58, 0.65, bevel=0.015), C(W_CAP[0]), 1.0, f)
        put(lay, bx(cx - 0.16, cx + 0.16, p.y - 0.16, p.y + 0.16, 0.65, 0.93, bevel=0.012), C(WALL[0]), 1.0, f)
        lit = ["#ffcf5c", "#ffc84a", "#ffd970", "#ffc243", "#ffd464", "#ffcb52", "#ffdc78", "#ffc64c"][f - 1]
        put(lay, bx(cx - 0.09, cx + 0.09, p.y - 0.165, p.y - 0.155, 0.7, 0.88), F(lit), 0, f)
        put(lay, bx(cx - 0.165, cx - 0.155, p.y - 0.09, p.y + 0.09, 0.7, 0.88), F(lit), 0, f)
        roof = bmesh.new(); bmesh.ops.create_cone(roof, cap_ends=True, segments=4, radius1=0.36, radius2=0.04, depth=0.2)
        xform(roof, Matrix.Translation(p + Vector((0, 0, 1.03))) @ Matrix.Rotation(math.pi / 4, 4, "Z"))
        put(lay, roof, C("#8f92ab"), 1.0, f)
        put(lay, ellipsoid(p + Vector((0, 0, 1.16)), (0.045, 0.045, 0.05), segs=8, rings=5), C(W_COPING), 1.0, f)
        k = 1 + 0.08 * math.sin(ph) + 0.04 * math.sin(3 * ph + 1)
        glow_disc(gl, p + Vector((0, 0.3, 0.8)), 0.56 * k, f, GLOW("#ffc865", 1.5, 0.8))
        contact_blob(lay, cx + 0.05, cy + 0.03, 0.34, 0.3, a=0.24, frame=f)
    target(name, [lay, gl], [c - 0.05, 0.05, c + 1.05, 1.0], 1.15, [cx, 1.0],
           "Stone lantern (toro) with a flickering warm light: 8-frame loop at 8 fps, layer 'lantern-glow' is its soft halo. "
           "anchor = bottom-centre of its cell. Stand it in a wall cell's spot or a corner against the wall, never in open floor "
           "(it must never hide a warning circle). Sort with the characters.", "props", frames=[1, NF], fps=8, loop=True)
lantern("lantern", 80)

# ---- lit doorway: a warm light pool on the floor in front of a door (single picture; the game can pulse it)
def door_light(name, c):
    lay = name
    XD, YD = ground_grid(c - 0.5, 1.0, 2.0, 1.4, res=64, marg=0)
    u = (XD - (c + 0.5)); v = (YD - 1.0)
    half = 0.42 + 0.35 * v
    a = 0.42 * (1 - smooth(0.55, 1.0, np.abs(u) / half)) * (1 - smooth(0.25, 1.35, v)) * (v >= 0)
    decal(lay, lay + "_pool", XD, YD, a, hexc="#ffd88a")
    target(name, [lay], [c - 0.5, 1.0, c + 1.5, 2.4], 0.0, [c + 0.5, 1.0],
           "Warm light spilling from a doorway onto the floor. anchor = the door's anchor (bottom-centre on the wall's foot line). "
           "Draw it over the floor and under everything else (depth about 0.45): full when the door is open, about half while it is closed. "
           "Soft and pale yellow, so warning circles still read on top of it.", "props")
door_light("door-light", 90)

# ---- floor cracks (decals that lie on any floor tile)
def crack_decal(name, c, seed):
    lay = name
    XD, YD = ground_grid(c, 0, 1, 1, res=128, marg=0)
    rng = np.random.default_rng(seed)
    segs = crack_lines(rng, c + 0.5, 0.5, n=2, length=0.24)
    d = seg_dist(XD, YD, segs)
    a = np.where(d < 0.005, 0.6, 0.0) + np.where((d >= 0.005) & (d < 0.009), 0.18, 0.0)
    COLx = np.broadcast_to(hexlin(F_CRACK), XD.shape + (3,)).copy()
    sheet(lay, lay + "_c", ground_P(XD, YD, np.full(XD.shape, 0.022)), COLx, alpha=a, shadow=False)
    # a few chips of stone beside the crack
    for k in range(3):
        x0, y0, x1, y1 = segs[int(rng.integers(len(segs)))]
        put(lay, ellipsoid(G(x1 + rng.uniform(-0.03, 0.03), y1 + rng.uniform(-0.03, 0.03), 0.022), (0.011, 0.009, 0.006), segs=6, rings=3), C("#a9a08e"))
    target(name, [lay], [c, 0, c + 1, 1], 0.0, [c + 0.5, 0.5],
           "Hairline cracks with a few stone chips, a decal for any floor tile: anchor = the centre of the cell; draw just above the floor.", "props")
crack_decal("crack-a", 100, 3)
crack_decal("crack-b", 102, 8)

flush()
add_sun()
save(A.out)
