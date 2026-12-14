"""The other eight shop auras, v2 (same standard as Thunder Spark): ember ring, frost mist, leaf dance, golden ki,
sakura swirl, rainbow halo, koi ripple, starfall. Colours come from content/shop/catalog.json's recipes."""
import math
import numpy as np
from fxkit import *

TEX = None
def tex():
    global TEX
    if TEX is None: TEX = puff_textures(6)
    return TEX
def lay_of(y): return "front" if y > 0 else "back"
def ring_pts(R, n=73, wob=None):
    return [proj(R * math.cos(a) * (wob(a) if wob else 1), R * math.sin(a) * (wob(a) if wob else 1)) for a in np.linspace(0, 2 * math.pi, n)]
def rs(seed): return np.random.default_rng(seed)

# ------------------------------------------------------------------ Ember Ring
def ember():
    OR, YE, RED, HOT = "#ff7a1f", "#ffd23f", "#ff4a2a", "#fff3c0"
    R = 58; frames = []
    T = [(i, 2 * math.pi * (i + rs(40 + i).uniform(-0.3, 0.3)) / 16, rs(60 + i).random(), rs(80 + i).uniform(0.6, 1.25)) for i in range(16)]
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        fl = 0.85 + 0.15 * math.sin(2 * math.pi * 4 * t) * math.sin(2 * math.pi * t + 1)
        F.blob("back", cx, cy, R * 1.3, R * 1.3 * KY, RED, 0.42 * fl, power=2.4)
        F.blob("back", cx, cy, R * 0.85, R * 0.85 * KY, OR, 0.34 * fl)
        F.glow("back", line_mask([(ring_pts(R), 2.4, 1.0)]), [(0.8, YE, 0.9 * fl), (3.5, OR, 0.9), (9, RED, 0.5)])
        parts = {"back": [], "front": []}
        for i, a0, ph, tall in T:
            behind = (1 - math.sin(a0)) / 2
            hmax = (22 + 42 * behind) * tall
            for j in range(7):
                k = (2 * t + j / 7 + ph) % 1
                x = R * math.cos(a0) * (1 - 0.08 * k) + 7 * k * math.sin(2 * math.pi * (1.2 * k - 2 * t + ph)); y = R * math.sin(a0)
                z = 3 + hmax * k
                px, py = proj(x, y, z)
                parts[lay_of(y)].append((px, py, 10.5 * (1 - 0.8 * k) * (0.85 + 0.3 * tall), smooth(k / 0.08) * (1 - smooth((k - 0.8) / 0.2))))
        for lay in ("back", "front"):
            toon_paint(F, lay, parts[lay], t, RED, OR, HOT, drift=2, grains=(0.3, 0.1), core_w=0.14, lit_gain=0.0, glow=(OR, 0.55, 7))
            inner = [(x, y + 2.5, r * 0.6, w) for x, y, r, w in parts[lay]]
            toon_paint(F, lay, inner, t, YE, HOT, HOT, drift=2, grains=(0.3, 0.1), core_w=0.1, lit_gain=0.0)
        for i in range(20):
            r = rs(500 + i); ph, a = r.random(), r.uniform(0, 2 * math.pi)
            k = (t * (1 + i % 2) + ph) % 1
            x = R * math.cos(a) * (1 - 0.15 * k) + 10 * math.sin(2 * math.pi * (2 * t + ph)); y = R * math.sin(a)
            z = 20 + k * (60 + 90 * r.random()); px, py = proj(x, y, z); al = (1 - k) ** 0.7 * smooth(k / 0.1)
            F.blob(lay_of(y), px, py, 4, 4, OR, 0.6 * al); F.blob(lay_of(y), px, py, 1.5, 1.5, HOT, 2.2 * al)
        frames.append(F.images())
    return frames

# ------------------------------------------------------------------ Frost Mist
def frost():
    ICE, WHITE, DEEP, PALE = "#9fe8ff", "#ffffff", "#4aa8d8", "#dff6ff"
    R = 58; frames = []
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        br = 0.85 + 0.15 * math.sin(2 * math.pi * t)
        F.blob("back", cx, cy, R * 1.3, R * 1.3 * KY, DEEP, 0.32 * br, power=2.6)
        F.blob("back", cx, cy, R * 0.8, R * 0.8 * KY, ICE, 0.25 * br)
        F.glow("back", line_mask([(ring_pts(R), 1.8, 1.0)]), [(0.7, WHITE, 0.9), (3, ICE, 0.8), (8, DEEP, 0.4)])
        st = []                                                  # ice shards growing out of the ring, along the floor
        for i in range(22):
            r = rs(100 + i); a = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / 22
            ln = (9 + 12 * r.random()) * (0.75 + 0.25 * math.sin(2 * math.pi * (t + r.random())))
            st.append(([proj(R * math.cos(a), R * math.sin(a)), proj((R + ln) * math.cos(a), (R + ln) * math.sin(a))], 2.2, 1.0))
            st.append(([proj((R - 2) * math.cos(a + 0.09), (R - 2) * math.sin(a + 0.09)), proj((R + ln * 0.5) * math.cos(a + 0.13), (R + ln * 0.5) * math.sin(a + 0.13))], 1.4, 0.7))
        F.glow("back", line_mask(st), [(0.4, WHITE, 1.5), (2, ICE, 0.9), (6, DEEP, 0.3)])
        items = []                                               # mist rolling low round the ring
        for i in range(18):
            a = 2 * math.pi * (i + 3 * t) / 18; bob = math.sin(2 * math.pi * (t + (i % 3) / 3))
            x, y = R * 1.05 * math.cos(a), R * 1.05 * math.sin(a)
            items.append((y, i % 3, x, y, 10 + 4 * bob, (70, 86, 62)[i % 3]))
        for y, tx, x, yy, z, size in sorted(items):
            px, py = proj(x, yy, z)
            F.stamp(lay_of(yy), tex()[tx], px, py, size, tx * 70, mixc(PALE, WHITE, 0.5), 0.3 if yy <= 0 else 0.22, squash=0.6)
        for i in range(6):                                       # ice crystals turning round the hero
            a = 2 * math.pi * (i + 2 * t) / 6
            x, y = R * 0.95 * math.cos(a), R * 0.95 * math.sin(a); z = 62 + 44 * (i % 3) / 2 + 7 * math.sin(2 * math.pi * (2 * t + i / 6))
            px, py = proj(x, y, z); s = (11, 8, 9.5)[i % 3]; w = 0.42 + 0.3 * abs(math.cos(a * 1 + i))
            dia = [(px, py - s * 1.5), (px + s * w, py - s * 0.2), (px, py + s * 1.2), (px - s * w, py - s * 0.2)]
            poly(F, lay_of(y), dia, PALE, "#3f86b0", 1.1, 0.95)
            poly(F, lay_of(y), [(px, py - s * 1.5), (px + s * w, py - s * 0.2), (px, py - s * 0.05)], WHITE, None, alpha=0.9)
            poly(F, lay_of(y), [(px - s * w, py - s * 0.2), (px, py - s * 0.05), (px, py + s * 1.2)], ICE, None, alpha=0.9)
            F.blob(lay_of(y), px, py, s * 1.6, s * 1.8, ICE, 0.35)
            tw = max(0.0, math.sin(2 * math.pi * (2 * t + i * 0.37))) ** 4
            glint(F, lay_of(y), px - s * 0.2, py - s * 0.7, 10 * tw + 0.5, WHITE, 1.6 * tw)
        for i in range(16):                                      # snow drifting down
            r = rs(300 + i); ph, a = r.random(), r.uniform(0, 2 * math.pi)
            k = (t + ph) % 1; rad = R * r.uniform(0.5, 1.15)
            x = rad * math.cos(a) + 8 * math.sin(2 * math.pi * (t + ph)); y = rad * math.sin(a); z = 190 * (1 - k) * (0.5 + 0.5 * (1 - math.sin(a)) / 2 + 0.2)
            px, py = proj(x, y, z); al = smooth(k / 0.15) * smooth((1 - k) / 0.15)
            F.blob(lay_of(y), px, py, 2.0, 2.0, WHITE, 1.5 * al); F.blob(lay_of(y), px, py, 4.5, 4.5, ICE, 0.35 * al)
        frames.append(F.images())
    return frames

# ------------------------------------------------------------------ Leaf Dance and Sakura Swirl (a spiral wind)
def _swirl(kind, cols, rim, glow_c, glow2, n_items, R, rise, wind_c):
    frames = []
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        br = 0.85 + 0.15 * math.sin(2 * math.pi * t)
        F.blob("back", cx, cy, R * 1.25, R * 1.25 * KY, glow_c, 0.3 * br, power=2.4)
        F.blob("back", cx, cy, R * 0.7, R * 0.7 * KY, glow2, 0.2 * br)
        F.glow("back", line_mask([(ring_pts(R), 1.6, 1.0)]), [(0.7, glow2, 0.7), (3.5, glow_c, 0.7)])
        for s in range(3):                                       # wind ribbons winding up round the hero
            k0 = (t + s / 3) % 1
            segs = {"back": [], "front": []}; cur = None; pts = []
            for q in range(25):
                kk = k0 - 0.30 * q / 24
                if kk < 0: break
                a = 2 * math.pi * (1.6 * kk + s / 3); rad = R * (1.0 - 0.25 * kk)
                x, y, z = rad * math.cos(a), rad * math.sin(a), (8 + 170 * kk) if rise > 0 else (178 - 170 * kk)
                l = lay_of(y)
                if l != cur and pts:
                    segs[cur].append(pts + [proj(x, y, z)]); pts = []
                cur = l; pts.append(proj(x, y, z))
            if pts and cur: segs[cur].append(pts)
            fade = smooth(k0 / 0.15) * smooth((1 - k0) / 0.25)
            for l in ("back", "front"):
                if segs[l]:
                    m = line_mask([(p, 1.5, 1.0) for p in segs[l] if len(p) > 1])
                    F.glow(l, m, [(0.6, "#ffffff", 0.7 * fade), (2.5, wind_c, 0.6 * fade), (7, wind_c, 0.25 * fade)])
        items = []
        for i in range(n_items):
            r = rs(200 + i); ph = r.random(); a0 = r.uniform(0, 2 * math.pi)
            k = (t + ph) % 1
            a = a0 + 2 * math.pi * 1.5 * k * (1 if rise > 0 else -1)
            rad = R * (1.05 - 0.2 * k + 0.12 * math.sin(2 * math.pi * (t + ph * 3)))
            z = (6 + 172 * k) if rise > 0 else (185 * (1 - k) ** 1.1 + 4)
            x, y = rad * math.cos(a), rad * math.sin(a)
            size = 8.5 + 4 * r.random()
            ang = 2 * math.pi * (2 * t * (1 if i % 2 else -1) + ph); flip = math.cos(2 * math.pi * (3 * t + ph * 2))
            al = smooth(k / 0.1) * smooth((1 - k) / 0.12)
            if y > 0 and z > 90: al *= 1 - smooth((z - 90) / 25) * (1 - smooth((abs(x) - 26) / 16))   # never across the face
            items.append((y, x, z, size, ang, flip, cols[i % len(cols)], al))
        for y, x, z, size, ang, flip, col, al in sorted(items):
            px, py = proj(x, y, z); l = lay_of(y)
            pts = shape_pts(kind, px, py, size, ang, flip)
            poly(F, l, pts, mixc(col, "#ffffff", 0.12 if flip > 0 else 0.0) if flip > 0 else mixc(col, rim, 0.25), rim, 1.0, al)
            if kind == "leaf":
                c, s = math.cos(ang), math.sin(ang)
                poly(F, l, [(px - c * size * 0.8, py - s * size * 0.8), (px + c * size * 0.8, py + s * size * 0.8), (px + c * size * 0.8 + 0.6, py + s * size * 0.8 + 0.6)], rim, None, alpha=al * 0.7)
            F.blob(l, px, py, size * 1.2, size * 1.2, glow_c, 0.16 * al)
        for i in range(8):
            r = rs(420 + i); a = r.uniform(0, 2 * math.pi); z = r.uniform(20, 160); rad = R * r.uniform(0.7, 1.1)
            tw = max(0.0, math.sin(2 * math.pi * (t * (1 + i % 2) + r.random()))) ** 3
            px, py = proj(rad * math.cos(a), rad * math.sin(a), z)
            glint(F, lay_of(math.sin(a)), px, py, 6 * tw + 0.4, "#ffffff", 1.1 * tw)
        frames.append(F.images())
    return frames

def leaf(): return _swirl("leaf", ["#7cc46a", "#c8e86a", "#5aa84e"], "#2f6a34", "#7cc46a", "#c8e86a", 14, 54, 1, "#d8f2a0")
def sakura(): return _swirl("petal", ["#f6b8c8", "#ffffff", "#ffd3de"], "#c8607e", "#f6a8c0", "#ffe3ea", 18, 56, -1, "#ffd3de")

# ------------------------------------------------------------------ Golden Ki
def golden():
    GOLD, PALE, AMBER, WHITE = "#ffd166", "#fff1b8", "#ffb020", "#ffffff"
    R = 62; frames = []
    EM = [(e, 2 * math.pi * (e + rs(20 + e).uniform(-0.25, 0.25)) / 12, rs(30 + e).random(), (0.8, 1.2, 0.95, 1.3, 0.7, 1.1)[e % 6]) for e in range(12)]
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        br = 0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)
        F.blob("back", cx, cy, R * 1.45, R * 1.45 * KY, AMBER, 0.5 * br, power=2.4)
        F.blob("back", cx, cy, R * 0.9, R * 0.9 * KY, GOLD, 0.5 * br); F.blob("back", cx, cy, R * 0.45, R * 0.45 * KY, PALE, 0.5 * br)
        rays = []
        for i in range(16):
            a = 2 * math.pi * (i + 2 * t) / 16; ln = R * (1.25 + 0.2 * math.sin(2 * math.pi * (2 * t + i / 4)))
            rays.append(([proj(R * 0.3 * math.cos(a), R * 0.3 * math.sin(a)), proj(ln * math.cos(a), ln * math.sin(a))], 2.6, 0.55))
        F.glow("back", line_mask(rays), [(1.2, PALE, 0.7), (4, GOLD, 0.5)])
        F.glow("back", line_mask([(ring_pts(R), 2.4, 1.0)]), [(0.8, WHITE, 1.0), (3, GOLD, 1.0), (9, AMBER, 0.5)])
        for i in range(2):                                       # rings of light washing outward
            k = (2 * t + i / 2) % 1
            F.glow("back", line_mask([(ring_pts(R * (0.45 + 1.0 * k)), 1.8, 1.0)]), [(0.8, PALE, 0.9 * (1 - k) ** 1.5), (4, GOLD, 0.6 * (1 - k) ** 1.5)])
        parts = {"back": [], "front": []}
        for e, a0, ph, tall in EM:
            behind = (1 - math.sin(a0)) / 2
            hmax = (22 + 168 * behind ** 1.1) * tall
            for j in range(12):
                k = (2 * t + j / 12 + ph) % 1
                x = R * 0.95 * math.cos(a0) * (1 - 0.3 * k) + 9 * k * math.sin(2 * math.pi * (1.5 * k - 2 * t + ph)); y = R * 0.95 * math.sin(a0)
                px, py = proj(x, y, 4 + hmax * k ** 0.9)
                parts[lay_of(y)].append((px, py, 12.5 * (1 - 0.7 * k) * (0.85 + 0.25 * tall) * (0.55 + 0.45 * behind), smooth(k / 0.06) * (1 - smooth((k - 0.6) / 0.4))))
        for lay, st in (("back", 0.5), ("front", 0.3)):
            toon_paint(F, lay, parts[lay], t, AMBER, GOLD, WHITE, strength=st, drift=2, grains=(0.3, 0.1), core_w=0.16, lit_gain=0.0, glow=(GOLD, 0.75, 6))
            toon_paint(F, lay, [(x, y + 3, r * 0.55, w) for x, y, r, w in parts[lay]], t, PALE, WHITE, WHITE, strength=st + (0.2 if lay == 'back' else 0.0), drift=2, grains=(0.3, 0.1), core_w=0.1, lit_gain=0.0)
        for i in range(18):                                      # light racing upward
            r = rs(600 + i); ph, a = r.random(), r.uniform(0, 2 * math.pi)
            k = (t * (2 + i % 2) + ph) % 1; rad = R * r.uniform(0.55, 1.1)
            x, y = rad * math.cos(a), rad * math.sin(a); z = k * (120 + 110 * (1 - math.sin(a)) / 2); ln = 16 + 26 * r.random()
            al = smooth(k / 0.1) * (1 - k) ** 0.8
            p0 = proj(x, y, z); p1 = proj(x, y, z + ln)
            F.blob(lay_of(y), p0[0], (p0[1] + p1[1]) / 2, 1.3, ln / 2, PALE, 1.1 * al); F.blob(lay_of(y), p1[0], p1[1], 2.2, 2.2, WHITE, 1.8 * al)
        for i in range(8):
            r = rs(650 + i); a = r.uniform(0, 2 * math.pi); z = r.uniform(30, 190); rad = R * r.uniform(0.6, 1.15)
            tw = max(0.0, math.sin(2 * math.pi * (t * (1 + i % 3) + r.random()))) ** 3
            px, py = proj(rad * math.cos(a), rad * math.sin(a), z)
            glint(F, lay_of(math.sin(a)), px, py, 9 * tw + 0.4, PALE, 1.5 * tw)
        frames.append(F.images())
    return frames

# ------------------------------------------------------------------ Rainbow Halo
def rainbow():
    COLS = ["#ff6b6b", "#ffd166", "#7cd67c", "#5cc8d6", "#9b7bea"]
    R = 68; frames = []
    ex = XX / SS - AX; ey = (YY / SS - AY) / KY
    rr = np.hypot(ex, ey); ang = np.arctan2(ey, ex) / (2 * math.pi)
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        col = palette(COLS, ang + t)
        pulse = 0.88 + 0.12 * math.sin(2 * math.pi * 2 * t)
        band = np.exp(-((rr - R) / 5.5) ** 2) * 1.5 + np.exp(-((rr - R) / 15) ** 2) * 0.45 + np.exp(-(rr / (R * 0.8)) ** 2) * 0.16
        F.g["back"] += band[..., None] * col * pulse
        F.glow("back", line_mask([(ring_pts(R), 1.2, 1.0)]), [(0.6, "#ffffff", 0.8)])
        for i in range(48):                                      # a curtain of coloured light standing on the ring
            a = 2 * math.pi * i / 48; behind = (1 - math.sin(a)) / 2
            h = (16 + 78 * behind ** 1.5) * (0.7 + 0.3 * math.sin(2 * math.pi * (t + i / 12)) * math.sin(2 * math.pi * (2 * t + i / 7)))
            c = palette(COLS, np.float32(i / 48 + t))
            x, y = R * math.cos(a), R * math.sin(a); px, py = proj(x, y, h / 2)
            F.blob(lay_of(y), px, py, 7.5, h / 2 + 4, c, 0.2 if y <= 0 else 0.12, power=2.6)
        hz = 204 + 4 * math.sin(2 * math.pi * t); hr = 30                      # the halo floating over the head
        for half, lay in ((0, "back"), (1, "front")):
            pts = [proj(hr * math.cos(a), hr * math.sin(a) * 0.8, hz) for a in np.linspace(math.pi + half * math.pi, 2 * math.pi + half * math.pi, 25)]
            m = line_mask([(pts, 2.6, 1.0)])
            F.glow(lay, m, [(0.6, "#ffffff", 1.6), (2.2, "#fff1b8", 1.2)])
            for q in range(5):
                a = math.pi + half * math.pi + math.pi * (q + 0.5) / 5
                px, py = proj(hr * math.cos(a), hr * math.sin(a) * 0.8, hz)
                F.blob(lay, px, py, 9, 6, palette(COLS, np.float32(a / (2 * math.pi) - t)), 0.5)
        for i in range(12):                                      # sparkles orbiting, each in its own colour
            a = 2 * math.pi * (i + 3 * t) / 12
            z = 40 + 110 * (0.5 + 0.5 * math.sin(2 * a + 1)) + 8 * math.sin(2 * math.pi * (2 * t + i / 5))
            x, y = R * 0.92 * math.cos(a), R * 0.92 * math.sin(a); px, py = proj(x, y, z)
            tw = 0.55 + 0.45 * math.sin(2 * math.pi * (3 * t + i * 0.31))
            glint(F, lay_of(y), px, py, 4 + 7 * tw, palette(COLS, np.float32(i / 12)), 1.5 * tw)
        frames.append(F.images())
    return frames

# ------------------------------------------------------------------ Koi Ripple
def _koi(F, lay, pos, heading, L, wag, body, patch, ground=True, alpha=1.0):
    """a koi seen from above on the floor (ground=True) or from the side in the air"""
    hx, hy = math.cos(heading), math.sin(heading)
    def P(u, v):
        if ground:
            x, y = pos[0] + hx * u - hy * v, pos[1] + hy * u + hx * v
            return proj(x, y, pos[2])
        return (pos[0] + hx * u - hy * v, pos[1] + hy * u + hx * v)
    w = L * 0.24
    outline = [P(L * 0.5, 0)] + [P(L * (0.5 - 0.9 * i / 8), w * math.sin(math.pi * (i / 8) ** 0.7) * (1 + 0.0)) for i in range(1, 8)]
    tail = wag * L * 0.22
    outline += [P(-L * 0.42, w * 0.18 + tail * 0.3), P(-L * 0.72, w * 1.0 + tail), P(-L * 0.6, tail * 0.8), P(-L * 0.72, -w * 1.0 + tail), P(-L * 0.42, -w * 0.18 + tail * 0.3)]
    outline += [P(L * (0.5 - 0.9 * i / 8), -w * math.sin(math.pi * (i / 8) ** 0.7)) for i in range(7, 0, -1)]
    for s in (1, -1):                                            # side fins
        poly(F, lay, [P(L * 0.12, s * w * 0.8), P(-L * 0.08, s * w * 1.9), P(-L * 0.12, s * w * 0.8)], body, "#8a4a22", 0.8, alpha * 0.9)
    poly(F, lay, outline, body, "#8a4a22", 1.0, alpha)
    poly(F, lay, [P(L * 0.42, 0)] + [P(L * (0.42 - 0.3 * i / 5), w * 0.7 * math.sin(math.pi * i / 5)) for i in range(1, 5)] + [P(L * 0.12, 0)] + [P(L * (0.42 - 0.3 * i / 5), -w * 0.6 * math.sin(math.pi * i / 5)) for i in range(4, 0, -1)], patch, None, alpha=alpha)
    poly(F, lay, [P(-L * 0.05, w * 0.1), P(-L * 0.2, w * 0.62), P(-L * 0.34, w * 0.2), P(-L * 0.22, -w * 0.2)], patch, None, alpha=alpha)
    for s in (1, -1):
        e = P(L * 0.36, s * w * 0.42); poly(F, lay, [(e[0] - 1.1, e[1]), (e[0], e[1] - 1.1), (e[0] + 1.1, e[1]), (e[0], e[1] + 1.1)], "#2a1c1c", None, alpha=alpha)

def koi():
    TEAL, PALE, ORANGE, WHITE, DEEP = "#5cc8d6", "#c8eefa", "#ff9a4a", "#fff8f0", "#2a7fa0"
    R = 64; frames = []
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        pool = ring_pts(R, wob=lambda a: 1 + 0.025 * math.sin(3 * a + 2 * math.pi * t) + 0.02 * math.sin(5 * a - 2 * math.pi * 2 * t))
        poly(F, "back", pool, mixc(TEAL, DEEP, 0.35), DEEP, 1.6, 0.62)
        poly(F, "back", ring_pts(R * 0.8, wob=lambda a: 1 + 0.03 * math.sin(4 * a - 2 * math.pi * t)), TEAL, None, alpha=0.4)
        F.blob("back", cx, cy, R * 1.3, R * 1.3 * KY, TEAL, 0.28, power=2.6)
        cau = []                                                 # light dancing on the water
        for i in range(9):
            r = rs(40 + i); a = r.uniform(0, 2 * math.pi); rad = R * r.uniform(0.15, 0.8); ln = r.uniform(0.25, 0.55)
            pts = [proj((rad + 4 * math.sin(6 * q / 8 + 2 * math.pi * (t + r.random()))) * math.cos(a + ln * q / 8), (rad + 4 * math.sin(6 * q / 8 + 2 * math.pi * (t + r.random()))) * math.sin(a + ln * q / 8)) for q in range(9)]
            cau.append((pts, 1.2, 0.5 + 0.5 * math.sin(2 * math.pi * (t + i / 9)) ** 2))
        F.glow("back", line_mask(cau), [(0.8, WHITE, 0.55), (2.5, PALE, 0.35)])
        for i in range(3):                                       # ripples spreading
            k = (t + i / 3) % 1
            F.glow("back", line_mask([(ring_pts(R * (0.2 + 1.0 * k)), 1.5, 1.0)]), [(0.7, WHITE, 0.9 * math.sin(math.pi * k) ** 1.2), (3, PALE, 0.5 * math.sin(math.pi * k))])
        F.glow("back", line_mask([(pool, 1.5, 1.0)]), [(0.7, WHITE, 0.7), (3, PALE, 0.5)])
        jump = smooth((t - 0.5) / 0.04) * (1 - smooth((t - 0.86) / 0.04))
        for i in range(3):                                       # koi circling under the surface
            a = 2 * math.pi * (i / 3 + t) + 0.35 * math.sin(2 * math.pi * (t + i / 3))
            rad = R * (0.6 + 0.06 * math.sin(2 * math.pi * (t + i / 3)))
            if i == 2 and jump > 0.5: continue
            body, patch = ((WHITE, ORANGE), (ORANGE, WHITE), (WHITE, "#e8502a"))[i]
            _koi(F, "back", (rad * math.cos(a), rad * math.sin(a), 0), a + math.pi / 2, 46, math.sin(2 * math.pi * (4 * t + i / 3)), body, patch, alpha=0.95)
        if 0.5 <= t <= 0.9:                                      # one koi leaps over, behind the hero
            k = (t - 0.5) / 0.36
            if k <= 1:
                x = -52 + 104 * k; z = 96 * 4 * k * (1 - k); px, py = proj(x, -30, z)
                slope = math.atan2(-(96 * 4 * (1 - 2 * k)), 104)
                _koi(F, "back", (px, py), slope, 54, math.sin(2 * math.pi * 3 * k), WHITE, "#e8502a", ground=False)
                F.blob("back", px, py, 22, 22, PALE, 0.22)
            for side, k0 in ((-52, 0.0), (52, 1.0)):                # splashes where it leaves and lands
                s = (t - 0.5) / 0.36 - k0
                if 0 <= s < 0.5:
                    sx, sy = proj(side, -30); u = s / 0.5
                    F.glow("back", line_mask([([(sx + 16 * (0.3 + u) * math.cos(a), sy + 16 * (0.3 + u) * math.sin(a) * KY) for a in np.linspace(0, 2 * math.pi, 25)], 1.6, 1.0)]), [(0.7, WHITE, 1.2 * (1 - u)), (3, PALE, 0.6 * (1 - u))])
                    for d in range(7):
                        da = math.pi * (0.15 + 0.7 * d / 6); v = 34 + 12 * (d % 3)
                        dx, dz = math.cos(da) * v * u, math.sin(da) * v * u * 2 - 90 * u * u
                        F.blob("back", sx + dx, sy - max(dz, 0), 2.2, 2.6, WHITE, 1.6 * (1 - u)); F.blob("back", sx + dx, sy - max(dz, 0), 5, 5, PALE, 0.4 * (1 - u))
        for i in range(10):                                      # bubbles
            r = rs(90 + i); ph, a = r.random(), r.uniform(0, 2 * math.pi); k = (t + ph) % 1; rad = R * r.uniform(0.4, 1.0)
            x, y = rad * math.cos(a) + 4 * math.sin(2 * math.pi * (2 * t + ph)), rad * math.sin(a)
            px, py = proj(x, y, 6 + 70 * k); al = smooth(k / 0.1) * (1 - k); sz = 2.5 + 2.5 * r.random()
            F.glow(lay_of(y), line_mask([([(px + sz * math.cos(q), py + sz * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)], 0.9, 1.0)]), [(0.5, WHITE, 1.2 * al), (2, PALE, 0.5 * al)])
        frames.append(F.images())
    return frames

# ------------------------------------------------------------------ Starfall
def starfall():
    GOLD, LILAC, WHITE, NIGHT, PALE = "#ffd166", "#b9a2dc", "#ffffff", "#2a2a66", "#fff1b8"
    R = 62; frames = []
    FALLS = [(0, 205, 1, -1), (5, 330, 2, 1), (9, 140, 3, -1), (14, 268, 4, 1), (19, 20, 5, 1), (23, 180, 6, -1), (27, 300, 7, -1)]
    for f in range(N):
        t = f / N; F = Frame(); cx, cy = proj(0, 0)
        poly(F, "back", ring_pts(R * 1.02), NIGHT, None, alpha=0.5)
        F.blob("back", cx, cy, R * 1.3, R * 1.3 * KY, LILAC, 0.3, power=2.6)
        F.glow("back", line_mask([(ring_pts(R), 1.8, 1.0)]), [(0.7, WHITE, 0.8), (3, GOLD, 0.9), (8, LILAC, 0.4)])
        for i in range(22):                                      # the night sky in the pool
            r = rs(100 + i); a = r.uniform(0, 2 * math.pi); rad = R * math.sqrt(r.random()) * 0.92
            tw = 0.35 + 0.65 * max(0.0, math.sin(2 * math.pi * (t * (1 + i % 3) + r.random()))) ** 2
            px, py = proj(rad * math.cos(a), rad * math.sin(a))
            F.blob("back", px, py, 1.4, 1.0, WHITE if i % 3 else GOLD, 1.5 * tw)
        for f0, a_deg, seed, side in FALLS:                      # shooting stars
            age = (f - f0) % N; r = rs(700 + seed)
            a = math.radians(a_deg); gx, gy = R * math.cos(a), R * math.sin(a); end = proj(gx, gy); lay = lay_of(gy)
            start = (end[0] + side * (38 + 22 * r.random()), end[1] - (185 + 30 * r.random()))
            if abs(start[0] - AX) > 148: start = (AX + 148 * (1 if start[0] > AX else -1), start[1])
            if age < 6:
                k = (age + 1) / 6; k0 = max(0.0, k - 0.42)
                head = (start[0] + (end[0] - start[0]) * k, start[1] + (end[1] - start[1]) * k)
                tail = (start[0] + (end[0] - start[0]) * k0, start[1] + (end[1] - start[1]) * k0)
                mid = ((head[0] + tail[0]) / 2, (head[1] + tail[1]) / 2)
                F.glow(lay, line_mask([([tail, mid], 1.2, 0.45), ([mid, head], 2.4, 1.0)]), [(0.6, WHITE, 2.0), (2.5, GOLD, 1.5), (7, LILAC, 0.8)])
                glint(F, lay, head[0], head[1], 13, PALE, 2.2)
            elif age < 11:
                u = (age - 6) / 5
                glint(F, lay, end[0], end[1] - 2, 22 * (1 - u) + 3, PALE, 2.2 * (1 - u))
                F.blob("back", end[0], end[1], 30 * (0.5 + u), 30 * (0.5 + u) * KY, GOLD, 1.1 * (1 - u))
                for d in range(6):
                    da = math.pi * (0.1 + 0.8 * d / 5); v = 26 + 10 * (d % 2)
                    px = end[0] + math.cos(da) * v * u; py = end[1] - (math.sin(da) * v * u * 1.6 - 40 * u * u)
                    F.blob(lay, px, py, 1.8, 1.8, WHITE, 2.0 * (1 - u)); F.blob(lay, px, py, 4, 4, GOLD, 0.5 * (1 - u))
        for i in range(6):                                       # stars circling the hero
            a = 2 * math.pi * (i + 3 * t) / 6
            z = 55 + 85 * (0.5 + 0.5 * math.sin(2 * a + 1)) + 6 * math.sin(2 * math.pi * (2 * t + i / 6))
            x, y = R * 0.95 * math.cos(a), R * 0.95 * math.sin(a); px, py = proj(x, y, z); l = lay_of(y)
            col = (GOLD, LILAC, WHITE)[i % 3]; s = (9.5, 8, 7)[i % 3] * (1 + 0.12 * math.sin(2 * math.pi * (3 * t + i / 3)))
            F.blob(l, px, py, s * 2.0, s * 2.0, col, 0.4)
            poly(F, l, shape_pts("star", px, py, s, 2 * math.pi * t * (1 if i % 2 else -1) - math.pi / 2), col, mixc(col, "#5a3a10", 0.55), 1.0)
            poly(F, l, shape_pts("star", px - s * 0.08, py - s * 0.1, s * 0.5, 2 * math.pi * t * (1 if i % 2 else -1) - math.pi / 2), mixc(col, WHITE, 0.6), None)
        for i in range(10):
            r = rs(860 + i); a = r.uniform(0, 2 * math.pi); z = r.uniform(20, 200); rad = R * r.uniform(0.5, 1.25)
            tw = max(0.0, math.sin(2 * math.pi * (t * (1 + i % 2) + r.random()))) ** 3
            px, py = proj(rad * math.cos(a), rad * math.sin(a), z)
            glint(F, lay_of(math.sin(a)), px, py, 8 * tw + 0.4, (WHITE, PALE, LILAC)[i % 3], 1.4 * tw)
        frames.append(F.images())
    return frames
