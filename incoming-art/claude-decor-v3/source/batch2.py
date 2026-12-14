# Batch 2 (Dec 13): shop pieces from the ideas list, sections 5 to 7: furniture, wall art and windows, garden and living things.
# Run by build_decor_v3.py (it uses that file's helpers).

FLAT = lambda col, glow=0.0: M(col, flat=True, glow=glow)


# =============================================================== FURNITURE
def low_table(lay):
    c = grid(1.0, 0.55)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(lay, c + V((sx * 0.62, sy * 0.2, 0.11)), (0.09, 0.09, 0.22), WOOD_D, bevel=0.01)
    B(lay, c + V((0, 0, 0.25)), (1.5, 0.6, 0.07), WOOD, bevel=0.015)
    B(lay, c + V((0, 0, 0.288)), (1.38, 0.5, 0.006), WOOD_L, outline=False)
    B(lay, c + V((-0.35, 0.02, 0.295)), (0.34, 0.26, 0.012), "#3f8f6a", rot=(0, 0, 8), outline=False)          # a place mat
    T(lay, c + V((-0.35, 0.02, 0.3)), c + V((-0.35, 0.02, 0.37)), 0.07, 0.09, "#f4efe2", segs=16)                # a rice bowl
    E(lay, c + V((-0.35, 0.02, 0.375)), (0.08, 0.08, 0.025), "#ffffff", outline=False)
    for k in range(2):
        T(lay, c + V((-0.2, -0.12 + k * 0.03, 0.305)), c + V((-0.02, -0.06 + k * 0.03, 0.305)), 0.007, 0.007, "#8a3a2a", segs=5, outline=False)
    T(lay, c + V((0.35, 0.0, 0.29)), c + V((0.35, 0.0, 0.43)), 0.06, 0.045, "#5a8fc4", segs=14)                 # a vase with a branch
    T(lay, c + V((0.35, 0.0, 0.43)), c + V((0.42, 0.0, 0.72)), 0.008, 0.006, WOOD_D, segs=5, outline=False)
    for i, (dx, dz) in enumerate(((0.05, 0.2), (0.09, 0.28), (0.03, 0.31), (0.1, 0.16))):
        flower(lay, c + V((0.35 + dx, -0.01, 0.43 + dz)), "#ffc0d8", 0.03, centre="#ff7aa8")


def floor_cushions(lay):
    c = grid(0.5, 0.55)
    for i, (x, y, z, col, col2) in enumerate(((-0.14, 0.08, 0.05, "#d9534a", "#f2c14e"), (0.16, 0.02, 0.05, "#3f7fbf", "#ffffff"), (0.0, 0.05, 0.14, "#58b07a", "#f2c14e"))):
        p = c + V((x, y, z))
        E(lay, p, (0.26, 0.24, 0.07), col, rot=(0, 0, i * 25), segs=20)
        E(lay, p + V((0, 0, 0.055)), (0.035, 0.035, 0.015), col2, outline=False)
        for k in range(4):
            a = math.radians(i * 25 + 45 + k * 90)
            E(lay, p + V((math.cos(a) * 0.26, math.sin(a) * 0.24, 0)), (0.03, 0.03, 0.03), col2, outline=False)


def books(lay, x0, x1, y, z, seed, lean=True):
    """a row of books standing on a shelf between x0 and x1"""
    cols = ("#d9534a", "#3f7fbf", "#58b07a", "#f2c14e", "#8a5fbf", "#e0703a", "#f4efe2", "#3a6ea5")
    x = x0
    i = seed
    while x < x1 - 0.05:
        w = 0.045 + 0.02 * ((i * 5) % 3) / 2
        h = 0.2 + 0.05 * ((i * 7) % 4) / 3
        tilt = 12 if (lean and x + w * 2 > x1 - 0.05) else 0
        B(lay, V((x + w / 2 + (0.02 if tilt else 0), y, z + h / 2)), (w, 0.16, h), cols[i % 8], rot=(0, tilt, 0), bevel=0.004)
        B(lay, V((x + w / 2 + (0.02 if tilt else 0), y - 0.081, z + h * 0.72)), (w * 0.7, 0.004, 0.02), FLAT("#fff3c0"), rot=(0, tilt, 0), outline=False)
        x += w + 0.008
        i += 1


def bookshelf(lay):
    c = grid(0.5, 0.5)
    B(lay, c + V((0, 0.06, 0.62)), (0.84, 0.3, 1.24), WOOD_D, bevel=0.015)
    B(lay, c + V((0, -0.08, 0.62)), (0.74, 0.02, 1.12), "#4a2e1c", outline=False)
    for k, z in enumerate((0.08, 0.44, 0.8)):
        B(lay, c + V((0, -0.03, z)), (0.76, 0.24, 0.035), WOOD, bevel=0.005)
        if k == 1:
            books(lay, c.x - 0.36, c.x + 0.05, c.y - 0.06, z + 0.018, 3)
            E(lay, V((c.x + 0.22, c.y - 0.06, z + 0.12)), (0.1, 0.1, 0.1), M("#5fb8d9", rim=0.5))                  # a little globe
            T(lay, V((c.x + 0.22, c.y - 0.06, z + 0.018)), V((c.x + 0.22, c.y - 0.06, z + 0.05)), 0.05, 0.02, GOLD, segs=10)
            E(lay, V((c.x + 0.2, c.y - 0.15, z + 0.14)), (0.05, 0.02, 0.04), "#6fbf6a", outline=False)
        else:
            books(lay, c.x - 0.36, c.x + 0.36, c.y - 0.06, z + 0.018, k * 4 + 1)
    B(lay, c + V((0, 0.05, 1.26)), (0.9, 0.36, 0.05), WOOD, bevel=0.01)
    T(lay, c + V((-0.2, 0.02, 1.285)), c + V((-0.2, 0.02, 1.38)), 0.06, 0.075, TERRA, segs=12)                   # a plant on top
    for k in range(5):
        E(lay, c + V((-0.2 + (k - 2) * 0.05, 0.02, 1.44 + 0.03 * (k % 2))), (0.035, 0.02, 0.07), LEAF if k % 2 else LEAF_D, rot=(0, (k - 2) * 18, 0))


def scroll_shelf(lay):
    c = grid(0.5, 0.5)
    B(lay, c + V((0, 0.06, 0.5)), (0.84, 0.3, 1.0), WOOD_D, bevel=0.015)
    ribbons = ("#d9534a", "#3f7fbf", "#58b07a", "#f2c14e", "#8a5fbf")
    for r in range(3):
        for k in range(3):
            p = c + V((-0.26 + k * 0.26, -0.09, 0.2 + r * 0.3))
            B(lay, p, (0.23, 0.02, 0.25), "#3a2418", outline=False)                                      # the cubby
            for j, (dx, dz) in enumerate(((-0.05, -0.06), (0.05, -0.06), (0.0, 0.02))):
                if (r + k + j) % 4 == 3:
                    continue
                q = p + V((dx, -0.02, dz))
                T(lay, q + V((0, 0.02, 0)), q + V((0, -0.06, 0)), 0.045, 0.045, CREAM, segs=12)
                T(lay, q + V((0, -0.02, 0)), q + V((0, -0.035, 0)), 0.047, 0.047, ribbons[(r * 3 + k + j) % 5], segs=12, outline=False)
                E(lay, q + V((0, -0.061, 0)), (0.02, 0.004, 0.02), FLAT("#d9c9a0"), outline=False)
    B(lay, c + V((0, 0.05, 1.02)), (0.9, 0.36, 0.05), WOOD, bevel=0.01)
    a, b = c + V((-0.25, 0.0, 1.07)), c + V((0.25, 0.04, 1.07))                                         # one open scroll on top
    T(lay, a, b, 0.035, 0.035, CREAM, segs=10)
    for t in (-0.06, 1.06):
        E(lay, a.lerp(b, t), (0.02, 0.025, 0.025), WOOD_D)


def shoe_rack(lay):
    c = grid(0.5, 0.55)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.36, 0, 0.3)), (0.05, 0.34, 0.6), WOOD, bevel=0.01)
    for z in (0.12, 0.38):
        for k in range(3):
            B(lay, c + V((0, -0.11 + k * 0.11, z + k * 0.012)), (0.72, 0.05, 0.025), WOOD_L, bevel=0.005)
    B(lay, c + V((0, 0, 0.6)), (0.8, 0.38, 0.04), WOOD_D, bevel=0.01)
    def shoe(p, col, sole="#f4efe2"):
        E(lay, p + V((0, 0, 0.015)), (0.06, 0.11, 0.02), sole)
        E(lay, p + V((0, 0.02, 0.05)), (0.055, 0.085, 0.04), col)
        E(lay, p + V((0, -0.06, 0.035)), (0.05, 0.045, 0.025), col, outline=False)
    for k, col in enumerate(("#d9534a", "#d9534a", "#3f7fbf", "#3f7fbf")):
        shoe(c + V((-0.24 + k * 0.15 + (0.03 if k > 1 else 0), 0, 0.15)), col)
    for k in range(2):                                                                              # sandals above
        p = c + V((-0.12 + k * 0.16, 0, 0.41))
        E(lay, p + V((0, 0, 0.012)), (0.06, 0.11, 0.015), "#c9975a")
        T(lay, p + V((-0.05, -0.03, 0.02)), p + V((0, -0.06, 0.04)), 0.008, 0.008, "#2a2230", segs=5, outline=False)
        T(lay, p + V((0.05, -0.03, 0.02)), p + V((0, -0.06, 0.04)), 0.008, 0.008, "#2a2230", segs=5, outline=False)
    T(lay, c + V((0.22, 0.0, 0.62)), c + V((0.22, 0.0, 0.7)), 0.05, 0.06, "#7fb7d9", segs=12)             # a small pot of keys and a mat
    B(lay, c + V((0, -0.28, 0.008)), (0.6, 0.16, 0.016), "#8a5a3a", outline=False)


def paper_floor_lamp(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0, 0.03)), (0.36, 0.36, 0.06), WOOD_D, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(lay, c + V((sx * 0.14, sy * 0.14, 0.5)), (0.03, 0.03, 0.9), WOOD_D, outline=False)
    B(lay, c + V((0, 0, 0.5)), (0.27, 0.27, 0.84), M("#fff0c4", glow=0.9), bevel=0.005)
    for z in (0.28, 0.5, 0.72):
        B(lay, c + V((0, -0.137, z)), (0.28, 0.006, 0.014), WOOD_D, outline=False)
    B(lay, c + V((0, -0.137, 0.5)), (0.014, 0.006, 0.84), WOOD_D, outline=False)
    B(lay, c + V((0, 0, 0.95)), (0.36, 0.36, 0.05), WOOD_D, bevel=0.01)
    for i, (dx, dz) in enumerate(((-0.07, 0.38), (0.06, 0.62), (-0.05, 0.8))):                          # a painted branch on the paper
        E(lay, c + V((dx, -0.14, dz)), (0.035, 0.003, 0.025), FLAT("#e58aa8"), outline=False)
    T(lay, c + V((-0.1, -0.14, 0.14)), c + V((0.08, -0.14, 0.86)), 0.007, 0.004, FLAT("#7a4a2a"), segs=5, outline=False, sy=0.3)


def toy_chest(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0, 0.2)), (0.78, 0.46, 0.4), "#3f7fbf", bevel=0.02)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.34, -0.232, 0.2)), (0.06, 0.01, 0.4), GOLD, outline=False)
    B(lay, c + V((0, -0.234, 0.2)), (0.14, 0.01, 0.14), GOLD, outline=False)
    put(lay, nm(lay), _star(c + V((0, -0.245, 0.2)), 0.05, 0.01), FLAT("#ffffff"), outline=False, smooth=False)
    B(lay, c + V((0, 0.21, 0.54)), (0.8, 0.06, 0.3), "#356aa3", rot=(-14, 0, 0), bevel=0.015)             # the lid, open
    E(lay, c + V((-0.2, 0.0, 0.47)), (0.12, 0.12, 0.12), M("#e8453a", rim=0.5))                          # a ball
    T(lay, c + V((-0.2, 0.0, 0.47)) + V((0, 0, -0.012)), c + V((-0.2, 0.0, 0.47)) + V((0, 0, 0.012)), 0.122, 0.122, "#ffffff", segs=16, outline=False)
    E(lay, c + V((0.05, 0.02, 0.5)), (0.1, 0.09, 0.11), "#c9975a")                                       # a teddy bear
    E(lay, c + V((0.05, 0.0, 0.66)), (0.085, 0.08, 0.075), "#c9975a")
    for sx in (-1, 1):
        E(lay, c + V((0.05 + sx * 0.065, 0.0, 0.73)), (0.03, 0.02, 0.03), "#c9975a")
        E(lay, c + V((0.05 + sx * 0.03, -0.075, 0.67)), (0.012, 0.006, 0.014), "#2a2230", outline=False)
    E(lay, c + V((0.05, -0.075, 0.64)), (0.03, 0.012, 0.022), "#f0dcb4", outline=False)
    T(lay, c + V((0.26, 0.02, 0.38)), c + V((0.3, 0.0, 0.78)), 0.014, 0.014, WOOD_L, segs=6)              # a toy sword
    B(lay, c + V((0.27, 0.015, 0.5)), (0.1, 0.02, 0.02), WOOD_D)
    B(lay, c + V((-0.34, -0.3, 0.035)), (0.1, 0.1, 0.07), "#58b07a", rot=(0, 0, 20), bevel=0.008)          # blocks on the floor
    B(lay, c + V((-0.22, -0.3, 0.035)), (0.1, 0.1, 0.07), "#f2c14e", rot=(0, 0, -12), bevel=0.008)


def bean_bag(lay):
    c = grid(0.5, 0.55)
    E(lay, c + V((0, 0.02, 0.2)), (0.4, 0.34, 0.24), "#e9a23b", segs=24)
    E(lay, c + V((0, 0.14, 0.4)), (0.3, 0.2, 0.2), "#e9a23b", segs=20)
    E(lay, c + V((0, -0.06, 0.3)), (0.24, 0.18, 0.08), "#d18a25", outline=False, segs=20)                # the dip where you sit
    for k in range(6):
        a = k / 6 * math.tau
        T(lay, c + V((math.cos(a) * 0.3, 0.02 + math.sin(a) * 0.25, 0.06)), c + V((math.cos(a) * 0.1, 0.1 + math.sin(a) * 0.08, 0.5)), 0.006, 0.006, "#c47f1f", segs=4, outline=False)
    E(lay, c + V((0, 0.14, 0.6)), (0.03, 0.03, 0.02), "#c47f1f", outline=False)
    B(lay, c + V((0.1, -0.1, 0.39)), (0.2, 0.15, 0.03), "#3f7fbf", rot=(0, 8, 20), bevel=0.005)            # a book left on it
    B(lay, c + V((0.1, -0.1, 0.405)), (0.17, 0.12, 0.006), FLAT("#ffffff"), rot=(0, 8, 20), outline=False)


# =============================================================== WALL ART AND WINDOWS
def frame(lay, x, y, z, w, h, col=WOOD_D, paper="#fbf2dc", glow=0.0):
    B(lay, V((x, y, z)), (w + 0.1, 0.035, h + 0.1), col, bevel=0.012)
    B(lay, V((x, y - 0.019, z)), (w, 0.008, h), M(paper, flat=True, glow=glow), outline=False)
    return V((x, y - 0.025, z))


def wave_painting(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    c = frame(lay, 0.5, y, 0.98, 0.7, 0.56, paper="#fbe9c8")
    E(lay, c + V((0.2, 0, 0.14)), (0.08, 0.003, 0.08), FLAT("#f08a5a"), outline=False, segs=20)            # the sun
    B(lay, c + V((0, -0.001, -0.2)), (0.7, 0.003, 0.16), FLAT("#2f6fae"), outline=False)
    for i, (dx, dz, r, col) in enumerate(((-0.2, -0.08, 0.17, "#2f6fae"), (-0.2, -0.06, 0.13, "#fbe9c8"), (0.05, -0.14, 0.12, "#4a8fd0"), (0.24, -0.16, 0.09, "#2f6fae"))):
        E(lay, c + V((dx, -0.002 - i * 0.001, dz)), (r, 0.003, r), FLAT(col), outline=False, segs=24)
    B(lay, c + V((-0.2, -0.006, -0.2)), (0.3, 0.003, 0.16), FLAT("#2f6fae"), outline=False)
    for k in range(6):                                                                              # the foam on the crest
        a = math.radians(40 + k * 22)
        E(lay, c + V((-0.2 + math.cos(a) * 0.17, -0.008, -0.08 + math.sin(a) * 0.17)), (0.03, 0.003, 0.03), FLAT("#ffffff"), outline=False, segs=10)
    for k in range(4):
        E(lay, c + V((-0.02 + k * 0.09, -0.008, -0.13 - 0.02 * (k % 2))), (0.04, 0.003, 0.012), FLAT("#ffffff"), outline=False, segs=10)


def crane_painting(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    c = frame(lay, 0.5, y, 0.98, 0.5, 0.74, col="#2a2230", paper="#f6efe0")
    E(lay, c + V((0.1, 0, 0.22)), (0.11, 0.003, 0.11), FLAT("#e8453a"), outline=False, segs=24)            # the red sun
    E(lay, c + V((0.0, -0.002, -0.02)), (0.12, 0.003, 0.085), FLAT("#ffffff"), outline=False, segs=20)       # the crane
    E(lay, c + V((-0.11, -0.003, -0.03)), (0.07, 0.003, 0.05), FLAT("#2a2230"), outline=False, segs=16)
    T(lay, c + V((0.08, -0.003, 0.02)), c + V((0.13, -0.003, 0.2)), 0.02, 0.014, FLAT("#ffffff"), segs=6, outline=False, sy=0.2)
    E(lay, c + V((0.135, -0.004, 0.215)), (0.028, 0.003, 0.024), FLAT("#ffffff"), outline=False)
    E(lay, c + V((0.135, -0.005, 0.235)), (0.014, 0.003, 0.01), FLAT("#e8453a"), outline=False)
    T(lay, c + V((0.15, -0.004, 0.21)), c + V((0.23, -0.004, 0.19)), 0.01, 0.002, FLAT("#f2a93b"), segs=5, outline=False, sy=0.2)
    for dx in (-0.02, 0.03):
        T(lay, c + V((dx, -0.002, -0.09)), c + V((dx, -0.002, -0.3)), 0.006, 0.006, FLAT("#2a2230"), segs=5, outline=False, sy=0.2)
    for k in range(5):                                                                              # reeds
        T(lay, c + V((-0.2 + k * 0.025, -0.002, -0.36)), c + V((-0.22 + k * 0.035, -0.002, -0.12 - 0.03 * (k % 2))), 0.005, 0.002, FLAT("#6f9a5a"), segs=4, outline=False, sy=0.2)
    B(lay, c + V((0, -0.001, -0.33)), (0.5, 0.003, 0.08), FLAT("#bcd7e6"), outline=False)
    B(lay, c + V((0.19, -0.004, -0.27)), (0.05, 0.003, 0.05), FLAT("#e8453a"), outline=False)              # the painter's seal


def bamboo_painting(lay):   # wall: a tall hanging scroll
    y = grid(0.5, WF).y - 0.03
    x = 0.5
    T(lay, V((x - 0.24, y, 1.4)), V((x + 0.24, y, 1.4)), 0.022, 0.022, WOOD_D, segs=10)
    T(lay, V((x - 0.26, y, 0.56)), V((x + 0.26, y, 0.56)), 0.03, 0.03, WOOD_D, segs=10)
    B(lay, V((x, y, 0.98)), (0.44, 0.012, 0.84), "#58795a")
    B(lay, V((x, y - 0.008, 0.98)), (0.34, 0.006, 0.7), FLAT("#f6efe0"), outline=False)
    c = V((x, y - 0.014, 0.98))
    for i, (dx, lean, h) in enumerate(((-0.07, 0.03, 0.66), (0.04, -0.02, 0.56))):
        n = 4
        for k in range(n):
            a = c + V((dx + lean * k / n, 0, -0.34 + h * k / n))
            b = c + V((dx + lean * (k + 1) / n, 0, -0.34 + h * (k + 1) / n - 0.012))
            T(lay, a, b, 0.016, 0.015, FLAT("#3d5a40" if i == 0 else "#6f8f70"), segs=6, outline=False, sy=0.2)
        for k in range(3):
            p = c + V((dx + lean * (0.4 + k * 0.25), -0.001, -0.34 + h * (0.4 + k * 0.25)))
            for s in (-1, 1):
                E(lay, p + V((s * 0.05, 0, 0.015)), (0.05, 0.003, 0.012), FLAT("#3d5a40" if i == 0 else "#6f8f70"), rot=(0, -s * 25, 0), outline=False)
    B(lay, c + V((0.12, -0.001, -0.28)), (0.04, 0.003, 0.04), FLAT("#e8453a"), outline=False)
    T(lay, V((x - 0.2, y + 0.01, 1.4)), V((x, y + 0.01, 1.5)), 0.006, 0.006, "#2a2230", segs=4, outline=False)
    T(lay, V((x + 0.2, y + 0.01, 1.4)), V((x, y + 0.01, 1.5)), 0.006, 0.006, "#2a2230", segs=4, outline=False)


def fan(lay, c, r, col, col2, tilt):
    """an open paper fan, flat on the wall, its handle at c"""
    n = 9
    rm = Euler((0, math.radians(tilt), 0)).to_matrix()
    for k in range(n):
        a0 = math.radians(20 + k * 140 / n)
        a1 = math.radians(20 + (k + 1) * 140 / n)
        bm = bmesh.new()
        pts = [V((0, 0, 0)), V((math.cos(a0) * r, 0, math.sin(a0) * r)), V((math.cos(a1) * r, 0, math.sin(a1) * r))]
        vs = [bm.verts.new(c + rm @ p) for p in pts]
        bm.faces.new(vs)
        put(lay, nm(lay), bm, FLAT(col if k % 2 else col2), outline=False, smooth=False)
        T(lay, c, c + rm @ pts[1], 0.006, 0.004, WOOD_D, segs=4, outline=False)
    T(lay, c, c + rm @ V((math.cos(math.radians(160)) * r, 0, math.sin(math.radians(160)) * r)), 0.006, 0.004, WOOD_D, segs=4, outline=False)
    E(lay, c + V((0, -0.006, 0)), (0.02, 0.01, 0.02), GOLD, outline=False)
    T(lay, c, c + V((0, 0, -0.14)), 0.006, 0.0, RED, segs=5, outline=False)


def paper_fans(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    fan(lay, V((0.32, y, 0.84)), 0.34, "#e8453a", "#f6efe0", 8)
    fan(lay, V((0.68, y - 0.01, 0.98)), 0.3, "#3f7fbf", "#f2c14e", -10)


def kite(lay, c, s, col, col2, rot):
    rm = Euler((0, math.radians(rot), 0)).to_matrix()
    pts = [V((0, 0, s)), V((s * 0.62, 0, 0.15 * s)), V((0, 0, -s * 0.9)), V((-s * 0.62, 0, 0.15 * s))]
    mid = V((0, 0, 0.15 * s))
    for k in range(4):
        bm = bmesh.new()
        vs = [bm.verts.new(c + rm @ p) for p in (mid, pts[k], pts[(k + 1) % 4])]
        bm.faces.new(vs)
        put(lay, nm(lay), bm, FLAT(col if k % 2 else col2), outline=False, smooth=False)
    T(lay, c + rm @ pts[0], c + rm @ pts[2], 0.006, 0.006, WOOD_D, segs=4, outline=False)
    T(lay, c + rm @ pts[1], c + rm @ pts[3], 0.006, 0.006, WOOD_D, segs=4, outline=False)
    tail = [c + rm @ (pts[2] + V((0.05 * math.sin(k * 1.4), 0, -0.07 * k))) for k in range(5)]
    arc(lay, tail, 0.005, "#2a2230", segs=4)
    for k in (1, 2, 3):
        E(lay, tail[k], (0.03, 0.004, 0.016), FLAT(col), rot=(0, 30, 0), outline=False)


def kites(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    kite(lay, V((0.26, y, 1.12)), 0.2, "#e8453a", "#f2c14e", 14)
    kite(lay, V((0.56, y - 0.01, 0.96)), 0.24, "#3f7fbf", "#7fd3c1", -8)
    kite(lay, V((0.8, y, 1.22)), 0.15, "#8a5fbf", "#ff9ac0", 20)


def pennant_string(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    cols = ("#e8453a", "#f2c14e", "#58b07a", "#3f7fbf", "#8a5fbf", "#ff8a5c", "#7fd3c1")
    n = 7
    pts = [V((0.06 + 0.88 * k / (n * 2), y, 1.34 - 0.14 * math.sin(math.pi * k / (n * 2)))) for k in range(n * 2 + 1)]
    arc(lay, pts, 0.008, CREAM, segs=5)
    for k in range(n):
        a, b = pts[k * 2], pts[k * 2 + 2]
        bm = bmesh.new()
        tip = (a + b) / 2 + V((0, -0.004, -0.2))
        vs = [bm.verts.new(p) for p in (a + V((0.008, -0.004, 0)), b + V((-0.008, -0.004, 0)), tip)]
        bm.faces.new(vs)
        put(lay, nm(lay), bm, M(cols[k], rim=0.1), outline=True, smooth=False)
        if k % 2 == 0:
            put(lay, nm(lay), _star((a + b) / 2 + V((0, -0.01, -0.07)), 0.03, 0.004), FLAT("#ffffff"), outline=False, smooth=False)
    for p in (pts[0], pts[-1]):
        E(lay, p, (0.025, 0.02, 0.025), GOLD)


def window(lay, x, y, z, w, h, sky, glow):
    B(lay, V((x, y, z)), (w + 0.12, 0.04, h + 0.12), WOOD_D, bevel=0.012)
    B(lay, V((x, y - 0.021, z)), (w, 0.008, h), M(sky, flat=True, glow=glow), outline=False)
    return V((x, y - 0.027, z))


def window_bars(lay, c, w, h):
    B(lay, c + V((0, -0.02, 0)), (0.02, 0.016, h), WOOD, outline=False)
    B(lay, c + V((0, -0.02, 0)), (w, 0.016, 0.02), WOOD, outline=False)
    B(lay, c + V((0, -0.04, -h / 2 - 0.05)), (w + 0.2, 0.1, 0.04), WOOD_L, bevel=0.008)


def night_window(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    c = window(lay, 0.5, y, 1.0, 0.66, 0.62, "#1f2a5c", 0.25)
    B(lay, c + V((0, -0.001, 0.1)), (0.66, 0.003, 0.3), FLAT("#2c3a7a", 0.25), outline=False)
    E(lay, c + V((0.17, -0.003, 0.15)), (0.09, 0.003, 0.09), FLAT("#fff3b8", 0.9), outline=False, segs=24)     # the moon
    E(lay, c + V((0.21, -0.004, 0.17)), (0.075, 0.003, 0.075), FLAT("#2c3a7a", 0.25), outline=False, segs=24)
    for i, (dx, dz, r) in enumerate(((-0.24, 0.2, 0.022), (-0.1, 0.24, 0.014), (-0.2, 0.02, 0.014), (0.02, 0.08, 0.018), (-0.04, -0.1, 0.012), (0.26, -0.06, 0.016), (-0.27, -0.12, 0.012), (0.1, 0.26, 0.012))):
        put(lay, nm(lay), _star(c + V((dx, -0.004, dz)), r, 0.003), FLAT("#fff8d8", 1.0), outline=False, smooth=False)
    for dx, hw, h, col in ((-0.2, 0.2, 0.1, "#141a3a"), (0.16, 0.24, 0.13, "#0f1430")):                      # dark hills
        E(lay, c + V((dx, -0.005, -0.31)), (hw, 0.003, h), FLAT(col), outline=False, segs=24)
    B(lay, c + V((0, -0.012, -0.37)), (0.78, 0.02, 0.12), WOOD_D, outline=False)
    window_bars(lay, c, 0.66, 0.62)


def mountain_window(lay):   # wall
    y = grid(0.5, WF).y - 0.03
    c = window(lay, 0.5, y, 1.0, 0.66, 0.62, "#bfe6fa", 0.45)
    for i, (dx, dz, r) in enumerate(((-0.18, 0.2, 0.06), (-0.11, 0.21, 0.05), (-0.24, 0.19, 0.04), (0.2, 0.12, 0.05), (0.26, 0.11, 0.04))):   # clouds
        E(lay, c + V((dx, -0.002, dz)), (r, 0.003, r * 0.6), FLAT("#ffffff", 0.5), outline=False, segs=16)
    for i, (dx, h, hw, col) in enumerate(((0.12, 0.44, 0.24, "#7f95c4"), (-0.14, 0.34, 0.22, "#9aaed6"))):                       # mountains with snow
        put(lay, nm(lay), tube(c + V((dx, -0.004 - i * 0.001, -0.3)), c + V((dx, -0.004 - i * 0.001, -0.3 + h)), hw, 0.0, segs=3, sy=0.01), FLAT(col), outline=False, smooth=False)
        put(lay, nm(lay), tube(c + V((dx, -0.006 - i * 0.001, -0.3 + h * 0.68)), c + V((dx, -0.006 - i * 0.001, -0.3 + h)), hw * 0.32, 0.0, segs=3, sy=0.01), FLAT("#ffffff"), outline=False, smooth=False)
    for dx, hw, h, col in ((-0.2, 0.22, 0.09, "#6fbf6a"), (0.14, 0.26, 0.11, "#4fa860")):
        E(lay, c + V((dx, -0.008, -0.31)), (hw, 0.003, h), FLAT(col), outline=False, segs=24)
    B(lay, c + V((0, -0.012, -0.37)), (0.78, 0.02, 0.12), WOOD_D, outline=False)
    window_bars(lay, c, 0.66, 0.62)


# =============================================================== GARDEN AND LIVING THINGS
def koi_barrel(lay):
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.2)), 0.26, 0.31, WOOD, segs=22)
    T(lay, c + V((0, 0, 0.2)), c + V((0, 0, 0.4)), 0.31, 0.28, WOOD, segs=22)
    for k in range(14):
        a = k / 14 * math.tau
        T(lay, c + V((math.cos(a) * 0.262, math.sin(a) * 0.262, 0.0)), c + V((math.cos(a) * 0.312, math.sin(a) * 0.312, 0.2)), 0.006, 0.006, WOOD_D, segs=4, outline=False)
        T(lay, c + V((math.cos(a) * 0.312, math.sin(a) * 0.312, 0.2)), c + V((math.cos(a) * 0.282, math.sin(a) * 0.282, 0.4)), 0.006, 0.006, WOOD_D, segs=4, outline=False)
    for z, r in ((0.07, 0.285), (0.33, 0.298)):
        T(lay, c + V((0, 0, z)), c + V((0, 0, z + 0.035)), r, r + (0.008 if z < 0.2 else -0.006), M(IRON, rim=0.3), segs=22, outline=False)
    T(lay, c + V((0, 0, 0.38)), c + V((0, 0, 0.41)), 0.29, 0.29, WOOD_D, segs=22)
    E(lay, c + V((0, 0, 0.405)), (0.26, 0.26, 0.012), M("#3f9fc8", rim=0.3, glow=0.25), outline=False, segs=24)
    for x, y, rot, col in ((-0.08, 0.04, 30, "#ff8a3d"), (0.09, -0.06, 200, "#f4f1ea")):
        p = c + V((x, y, 0.418))
        d = V((math.cos(math.radians(rot)), math.sin(math.radians(rot)), 0))
        E(lay, p, (0.075, 0.03, 0.01), col, rot=(0, 0, rot), outline=False)
        E(lay, p - d * 0.085, (0.035, 0.026, 0.006), col, rot=(0, 0, rot), outline=False)
        E(lay, p + d * 0.02, (0.02, 0.02, 0.011), "#e8453a" if col != "#ff8a3d" else "#ffffff", outline=False)
    E(lay, c + V((0.12, 0.12, 0.418)), (0.07, 0.06, 0.006), "#5fbf5a", outline=False)
    flower(lay, c + V((0.12, 0.1, 0.45)), "#f6a7c8", 0.028)
    E(lay, c + V((-0.16, 0.1, 0.418)), (0.05, 0.045, 0.006), "#5fbf5a", outline=False)


def bird_perch(lay):
    c = grid(0.5, 0.55)
    E(lay, c + V((0, 0, 0.04)), (0.2, 0.18, 0.06), STONE_D)
    T(lay, c + V((0, 0, 0.04)), c + V((0, 0, 0.95)), 0.03, 0.025, WOOD_D, segs=8)
    T(lay, c + V((-0.26, 0, 0.92)), c + V((0.26, 0, 0.92)), 0.022, 0.022, WOOD, segs=8)
    T(lay, c + V((0, 0, 0.6)), c + V((0.2, 0, 0.72)), 0.016, 0.014, WOOD, segs=6)
    T(lay, c + V((0.2, 0, 0.72)), c + V((0.2, 0, 0.75)), 0.07, 0.08, "#7fb7d9", segs=12)                  # a seed dish
    E(lay, c + V((0.2, 0, 0.752)), (0.07, 0.07, 0.01), "#e8c98a", outline=False)
    b = c + V((-0.14, 0, 1.0))                                                                     # a sparrow visiting
    E(lay, b, (0.075, 0.065, 0.065), "#b98a5a")
    E(lay, b + V((0.0, -0.03, -0.015)), (0.05, 0.045, 0.045), "#f3e6d0", outline=False)
    E(lay, b + V((0.055, -0.01, 0.055)), (0.05, 0.048, 0.046), "#8a5a3a")
    E(lay, b + V((0.07, -0.05, 0.06)), (0.008, 0.005, 0.01), "#2a2230", outline=False)
    cone(lay, b + V((0.1, -0.02, 0.05)), 0.04, 0.014, "#f2a93b", segs=5, rot=(0, 90, 0), outline=False)
    E(lay, b + V((-0.085, 0.0, 0.0)), (0.06, 0.02, 0.016), "#8a5a3a", rot=(0, 25, 0))
    E(lay, b + V((-0.01, -0.06, 0.005)), (0.045, 0.012, 0.03), "#8a5a3a", outline=False)
    for i in range(3):
        E(lay, c + V((0.1 + i * 0.05, 0.0, 0.94 + (0.02 if i == 1 else 0))), (0.03, 0.015, 0.02), LEAF, rot=(0, 20 * (i - 1), 0), outline=False)


def sunflower_pot(lay):
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.26)), 0.14, 0.19, "#5a8fc4", segs=18)
    T(lay, c + V((0, 0, 0.24)), c + V((0, 0, 0.3)), 0.21, 0.21, "#7fb7d9", segs=18)
    E(lay, c + V((0, 0, 0.295)), (0.18, 0.18, 0.02), "#5a3d2a", outline=False)
    for i, (x, h, r) in enumerate(((-0.07, 1.05, 0.11), (0.09, 0.8, 0.09))):
        top = c + V((x * 1.6, -0.02, h))
        T(lay, c + V((x * 0.4, 0, 0.3)), top + V((0, 0.02, 0)), 0.018, 0.014, LEAF_D, segs=6)
        for s in (-1, 1):
            E(lay, c + V((x + s * 0.09, 0, 0.3 + (h - 0.3) * (0.4 if s > 0 else 0.6))), (0.09, 0.02, 0.045), LEAF, rot=(0, s * 25, 0))
        for k in range(12):
            a = k / 12 * math.tau
            E(lay, top + V((math.cos(a) * r * 1.25, 0, math.sin(a) * r * 1.25)), (r * 0.5, 0.012, r * 0.24), "#ffd23f", rot=(0, -math.degrees(a), 0), outline=False, segs=8, rings=5)
        E(lay, top + V((0, -0.01, 0)), (r, 0.03, r), "#7a4a2a", segs=16)
        E(lay, top + V((0, -0.04, 0)), (r * 0.6, 0.01, r * 0.6), "#5a3320", outline=False, segs=12)


def rock_garden(lay):
    c = grid(1.0, 0.55)
    B(lay, c + V((0, 0, 0.05)), (1.7, 0.72, 0.1), WOOD_D, bevel=0.02)
    B(lay, c + V((0, 0, 0.102)), (1.58, 0.6, 0.01), "#efe6cf", outline=False)
    for k in range(7):                                                                              # raked lines
        B(lay, c + V((0, -0.26 + k * 0.085, 0.109)), (1.56, 0.012, 0.004), "#d9cdb0", outline=False)
    for x, y, s in ((-0.45, 0.02, 0.17), (0.35, -0.05, 0.12), (0.52, 0.1, 0.08)):
        for k in range(3):                                                                          # rings in the sand around each rock
            T(lay, c + V((x, y, 0.108 + k * 0.001)), c + V((x, y, 0.112 + k * 0.001)), s * (1.9 - k * 0.3), s * (1.9 - k * 0.3), "#d9cdb0" if k % 2 == 0 else "#efe6cf", segs=24, outline=False, sy=0.62)
        E(lay, c + V((x, y, 0.1 + s * 0.6)), (s, s * 0.8, s * 0.75), STONE_D if s > 0.1 else STONE, rot=(0, 10, 20))
    E(lay, c + V((-0.45, 0.0, 0.33)), (0.1, 0.08, 0.03), MOSS, outline=False)
    T(lay, c + V((0.0, 0.1, 0.1)), c + V((0.02, 0.1, 0.34)), 0.02, 0.014, WOOD_D, segs=6)                 # a tiny pine
    for dx, dz, r in ((0.0, 0.4, 0.1), (-0.09, 0.33, 0.07), (0.1, 0.34, 0.07)):
        E(lay, c + V((0.02 + dx, 0.1, dz)), (r, r * 0.8, r * 0.55), LEAF_D)
    T(lay, c + V((0.7, -0.2, 0.11)), c + V((0.4, -0.26, 0.13)), 0.01, 0.01, WOOD_L, segs=5)               # the little rake
    B(lay, c + V((0.4, -0.26, 0.13)), (0.02, 0.12, 0.02), WOOD_L, rot=(0, 0, 10))


def wind_chimes(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.16
    T(lay, V((x, y + 0.14, 1.42)), V((x, y, 1.4)), 0.014, 0.014, WOOD_D, segs=6)
    E(lay, V((x, y + 0.14, 1.42)), (0.04, 0.02, 0.04), GOLD)
    T(lay, V((x, y, 1.4)), V((x, y, 1.3)), 0.005, 0.005, "#2a2230", segs=4, outline=False)
    T(lay, V((x, y, 1.27)), V((x, y, 1.31)), 0.17, 0.13, WOOD, segs=20)
    T(lay, V((x, y, 1.31)), V((x, y, 1.34)), 0.13, 0.04, WOOD_D, segs=20)
    for k in range(6):
        a = k / 6 * math.tau + 0.4
        p = V((x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, 1.27))
        ln = 0.3 + 0.07 * ((k * 3) % 4)
        T(lay, p, p + V((0, 0, -0.06)), 0.004, 0.004, "#2a2230", segs=4, outline=False)
        T(lay, p + V((0, 0, -0.06)), p + V((0, 0, -0.06 - ln)), 0.022, 0.022, M("#d9e6ee" if k % 2 else "#bcd0dc", rim=0.6), segs=10)
    T(lay, V((x, y, 1.27)), V((x, y, 0.92)), 0.004, 0.004, "#2a2230", segs=4, outline=False)
    T(lay, V((x, y, 1.02)), V((x, y, 1.05)), 0.05, 0.05, WOOD_L, segs=12)                                # the striker
    B(lay, V((x, y, 0.82)), (0.1, 0.006, 0.2), M("#e8453a", rim=0.1), rot=(0, 8, 0))                       # the paper that catches the wind
    B(lay, V((x, y - 0.004, 0.82)), (0.03, 0.004, 0.12), FLAT("#fff3c0"), rot=(0, 8, 0), outline=False)


def fish_tank(lay):
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0, 0.2)), (0.8, 0.4, 0.4), WOOD_D, bevel=0.015)                                    # the stand
    B(lay, c + V((0, -0.202, 0.2)), (0.32, 0.006, 0.28), WOOD, outline=False)
    E(lay, c + V((0.1, -0.21, 0.2)), (0.02, 0.01, 0.02), GOLD, outline=False)
    B(lay, c + V((0, 0, 0.66)), (0.74, 0.36, 0.5), M("#5cc0e0", rim=0.5, glow=0.35), bevel=0.01)             # the water
    B(lay, c + V((0, 0, 0.43)), (0.78, 0.4, 0.05), "#2a2230", bevel=0.008)
    B(lay, c + V((0, 0, 0.93)), (0.78, 0.4, 0.05), "#2a2230", bevel=0.008)
    f = c.y - 0.183
    B(lay, V((c.x, f, 0.48)), (0.72, 0.004, 0.06), FLAT("#e8d6a0"), outline=False)                        # sand
    for i, (dx, h) in enumerate(((-0.28, 0.3), (-0.22, 0.2), (0.27, 0.26), (0.2, 0.16))):                # water plants
        for k in range(3):
            E(lay, V((c.x + dx + 0.015 * math.sin(k * 2.0 + i), f - 0.002, 0.52 + h * k / 3)), (0.02, 0.003, h / 5), FLAT("#3fa66a" if i % 2 else "#58c07a"), outline=False)
    E(lay, V((c.x + 0.02, f - 0.002, 0.52)), (0.07, 0.003, 0.045), FLAT("#8f8a94"), outline=False)        # a rock with a little arch
    E(lay, V((c.x + 0.02, f - 0.003, 0.51)), (0.03, 0.003, 0.025), FLAT("#3a8fb0"), outline=False)
    for dx, dz, col, s, flip in ((-0.1, 0.72, "#ff8a3d", 1.0, 1), (0.14, 0.64, "#ffd23f", 0.8, -1), (0.0, 0.82, "#ff6f91", 0.7, 1)):
        p = V((c.x + dx, f - 0.004, dz))
        E(lay, p, (0.05 * s, 0.003, 0.03 * s), FLAT(col), outline=False, segs=12)
        put(lay, nm(lay), tube(p + V((-flip * 0.04 * s, 0, 0)), p + V((-flip * 0.085 * s, 0, 0)), 0.004, 0.03 * s, segs=3, sy=0.1), FLAT(col), outline=False, smooth=False)
        E(lay, p + V((flip * 0.025 * s, -0.001, 0.008 * s)), (0.007, 0.003, 0.007), FLAT("#2a2230"), outline=False)
    for dx, dz, r in ((0.24, 0.6, 0.012), (0.25, 0.7, 0.016), (0.23, 0.8, 0.02)):                         # bubbles
        E(lay, V((c.x + dx, f - 0.004, dz)), (r, 0.003, r), FLAT("#e6f8ff", 0.5), outline=False)


def firefly_jar(lay):
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.05)), 0.2, 0.2, WOOD, segs=18)                                           # a slice of log to stand on
    T(lay, c + V((0, 0, 0.049)), c + V((0, 0, 0.052)), 0.17, 0.17, WOOD_L, segs=18, outline=False)
    j = c + V((0, 0, 0.05))
    T(lay, j, j + V((0, 0, 0.34)), 0.15, 0.15, M("#cfeee0", rim=0.6, glow=0.3), segs=20)
    E(lay, j + V((0, 0, 0.34)), (0.15, 0.15, 0.05), M("#cfeee0", rim=0.6, glow=0.3), segs=20)
    T(lay, j + V((0, 0, 0.37)), j + V((0, 0, 0.43)), 0.1, 0.1, "#c9975a", segs=16)
    T(lay, j + V((0, 0, 0.395)), j + V((0, 0, 0.41)), 0.104, 0.104, "#8a5a3a", segs=16, outline=False)
    for i, (dx, dz, r) in enumerate(((-0.06, 0.1, 0.02), (0.05, 0.16, 0.024), (-0.02, 0.24, 0.018), (0.07, 0.28, 0.016), (-0.07, 0.3, 0.014), (0.0, 0.06, 0.014))):
        E(lay, j + V((dx, -0.152, dz)), (r * 2.2, 0.003, r * 2.2), FLAT("#f6ff9a", 0.6), outline=False, segs=12)
        E(lay, j + V((dx, -0.154, dz)), (r, 0.003, r), FLAT("#ffffd8", 1.0), outline=False, segs=10)
    for i, (dx, dy, dz) in enumerate(((0.24, -0.05, 0.5), (-0.26, -0.02, 0.36), (0.2, 0.0, 0.2))):         # a few got out
        E(lay, c + V((dx, dy, dz)), (0.03, 0.02, 0.03), FLAT("#f6ff9a", 0.7), outline=False)
        E(lay, c + V((dx, dy - 0.02, dz)), (0.014, 0.01, 0.014), FLAT("#ffffd8", 1.0), outline=False)
    E(lay, c + V((-0.14, -0.14, 0.06)), (0.07, 0.03, 0.03), LEAF, rot=(0, 0, 30))


def crane_mobile(lay):   # wall
    x = 0.5
    y = grid(x, WF).y - 0.16
    T(lay, V((x, y + 0.14, 1.44)), V((x, y, 1.42)), 0.012, 0.012, WOOD_D, segs=6)
    T(lay, V((x, y, 1.42)), V((x, y, 1.36)), 0.004, 0.004, "#2a2230", segs=4, outline=False)
    T(lay, V((x - 0.34, y, 1.36)), V((x + 0.34, y, 1.36)), 0.012, 0.012, WOOD, segs=6)
    T(lay, V((x, y - 0.2, 1.36)), V((x, y + 0.1, 1.36)), 0.012, 0.012, WOOD, segs=6)
    cols = ("#ff9ac0", "#7fd3c1", "#f2c14e", "#b79cf0", "#ffffff")
    for i, (dx, dy, drop) in enumerate(((-0.32, 0, 0.3), (0.32, 0, 0.42), (0, -0.19, 0.56), (-0.14, 0, 0.5), (0.16, 0, 0.24))):
        top = V((x + dx, y + dy, 1.36))
        p = top + V((0, 0, -drop))
        T(lay, top, p + V((0, 0, 0.04)), 0.003, 0.003, "#2a2230", segs=4, outline=False)
        col = cols[i]
        s = 0.14
        def tri(a, b, cc, shade=1.0, o=True):
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p + V(q) * s) for q in (a, b, cc)])
            put(lay, nm(lay), bm, M(col, rim=0.1) if shade == 1.0 else FLAT(col), outline=o, smooth=False)
        tri((-0.7, 0, 0), (0.7, 0, 0), (0, 0, -0.45))                                              # body
        tri((-0.25, -0.02, -0.05), (0.3, -0.02, -0.05), (0.05, -0.02, 1.0))                        # the near wing, up
        tri((0.6, 0, -0.05), (1.3, 0, 0.55), (0.75, 0, 0.1))                                       # neck and head
        tri((-0.6, 0, -0.05), (-1.25, 0, 0.5), (-0.75, 0, 0.1))                                    # tail


BATCH2 = [
    ("furniture", "Furniture", [("low-table", low_table, 2, 1, "floor", 0.5), ("floor-cushions", floor_cushions, 1, 1, "floor", 0.3), ("bookshelf", bookshelf, 1, 1, "floor", 1.3),
                                ("scroll-shelf", scroll_shelf, 1, 1, "floor", 0.9), ("shoe-rack", shoe_rack, 1, 1, "floor", 0.5), ("paper-floor-lamp", paper_floor_lamp, 1, 1, "floor", 0.8),
                                ("toy-chest", toy_chest, 1, 1, "floor", 0.6), ("bean-bag", bean_bag, 1, 1, "floor", 0.4)]),
    ("walls", "Walls and windows", [("wave-painting", wave_painting, 1, 1, "wall", 0.9), ("crane-painting", crane_painting, 1, 1, "wall", 0.9), ("bamboo-painting", bamboo_painting, 1, 1, "wall", 1.0),
                                    ("paper-fans", paper_fans, 1, 1, "wall", 0.9), ("kites", kites, 1, 1, "wall", 0.9), ("pennant-string", pennant_string, 1, 1, "wall", 0.9),
                                    ("night-window", night_window, 1, 1, "wall", 0.9), ("mountain-window", mountain_window, 1, 1, "wall", 0.9)]),
    ("garden", "Garden and friends", [("koi-barrel", koi_barrel, 1, 1, "floor", 0.3), ("bird-perch", bird_perch, 1, 1, "floor", 0.9), ("sunflower-pot", sunflower_pot, 1, 1, "floor", 1.0),
                                      ("rock-garden", rock_garden, 2, 1, "floor", 0.3), ("wind-chimes", wind_chimes, 1, 1, "wall", 1.0), ("fish-tank", fish_tank, 1, 1, "floor", 0.8),
                                      ("firefly-jar", firefly_jar, 1, 1, "floor", 0.4), ("crane-mobile", crane_mobile, 1, 1, "wall", 1.0)]),
]
SETS += BATCH2
