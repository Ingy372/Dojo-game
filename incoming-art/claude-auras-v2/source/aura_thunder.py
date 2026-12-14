"""Thunder Spark v2: branching bolts strike the ground round the hero, small arcs crackle across the body, the floor
hums with a ring of jittering electricity and flashes at every strike. Strikes come at uneven moments in the loop."""
import math
import numpy as np
from fxkit import *

YEL, BLUE, WHITE, DEEP = "#ffe14a", "#8fd8ff", "#ffffff", "#5a7cff"
R = 64                                           # ring radius, px

# (first frame, angle on the ring in degrees: 90 = in front of the hero, 270 = behind, seed, size)
STRIKES = [(1, 215, 11, 1.0), (6, 330, 23, 0.85), (9, 148, 5, 0.7), (16, 262, 42, 1.1), (21, 28, 17, 0.75), (25, 160, 8, 0.9), (28, 295, 77, 0.8)]
FLICKER = [1.0, 0.45, 0.85, 0.3, 0.12]           # a strike's brightness over its 5 frames (it re-strikes once)

def bolt_strokes(seed, sub, a_deg, size, power):
    """the strokes of one strike on one of its frames"""
    shape = np.random.default_rng(seed); frame = np.random.default_rng(seed * 100 + sub)
    a = math.radians(a_deg); gx, gy = R * math.cos(a), R * math.sin(a)
    end = proj(gx, gy)
    if gy > 0:   # lands in front of the hero: comes in from that side, so it never crosses the face
        side = 1 if gx >= 0 else -1
        top = (AX + gx + side * shape.uniform(55, 85), AY - (150 + 60 * size) + shape.uniform(-12, 12))
    else:
        top = (AX + gx * 0.55 + shape.uniform(-46, 46), AY - (190 + 70 * size) + shape.uniform(-12, 12))
    main = jag(shape, frame, top, end, rough=0.12 if gy > 0 else 0.17, depth=6, coarse=4)
    st = [(main, 2.2 * size, power)]
    nb = 2 + int(shape.integers(0, 3))
    for b in range(nb):
        i = int(shape.integers(len(main) // 6, len(main) * 5 // 6))
        p = main[i]; q = main[min(len(main) - 1, i + 6)]
        ang = math.atan2(q[1] - p[1], q[0] - p[0]) + shape.choice([-1, 1]) * shape.uniform(0.45, 1.0)
        ln = shape.uniform(28, 70) * size
        tip = (p[0] + math.cos(ang) * ln, p[1] + math.sin(ang) * ln)
        br = jag(shape, frame, p, tip, rough=0.22, depth=4, coarse=2)
        st.append((br, 1.3 * size, power * 0.7))
        if shape.random() < 0.5:                                # a twig off the branch
            j = len(br) // 2; ang2 = ang + shape.choice([-1, 1]) * 0.7
            st.append((jag(shape, frame, br[j], (br[j][0] + math.cos(ang2) * ln * 0.45, br[j][1] + math.sin(ang2) * ln * 0.45), 0.25, 3, 1), 1.0, power * 0.5))
    return st, end

def ring_crackle(f, rng):
    """jagged arcs running along the floor ring; they change every frame"""
    st = []
    for k in range(5):
        a0 = rng.uniform(0, 2 * math.pi); span = rng.uniform(0.5, 1.3); n = 9
        pts = []
        for i in range(n + 1):
            a = a0 + span * i / n; rr = R * (1 + rng.normal() * 0.07)
            pts.append(proj(rr * math.cos(a), rr * math.sin(a)))
        st.append((pts, 1.3, rng.uniform(0.5, 1.0)))
    return st

def body_arcs(f):
    """small arcs leaping across the body (2 frames each)"""
    back, front = [], []
    for e in range(18):
        rs = np.random.default_rng(900 + e)
        f0 = int(rs.integers(0, N)); age = (f - f0) % N
        if age > 1: continue
        rf = np.random.default_rng(900 + e * 31 + age)
        a = rs.uniform(0, 2 * math.pi); z = rs.uniform(18, 165); rad = 30 + rs.uniform(-4, 10)
        da = rs.uniform(0.5, 1.1) * rs.choice([-1, 1]); dz = rs.uniform(-38, 38)
        p0 = proj(rad * math.cos(a), rad * math.sin(a) * 0.9, z)
        p1 = proj(rad * math.cos(a + da), rad * math.sin(a + da) * 0.9, z + dz)
        s = (jag(rs, rf, p0, p1, 0.28, 4, 2), 1.2, 0.9 if age == 0 else 0.5)
        (front if math.sin(a + da / 2) > 0 else back).append(s)
    return back, front

def build():
    frames = []
    for f in range(N):
        t = f / N; F = Frame()
        flash = 0.0; hits = []
        strokes = {"back": [], "front": []}
        for f0, a_deg, seed, size in STRIKES:
            age = (f - f0) % N
            if age >= len(FLICKER): continue
            p = FLICKER[age]
            if age < 4:
                st, end = bolt_strokes(seed, age, a_deg, size, p)
                lay = "front" if math.sin(math.radians(a_deg)) > 0 else "back"
                strokes[lay] += st; hits.append((lay, end, p * size))
            flash += p * size
        # ---- the floor: a soft electric pool, a thin ring, crackle
        hum = 0.75 + 0.25 * math.sin(2 * math.pi * 3 * t)
        cx, cy = proj(0, 0)
        F.blob("back", cx, cy, R * 1.15, R * 1.15 * KY, DEEP, 0.30 * hum + 0.28 * flash, power=2.4)
        F.blob("back", cx, cy, R * 0.8, R * 0.8 * KY, YEL, 0.16 * hum + 0.30 * flash, power=2.0)
        ring = [proj(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 73)]
        F.glow("back", line_mask([(ring, 1.6, 1.0)]), [(0.7, YEL, 0.55 * hum), (4, YEL, 0.5 * hum), (9, BLUE, 0.35)])
        cr = line_mask(ring_crackle(f, np.random.default_rng(300 + f)))
        F.glow("back", cr, [(0, WHITE, 1.2), (1.5, BLUE, 1.4), (5, DEEP, 0.9)])
        # ---- strikes
        for lay in ("back", "front"):
            if strokes[lay]:
                m = line_mask(strokes[lay])
                F.glow(lay, m, [(0.5, WHITE, 2.6), (2.0, YEL, 2.6), (6, YEL, 1.3), (15, BLUE, 0.7)])
        for lay, (x, y), p in hits:                             # where it lands: a burst on the floor
            F.blob("back", x, y, 26, 26 * KY, WHITE, 1.6 * p); F.blob(lay, x, y - 3, 9, 7, WHITE, 2.2 * p)
            F.blob("back", x, y, 46, 46 * KY, YEL, 0.9 * p)
        # ---- arcs across the body
        ab, af = body_arcs(f)
        for lay, st in (("back", ab), ("front", af)):
            if st: F.glow(lay, line_mask(st), [(0.4, WHITE, 2.4), (1.6, BLUE, 1.8), (5, DEEP, 0.8)])
        # ---- sparks rising from the ring
        for i in range(16):
            rs = np.random.default_rng(500 + i)
            ph, a = rs.random(), rs.uniform(0, 2 * math.pi)
            k = (t * 2 + ph) % 1
            x = R * math.cos(a) * (1 - 0.25 * k) + 6 * math.sin(2 * math.pi * (2 * t + ph)); y = R * math.sin(a)
            z = k * (70 + 60 * rs.random())
            px, py = proj(x, y, z); al = math.sin(k * math.pi) ** 0.7 * (0.6 + 0.4 * math.sin(2 * math.pi * (4 * t + ph * 7)))
            lay = "front" if y > 0 else "back"
            col = YEL if i % 2 else BLUE
            F.blob(lay, px, py + 3, 1.3, 4.5, col, 1.3 * al); F.blob(lay, px, py, 1.6, 1.6, WHITE, 2.4 * al)
        frames.append(F.images())
    return frames
