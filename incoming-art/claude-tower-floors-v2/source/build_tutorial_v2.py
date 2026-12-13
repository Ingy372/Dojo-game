"""
Dojo Ascent - Tower Path (tutorial grounds) v2: grass, flagstone path, path edges and hedges, modelled in Blender
so they join with no visible grid (Claude Code, Dec 12, 2026). Replaces the ground and hedge pieces of
incoming-art/tutorial-path (same ids, same 80 px tile, same anchors), plus extra variants the game may pick.

    B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=incoming-art/claude-tower-floors-v2
    "$B" -b -P $O/source/build_tutorial_v2.py -- --out "$(pwd -W)/$O/source/tutorial_v2.blend"
    "$B" -b $O/source/tutorial_v2.blend -P incoming-art/tools/render_static.py -- --out "$(pwd -W)/$O/sprites/tutorial" --samples 48

The ground is one world, laid out as the game lays it out (tutorial-path room: grass, then path-edge-w | path |
path-edge-e up the middle, grass again). Each tile renders a 1 x 1 window of that world:
  grass tiles      -> x in [-1, 0]   (the grass is periodic, so any grass tile fits anywhere)
  path-edge-w      -> x in [0, 1]    grass on its west part, then a worn soil edge, then flagstones
  path             -> x in [1, 2]
  path-edge-e      -> x in [2, 3]
Everything within BAND of a tile edge is shared by all variants (see floors_lib.py), so variants mix freely.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floors_lib import *   # noqa

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)
sc = init_scene("TowerPathV2")

# ===================================================================================== palette
GT = ["#77b85f", "#7ebd64", "#82c068", "#89c76e"]            # grass tones, dark -> light (posterised patches)
G_DRY = "#8cc56b"; G_FL_L = "#97d17b"; G_FL_D = "#689f52"
TUFT = ["#68a853", "#6fae58", "#92cd79", "#98d27f", "#63a14f"]
STONE = ["#e3d0a4", "#dcc798", "#e9d8b1", "#d5bf91", "#eddcb8", "#d9c49b", "#e0cb9f"]
SPECK = "#c8b285"; GROUT = "#b09872"; GROUT_D = "#9f875f"; SOIL = "#ab8f63"; SOIL_D = "#977b52"; MOSS = "#86a85a"
FLOWER = ["#ffffff", "#ffe48a", "#cdbaf4", "#bcd6ff", "#ffffff", "#fff3b0"]

# ===================================================================================== the path's outline
def var_wobble(Y, amp, yc, w=0.16):
    f = Y - np.floor(Y)
    win = smooth(BAND, BAND + 0.14, np.minimum(f, 1 - f))
    return amp * np.exp(-((f - yc) / w) ** 2) * win
VAR = {}   # variant name -> dict
def bw(Y, v=None):
    v = VAR.get(v, {}); return 0.30 + 0.045 * pnoise1(Y, 21) + var_wobble(Y, v.get("ww", 0.0), v.get("wy", 0.5))
def be(Y, v=None):
    v = VAR.get(v, {}); return 2.70 + 0.045 * pnoise1(Y, 22) + var_wobble(Y, v.get("we", 0.0), v.get("ey", 0.5))

# ===================================================================================== stone layout (shared + per variant)
rng0 = np.random.default_rng(5)
S0 = np.array(poisson(rng0, 0.12, 2.88, 0.0, 1.0, 0.31, tries=6000, py=1.0))
_Xg, _Yg = np.meshgrid(np.linspace(0, 3, 769), np.linspace(0, 1, 257, endpoint=False))
_lab, _ = nearest(_Xg, _Yg, S0, px=None, py=1.0)
_band = (line_dist(_Xg, _Yg, xlines=[1, 2]) < STONE_BAND + 0.02) & (_Xg > 0.1) & (_Xg < 2.9)
R_SET = np.unique(_lab[_band])
def seeds_for(col, vname, r=0.25):
    """this variant's own stones: seeds inside the tile, where the shared layout has no shared stone"""
    rng = np.random.default_rng(sid("stones", col, vname))
    def keep(x, y):
        i, _ = nearest(np.array([[x]]), np.array([[y]]), S0, px=None, py=1.0)
        return int(i[0, 0]) not in R_SET
    return np.array(poisson(rng, col + 0.08, col + 0.92, 0.08, 0.92, r, tries=1500, keep=keep)).reshape(-1, 2)

# ===================================================================================== colour functions
def grass_colour(X, Y, blobs=(), c0=0, dry=None):
    # the periodic base is kept very quiet (it repeats every tile); the patches that show come from each variant
    n1 = pnoise(X, Y, 11, maxf=2)
    v = 0.35 * n1
    win = smooth(BAND, BAND + 0.14, tile_inner(X, Y, c0, 0))
    for (bx_, by_, rad, amp) in blobs:
        v = v + amp * np.exp(-((X - bx_) ** 2 + (Y - by_) ** 2) / rad ** 2) * win
    idx = np.digitize(v, [-0.6, 0.0, 0.6])
    COL = np.stack([hexlin(h) for h in GT])[idx]
    if dry is not None:
        COL[dry > 0.5] = hexlin(G_DRY)
    return COL

def ground_tile(layer, kind, c, vname, blobs=()):
    """kind: G (grass), EW / P / EE (path columns). Builds the ground sheet; returns the grass mask function."""
    X, Y = ground_grid(c, 0)
    H = np.zeros(X.shape)
    if kind == "G":
        COL = grass_colour(X, Y, blobs, c)
    else:
        BW, BE = bw(Y, vname), be(Y, vname)
        edge_noise = 0.012 * pnoise(X, Y, 33, maxf=12)
        M = (X > BW + edge_noise) & (X < BE - edge_noise)
        lab0, _ = nearest(X, Y, S0, px=None, py=1.0)
        inR = np.isin(lab0, R_SET)
        Sv = seeds_for(c, vname)
        if len(Sv):
            labv, _ = nearest(X, Y, Sv, px=None, py=1.0)
            lab = np.where(inR, lab0, 1000 + labv)
            sx = np.concatenate([S0[:, 0], np.full(1000 - len(S0), 9.0), Sv[:, 0]])
        else:
            lab = lab0; sx = S0[:, 0]
        lab = np.where(M, lab, -1)
        dist = edge_dist(lab, 12)
        # stones near the grass are worn: wider gaps and chipped edges
        seedx = np.where(lab >= 0, sx[np.clip(lab, 0, len(sx) - 1)], 9.0)
        worn = np.clip(1 - np.minimum(np.abs(seedx - 0.30), np.abs(seedx - 2.70)) / 0.32, 0, 1)
        hf = np.clip(pnoise(X, Y, 31, maxf=20), 0, None)
        g = 2.0 + worn * (1.5 + 2.2 * hf)
        stone = (lab >= 0) & (dist > g)
        top = 0.013 + 0.008 * hash01(np.clip(lab, 0, None), 3)
        H = np.where(stone, top * smooth(g, g + 3.6, dist), 0.0)
        # colours: grass, worn soil edge, grout, stones with a few darker specks
        dryW = (X < BW) * (1 - smooth(0.01, 0.05, BW - X + 0.02 * pnoise(X, Y, 38, maxf=10)))
        dryE = (X > BE) * (1 - smooth(0.01, 0.05, X - BE + 0.02 * pnoise(X, Y, 39, maxf=10)))
        COL = grass_colour(X, Y, blobs, c, dry=np.maximum(dryW, dryE) * (~M))
        soil = (~M) & ((np.abs(X - BW) < 0.022 + 0.01 * pnoise(X, Y, 34, maxf=10)) | (np.abs(X - BE) < 0.022 + 0.01 * pnoise(X, Y, 35, maxf=10)))
        COL[soil] = hexlin(SOIL)
        gr = M & ~stone
        gcol = np.where((pnoise(X, Y, 36, maxf=9) > 0.9)[..., None], hexlin(GROUT_D), hexlin(GROUT))
        COL[gr] = gcol[gr]
        moss = gr & (pnoise(X, Y, 37, maxf=6) > 1.5)
        COL[moss] = hexlin(MOSS)
        scol = pick(STONE, hash01(np.clip(lab, 0, None), 1))
        sp = pnoise(X, Y, 41, maxf=26) > 1.55
        scol[sp] = scol[sp] * 0.5 + hexlin(SPECK) * 0.5
        COL[stone] = scol[stone]
    sheet(layer, layer + "_ground", ground_P(X, Y, H), COL)

def grass_ok(kind, vname, x, y, pad=0.035):
    if kind == "G": return True
    yy = np.array([y])
    return bool(x < bw(yy, vname)[0] - pad or x > be(yy, vname)[0] + pad)

# ===================================================================================== little modelled things
def tuft(layer, x, y, rng, s=1.0, col=None):
    col = col or TUFT[rng.integers(len(TUFT))]
    s = s * 1.15
    hgt = rng.uniform(0.09, 0.14) * s
    for b in range(int(rng.integers(5, 8))):
        a = rng.uniform(0, 2 * math.pi); lean = rng.uniform(0.025, 0.06) * s
        p0 = G(x, y) + Vector((0.022 * s * math.cos(a), 0.022 * s * math.sin(a), 0))
        put(layer, tube(p0, p0 + Vector((lean * math.cos(a), lean * math.sin(a), hgt * rng.uniform(0.65, 1.0))), 0.02 * s, 0.003, segs=4), C(col))
def flower(layer, x, y, rng, col=None, s=1.0):
    hgt = rng.uniform(0.06, 0.1) * s; p = G(x, y)
    put(layer, tube(p, p + Vector((0, 0, hgt)), 0.008, 0.006, segs=4), C("#4f8a3f"))
    fc = col or FLOWER[rng.integers(len(FLOWER))]
    for q in range(5):
        a = q * 2 * math.pi / 5
        put(layer, ellipsoid(p + Vector((0.021 * s * math.cos(a), 0.021 * s * math.sin(a), hgt)), (0.019 * s, 0.019 * s, 0.008), segs=6, rings=3), C(fc))
    put(layer, ellipsoid(p + Vector((0, 0, hgt + 0.006)), (0.011 * s, 0.011 * s, 0.008), segs=6, rings=3), C("#f0b030"))
def rock(layer, x, y, s, seed, col="#b8b2a4"):
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        k = 1 + rnd.uniform(-0.12, 0.12); v.co = Vector((v.co.x * s * k, v.co.y * s * 0.8 * k, max(v.co.z, -0.3) * s * 0.55 * k))
    put(layer, xform(bm, Matrix.Translation(G(x, y, 0.0))), C(col), ol=0.9)
def pebble(layer, x, y, s, col):
    put(layer, ellipsoid(G(x, y, s * 0.2), (s, s * 0.8, s * 0.5), segs=7, rings=4), C(col))

# shared tufts and flowers near the tile edges (the same in every tile that has grass there)
rngS = np.random.default_rng(101)
SH_TUFTS = [(x, y) for x, y in rngS.uniform(0, 1, (16, 2)) if line_dist(np.array(x), np.array(y)) < BAND * 0.7][:3]
SH_FLOWERS = []
SH_EDGE_TUFTS_Y = [y for y in rngS.uniform(0, 1, 40) if min(y, 1 - y) < BAND * 0.7][:2]

def dress(layer, kind, c, vname, n_tufts=9, n_flowers=0, extra=None):
    seed = sid("dress", layer)
    rng = np.random.default_rng(seed)
    # 1. shared edge tufts / flowers, wrapped to every place they can show in this tile
    for (x, y) in SH_TUFTS:
        for dx in range(-2, 5):
            for dy in (-1, 0, 1):
                X_, Y_ = x + dx, y + dy
                if c - 0.2 < X_ < c + 1.2 and -0.2 < Y_ < 1.2 and grass_ok(kind, vname, X_, Y_):
                    tuft(layer, X_, Y_, np.random.default_rng(int(x * 1e6) + 7))
    for (x, y) in SH_FLOWERS:
        for dx in range(-2, 5):
            for dy in (-1, 0, 1):
                X_, Y_ = x + dx, y + dy
                if c - 0.15 < X_ < c + 1.15 and -0.15 < Y_ < 1.15 and grass_ok(kind, vname, X_, Y_, 0.06):
                    flower(layer, X_, Y_, np.random.default_rng(int(y * 1e6) + 3))
    # 2. grass hanging over the path's worn edge (shared near the tile's top and bottom edges)
    if kind in ("EW", "EE"):
        side = -1 if kind == "EW" else 1
        def edge_tuft(y, r):
            yy = np.array([y]); bx_ = (bw(yy, vname) if kind == "EW" else be(yy, vname))[0]
            tuft(layer, bx_ + side * 0.012, y, r, s=0.9)
        for y in SH_EDGE_TUFTS_Y:
            for dy in (-1, 0, 1): edge_tuft(y + dy, np.random.default_rng(int(y * 1e6) + 11))
        for _ in range(3):
            edge_tuft(rng.uniform(BAND + 0.06, 1 - BAND - 0.06), rng)
    # 3. this variant's own tufts and flowers, inside the tile (their shadows stay inside too)
    # (tips lean and stand up the screen, shadows fall to the east and north: keep clear of those edges)
    X0, X1, Y0, Y1 = BAND + 0.05, 1 - BAND - 0.13, BAND + 0.18, 1 - BAND - 0.03
    placed = 0; tries = 0
    while placed < n_tufts and tries < 400:
        tries += 1; x, y = c + rng.uniform(X0, X1), rng.uniform(Y0, Y1)
        if grass_ok(kind, vname, x, y): tuft(layer, x, y, rng); placed += 1
    placed = 0; tries = 0
    while placed < n_flowers and tries < 400:
        tries += 1; x, y = c + rng.uniform(X0, X1), rng.uniform(Y0, Y1)
        if grass_ok(kind, vname, x, y, 0.06): flower(layer, x, y, rng); placed += 1
    if extra: extra(layer, c, rng)

# ===================================================================================== the ground tiles
NOTE_T = "ground tile, exactly 80 x 80 px; anchorPx = top-left corner of the cell. Joins seamlessly with every other tile of its type and every variant, in any order"
def ground(name, kind, vname, blobs=(), n_tufts=9, n_flowers=0, extra=None, note=""):
    c = {"G": -1, "EW": 0, "P": 1, "EE": 2}[kind]
    ground_tile(name, kind, c, vname, blobs)
    if kind != "P": dress(name, kind, c, vname, n_tufts, n_flowers, extra)
    elif extra: extra(name, c, np.random.default_rng(sid(name)))
    target(name, [name], [c, 0, c + 1, 1], 0, [c, 0], (note + " " + NOTE_T).strip(), "tiles")

def daisies(layer, c, rng):
    cx, cy = c + rng.uniform(0.35, 0.65), rng.uniform(0.35, 0.65)
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.02, 0.09)
        flower(layer, cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8, rng, col="#ffffff", s=0.85)
def small_rock(layer, c, rng):
    pebble(layer, c + 0.58, 0.42, 0.022, "#b3ad9f"); pebble(layer, c + 0.63, 0.47, 0.015, "#c9c3b5")
def path_pebbles(layer, c, rng):
    for k in range(3):
        pebble(layer, c + rng.uniform(0.25, 0.75), rng.uniform(0.25, 0.75), rng.uniform(0.012, 0.02), ["#a9a396", "#c9bfa9", "#8f8a80"][k])

ground("grass", "G", "g1", blobs=[(-0.62, 0.35, 0.2, 0.7), (-0.35, 0.68, 0.16, -0.6)], n_tufts=3,
       note="Grass with tufts and soft colour patches.")
ground("grass-flowers", "G", "g2", blobs=[(-0.5, 0.5, 0.25, 0.5)], n_tufts=3, n_flowers=5,
       note="Grass with small white, yellow and lilac flowers (no red or pink, so warning circles stay clear).")
ground("grass-2", "G", "g3", blobs=[(-0.3, 0.6, 0.2, -0.9)], n_tufts=6, note="EXTRA variant: darker clover patch, more tufts.")
ground("grass-3", "G", "g4", blobs=[(-0.7, 0.3, 0.2, 0.8)], n_tufts=4, extra=small_rock, note="EXTRA variant: two pebbles.")
ground("grass-4", "G", "g5", blobs=[(-0.45, 0.7, 0.2, 0.9)], n_tufts=3, extra=daisies, note="EXTRA variant: a little ring of daisies.")

VAR.update({"p1": {}, "p2": {}, "p3": {},
            "ew1": {"ww": 0.0}, "ew2": {"ww": 0.07, "wy": 0.45}, "ee1": {"we": 0.0}, "ee2": {"we": -0.07, "ey": 0.55}})
ground("path", "P", "p1", note="Flagstone path (the middle column), irregular stones with bevels.")
ground("path-2", "P", "p2", extra=path_pebbles, note="EXTRA variant of path: other stones in the middle, a few pebbles.")
ground("path-3", "P", "p3", note="EXTRA variant of path: other stones in the middle.")
ground("path-edge-w", "EW", "ew1", n_tufts=2, note="Path with grass on its west side and a worn soil edge.")
ground("path-edge-w-2", "EW", "ew2", n_tufts=2, note="EXTRA variant of path-edge-w: the edge bulges into the path.")
ground("path-edge-e", "EE", "ee1", n_tufts=2, note="Path with grass on its east side and a worn soil edge.")
ground("path-edge-e-2", "EE", "ee2", n_tufts=2, note="EXTRA variant of path-edge-e: the edge bulges into the path.")

# ===================================================================================== hedges
HEDGE_H = 0.38
LEAF = ["#3f8a47", "#45914c", "#4b9851", "#418c49", "#489550"]
LEAF_F = ["#357a3e", "#3b8243", "#418847", "#377d40"]
NEW_GROWTH = "#7cbb5a"
def f1f2(X, Y, S, px=1.0, py=1.0):
    dx = wrapd(X[..., None] - S[:, 0], px); dy = wrapd(Y[..., None] - S[:, 1], py)
    d = np.sqrt(dx * dx + dy * dy); part = np.partition(d, 1, axis=-1)
    return np.argmin(d, -1), part[..., 0], part[..., 1]
rngL = np.random.default_rng(77)
LEAF_TOP = np.array(poisson(rngL, 0, 1, 0, 1, 0.085, tries=6000, px=1.0, py=1.0))
LEAF_FRONT = np.array(poisson(rngL, 0, 1, 0, HEDGE_H, 0.08, tries=6000, px=1.0))
def leafy(X, Y, S, pal, py=1.0, blobs=(), c0=0, r0=0, win=None):
    i, d1, d2 = f1f2(X, Y, S, 1.0, py)
    dome = np.clip(1 - (2 * d1 / (d1 + d2 + 1e-9)) ** 2, 0, 1)
    COL = pick(pal, hash01(i, 5))
    return dome, COL
# round leaf puffs: a union of overlapping half-spheres, periodic with 1 tile in x (and in y on top), so rows and
# columns join. Shaded by their own surface direction with the sun from the south-west, dark where puffs meet.
_rc = np.random.default_rng(93)
_pt = poisson(_rc, 0, 1, 0, 1, 0.24, tries=6000, px=1.0, py=1.0)
PUFF_TOP = np.array([(x, y, _rc.uniform(0.15, 0.21)) for x, y in _pt])
_pf = poisson(_rc, 0, 1, 0.12, HEDGE_H - 0.02, 0.17, tries=6000, px=1.0)
PUFF_FRONT = np.array([(x, z, _rc.uniform(0.11, 0.15)) for x, z in _pf])
TOP_DARK, TOP_MID, TOP_LIGHT = "#1b4a2c", "#357f4a", "#6db866"
FR_DARK, FR_MID, FR_LIGHT = "#143a22", "#29653a", "#4b9651"
def puffs(U, V, S, pv=1.0):
    """height of the puff union over (U, V), and which puff is on top"""
    best = np.zeros_like(U); idx = np.zeros(U.shape, int)
    for k, (x, y, r) in enumerate(S):
        du = wrapd(U - x, 1.0); dv = wrapd(V - y, pv) if pv else V - y
        h = np.sqrt(np.clip(r * r - du * du - dv * dv, 0, None))
        m = h > best; best = np.where(m, h, best); idx = np.where(m, k, idx)
    return best, idx
def puff_shade(Hf, step, L):
    gu = np.gradient(Hf, step, axis=1); gv = np.gradient(Hf, step, axis=0)
    n = np.stack([-gu, -gv, np.ones_like(Hf)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array(L, float); L /= np.linalg.norm(L)
    return np.clip((n * L).sum(-1), 0, 1)
def ramp(t, dark, mid, light):
    t = t[..., None]; d, m, l = hexlin(dark), hexlin(mid), hexlin(light)
    return np.where(t < 0.5, d + (m - d) * (t / 0.5), m + (l - m) * ((t - 0.5) / 0.5))
def hedge(name, c, face, vname, patches=(), flowers=0):
    lay = name
    X, Y = ground_grid(c, 0)
    Hf, i = puffs(X - c, Y, PUFF_TOP)
    small = leafy(X - c, Y, LEAF_TOP, LEAF)[0]
    # raster rows go DOWN (south) the screen; the gradient in v is toward the south, so the sun vector is (west, south, up)
    lit = puff_shade(Hf + 0.006 * small, 1.0 / RES, (-0.55, 0.55, 0.62))
    ao = smooth(0.02, 0.1, Hf)
    t = np.clip(0.12 + 0.88 * lit * ao + 0.08 * (small - 0.5), 0, 1)
    COL = ramp(t, TOP_DARK, TOP_MID, TOP_LIGHT) * (0.95 + 0.1 * hash01(i, 3))[..., None]
    win = smooth(BAND, BAND + 0.12, tile_inner(X, Y, c, 0))
    for (px_, py_, rad, kind) in patches:      # a soft patch of fresher leaves (a tint, no hard shape)
        tt = np.exp(-((X - c - px_) ** 2 + (Y - py_) ** 2) / rad ** 2) * win
        COL = COL * (1 - 0.3 * tt[..., None]) + hexlin(NEW_GROWTH) * (0.3 * tt[..., None])
    sheet(lay, lay + "_top", ground_P(X, Y, HEDGE_H - 0.06 + 0.45 * Hf), COL, mat=VC(False))
    # front: the same puffs, in shade, bulging toward the camera; their tops make a scalloped edge under the top
    xs = c + (np.arange(RES + 2 * MARG + 1) - MARG) / RES
    zs = np.linspace(0, HEDGE_H + 0.02, int((HEDGE_H + 0.02) * RES) + 1)
    XF, ZF = np.meshgrid(xs, zs[::-1])
    HF, iF = puffs(XF - c, ZF, PUFF_FRONT, pv=None)
    HF = np.maximum(HF, 0.02 * smooth(0.0, 0.05, ZF))      # no holes between puffs: a dark leafy core behind them
    smallF = leafy(XF - c, ZF, LEAF_FRONT, LEAF_F, py=None)[0]
    # rows go DOWN the raster (z decreasing), so "up" in z is -v: the light (west, up, toward camera)
    litF = puff_shade(HF + 0.005 * smallF, 1.0 / RES, (-0.5, -0.6, 0.62))
    tF = np.clip((0.1 + 0.8 * litF * smooth(0.02, 0.08, HF) + 0.08 * (smallF - 0.5)) * (0.6 + 0.4 * smooth(0.0, 0.18, ZF)), 0, 1)
    COLF = ramp(tF, FR_DARK, FR_MID, FR_LIGHT) * (0.95 + 0.1 * hash01(iF, 4))[..., None]
    winF = smooth(BAND, BAND + 0.12, np.minimum(XF - c, 1 - (XF - c)))
    for (px_, py_, rad, kind) in patches:
        tt = np.exp(-((XF - c - px_) ** 2 + (ZF - HEDGE_H * 0.55) ** 2) / rad ** 2) * winF
        COLF = COLF * (1 - 0.25 * tt[..., None]) + hexlin(NEW_GROWTH) * 0.8 * (0.25 * tt[..., None])
    YF = -K * (1.0 - 0.08) - 0.6 * HF * K
    sheet(lay, lay + "_front", np.stack([XF, YF, ZF], -1), COLF, mat=VC(False))
    # a low pale stone kerb along the foot, standing out in front of the leaves (joints off the tile line, so rows join)
    put(lay, gbx(c, c + 1, 0.96, 1.1, 0.0, 0.1), C("#d9cba6"))
    put(lay, gbx(c, c + 1, 0.96, 1.102, 0.09, 0.104), C("#ece2c6"))
    for xj in (0.25, 0.75):
        put(lay, gbx(c + xj - 0.007, c + xj + 0.007, 0.959, 1.103, 0.0, 0.105), C("#9c8c6e"))
    # white blossoms on some variants (inside the tile)
    rng = np.random.default_rng(sid("hedge", name))
    for _ in range(flowers):
        if rng.uniform() < 0.55:
            x, y = c + rng.uniform(0.2, 0.8), rng.uniform(0.2, 0.8)
            p = G(x, y, HEDGE_H + 0.06)
        else:
            x, z = c + rng.uniform(0.2, 0.8), rng.uniform(0.2, HEDGE_H - 0.12)
            p = Vector((x, -K - 0.08, z))
        for q in range(5):
            a = q * 2 * math.pi / 5
            put(lay, ellipsoid(p + Vector((0.017 * math.cos(a), 0.0, 0.017 * math.sin(a))) if p.z < HEDGE_H + 0.05 else p + Vector((0.017 * math.cos(a), 0.017 * math.sin(a), 0)),
                               (0.016, 0.012, 0.016), segs=6, rings=3), C("#fffaf0"))
        put(lay, ellipsoid(p + Vector((0, -0.006, 0.004)), (0.009, 0.009, 0.009), segs=6, rings=3), C("#f2c040"))
    # soft shadow onto the floor: the sun's cast shadow to the east, contact bands along the south and east feet
    XD, YD = ground_grid(c, -0.45, 1.6, 1.65, res=48, marg=0)
    decal(lay, lay + "_shadow", XD, YD, wall_shadow_alpha(XD, YD, c, 0, HEDGE_H, cast=0.28, contact=0.26))
    target(name, [name], [c, 0, c + 1.4, 1.15], 0.4, [c, 1],
           ("Hedge along the room's top edge (one per top-row wall cell). " if face else "Hedge block for the side and bottom edges (one per wall cell). ") +
           "A clipped leafy hedge on a low stone kerb; joins its neighbours with no seam in rows and columns. "
           "anchorPx = bottom-left corner of its cell (same spot as before). The picture is wider and taller than the cell: "
           "the extra right and bottom parts are its soft shadow on the floor (draw it like before; the next wall piece covers the shadow where they touch).",
           "hedges")

hedge("hedge-face", 10, True, "hf1")
hedge("hedge-face-2", 12, True, "hf2", flowers=7)
hedge("hedge-face-3", 14, True, "hf3", patches=[(0.4, 0.45, 0.16, "new")])
hedge("hedge-block", 16, False, "hb1")
hedge("hedge-block-2", 18, False, "hb2", flowers=6)
hedge("hedge-block-3", 20, False, "hb3", patches=[(0.6, 0.5, 0.15, "new")])

flush()
add_sun()
save(A.out)
