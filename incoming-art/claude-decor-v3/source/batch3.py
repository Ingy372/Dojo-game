# Batch 3 (Dec 13, Jay: "a full set of all the weapons we teach in the dojo ... set them up as cool decorative"):
# bo, sai, tonfa, kama, the Chinese straight sword (jian), nunchaku and escrima sticks, each as a display piece.
# Run by build_decor_v3.py (it uses that file's helpers).

STEEL = lambda: M("#dfe6ee", rim=0.7)
STEEL_D = lambda: M("#9aa6b4", rim=0.5)
LACQUER = "#2a2230"


def plaque(lay, x, z, w, h, col=WOOD_D, cloth="#8f2a2a"):
    """a wooden display board on the wall with a cloth panel; returns the point just in front of its middle"""
    y = grid(x, WF).y - 0.03
    B(lay, V((x, y, z)), (w, 0.04, h), col, bevel=0.015)
    B(lay, V((x, y - 0.021, z)), (w - 0.1, 0.008, h - 0.1), M(cloth, rim=0.05), outline=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            E(lay, V((x + sx * (w / 2 - 0.03), y - 0.022, z + sz * (h / 2 - 0.03))), (0.014, 0.008, 0.014), GOLD, outline=False)
    return V((x, y - 0.05, z))


def tassel(lay, p, col=RED, ln=0.16):
    T(lay, p, p + V((0, 0, -0.05)), 0.006, 0.006, GOLD, segs=5, outline=False)
    E(lay, p + V((0, 0, -0.06)), (0.02, 0.02, 0.02), GOLD, outline=False)
    T(lay, p + V((0, 0, -0.07)), p + V((0, 0, -0.07 - ln)), 0.02, 0.008, col, segs=8)


def bo_display(lay):   # wall: one fine bo on two brass hooks
    c = plaque(lay, 0.5, 1.02, 0.9, 0.34, cloth="#2c4a7a")
    a, b = c + V((-0.47, -0.02, -0.03)), c + V((0.47, -0.02, 0.03))
    T(lay, a, b, 0.024, 0.024, "#c9975a", segs=12)
    for t in (0.0, 1.0):
        T(lay, a.lerp(b, t * 0.94), a.lerp(b, t * 0.94 + 0.06), 0.027, 0.027, LACQUER, segs=12, outline=False)
    for t in (0.42, 0.5, 0.58):
        T(lay, a.lerp(b, t - 0.012), a.lerp(b, t + 0.012), 0.027, 0.027, RED, segs=12, outline=False)
    for t in (0.2, 0.8):
        p = a.lerp(b, t)
        T(lay, p + V((0, 0.03, -0.05)), p + V((0, -0.02, -0.035)), 0.012, 0.012, GOLD, segs=6)
        E(lay, p + V((0, -0.03, -0.02)), (0.014, 0.014, 0.022), GOLD, outline=False)
    tassel(lay, a.lerp(b, 0.5) + V((0, 0, -0.03)))


def sai(lay, hilt, d, ln=0.5):
    """one sai: the hilt point, the unit direction of its long prong"""
    side = V((d.z, 0, -d.x))
    T(lay, hilt - d * 0.16, hilt, 0.016, 0.016, LACQUER, segs=8)                                       # wrapped handle
    for k in range(4):
        q = hilt - d * (0.03 + k * 0.035)
        T(lay, q - d * 0.006, q + d * 0.006, 0.018, 0.018, RED, segs=8, outline=False)
    E(lay, hilt - d * 0.17, (0.022, 0.022, 0.022), STEEL())
    T(lay, hilt, hilt + d * ln, 0.014, 0.004, STEEL(), segs=8)                                           # the long prong
    for s in (-1, 1):                                                                                # the two curved guards
        pts = [hilt + side * (s * 0.075 * math.sin(math.pi / 2 * min(1, k / 3))) + d * (0.2 * (k / 6) ** 1.5) for k in range(7)]
        for p0, p1 in zip(pts, pts[1:]):
            T(lay, p0, p1, 0.011, 0.009, STEEL(), segs=6)


def sai_display(lay):   # wall: a crossed pair
    c = plaque(lay, 0.5, 1.0, 0.72, 0.72)
    for s in (-1, 1):
        d = V((s * 0.5, 0, 0.87)).normalized()
        sai(lay, c + V((-s * 0.12, -0.02 - (0.012 if s > 0 else 0), -0.17)), d, 0.5)
    E(lay, c + V((0, -0.04, 0.02)), (0.035, 0.012, 0.035), GOLD)


def tonfa_stand(lay):   # floor: a pair standing in a rack
    c = grid(0.5, 0.55)
    B(lay, c + V((0, 0.02, 0.04)), (0.66, 0.34, 0.08), LACQUER, bevel=0.015)
    B(lay, c + V((0, -0.155, 0.04)), (0.3, 0.008, 0.04), M(GOLD, rim=0.3), outline=False)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.28, 0.08, 0.3)), (0.05, 0.06, 0.46), WOOD_D, bevel=0.01)
    B(lay, c + V((0, 0.08, 0.5)), (0.62, 0.05, 0.05), WOOD_D, bevel=0.01)
    for sx in (-1, 1):
        a = c + V((sx * 0.13, -0.02, 0.08))
        b = c + V((sx * 0.17, 0.05, 0.86))
        T(lay, a, b, 0.03, 0.028, "#8a5a36", segs=4, sx=0.85, sy=1.1)                                    # the long body
        T(lay, a.lerp(b, 0.985), a.lerp(b, 1.0), 0.031, 0.031, WOOD_D, segs=4, outline=False)
        h = a.lerp(b, 0.74)                                                                        # the side handle, pointing out to the side
        T(lay, h, h + V((sx * 0.17, -0.03, 0.0)), 0.022, 0.022, "#a46e40", segs=10)
        E(lay, h + V((sx * 0.18, -0.03, 0.0)), (0.02, 0.032, 0.032), WOOD_D)
        for k in range(2):
            T(lay, a.lerp(b, 0.2 + k * 0.3), a.lerp(b, 0.215 + k * 0.3), 0.032, 0.032, WOOD_D, segs=4, outline=False)


def kama(lay, base, d, ln=0.46, flip=1):
    """one kama: the butt of the handle, the unit direction of the handle; the blade hooks to the side"""
    side = V((d.z, 0, -d.x)) * flip
    top = base + d * ln
    T(lay, base, top, 0.02, 0.018, "#c9975a", segs=10)
    for k in range(3):
        q = base + d * (0.03 + k * 0.03)
        T(lay, q, q + d * 0.012, 0.022, 0.022, LACQUER, segs=10, outline=False)
    T(lay, top - d * 0.05, top + d * 0.01, 0.024, 0.024, STEEL_D(), segs=10)
    pts = [top - d * 0.02 + side * (0.26 * k / 6) - d * (0.1 * (k / 6) ** 2) for k in range(7)]          # the curved blade
    for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
        w = 0.034 * (1 - i / 6.5)
        T(lay, p0, p1, w, w * 0.8, STEEL(), segs=4, sy=0.25)


def kama_display(lay):   # wall: a crossed pair
    c = plaque(lay, 0.5, 1.0, 0.76, 0.7, cloth="#2f5a3a")
    for s in (-1, 1):
        d = V((s * 0.45, 0, 0.89)).normalized()
        kama(lay, c + V((-s * 0.14, -0.02 - (0.012 if s > 0 else 0), -0.26)), d, 0.46, flip=-s)
    E(lay, c + V((0, -0.04, -0.07)), (0.035, 0.012, 0.035), GOLD)


def jian_stand(lay):   # floor: the Chinese straight sword on a carved stand, with its scabbard below
    c = grid(1.0, 0.55)
    B(lay, c + V((0, 0.02, 0.035)), (1.2, 0.3, 0.07), LACQUER, bevel=0.015)
    for sx in (-1, 1):
        B(lay, c + V((sx * 0.46, 0.02, 0.3)), (0.07, 0.16, 0.5), "#7a1f1f", bevel=0.015)
        for z in (0.3, 0.52):
            T(lay, c + V((sx * 0.46, 0.0, z)), c + V((sx * 0.46, -0.14, z + 0.04)), 0.018, 0.016, GOLD, segs=8)
        E(lay, c + V((sx * 0.46, 0.02, 0.57)), (0.05, 0.09, 0.04), GOLD)
    y = -0.1
    s0 = c + V((-0.62, y, 0.34))                                                                    # the scabbard, lower
    T(lay, s0, s0 + V((1.0, 0, 0)), 0.03, 0.026, "#3a2418", segs=4, sy=0.55)
    for t in (0.02, 0.3, 0.6, 0.97):
        T(lay, s0 + V((t, 0, 0)), s0 + V((t + 0.035, 0, 0)), 0.033, 0.031, GOLD, segs=4, sy=0.55, outline=False)
    z = 0.56
    hilt = c + V((-0.36, y, z))                                                                     # the sword, upper
    T(lay, hilt, hilt + V((0.98, 0, 0)), 0.03, 0.018, STEEL(), segs=4, sy=0.22)                       # the double-edged blade
    T(lay, hilt + V((0.98, 0, 0)), hilt + V((1.04, 0, 0)), 0.018, 0.0, STEEL(), segs=4, sy=0.22)
    T(lay, hilt + V((0.02, -0.006, 0)), hilt + V((0.96, -0.006, 0)), 0.004, 0.003, STEEL_D(), segs=4, outline=False)    # the ridge down the middle
    for s in (-1, 1):                                                                              # the winged guard
        T(lay, hilt, hilt + V((0.03, 0, s * 0.075)), 0.03, 0.012, GOLD, segs=6)
    B(lay, hilt, (0.035, 0.03, 0.07), M(GOLD, rim=0.4), bevel=0.008)
    T(lay, hilt + V((-0.17, 0, 0)), hilt, 0.02, 0.022, "#7a1f1f", segs=10)                            # the grip
    for k in range(4):
        T(lay, hilt + V((-0.15 + k * 0.035, 0, 0)), hilt + V((-0.14 + k * 0.035, 0, 0)), 0.024, 0.024, LACQUER, segs=10, outline=False)
    E(lay, hilt + V((-0.19, 0, 0)), (0.03, 0.022, 0.034), M(GOLD, rim=0.4))                           # the pommel
    tassel(lay, hilt + V((-0.2, 0, -0.02)), RED, 0.2)


def nunchaku_display(lay):   # wall: a wooden pair hung over a peg
    c = plaque(lay, 0.5, 1.0, 0.5, 0.8, cloth="#3a3150")
    peg = c + V((0, -0.01, 0.3))
    T(lay, peg + V((0, 0.03, 0)), peg + V((0, -0.05, 0.01)), 0.02, 0.02, GOLD, segs=8)
    E(lay, peg + V((0, -0.06, 0.01)), (0.028, 0.02, 0.028), GOLD)
    for s in (-1, 1):
        top = peg + V((s * 0.07, -0.03, -0.1))
        pts = [peg + V((s * 0.07 * math.sin(math.pi / 2 * k / 5), -0.03, 0.022 - 0.122 * (k / 5) ** 1.6)) for k in range(6)]     # the chain over the peg
        for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
            E(lay, (p0 + p1) / 2, (0.012, 0.008, 0.016), STEEL_D(), outline=False)
        bot = top + V((s * 0.03, 0, -0.5))
        T(lay, top, bot, 0.022, 0.03, "#8a5a36", segs=8)                                             # the eight-sided stick
        T(lay, top, top.lerp(bot, 0.06), 0.026, 0.026, STEEL_D(), segs=8, outline=False)
        for t in (0.55, 0.62, 0.69):
            T(lay, top.lerp(bot, t), top.lerp(bot, t + 0.02), 0.03, 0.031, LACQUER, segs=8, outline=False)


def escrima_holder(lay):   # floor: a pair of rattan sticks crossed in a woven holder
    c = grid(0.5, 0.55)
    T(lay, c, c + V((0, 0, 0.36)), 0.15, 0.19, "#c9975a", segs=18)
    for k in range(5):
        z = 0.04 + k * 0.07
        r = 0.15 + 0.04 * z / 0.36
        T(lay, c + V((0, 0, z)), c + V((0, 0, z + 0.014)), r * 1.015, r * 1.02, "#9a6a3a", segs=18, outline=False)
    T(lay, c + V((0, 0, 0.34)), c + V((0, 0, 0.39)), 0.2, 0.2, "#a8733f", segs=18)
    E(lay, c + V((0, 0, 0.385)), (0.17, 0.17, 0.015), "#4a2e1c", outline=False)
    T(lay, c + V((0, 0, 0.17)), c + V((0, 0, 0.2)), 0.176, 0.178, RED, segs=18, outline=False)
    for s, col in ((-1, "#e0b377"), (1, "#d6a565")):
        a = c + V((-s * 0.07, 0.01 * s, 0.3))
        b = c + V((s * 0.3, 0.01 * s, 1.02))
        T(lay, a, b, 0.024, 0.024, col, segs=10)
        for t in (0.18, 0.36, 0.54, 0.72, 0.9):                                                      # rattan's dark burn rings
            T(lay, a.lerp(b, t), a.lerp(b, t + 0.012), 0.0255, 0.0255, "#6b4428", segs=10, outline=False)
        T(lay, a.lerp(b, 0.985), b, 0.0255, 0.0255, "#8a5a36", segs=10, outline=False)
        T(lay, a.lerp(b, 0.28), a.lerp(b, 0.44), 0.027, 0.027, LACQUER if s > 0 else RED, segs=10, outline=False)     # grip tape


BATCH3 = [
    ("weapons", "Dojo weapons", [("bo-display", bo_display, 1, 1, "wall", 0.9), ("sai-display", sai_display, 1, 1, "wall", 1.0), ("tonfa-stand", tonfa_stand, 1, 1, "floor", 0.7),
                                 ("kama-display", kama_display, 1, 1, "wall", 1.0), ("jian-stand", jian_stand, 2, 1, "floor", 0.5), ("nunchaku-display", nunchaku_display, 1, 1, "wall", 1.0),
                                 ("escrima-holder", escrima_holder, 1, 1, "floor", 0.9)]),
]
SETS += BATCH3
