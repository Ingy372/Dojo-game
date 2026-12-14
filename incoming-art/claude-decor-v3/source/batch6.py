# Batch 6 (Dec 13, Jay: "focus on creating martial arts stuff"): four more class pieces.
# Run by build_decor_v3.py after batch5.py (it uses that file's helpers and batch 3's plaque and tassel).


def fan_display(lay):   # wall: an open kung fu fan
    c = plaque(lay, 0.5, 1.0, 0.86, 0.62, cloth="#22202a")
    piv = c + V((0, -0.02, -0.22))
    n = 26
    for k in range(n + 1):                                                                         # the pleated leaf
        a = math.radians(-72 + 144 * k / n)
        d = V((math.sin(a), 0, math.cos(a)))
        T(lay, piv + d * 0.15 + V((0, -0.001 * (k % 2), 0)), piv + d * 0.4, 0.014, 0.03, M("#c8322e" if k % 2 else "#d8423a", rim=0.3), segs=4, sy=0.2, outline=k in (0, n))
    for k in range(9):                                                                             # the ribs
        a = math.radians(-72 + 144 * k / 8)
        d = V((math.sin(a), 0, math.cos(a)))
        T(lay, piv + V((0, -0.012, 0)), piv + d * 0.17 + V((0, -0.012, 0)), 0.008, 0.007, "#3a2418", segs=5)
        E(lay, piv + d * 0.33 + V((0, -0.014, 0)), (0.016, 0.006, 0.016), M(GOLD, rim=0.4), outline=False)
    E(lay, piv + V((0, -0.02, 0)), (0.024, 0.014, 0.024), M(GOLD, rim=0.4))
    tassel(lay, piv + V((0, -0.02, -0.02)), "#f2c14e", 0.06)


def chest_guard(lay):   # floor: a sparring chest guard on its stand
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.05, 0.035)), (0.5, 0.34, 0.07), WOOD_D, bevel=0.015)
    T(lay, c + V((0, 0.06, 0.07)), c + V((0, 0.06, 1.24)), 0.028, 0.024, WOOD, segs=10)
    T(lay, c + V((-0.26, 0.05, 1.16)), c + V((0.26, 0.05, 1.16)), 0.022, 0.022, WOOD, segs=10)
    g = c + V((0, -0.01, 0.78))
    B(lay, g, (0.46, 0.15, 0.56), M(PAD_RED, rim=0.4), bevel=0.07)                                     # the padded body
    for sx in (-1, 1):
        T(lay, g + V((sx * 0.15, 0.0, 0.26)), c + V((sx * 0.17, 0.05, 1.16)), 0.035, 0.03, M(PAD_RED, rim=0.4), segs=8)   # shoulder straps
        B(lay, g + V((sx * 0.235, 0.0, -0.05)), (0.02, 0.1, 0.05), "#22202a", outline=False)             # side buckles
    for z in (-0.17, 0.0, 0.17):
        B(lay, g + V((0, -0.077, z)), (0.38, 0.006, 0.012), "#a82a26", outline=False)                    # stitched rows
    E(lay, g + V((0, -0.078, 0.02)), (0.085, 0.01, 0.085), "#f4f2ee", outline=False)                    # the white target
    E(lay, g + V((0, -0.083, 0.02)), (0.04, 0.008, 0.04), M(MAT_BLUE, rim=0.3), outline=False)


def agility_ladder(lay):   # floor, two tiles wide: a flat ladder and two cones for quick feet
    c = grid(1.0, 0.55)
    for sy in (-1, 1):
        B(lay, c + V((-0.12, 0.02 + sy * 0.17, 0.012)), (1.5, 0.03, 0.012), "#22202a", outline=False)
    for k in range(7):
        B(lay, c + V((-0.84 + k * 0.24, 0.02, 0.016)), (0.045, 0.37, 0.016), M("#f2c14e", rim=0.2), bevel=0.004)
    for dx, dy, col in ((0.78, 0.12, "#f08a2e"), (0.86, -0.12, "#3fa66a")):
        p = c + V((dx, dy, 0))
        B(lay, p + V((0, 0, 0.012)), (0.17, 0.17, 0.024), M(col, rim=0.3), bevel=0.005)
        cone(lay, p + V((0, 0, 0.02)), 0.24, 0.07, M(col, rim=0.4), segs=14, r2=0.018)
        T(lay, p + V((0, 0, 0.11)), p + V((0, 0, 0.14)), 0.05, 0.043, "#f4f2ee", segs=14, outline=False)


def jump_rope(lay):   # wall: a jump rope looped over a peg
    c = plaque(lay, 0.5, 1.0, 0.5, 0.72, cloth="#2c4a7a")
    peg = c + V((0, -0.01, 0.24))
    T(lay, peg + V((0, 0.03, 0)), peg + V((0, -0.06, 0.01)), 0.02, 0.02, GOLD, segs=8)
    E(lay, peg + V((0, -0.07, 0.01)), (0.028, 0.02, 0.028), GOLD)
    for loop, (w, drop) in enumerate(((0.13, 0.36), (0.09, 0.27))):                                    # two hanging loops
        pts = [peg + V((math.sin(math.pi * k / 12 - math.pi / 2) * w, -0.035 - loop * 0.012, 0.012 - drop * (1 - abs(math.cos(math.pi * k / 12 - math.pi / 2)) ** 1.5))) for k in range(13)]
        for p0, p1 in zip(pts, pts[1:]):
            T(lay, p0, p1, 0.009, 0.009, "#f4f2ee", segs=5)
    for s in (-1, 1):                                                                              # the two handles
        top = peg + V((s * 0.055, -0.06, -0.03))
        bot = top + V((s * 0.05, 0, -0.34))
        T(lay, peg + V((0, -0.05, 0.012)), top, 0.009, 0.009, "#f4f2ee", segs=5)
        T(lay, top.lerp(bot, 0.45), bot, 0.022, 0.024, M(PAD_RED, rim=0.4), segs=10)
        T(lay, top, top.lerp(bot, 0.45), 0.009, 0.009, "#f4f2ee", segs=5)
        E(lay, bot, (0.026, 0.026, 0.018), "#22202a", outline=False)


BATCH6 = [
    ("classgear", "Class gear", [("fan-display", fan_display, 1, 1, "wall", 1.0), ("chest-guard", chest_guard, 1, 1, "floor", 0.6),
                                 ("agility-ladder", agility_ladder, 2, 1, "floor", 0.2), ("jump-rope", jump_rope, 1, 1, "wall", 1.0)]),
]
SETS += BATCH6
