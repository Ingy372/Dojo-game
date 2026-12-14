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
