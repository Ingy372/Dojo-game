"""Shadow Smoke v2: thick dark smoke rolls round the hero's feet and climbs behind him in curling plumes that taper
into wisps, lit violet from below, with slow violet embers drifting up inside it.

The smoke is painted the way the game's toon art is: every puff adds to a "thickness" picture, a drifting grain
breaks its edge into billows, and the picture is cut into a clean shape with a violet lit rim and a dark heart."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from fxkit import *

VIOLET, DEEP, INK, RIM, EMBER = "#7b4fd6", "#3a2f5a", "#15101f", "#b79cff", "#d9bcff"
R = 66

def _grain(seed, scales):
    rng = np.random.default_rng(seed)
    f = sum(gaussian_filter(rng.normal(size=(H * SS, W * SS)).astype(np.float32), s * SS, mode="wrap") * s for s in scales)
    return (f - f.mean()) / (f.std() + 1e-6)
GRAIN_A, GRAIN_B = _grain(3, (4, 9, 18)), _grain(8, (2.5, 6))
YY, XX = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)

def field(parts):
    """parts: [(frame x, frame y, radius px, weight)] -> thickness picture at SS"""
    D = np.zeros((H * SS, W * SS), np.float32)
    for x, y, r, w in parts:
        if w <= 0.003: continue
        x0, x1 = int(max(0, (x - r * 2.6) * SS)), int(min(W * SS, (x + r * 2.6) * SS + 1))
        y0, y1 = int(max(0, (y - r * 2.6) * SS)), int(min(H * SS, (y + r * 2.6) * SS + 1))
        if x1 <= x0 or y1 <= y0: continue
        d = ((XX[y0:y1, x0:x1] / SS - x) ** 2 + (YY[y0:y1, x0:x1] / SS - y) ** 2) / (r * r)
        D[y0:y1, x0:x1] += w * np.exp(-d)
    return D

def paint(F, lay, parts, t, strength=1.0):
    D = field(parts)
    if D.max() < 0.05: return
    sh = int(round(t * H * SS))                                 # the grain drifts up exactly one frame height per loop
    ga = np.roll(GRAIN_A, -sh, axis=0); gb = np.roll(GRAIN_B, -2 * sh, axis=0)
    D = D * (1 + 0.24 * ga + 0.07 * gb)
    TH = 0.5
    a = np.clip((D - TH) / 0.07, 0, 1); a = a * a * (3 - 2 * a)
    core = np.clip((D - TH - 0.03) / 0.2, 0, 1)          # 0 at the rim, 1 in the heart
    Dg = gaussian_filter(D, 3 * SS); gy, gx = np.gradient(Dg)
    lit = np.clip((gx * 0.55 + gy * 0.85) * 9 * SS, 0, 1)        # faces turned up and to the left catch light
    low = np.clip(1 - (AY * SS - YY) / (150 * SS), 0, 1)         # near the floor the violet glow lights it from below
    edge = hexc(VIOLET) * (0.75 + 0.25 * low[..., None]) + hexc(RIM) * 0.18
    heart = hexc(INK) * (1 - 0.5 * low[..., None]) + hexc(VIOLET) * 0.42 * low[..., None] + hexc(DEEP) * 0.1
    col = edge * (1 - core[..., None]) + heart * core[..., None]
    col = col + hexc(VIOLET) * (lit * 0.55 * core)[..., None] + hexc(RIM) * (lit * 0.3 * (1 - core))[..., None]
    a = a * strength
    dst = F.n[lay]
    dst[..., :3] = np.clip(col, 0, 1) * a[..., None] + dst[..., :3] * (1 - a[..., None])
    dst[..., 3] = a + dst[..., 3] * (1 - a)

def build():
    frames = []
    rs = np.random.default_rng(4)
    NE = 5
    EM = [(e, math.pi * (1.0 + (e + 0.5 + rs.uniform(-0.2, 0.2)) / NE) + (0.0), rs.random(), (0.7, 1.2, 0.85, 1.25, 0.75, 1.1)[e % 6], (1, -1)[e % 2]) for e in range(NE)]
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        # ---- the floor: a dark pool with a violet glow coming up through it
        breathe = 0.8 + 0.2 * math.sin(2 * math.pi * t)
        F.blob("back", cx, cy, R * 1.25, R * 1.25 * KY, VIOLET, 0.5 * breathe, power=2.6)
        F.blob("back", cx, cy, R * 0.6, R * 0.6 * KY, VIOLET, 0.3 * breathe)
        parts = {"back": [], "front": []}
        # ---- ground fog: fat puffs rolling round the ring (a quarter turn per loop), bobbing as they go
        nf = 16
        for i in range(nf):
            a = 2 * math.pi * (i + 4 * t) / nf
            bob = math.sin(2 * math.pi * (2 * t + (i % 4) / 4))
            x, y = R * 1.0 * math.cos(a), R * 1.0 * math.sin(a)
            fr = 0.5 + 0.5 * math.sin(a)                         # 1 = right in front of the hero: keep it low there
            r = (16, 20, 15, 18)[i % 4] * (1 + 0.1 * bob) * (1 - 0.38 * fr)
            px, py = proj(x * (1 + 0.06 * fr), y * (1 + 0.1 * fr), 6 + 3 * bob - 4 * fr)
            parts["front" if y > 0 else "back"].append((px, py, r, 0.95))
        # ---- plumes: streams of puffs that climb, sway into S-curves, taper and curl at the tip
        P = 16
        for e, a0, eph, tall, turn in EM:
            behind = (1 - math.sin(a0)) / 2                     # 1 = straight behind the hero, 0 = in front
            hmax = (52 + 92 * behind ** 1.2) * tall
            for j in range(P):
                k = (t + j / P + eph) % 1
                a = a0 + turn * 0.8 * k
                rad = R * (1 - 0.38 * k)
                sway = 30 * k * math.sin(2 * math.pi * (1.3 * k - t + eph))
                curl = 14 * smooth((k - 0.6) / 0.4)             # the tip rolls over on itself
                ca = 2 * math.pi * (1.5 * k + eph) * turn
                x = rad * math.cos(a) + sway + curl * math.cos(ca); y = rad * math.sin(a)
                z = 8 + hmax * k ** 0.8 + curl * math.sin(ca)
                r = 14 * (1 - 0.68 * k) * (0.9 + 0.2 * tall)
                w = smooth(k / 0.1) * (1 - smooth((k - 0.86) / 0.14)) * 0.92
                px, py = proj(x, y, z)
                parts["front" if y > 0 else "back"].append((px, py, r, w))
        paint(F, "back", parts["back"], t, strength=0.86)
        paint(F, "front", parts["front"], t, strength=0.82)
        # ---- embers inside the smoke
        for i in range(14):
            r2 = np.random.default_rng(700 + i)
            ph, a = r2.random(), r2.uniform(0, 2 * math.pi)
            k = (t + ph) % 1
            x = R * 0.85 * math.cos(a) + 9 * math.sin(2 * math.pi * (2 * t + ph)); y = R * 0.85 * math.sin(a)
            z = 8 + k * (50 + 120 * (1 - math.sin(a)) / 2)
            px, py = proj(x, y, z); al = math.sin(k * math.pi) * (0.55 + 0.45 * math.sin(2 * math.pi * (3 * t + ph * 5)))
            lay = "front" if y > 0 else "back"
            F.blob(lay, px, py, 6, 6, VIOLET, 0.6 * al); F.blob(lay, px, py, 2.0, 2.0, EMBER, 2.0 * al)
        # ---- twinkles: it reads as mystic night smoke, not a storm cloud
        for i in range(10):
            r3 = np.random.default_rng(820 + i)
            a = r3.uniform(0, 2 * math.pi); z = r3.uniform(14, 150 * (1 - math.sin(a)) / 2 + 30); rad = R * r3.uniform(0.6, 1.05)
            tw = max(0.0, math.sin(2 * math.pi * (t * (1 + i % 2) + r3.random()))) ** 3
            px, py = proj(rad * math.cos(a), rad * math.sin(a), z)
            glint(F, "front" if math.sin(a) > 0 else "back", px, py, 7 * tw + 0.5, RIM, 1.3 * tw)
        frames.append(F.images())
    return frames
