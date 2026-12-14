# Batch 5 (Dec 13, Jay: "focus on creating martial arts stuff"): five pieces with a Chinese martial arts feel.
# Run by build_decor_v3.py after batch4.py (it uses that file's helpers and batch 3's plaque).

FUR = lambda: M("#f7f4ec", rim=0.3)
LION_RED = lambda: M("#d2332b", rim=0.45)


def lion_head(lay):   # floor: a lion dance head resting on its stand
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.05, 0.035)), (0.56, 0.4, 0.07), LACQUER, bevel=0.015)
    T(lay, c + V((0, 0.06, 0.07)), c + V((0, 0.06, 0.6)), 0.035, 0.03, WOOD_D, segs=10)
    h = c + V((0, 0.04, 0.86))
    for k in range(9):                                                                             # the fur around the back of the head
        a = math.radians(-100 + k * 25)
        E(lay, h + V((math.sin(a) * 0.3, 0.07, math.cos(a) * 0.25)), (0.07, 0.07, 0.07), FUR(), segs=10, rings=8)
    E(lay, h, (0.3, 0.26, 0.25), LION_RED())                                                         # the head
    for sx in (-1, 1):
        E(lay, h + V((sx * 0.27, 0.0, 0.2)), (0.06, 0.035, 0.085), LION_RED())                          # ears
        E(lay, h + V((sx * 0.27, -0.03, 0.2)), (0.035, 0.012, 0.055), FUR(), outline=False)
    cone(lay, h + V((0, -0.04, 0.22)), 0.15, 0.05, M(GOLD, rim=0.4), segs=10)                           # the horn
    E(lay, h + V((0, -0.2, -0.05)), (0.2, 0.15, 0.12), LION_RED())                                    # the snout
    E(lay, h + V((0, -0.19, -0.155)), (0.17, 0.12, 0.022), "#3a1210", outline=False)                    # the mouth
    E(lay, h + V((0, -0.18, -0.2)), (0.19, 0.13, 0.05), FUR())                                        # the beard
    for k in range(5):
        E(lay, h + V((-0.14 + k * 0.07, -0.25, -0.24)), (0.04, 0.035, 0.06), FUR(), segs=10, rings=8)
    E(lay, h + V((0, -0.345, -0.03)), (0.055, 0.03, 0.04), M(GOLD, rim=0.4))                           # the nose
    E(lay, h + V((0, -0.245, 0.15)), (0.045, 0.012, 0.045), M(GOLD, rim=0.5), outline=False)            # the mirror on the brow
    for sx in (-1, 1):
        E(lay, h + V((sx * 0.13, -0.215, 0.07)), (0.075, 0.03, 0.08), "#ffffff")                        # eyes
        E(lay, h + V((sx * 0.125, -0.243, 0.065)), (0.035, 0.012, 0.042), "#17131c", outline=False)
        E(lay, h + V((sx * 0.115, -0.256, 0.08)), (0.012, 0.005, 0.014), "#ffffff", outline=False)
        E(lay, h + V((sx * 0.14, -0.2, 0.165)), (0.1, 0.04, 0.035), FUR(), rot=(0, sx * 0.3, 0))         # brows
        E(lay, h + V((sx * 0.2, -0.27, -0.08)), (0.04, 0.04, 0.04), M("#f2c14e", rim=0.3))               # pompoms


def plum_poles(lay):   # floor: plum blossom poles for balance and footwork
    c = grid(0.5, 0.55)
    for dx, dy, hh in ((-0.26, 0.16, 0.6), (0.24, 0.18, 0.46), (0.0, 0.02, 0.34), (-0.27, -0.14, 0.22), (0.26, -0.13, 0.28)):
        p = c + V((dx, dy, 0))
        T(lay, p, p + V((0, 0, hh)), 0.105, 0.1, "#8a5a36", segs=14)
        E(lay, p + V((0, 0, hh)), (0.1, 0.1, 0.018), "#d9b27a", outline=False)
        E(lay, p + V((0, 0, hh + 0.012)), (0.055, 0.055, 0.008), "#c49a62", outline=False)
        T(lay, p + V((0, 0, hh - 0.1)), p + V((0, 0, hh - 0.06)), 0.107, 0.107, RED, segs=14, outline=False)


def board_holder(lay):   # floor: a board broken clean in two, still in its holder
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.04, 0.04)), (0.86, 0.44, 0.08), WOOD_D, bevel=0.015)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.36, 0.04, 0.38)), (0.08, 0.36, 0.62), WOOD, bevel=0.015)
        B(lay, c + V((sx * 0.31, 0.04, 0.6)), (0.03, 0.32, 0.04), WOOD_D, outline=False)                 # the ledge the board sits on
        B(lay, c + V((sx * 0.17, 0.04, 0.585)), (0.3, 0.3, 0.035), "#ecd3a2", rot=(0, sx * 0.33, 0), bevel=0.004)   # half a board
        for k in range(3):
            B(lay, c + V((sx * 0.17, -0.09 + k * 0.1, 0.606)), (0.27, 0.006, 0.004), "#d1b27c", rot=(0, sx * 0.33, 0), outline=False)   # wood grain
    for dx, dy, r in ((-0.05, -0.1, 0.5), (0.07, 0.05, -0.8), (0.0, 0.12, 1.4)):                            # splinters on the base
        B(lay, c + V((dx, dy, 0.09)), (0.09, 0.02, 0.012), "#ecd3a2", rot=(0, 0, r), outline=False)


def meditation_set(lay):   # floor: a cushion and a singing bowl
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.02, 0.015)), (0.84, 0.56, 0.03), M("#6b4a2f", rim=0.1), bevel=0.01)
    p = c + V((-0.13, 0.05, 0.03))
    E(lay, p + V((0, 0, 0.08)), (0.27, 0.25, 0.09), M("#5a3f8e", rim=0.3), segs=24)                    # the cushion
    E(lay, p + V((0, 0, 0.165)), (0.03, 0.03, 0.012), M(GOLD, rim=0.3), outline=False)
    for k in range(8):
        a = k * math.pi / 4
        T(lay, p + V((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.166)), p + V((math.cos(a) * 0.25, math.sin(a) * 0.23, 0.1)), 0.006, 0.006, "#46307a", segs=4, outline=False)
    b = c + V((0.26, -0.1, 0.03))
    E(lay, b + V((0, 0, 0.025)), (0.11, 0.11, 0.03), M(RED, rim=0.3))                                   # the bowl's little pillow
    T(lay, b + V((0, 0, 0.05)), b + V((0, 0, 0.14)), 0.065, 0.1, M(GOLD, rim=0.6), segs=18)              # the singing bowl
    E(lay, b + V((0, 0, 0.14)), (0.088, 0.088, 0.012), "#6b5320", outline=False)
    T(lay, b + V((-0.05, -0.02, 0.15)), b + V((0.14, 0.05, 0.2)), 0.014, 0.012, "#8a5a36", segs=8)       # the striker
    T(lay, b + V((0.09, 0.03, 0.187)), b + V((0.14, 0.05, 0.2)), 0.02, 0.02, RED, segs=8, outline=False)


def ring_at(lay, p, r, mat, thick=0.014, n=20):
    pts = [p + V((math.cos(2 * math.pi * k / n) * r, 0, math.sin(2 * math.pi * k / n) * r)) for k in range(n + 1)]
    for p0, p1 in zip(pts, pts[1:]):
        T(lay, p0, p1, thick, thick, mat, segs=6)


def training_rings(lay):   # wall: rattan and steel rings for arm drills
    c = plaque(lay, 0.5, 1.0, 0.7, 0.62, cloth="#2f5a3a")
    for s, mat, r in ((-1, "#d6a565", 0.15), (1, STEEL(), 0.13)):
        peg = c + V((s * 0.15, -0.01, 0.17))
        T(lay, peg + V((0, 0.03, 0)), peg + V((0, -0.06, 0.01)), 0.018, 0.018, GOLD, segs=8)
        E(lay, peg + V((0, -0.07, 0.01)), (0.026, 0.018, 0.026), GOLD)
        ring_at(lay, peg + V((0, -0.035, -r + 0.01)), r, mat)
        if s < 0:
            for k in range(3):
                a = math.radians(200 + k * 70)
                q = peg + V((math.cos(a) * r, -0.035, -r + 0.01 + math.sin(a) * r))
                E(lay, q, (0.02, 0.02, 0.02), "#8a5a36", outline=False)                               # rattan bindings


BATCH5 = [
    ("kungfu", "Kung fu hall", [("lion-head", lion_head, 1, 1, "floor", 0.6), ("plum-poles", plum_poles, 1, 1, "floor", 0.5), ("board-holder", board_holder, 1, 1, "floor", 0.5),
                                ("meditation-set", meditation_set, 1, 1, "floor", 0.4), ("training-rings", training_rings, 1, 1, "wall", 1.0)]),
]
SETS += BATCH5
