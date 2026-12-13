"""
Dojo Ascent - pack the rendered Action Zone entrance sprites and make the previews (Claude Code, Dec 12, 2026).

Run after render_static.py (plain Python 3 with Pillow and numpy, not Blender):
    python incoming-art/claude-az-outside/source/pack_az_outside.py [--sprites DIR] [--preview DIR]

1. azo-ground + azo-building become one two-layer sprite "azo-entrance" (same frame as the old outside-entrance-day:
   1120 x 712, tile (0,0) at pixel (0,-8)); their separate entries are dropped.
2. Every other sprite is trimmed to its pixels (animated strips: one box for all frames), its anchorPx moved to
   match, and the game fields (anchorTile, sortRow, footprintRect) lifted from "info" to the top level, like the
   existing outside-* sprites.
3. Previews: after.png (the game's framing, about 844 x 390), after-full.png (the whole frame), before-after.png,
   after-anim.gif (palm, beds, doors).
"""
import os, json, argparse
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--sprites", default=os.path.join(HERE, "..", "sprites"))
ap.add_argument("--preview", default=os.path.join(HERE, "..", "preview"))
A = ap.parse_args()
SP, PV = A.sprites, A.preview
os.makedirs(PV, exist_ok=True)
meta = json.load(open(os.path.join(SP, "static.json")))
S = meta["sprites"]
PPT = meta["pixelsPerTile"]

# ---------------------------------------------------------------- 1. the entrance (ground + building)
if "azo-ground" in S:
    g, b = S.pop("azo-ground"), S.pop("azo-building")
    for e, ln in ((g, "ground"), (b, "building")):
        src = os.path.join(SP, e["files"][ln]); dst = os.path.join(SP, f"azo-entrance_{ln}.png")
        os.replace(src, dst)
    S["azo-entrance"] = {
        "size": g["size"], "layers": ["ground", "building"],
        "files": {"ground": "azo-entrance_ground.png", "building": "azo-entrance_building.png"},
        "groundRect": g["groundRect"], "topExtraTiles": 0.0, "anchorPx": g["anchorPx"],
        "anchorNote": "the frame's pixel for tile (0,0) (ground, z=0): same frame as outside-entrance-day",
        "place": "scene", "note": meta.pop("_entranceNote", None) or g.get("note", "")}

# ---------------------------------------------------------------- 2. trim + game fields
def frames_of(e, im):
    n = e.get("frames", 1); fw = im.width // n
    return [im.crop((k * fw, 0, (k + 1) * fw, im.height)) for k in range(n)]
for name, e in S.items():
    if "info" in e:
        e.update(e.pop("info"))
    if name == "azo-entrance": continue
    fn = os.path.join(SP, e["files"][e["layers"][0]])
    im = Image.open(fn).convert("RGBA")
    fr = frames_of(e, im)
    a = np.zeros((im.height, fr[0].width), bool)
    for f in fr: a |= np.asarray(f)[..., 3] > 0
    ys, xs = np.where(a)
    if not len(xs): print("EMPTY", name); continue
    x0, y0, x1, y1 = int(max(0, xs.min() - 1)), int(max(0, ys.min() - 1)), int(min(a.shape[1], xs.max() + 2)), int(min(a.shape[0], ys.max() + 2))
    out = Image.new("RGBA", ((x1 - x0) * len(fr), y1 - y0))
    for k, f in enumerate(fr): out.paste(f.crop((x0, y0, x1, y1)), (k * (x1 - x0), 0))
    out.save(fn, optimize=True)
    e["size"] = [x1 - x0, y1 - y0]
    e["anchorPx"] = [round(e["anchorPx"][0] - x0, 1), round(e["anchorPx"][1] - y0, 1)]
    if "frames" in e: e["frameWidth"] = x1 - x0
    e["anchorNote"] = "the point of the image that sits on anchorTile (on the ground, z=0)"
    e.pop("groundRect", None); e.pop("topExtraTiles", None)
for name in ("azo-entrance",):
    for ln, f in S[name]["files"].items():
        Image.open(os.path.join(SP, f)).save(os.path.join(SP, f), optimize=True)
meta["note"] = ("Action Zone entrance, rebuilt at entrance detail (incoming-art/claude-az-outside). Waiting for Jay's OK. "
                "Draw order: azo-entrance ground; trees with sortRow < 6; azo-entrance building; azo-doors (frame 0 unless the doors are opening); "
                "azo-lamp-glow-l/-r; then every other sprite and the hero sorted by sortRow. Positions: a sprite's anchorPx sits on anchorTile, "
                "tile (c, r) is at frame pixel (c*80, r*80 - 8) (80 px per tile before the import shrinks it).")
json.dump(meta, open(os.path.join(SP, "static.json"), "w"), indent=2)
print("packed", len(S), "sprites")

# ---------------------------------------------------------------- 3. previews
ent = S["azo-entrance"]; EW, EH = ent["size"]; OX, OY = ent["anchorPx"][0], ent["anchorPx"][1]     # tile (0,0) is at pixel (OX, OY) of the frame
def L(name, layer=None):
    e = S[name]; return Image.open(os.path.join(SP, e["files"][layer or e["layers"][0]])).convert("RGBA")
def frame(name, k):
    e = S[name]; im = L(name); n = e.get("frames", 1); fw = im.width // n; k %= n
    return im.crop((k * fw, 0, (k + 1) * fw, im.height))
def pos(name):
    e = S[name]; c, r = e["anchorTile"]; return round(OX + c * PPT - e["anchorPx"][0]), round(OY + r * PPT - e["anchorPx"][1])
def compose(k_palm=0, k_bed=0, k_door=0, glow=0.75):
    im = Image.new("RGBA", (EW, EH), (47, 42, 61, 255))
    im.alpha_composite(L("azo-entrance", "ground"))
    stand = [n for n in S if n != "azo-entrance" and S[n].get("place") not in ("door", "glow")]
    for n in sorted([n for n in stand if S[n]["sortRow"] < 6], key=lambda n: S[n]["sortRow"]):
        im.alpha_composite(frame(n, 0), pos(n))
    im.alpha_composite(L("azo-entrance", "building"))
    im.alpha_composite(frame("azo-doors", k_door), pos("azo-doors"))
    for n in ("azo-lamp-glow-l", "azo-lamp-glow-r"):
        g = frame(n, 0); a = np.asarray(g).copy(); a[..., 3] = (a[..., 3] * glow).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a), pos(n))
    for n in sorted([n for n in stand if S[n]["sortRow"] >= 6], key=lambda n: S[n]["sortRow"]):
        kk = k_palm if n == "azo-palm" else (k_bed if n.startswith("azo-bed") else 0)
        im.alpha_composite(frame(n, kk), pos(n))
    return im
full = compose()
full.convert("RGB").save(os.path.join(PV, "after-full.png"), optimize=True)
# the game's framing: the view is ~14 tiles wide on a phone, from about row 2.6 to the bottom edge (like before-in-game.jpg)
def game_crop(im):
    y0 = int(OY + 2.6 * PPT); c = im.crop((0, y0, EW, EH)); s = 844 / c.width
    return c.resize((844, round(c.height * s)), Image.LANCZOS)
after = game_crop(full).convert("RGB"); after.save(os.path.join(PV, "after.png"), optimize=True)
bp = os.path.join(PV, "before-in-game.jpg")
if os.path.exists(bp):
    before = Image.open(bp).convert("RGB"); before = before.resize((844, round(before.height * 844 / before.width)), Image.LANCZOS)
    h = max(before.height, after.height); sb = Image.new("RGB", (844 * 2 + 12, h + 30), (30, 28, 40))
    sb.paste(before, (0, 30)); sb.paste(after, (856, 30))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sb); d.text((8, 8), "BEFORE (in game today)", fill=(255, 255, 255)); d.text((864, 8), "AFTER (new Blender entrance, not in the game yet)", fill=(255, 255, 255))
    sb.save(os.path.join(PV, "before-after.png"), optimize=True)
# the animation: palm (16-frame loop), beds (12-frame loops), doors open once then hold, glow breathing
gif = []
N = 48
for i in range(N):
    kd = 0 if i < 18 else min(9, i - 18)
    import math
    g = 0.65 + 0.2 * math.sin(2 * math.pi * i / N)
    im = compose(i % 16, i % 12, kd, g)
    y0 = int(OY + 3.0 * PPT); c = im.crop((0, y0, EW, int(OY + 8.6 * PPT)))
    gif.append(c.resize((c.width * 3 // 5, c.height * 3 // 5), Image.LANCZOS).convert("RGB").quantize(colors=200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
gif[0].save(os.path.join(PV, "after-anim.gif"), save_all=True, append_images=gif[1:], duration=83, loop=0, optimize=True)
print("previews in", PV)
