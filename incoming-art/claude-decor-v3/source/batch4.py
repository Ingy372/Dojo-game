# Batch 4 (Dec 13, Jay: "focus on creating martial arts stuff"): six more pieces of training gear the game doesn't have yet.
# Run by build_decor_v3.py after batch3.py (it uses that file's helpers and batch 3's plaque).

STRAW = "#d9c08a"
GI_WHITE = lambda: M("#f4f2ee", rim=0.25)


def makiwara(lay):   # floor: the straw-wrapped striking post
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.04, 0.04)), (0.62, 0.42, 0.08), WOOD_D, bevel=0.015)
    B(lay, c + V((0, 0.06, 0.62)), (0.13, 0.05, 1.12), WOOD_L, bevel=0.01)                              # the springy board
    for sx in (-1, 1):
        T(lay, c + V((sx * 0.24, 0.06, 0.08)), c + V((sx * 0.05, 0.06, 0.4)), 0.025, 0.02, WOOD, segs=6)   # braces
    B(lay, c + V((0, 0.035, 1.0)), (0.17, 0.1, 0.34), STRAW, bevel=0.03)                               # the straw pad
    for k in range(6):
        B(lay, c + V((0, 0.03, 0.87 + k * 0.052)), (0.176, 0.106, 0.012), "#a8894e", outline=False)       # rope turns
    for z in (0.82, 1.18):
        B(lay, c + V((0, 0.03, z)), (0.18, 0.11, 0.025), RED, outline=False)


def gi_stand(lay):   # floor: a clean uniform on a wooden stand
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.05, 0.035)), (0.5, 0.34, 0.07), WOOD_D, bevel=0.015)
    T(lay, c + V((0, 0.06, 0.07)), c + V((0, 0.06, 1.3)), 0.028, 0.024, WOOD, segs=10)
    T(lay, c + V((-0.34, 0.05, 1.2)), c + V((0.34, 0.05, 1.2)), 0.024, 0.024, WOOD, segs=10)             # the hanger bar
    E(lay, c + V((0, 0.06, 1.33)), (0.04, 0.04, 0.04), WOOD_D)
    B(lay, c + V((0, 0.0, 0.84)), (0.5, 0.13, 0.68), GI_WHITE(), bevel=0.05)                            # the jacket
    for sx in (-1, 1):
        T(lay, c + V((sx * 0.22, 0.0, 1.14)), c + V((sx * 0.44, 0.0, 0.78)), 0.085, 0.075, GI_WHITE(), segs=10)   # sleeves
        T(lay, c + V((sx * 0.13, -0.068, 1.17)), c + V((0.0, -0.068, 0.82)), 0.014, 0.014, "#c9c7cf", segs=6, outline=False)   # lapels
    B(lay, c + V((0, -0.005, 0.72)), (0.52, 0.145, 0.055), "#efe6d2", bevel=0.01)                        # a plain white belt
    B(lay, c + V((0, -0.08, 0.72)), (0.07, 0.03, 0.07), "#efe6d2", bevel=0.01)
    for sx in (-1, 1):
        T(lay, c + V((sx * 0.02, -0.085, 0.7)), c + V((sx * 0.1, -0.085, 0.5)), 0.022, 0.022, "#efe6d2", segs=4, sy=0.4)


def sparring_gloves(lay):   # wall: a pair of gloves hung on a peg
    c = plaque(lay, 0.5, 1.0, 0.56, 0.62, cloth="#2c4a7a")
    peg = c + V((0, -0.01, 0.2))
    T(lay, peg + V((0, 0.03, 0)), peg + V((0, -0.05, 0.01)), 0.02, 0.02, GOLD, segs=8)
    E(lay, peg + V((0, -0.06, 0.01)), (0.028, 0.02, 0.028), GOLD)
    for s in (-1, 1):
        g = c + V((s * 0.11, -0.05, -0.08))
        T(lay, peg + V((0, -0.04, 0.0)), g + V((0, 0, 0.13)), 0.007, 0.007, "#22202a", segs=5, outline=False)   # the lace
        T(lay, g + V((0, 0, 0.06)), g + V((0, 0, 0.14)), 0.06, 0.055, "#f4f2ee", segs=12)                  # the cuff
        E(lay, g + V((0, 0, -0.02)), (0.085, 0.07, 0.11), M(PAD_RED, rim=0.45))                           # the fist
        E(lay, g + V((-s * 0.075, -0.01, 0.0)), (0.035, 0.04, 0.06), M(PAD_RED, rim=0.45))                # the thumb
        E(lay, g + V((0, -0.066, -0.02)), (0.035, 0.008, 0.035), "#f4f2ee", outline=False)


def target_paddles(lay):   # wall: two kicking paddles, crossed
    c = plaque(lay, 0.5, 1.0, 0.7, 0.66, cloth="#3a3150")
    for s, col in ((-1, MAT_BLUE), (1, PAD_RED)):
        a = s * 0.5
        d = V((math.sin(a), 0, math.cos(a)))
        base = c + V((-s * 0.13, -0.02 - (0.03 if s > 0 else 0), -0.24))
        T(lay, base, base + d * 0.22, 0.022, 0.022, "#22202a", segs=10)                                   # the handle
        T(lay, base, base + d * 0.03, 0.026, 0.026, "#f4f2ee", segs=10, outline=False)
        head = base + d * 0.36
        E(lay, head, (0.115, 0.03, 0.17), M(col, rim=0.4), rot=(0, a, 0))                                 # the padded head
        E(lay, head + V((0, -0.028, 0)), (0.05, 0.008, 0.05), "#f4f2ee", outline=False)


def balance_beam(lay):   # floor, two tiles wide: a low beam for balance drills
    c = grid(1.0, 0.55)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.72, 0.02, 0.09)), (0.12, 0.46, 0.18), WOOD_D, bevel=0.02)
    B(lay, c + V((0, 0.02, 0.23)), (1.76, 0.14, 0.11), WOOD_L, bevel=0.015)
    B(lay, c + V((0, 0.02, 0.292)), (1.7, 0.12, 0.02), M(MAT_BLUE, rim=0.3), bevel=0.008)                  # the padded top
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.86, 0.02, 0.24)), (0.03, 0.15, 0.12), RED, outline=False)


def strength_stones(lay):   # floor: two old stone weights on wooden handles, on a small mat
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.02, 0.015)), (0.8, 0.5, 0.03), M("#3d6a4a", rim=0.1), bevel=0.01)
    for dx, dy, r, h in ((-0.17, 0.06, 0.15, 0.62), (0.2, -0.04, 0.12, 0.5)):
        p = c + V((dx, dy, 0.03))
        T(lay, p, p + V((0, 0, r * 0.95)), r, r * 0.92, M("#9a9a9f", rim=0.2), segs=18)                   # the stone
        E(lay, p + V((0, 0, r * 0.95)), (r * 0.92, r * 0.92, 0.025), M("#b0b0b6", rim=0.2), outline=False)
        T(lay, p + V((0, 0, r * 0.9)), p + V((0, 0, h)), 0.024, 0.022, "#c9975a", segs=10)                # the handle
        T(lay, p + V((0, 0, h - 0.12)), p + V((0, 0, h - 0.02)), 0.027, 0.027, RED, segs=10, outline=False)


BATCH4 = [
    ("training", "Training hall", [("makiwara", makiwara, 1, 1, "floor", 0.6), ("gi-stand", gi_stand, 1, 1, "floor", 0.6), ("sparring-gloves", sparring_gloves, 1, 1, "wall", 1.0),
                                   ("target-paddles", target_paddles, 1, 1, "wall", 1.0), ("balance-beam", balance_beam, 2, 1, "floor", 0.3), ("strength-stones", strength_stones, 1, 1, "floor", 0.5)]),
]
SETS += BATCH4
