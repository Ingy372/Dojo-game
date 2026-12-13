"""Shared bits for the B15 previews: load sprite strips, put the hero in the middle of an aura, label cells."""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
B15 = os.path.join(HERE, "..")
SP, PV = os.path.join(B15, "sprites"), os.path.join(B15, "preview")
DARK, LIGHT = (34, 29, 46), (236, 226, 204)
try: FONT = ImageFont.truetype("arial.ttf", 13); FONT_B = ImageFont.truetype("arialbd.ttf", 15)
except Exception: FONT = FONT_B = ImageFont.load_default()

def strip(path, n):
    im = Image.open(path).convert("RGBA"); w = im.width // n
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]

_hero = None
def hero(frame=0):
    """The hero (body A, idle, facing S), layers tinted with a default look, as one 192 x 240 picture."""
    global _hero
    if _hero is None:
        d = os.path.join(ROOT, "incoming-art", "claude-hero-v2", "sprites", "body-a"); J = json.load(open(os.path.join(d, "player-a.json")))
        idle = J["animations"]["idle"]; fw, fh = J["frameWidth"], J["frameHeight"]; row = J["directions"].index("S")
        tint = {"skin": (238, 186, 146), "gi": (250, 250, 250), "belt": (60, 110, 200), "belt-rim": (40, 70, 140), "hair-01": (80, 52, 40)}
        frames = []
        for f in range(idle["frames"]):
            out = Image.new("RGBA", (fw, fh))
            for ln in ("body", "skin", "gi", "belt", "belt-rim", "face-01", "hair-01"):
                sh = idle["sheets"].get(ln)
                if not sh: continue
                im = Image.open(os.path.join(d, sh)).convert("RGBA").crop((f * fw, row * fh, (f + 1) * fw, (row + 1) * fh))
                if ln in tint:
                    r, g, b, a = im.split(); t = tint[ln]
                    im = Image.merge("RGBA", (r.point(lambda v, k=t[0]: v * k // 255), g.point(lambda v, k=t[1]: v * k // 255), b.point(lambda v, k=t[2]: v * k // 255), a))
                out.alpha_composite(im)
            frames.append(out)
        _hero = frames
    return _hero[frame % len(_hero)]

def label(d, xy, text, bg, bold=False):
    d.text(xy, text, fill=(220, 214, 230) if bg == DARK else (60, 48, 36), font=FONT_B if bold else FONT)
