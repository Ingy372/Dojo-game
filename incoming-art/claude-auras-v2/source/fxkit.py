"""
Dojo Ascent - hero auras v2 (Claude Code, Dec 13, 2026): shared painter for glowing, flowing aura loops.

Light and smoke are not solid objects, so these frames are painted by this program, frame by frame, in the game's
camera (ground circles are squashed to 0.42, height goes straight up the screen), instead of being sculpted.
Each aura comes out as four looping sprite strips:

    <id>_back.png       under the hero, normal blend   (smoke, dark pools)
    <id>_back-glow.png  under the hero, ADD blend      (light: glows, bolts, embers)
    <id>_front.png      over the hero, normal blend
    <id>_front-glow.png over the hero, ADD blend

Frame 320 x 352 at 120 px per tile (the hero's scale), feet at (160, 280). 32 frames at 16 fps = a 2 second loop.
Everything is periodic over the loop, so it never jumps. No randomness at run time: every seed is fixed.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

W, H = 320, 352            # frame size (1x)
AX, AY = 160, 280          # the hero's feet in the frame
SS = 2                     # painted at 2x, then shrunk (smooth edges)
N, FPS = 32, 16            # frames per loop, speed
KY = 0.42                  # ground squash (as the game's aura ellipse)
TILE = 120                 # px per tile at 1x

def hexc(c):
    c = c.lstrip("#"); return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def proj(x, y, z=0.0):
    """world px (x right, y toward the camera, z up) -> frame px"""
    return AX + x, AY + y * KY - z

def smooth(k): k = min(1.0, max(0.0, k)); return k * k * (3 - 2 * k)

class Frame:
    """One frame: two normal-blend layers (premultiplied RGBA) and two light layers (additive RGB)."""
    def __init__(self):
        s = (H * SS, W * SS)
        self.n = {"back": np.zeros(s + (4,), np.float32), "front": np.zeros(s + (4,), np.float32)}
        self.g = {"back": np.zeros(s + (3,), np.float32), "front": np.zeros(s + (3,), np.float32)}

    # ---- light
    def light(self, lay, mask, col, gain=1.0):
        self.g[lay] += mask[..., None] * (hexc(col) if isinstance(col, str) else col) * gain

    def glow(self, lay, mask, passes):
        """passes: [(sigma px at 1x, colour, gain)]; sigma 0 = the mask itself"""
        for sig, col, gain in passes:
            m = mask if sig <= 0 else gaussian_filter(mask, sig * SS)
            self.light(lay, m, col, gain)

    def blob(self, lay, x, y, rx, ry, col, gain=1.0, power=2.0):
        """a soft elliptical light at frame px (x, y)"""
        x0, x1 = int(max(0, (x - rx * 3) * SS)), int(min(W * SS, (x + rx * 3) * SS + 1))
        y0, y1 = int(max(0, (y - ry * 3) * SS)), int(min(H * SS, (y + ry * 3) * SS + 1))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = ((xx / SS - x) / rx) ** 2 + ((yy / SS - y) / ry) ** 2
        m = np.exp(-d ** (power / 2))
        self.g[lay][y0:y1, x0:x1] += m[..., None] * (hexc(col) if isinstance(col, str) else col) * gain

    # ---- solid-ish (smoke): premultiplied over
    def stamp(self, lay, tex, x, y, size, rot, col, alpha, squash=1.0):
        """tex: float alpha texture (square). Drawn centred at frame px (x, y), `size` px wide at 1x."""
        w = max(2, int(size * SS)); h = max(2, int(size * SS * squash))
        im = Image.fromarray((tex * 255).astype(np.uint8))
        if rot: im = im.rotate(rot, resample=Image.BILINEAR)
        a = np.asarray(im.resize((w, h), Image.BILINEAR), np.float32) / 255 * alpha
        x0, y0 = int(x * SS - w / 2), int(y * SS - h / 2)
        sx0, sy0 = max(0, -x0), max(0, -y0)
        x1, y1 = min(W * SS, x0 + w), min(H * SS, y0 + h)
        x0, y0 = max(0, x0), max(0, y0)
        if x1 <= x0 or y1 <= y0: return
        a = a[sy0:sy0 + (y1 - y0), sx0:sx0 + (x1 - x0)]
        c = hexc(col) if isinstance(col, str) else col
        dst = self.n[lay][y0:y1, x0:x1]
        dst[..., :3] = c * a[..., None] + dst[..., :3] * (1 - a[..., None])
        dst[..., 3] = a + dst[..., 3] * (1 - a)

    # ---- out
    def images(self):
        out = {}
        for lay in ("back", "front"):
            p = self.n[lay]; a = np.clip(p[..., 3], 0, 1)
            rgb = np.where(a[..., None] > 1e-4, p[..., :3] / np.maximum(a[..., None], 1e-4), 0)
            out[lay] = _img(rgb, a)
            g = 1 - np.exp(-self.g[lay])                       # soft clip: very bright light goes white
            a = np.clip(g.max(axis=2), 0, 1)
            rgb = np.where(a[..., None] > 1e-4, g / np.maximum(a[..., None], 1e-4), 0)
            out[lay + "-glow"] = _img(rgb, a)
        return out

def _img(rgb, a):
    arr = np.dstack([np.clip(rgb, 0, 1), a[..., None]])
    im = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")
    # shrink premultiplied, so dark fringes never appear
    pm = np.asarray(im, np.float32) / 255; pm[..., :3] *= pm[..., 3:4]
    small = pm.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
    al = small[..., 3:4]
    small[..., :3] = np.where(al > 1e-4, small[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(small, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")

def line_mask(strokes):
    """strokes: [(points in frame px, width px at 1x, strength 0..1)] -> float mask at SS"""
    out = np.zeros((H * SS, W * SS), np.float32)
    by = {}
    for pts, wd, st in strokes: by.setdefault((round(wd * SS), round(st, 2)), []).append(pts)
    for (wd, st), lst in by.items():
        im = Image.new("L", (W * SS, H * SS)); d = ImageDraw.Draw(im)
        for pts in lst: d.line([(x * SS, y * SS) for x, y in pts], fill=255, width=max(1, wd), joint="curve")
        out = np.maximum(out, np.asarray(im, np.float32) / 255 * st)
    return out

def jag(rng_shape, rng_frame, p0, p1, rough=0.2, depth=5, coarse=3):
    """a jagged line p0 -> p1: the big bends come from rng_shape (the bolt's shape), the fine ones from rng_frame"""
    pts = [p0, p1]
    for d in range(depth):
        rng = rng_shape if d < coarse else rng_frame
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
            off = rng.normal() * rough * L
            new += [((a[0] + b[0]) / 2 - dy / L * off, (a[1] + b[1]) / 2 + dx / L * off), b]
        pts = new
    return pts

def puff_textures(n=6, size=128, seed=7):
    """soft, wispy smoke puffs (alpha only)"""
    rng = np.random.default_rng(seed); out = []
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32); c = (size - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    for i in range(n):
        f = sum(gaussian_filter(rng.normal(size=(size, size)).astype(np.float32), s, mode="wrap") * s for s in (3, 6, 12, 22))
        f = (f - f.mean()) / (f.std() + 1e-6)
        body = np.clip(1.15 - r * (1.0 + 0.28 * f), 0, 1)
        a = np.clip(body * 1.6, 0, 1) ** 1.4 * np.clip(0.75 + 0.3 * f, 0.25, 1)
        a *= np.clip((1 - r) * 6, 0, 1)                         # nothing touches the edge of the square
        out.append(gaussian_filter(a, 1.2))
    return out

def save_strips(frames, out_dir, aid):
    """frames: [dict layer -> image]; writes one strip per layer and returns the sprite's entry for static.json"""
    os.makedirs(out_dir, exist_ok=True); files = {}
    for lay in ("back", "back-glow", "front", "front-glow"):
        strip = Image.new("RGBA", (W * len(frames), H))
        for i, f in enumerate(frames): strip.paste(f[lay], (i * W, 0))
        if strip.getbbox() is None: continue                    # an empty layer is left out
        name = f"{aid}_{lay}.png"; strip.save(os.path.join(out_dir, name), optimize=True); files[lay] = name
    return {"size": [W, H], "frameWidth": W, "frames": len(frames), "fps": FPS, "loop": True, "anchorPx": [AX, AY],
            "layers": list(files), "add": [l for l in files if l.endswith("-glow")], "files": files}

# ------------------------------------------------------------------ v2 kit, part 2 (all ten auras)
YY, XX = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
_GR = {}
def grain(seed, scales):
    k = (seed, scales)
    if k not in _GR:
        rng = np.random.default_rng(seed)
        f = sum(gaussian_filter(rng.normal(size=(H * SS, W * SS)).astype(np.float32), s * SS, mode="wrap") * s for s in scales)
        _GR[k] = (f - f.mean()) / (f.std() + 1e-6)
    return _GR[k]

def mixc(a, b, k):
    a = hexc(a) if isinstance(a, str) else a; b = hexc(b) if isinstance(b, str) else b
    return a * (1 - k) + b * k

def field(parts):
    """parts: [(frame x, frame y, radius px, weight)] -> a 'thickness' picture at SS"""
    D = np.zeros((H * SS, W * SS), np.float32)
    for x, y, r, w in parts:
        if w <= 0.003 or r <= 0.3: continue
        x0, x1 = int(max(0, (x - r * 2.6) * SS)), int(min(W * SS, (x + r * 2.6) * SS + 1))
        y0, y1 = int(max(0, (y - r * 2.6) * SS)), int(min(H * SS, (y + r * 2.6) * SS + 1))
        if x1 <= x0 or y1 <= y0: continue
        d = ((XX[y0:y1, x0:x1] / SS - x) ** 2 + (YY[y0:y1, x0:x1] / SS - y) ** 2) / (r * r)
        D[y0:y1, x0:x1] += w * np.exp(-d)
    return D

def toon_paint(F, lay, parts, t, edge, heart, lit="#ffffff", strength=1.0, grains=(0.24, 0.07), core_w=0.2, drift=1, lit_gain=0.4, glow=None):
    """Toon smoke / fire / energy: the puffs add up to a thickness picture, a drifting grain breaks the edge into
    billows, and it is cut into a clean shape coloured `edge` at the rim and `heart` inside, lit from the upper left.
    drift: whole frame heights the grain climbs per loop. glow: (colour, gain, blur px) of light added around it."""
    D = field(parts)
    if D.max() < 0.05: return
    sh = int(round(t * H * SS)) * drift
    D = D * (1 + grains[0] * np.roll(grain(3, (4, 9, 18)), -sh, axis=0) + grains[1] * np.roll(grain(8, (2.5, 6)), -2 * sh, axis=0))
    a = np.clip((D - 0.5) / 0.07, 0, 1); a = a * a * (3 - 2 * a)
    core = np.clip((D - 0.53) / core_w, 0, 1)[..., None]
    gy, gx = np.gradient(gaussian_filter(D, 3 * SS))
    l = np.clip((gx * 0.55 + gy * 0.85) * 9 * SS, 0, 1)[..., None]
    col = hexc(edge) * (1 - core) + hexc(heart) * core + hexc(lit) * l * lit_gain
    a = a * strength
    dst = F.n[lay]
    dst[..., :3] = np.clip(col, 0, 1) * a[..., None] + dst[..., :3] * (1 - a[..., None])
    dst[..., 3] = a + dst[..., 3] * (1 - a)
    if glow: F.g[lay] += gaussian_filter(a, glow[2] * SS)[..., None] * hexc(glow[0]) * glow[1]

def _rgba(c, alpha=1.0):
    v = hexc(c) if isinstance(c, str) else c
    return tuple(int(x * 255 + 0.5) for x in v) + (int(alpha * 255 + 0.5),)

def poly(F, lay, pts, fill, outline=None, ow=1.0, alpha=1.0):
    """a filled shape with an optional outline, on a normal layer (frame px)"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; pad = 3
    x0, y0 = int(max(0, (min(xs) - pad) * SS)), int(max(0, (min(ys) - pad) * SS))
    x1, y1 = int(min(W * SS, (max(xs) + pad) * SS)), int(min(H * SS, (max(ys) + pad) * SS))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    im = Image.new("RGBA", (x1 - x0, y1 - y0)); d = ImageDraw.Draw(im)
    loc = [(x * SS - x0, y * SS - y0) for x, y in pts]
    d.polygon(loc, fill=_rgba(fill, alpha))
    if outline is not None: d.line(loc + [loc[0]], fill=_rgba(outline, alpha), width=max(1, round(ow * SS)), joint="curve")
    a = np.asarray(im, np.float32) / 255; al = a[..., 3]
    dst = F.n[lay][y0:y1, x0:x1]
    dst[..., :3] = a[..., :3] * al[..., None] + dst[..., :3] * (1 - al[..., None]); dst[..., 3] = al + dst[..., 3] * (1 - al)

def glint(F, lay, x, y, r, col, gain=1.0):
    """a four-point twinkle"""
    F.blob(lay, x, y, r, max(0.6, r * 0.16), col, gain); F.blob(lay, x, y, max(0.6, r * 0.16), r, col, gain)
    F.blob(lay, x, y, r * 0.3, r * 0.3, "#ffffff", gain * 1.4)

def streak(F, lay, pts, width, col, gain=1.0, core="#ffffff"):
    m = line_mask([(pts, width, 1.0)])
    F.glow(lay, m, [(0.5, core, 1.6 * gain), (2.5, col, 1.3 * gain), (7, col, 0.5 * gain)])

def shape_pts(kind, cx, cy, size, ang, flip=1.0):
    """leaf / petal / star outline, turned by `ang` and squeezed by `flip` (a tumble seen edge-on)"""
    if kind == "leaf":
        up = [(-1 + 2 * i / 8, 0.42 * math.sin(math.pi * i / 8) ** 0.75) for i in range(9)]
        base = up + [(u, -v) for u, v in up[-2:0:-1]]
    elif kind == "petal":
        base = [(-1, 0)] + [(-1 + 1.9 * i / 7, 0.62 * math.sin(math.pi * (i / 7) ** 0.75) ** 0.8) for i in range(1, 7)] + [(0.95, 0.2), (0.7, 0), (0.95, -0.2)] + \
               [(-1 + 1.9 * i / 7, -0.62 * math.sin(math.pi * (i / 7) ** 0.75) ** 0.8) for i in range(6, 0, -1)]
    else:   # star
        base = [(math.cos(math.pi * i / 5) * (1 if i % 2 == 0 else 0.45), math.sin(math.pi * i / 5) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
    f = flip if abs(flip) > 0.18 else (0.18 if flip >= 0 else -0.18)
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (u * c - v * f * s) * size, cy + (u * s + v * f * c) * size) for u, v in base]

def palette(cols, k):
    """cyclic colour from a list, k in 0..1 (array or number)"""
    arr = np.array([hexc(c) for c in cols] + [hexc(cols[0])]); xs = np.linspace(0, 1, len(arr))
    k = np.mod(k, 1.0)
    return np.stack([np.interp(k, xs, arr[:, i]) for i in range(3)], axis=-1).astype(np.float32)
