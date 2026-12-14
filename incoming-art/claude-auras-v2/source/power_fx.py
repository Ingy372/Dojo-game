"""Power effects v2 (Claude Code, Dec 13, 2026): the Three Powers' looks to the Thunder Spark standard.

Each piece is painted in white light, in two layers, and coloured by the game:
    glow  - the wide soft light; the game tints it the belt colour and draws it with ADD blending
    core  - the thin white-hot middle; drawn white, ADD
Top-down pieces (rings, cracks) are round, because the game's power reach is a circle on the floor.

    python power_fx.py      -> ../sprites-power/*.png + static.json, ../preview/power-fx.png
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

SS = 2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "sprites-power"); PV = os.path.join(HERE, "..", "preview")

class C:
    """a frame of white light: .g glow and .c core, floats at SS"""
    def __init__(s, w, h): s.w, s.h = w, h; s.g = np.zeros((h * SS, w * SS), np.float32); s.c = np.zeros((h * SS, w * SS), np.float32)
    def mask(s, strokes):
        out = np.zeros((s.h * SS, s.w * SS), np.float32); by = {}
        for pts, wd, st in strokes: by.setdefault((max(1, round(wd * SS)), round(st, 2)), []).append(pts)
        for (wd, st), lst in by.items():
            im = Image.new("L", (s.w * SS, s.h * SS)); d = ImageDraw.Draw(im)
            for pts in lst:
                if len(pts) > 1: d.line([(x * SS, y * SS) for x, y in pts], fill=255, width=wd, joint="curve")
            out = np.maximum(out, np.asarray(im, np.float32) / 255 * st)
        return out
    def lines(s, strokes, gain=1.0, wide=(2.5, 7), core=0.5):
        m = s.mask(strokes)
        s.c += gaussian_filter(m, core * SS) * 2.2 * gain
        s.g += gaussian_filter(m, wide[0] * SS) * 2.0 * gain + gaussian_filter(m, wide[1] * SS) * 1.3 * gain
    def blob(s, x, y, rx, ry, gain=1.0, core=0.0, power=2.0):
        yy, xx = np.mgrid[0:s.h * SS, 0:s.w * SS].astype(np.float32)
        m = np.exp(-((((xx / SS - x) / rx) ** 2 + ((yy / SS - y) / ry) ** 2) ** (power / 2)))
        s.g += m * gain
        if core: s.c += np.exp(-((((xx / SS - x) / (rx * 0.4)) ** 2 + ((yy / SS - y) / (ry * 0.4)) ** 2))) * core
    def glint(s, x, y, r, gain=1.0):
        s.blob(x, y, r, max(0.7, r * 0.14), gain, gain * 1.2); s.blob(x, y, max(0.7, r * 0.14), r, gain, gain * 1.2)
    def out(s):
        res = []
        for buf in (s.g, s.c):
            a = 1 - np.exp(-buf); a = a.reshape(s.h, SS, s.w, SS).mean(axis=(1, 3))
            arr = np.dstack([np.ones((s.h, s.w, 3), np.float32), a[..., None]])
            res.append(Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA"))
        return res

def jag(rng_shape, rng_frame, p0, p1, rough=0.18, depth=5, coarse=3):
    pts = [p0, p1]
    for d in range(depth):
        rng = rng_shape if d < coarse else rng_frame; new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; off = rng.normal() * rough * L
            new += [((a[0] + b[0]) / 2 - dy / L * off, (a[1] + b[1]) / 2 + dx / L * off), b]
        pts = new
    return pts
def rs(seed): return np.random.default_rng(seed)
def sm(k): k = min(1.0, max(0.0, k)); return k * k * (3 - 2 * k)
def circle(cx, cy, r, n=64, jit=None): return [(cx + r * (1 + (jit(i) if jit else 0)) * math.cos(2 * math.pi * i / n), cy + r * (1 + (jit(i) if jit else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]

SPR = {}
def sprite(name, w, h, fps, frames, anchor):
    os.makedirs(OUT, exist_ok=True)
    for li, lay in enumerate(("glow", "core")):
        strip = Image.new("RGBA", (w * len(frames), h))
        for i, f in enumerate(frames): strip.paste(f[li], (i * w, 0))
        strip.save(os.path.join(OUT, f"{name}_{lay}.png"), optimize=True)
    SPR[name] = {"size": [w, h], "frameWidth": w, "frames": len(frames), "fps": fps, "loop": False, "anchorPx": anchor,
                 "layers": ["glow", "core"], "files": {"glow": f"{name}_glow.png", "core": f"{name}_core.png"}}

# ---- pw-bolt: a lightning streak along +x, from (10, 48) to (310, 48). Lightning Slip.
fr = []
for f, p in enumerate((0.7, 1.0, 0.5, 0.95, 0.6, 0.35, 0.18, 0.08)):
    c = C(320, 96); a, b = rs(5), rs(50 + f)
    main = jag(a, b, (10, 48), (310, 48), 0.09, 6, 3)
    st = [(main, 2.6, p)]
    for k in range(5):
        i = int(a.integers(8, len(main) - 12)); ang = a.choice([-1, 1]) * a.uniform(0.5, 1.1); ln = a.uniform(18, 40)
        tip = (main[i][0] + math.cos(ang) * ln, main[i][1] + math.sin(ang) * ln)
        if f < 5: st.append((jag(a, b, main[i], tip, 0.22, 3, 1), 1.3, p * 0.7))
    c.lines(st, 1.0)
    c.blob(310, 48, 16, 16, 1.2 * p, 1.5 * p); c.blob(160, 48, 150, 10, 0.25 * p)
    for k in range(9):                                           # sparks left hanging on the path
        r = rs(200 + k); x = r.uniform(20, 300); y = 48 + r.normal() * 9 - f * r.uniform(0.2, 1.4)
        c.blob(x, y, 2.4, 2.4, 0.9 * sm((f - 1) / 2) * (1 - f / 8), 1.2 * sm((f - 1) / 2) * (1 - f / 8))
    fr.append(c.out())
sprite("pw-bolt", 320, 96, 24, fr, [10, 48])

# ---- pw-burst: a hit landing. 128 x 128, centre.
fr = []
for f in range(8):
    k = f / 7; c = C(128, 128); p = (1 - k) ** 1.4 if f else 0.8
    c.blob(64, 64, 20 * (0.6 + k), 20 * (0.6 + k), 1.5 * p, 2.0 * p)
    st = []
    for i in range(10):
        r = rs(i); a = 2 * math.pi * i / 10 + r.uniform(-0.15, 0.15); ln = (30 if i % 2 == 0 else 17) * (0.5 + 1.1 * sm(k * 2)) * r.uniform(0.8, 1.2)
        r0 = 8 + 26 * k
        st.append(([(64 + r0 * math.cos(a), 64 + r0 * math.sin(a)), (64 + (r0 + ln) * math.cos(a), 64 + (r0 + ln) * math.sin(a))], 2.4 * (1 - k) + 0.6, p))
    c.lines(st, 1.0, wide=(2, 5))
    for i in range(8):
        r = rs(40 + i); a = r.uniform(0, 2 * math.pi); d = 14 + 46 * k * r.uniform(0.6, 1.1)
        c.blob(64 + d * math.cos(a), 64 + d * math.sin(a), 2.2, 2.2, 1.0 * (1 - k), 1.4 * (1 - k))
    fr.append(c.out())
sprite("pw-burst", 128, 128, 24, fr, [64, 64])

# ---- pw-ring: a shock ring racing outward to r = 120 with a crackling edge. Kiai!, Thunder Throw, Breaker Punch.
fr = []
for f in range(12):
    k = f / 11; c = C(256, 256); r = 120 * (0.25 + 0.75 * (1 - (1 - k) ** 2.2)); p = 1 - sm((k - 0.55) / 0.45)
    j = rs(300 + f)
    jit = [j.normal() * 0.035 for _ in range(65)]
    c.lines([(circle(128, 128, r), 3.4 * (1 - 0.6 * k), p)], 1.0, wide=(3, 9))
    c.lines([(circle(128, 128, r * 0.98, jit=lambda i: jit[i]), 1.2, p * 0.9)], 0.9, wide=(1.5, 4))
    c.lines([(circle(128, 128, r * 0.72), 1.5, p * 0.45)], 0.7)
    st = []
    for i in range(14):                                          # short forks jumping off the ring
        a = j.uniform(0, 2 * math.pi); ln = j.uniform(6, 16)
        st.append((jag(j, j, (128 + r * math.cos(a), 128 + r * math.sin(a)), (128 + (r - ln) * math.cos(a + 0.12), 128 + (r - ln) * math.sin(a + 0.12)), 0.3, 2, 1), 1.0, p * 0.8))
    c.lines(st, 0.9, wide=(1.5, 4))
    c.blob(128, 128, r * 0.9, r * 0.9, 0.22 * p, power=6)
    fr.append(c.out())
sprite("pw-ring", 256, 256, 30, fr, [128, 128])

# ---- pw-cracks: the floor splits and light bursts out of it (reach r = 120). Thunder Throw.
fr = []
a0 = rs(9); CR = []
for i in range(7):
    a = 2 * math.pi * i / 7 + a0.uniform(-0.25, 0.25); ln = 120 * a0.uniform(0.75, 1.0)
    main = jag(a0, a0, (128, 128), (128 + ln * math.cos(a), 128 + ln * math.sin(a)), 0.16, 5, 5); CR.append((main, 2.6))
    for q in range(2):
        i0 = int(a0.integers(8, 24)); ang = a + a0.choice([-1, 1]) * a0.uniform(0.5, 0.9); l2 = a0.uniform(18, 40)
        CR.append((jag(a0, a0, main[i0], (main[i0][0] + l2 * math.cos(ang), main[i0][1] + l2 * math.sin(ang)), 0.2, 3, 3), 1.4))
for f in range(12):
    k = f / 11; c = C(256, 256); grow = sm(f / 3); p = (1.0 if f < 4 else (1 - sm((f - 4) / 7)))
    st = [(pts[: max(2, int(len(pts) * grow))], wd, p) for pts, wd in CR]
    c.lines(st, 1.0 + 0.8 * (1 - sm(f / 4)), wide=(2.5, 8))
    c.blob(128, 128, 26 + 20 * grow, 26 + 20 * grow, 1.6 * p * (1 - sm(f / 6)), 2.0 * p * (1 - sm(f / 5)))
    for i in range(12):                                          # chips of light thrown up from the cracks
        r = rs(70 + i); a = r.uniform(0, 2 * math.pi); d = r.uniform(25, 110) * grow
        c.blob(128 + d * math.cos(a), 128 + d * math.sin(a) - 22 * math.sin(math.pi * min(1, k * 1.6)), 2.2, 2.2, 0.9 * p, 1.3 * p)
    fr.append(c.out())
sprite("pw-cracks", 256, 256, 24, fr, [128, 128])

# ---- pw-grip: a ring of light snaps shut on the target (r 120 -> 48), six claws of lightning closing with it. Iron Grip.
fr = []
for f in range(10):
    k = f / 9; c = C(256, 256); shut = 1 - (1 - min(1, k / 0.7)) ** 2.5; r = 120 - 72 * shut; p = 1 - sm((k - 0.75) / 0.25)
    c.lines([(circle(128, 128, r), 4.0, p)], 1.0, wide=(3, 9)); c.lines([(circle(128, 128, r + 9), 1.3, p * 0.5)], 0.7)
    j = rs(400 + f); st = []
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.9 * shut
        st.append((jag(rs(410 + i), j, (128 + (r + 34) * math.cos(a - 0.35), 128 + (r + 34) * math.sin(a - 0.35)), (128 + r * 0.72 * math.cos(a), 128 + r * 0.72 * math.sin(a)), 0.2, 4, 2), 2.0, p))
    c.lines(st, 1.0)
    if k > 0.6: c.blob(128, 128, 50, 50, 1.4 * (1 - abs(k - 0.75) / 0.25) * p, 1.2 * (1 - abs(k - 0.75) / 0.25) * p)
    fr.append(c.out())
sprite("pw-grip", 256, 256, 30, fr, [128, 128])

# ---- pw-rush: a charge trail along +x (10 -> 310): racing speed lines inside a band of light. Kick Rush.
fr = []
for f in range(8):
    k = f / 7; c = C(320, 128); p = 1 - sm((k - 0.35) / 0.65)
    c.blob(160, 64, 170, 17, 0.55 * p, power=3)
    st = []
    for i in range(13):
        r = rs(500 + i); y = 64 + r.normal() * 15; ln = r.uniform(50, 150); x1 = min(310, 30 + (280 + ln) * min(1, (k + r.uniform(0, 0.25)) * 1.6)); x0 = max(10, x1 - ln)
        st.append(([(x0, y), ((x0 + x1) / 2, y)], 1.0, 0.5 * p)); st.append(([((x0 + x1) / 2, y), (x1, y)], 2.2, p))
    c.lines(st, 1.0, wide=(2, 6))
    c.blob(min(310, 30 + 300 * min(1, k * 1.8)), 64, 20, 22, 1.2 * p, 1.6 * p)
    fr.append(c.out())
sprite("pw-rush", 320, 128, 20, fr, [10, 64])

# ---- pw-arc: a guard of light, an arc of 2 radians facing +x at r = 110, built from plates. Breaker Punch.
fr = []
for f in range(8):
    k = f / 7; c = C(256, 256); form = sm(f / 2); p = (1 - sm((k - 0.6) / 0.4)) * form
    arc = [(128 + 110 * math.cos(a), 128 + 110 * math.sin(a)) for a in np.linspace(-1.0 * form, 1.0 * form, 33)]
    c.lines([(arc, 6.0, p)], 1.0, wide=(4, 11)); c.lines([([(128 + 98 * math.cos(a), 128 + 98 * math.sin(a)) for a in np.linspace(-0.9 * form, 0.9 * form, 33)], 1.5, p * 0.6)], 0.7)
    st = [([(128 + 96 * math.cos(a), 128 + 96 * math.sin(a)), (128 + 121 * math.cos(a), 128 + 121 * math.sin(a))], 1.3, p * 0.8) for a in np.linspace(-0.8, 0.8, 7) * form]
    c.lines(st, 0.8, wide=(1.5, 4))
    sweep = -1 + 2 * ((k * 1.5) % 1)
    c.blob(128 + 110 * math.cos(sweep), 128 + 110 * math.sin(sweep), 14, 14, 1.2 * p, 1.6 * p)
    fr.append(c.out())
sprite("pw-arc", 256, 256, 24, fr, [128, 128])

# ---- pw-glint: a twinkle (Mastered sparkle, hit accents). 64 x 64.
fr = []
for f in range(6):
    c = C(64, 64); s = math.sin(math.pi * (f + 0.5) / 6)
    c.glint(32, 32, 26 * s + 2, 1.6 * s); c.blob(32, 32, 9 * s + 1, 9 * s + 1, 0.8 * s, 1.5 * s)
    fr.append(c.out())
sprite("pw-glint", 64, 64, 20, fr, [32, 32])

json.dump({"sprites": SPR}, open(os.path.join(OUT, "static.json"), "w"), indent=1)

# ---- review sheet: every piece at its brightest frames, in a belt colour over a dark floor
os.makedirs(PV, exist_ok=True)
tints = {"pw-bolt": (255, 225, 74), "pw-burst": (255, 150, 60), "pw-ring": (120, 200, 255), "pw-cracks": (255, 140, 60), "pw-grip": (110, 220, 120), "pw-rush": (255, 225, 74), "pw-arc": (120, 160, 255), "pw-glint": (255, 209, 102)}
rows = []
for name, e in SPR.items():
    w, h = e["size"]; n = e["frames"]; picks = [0, n // 3, 2 * n // 3, n - 2]
    row = np.zeros((h, w * 4, 3), np.float32) + np.array((40, 36, 52), np.float32) / 255
    for li, lay in enumerate(("glow", "core")):
        im = np.asarray(Image.open(os.path.join(OUT, e["files"][lay])), np.float32) / 255
        for q, f in enumerate(picks):
            a = im[:, f * w:(f + 1) * w, 3:4]
            row[:, q * w:(q + 1) * w] += a * (np.array(tints[name], np.float32) / 255 if lay == "glow" else 1.0)
    rows.append(Image.fromarray((np.clip(row, 0, 1) * 255).astype(np.uint8)))
W = max(r.width for r in rows); sheet = Image.new("RGB", (W, sum(r.height for r in rows)), (40, 36, 52)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.resize((W // 2, y // 2), Image.LANCZOS).save(os.path.join(PV, "power-fx.png"))
print("ok", list(SPR))
