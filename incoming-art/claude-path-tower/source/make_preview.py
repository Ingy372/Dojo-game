"""Preview of the B3 Path Tower: tiers stacked as the Path screen shows them (belt-coloured roofs and sashes,
cleared tiers lit, the current one glowing, the next in mist, the rest grey). Run from the repo root."""
import json, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP = os.path.join(HERE, "sprites"); OUT = os.path.join(HERE, "preview"); os.makedirs(OUT, exist_ok=True)
meta = json.load(open(os.path.join(SP, "static.json")))["sprites"]

def lay(name, layer):
    return Image.open(os.path.join(SP, meta[name]["files"][layer])).convert("RGBA")

def mult(im, rgb):
    r, g, b, a = im.split()
    col = Image.merge("RGB", (r, g, b))
    col = ImageChops.multiply(col, Image.new("RGB", im.size, rgb))
    return Image.merge("RGBA", (*col.split(), a))

def fade(im, k):
    a = im.split()[3].point(lambda v: int(v * k)); im = im.copy(); im.putalpha(a); return im

BELTS = [("White", (245, 245, 245)), ("Yellow", (250, 214, 40)), ("Orange", (250, 140, 40)), ("Green", (70, 180, 80)),
         ("Blue", (60, 120, 230)), ("Purple", (150, 90, 210)), ("Red", (205, 50, 50))]
CURRENT = 3
W = 150                      # drawn width of a tier in the preview (the game column is 110-170)
tier_w = meta["path-tier"]["size"][0]; tier_h = meta["path-tier"]["size"][1]
k = W / tier_w
ax, ay = meta["path-tier"]["anchorPx"]
STEP = 50                    # px between tiers

def tier_img(i, state):
    name = "path-tier-first" if i == 0 else "path-tier"
    stone, tint, glow = (lay(name, f"{name}-{l}") for l in ("stone", "tint", "glow"))
    colour = BELTS[i][1] if state != "ahead" else (150, 145, 160)
    tint = mult(tint, colour)
    if state not in ("cleared", "current"): glow = mult(glow, (70, 62, 90))
    im = Image.alpha_composite(Image.alpha_composite(stone, tint), glow)
    if state == "ahead": im = mult(im, (150, 150, 170))
    if state == "next": im = fade(im, 0.6)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

n = len(BELTS)
cw, ch = 220, STEP * n + 170
canvas = Image.new("RGBA", (cw, ch), (42, 58, 85, 255))
d = ImageDraw.Draw(canvas)
for y in range(ch):   # soft sky
    t = y / ch; d.line([(0, y), (cw, y)], fill=(int(30 + 25 * t), int(40 + 30 * t), int(70 + 25 * t), 255))
base_y = ch - 30
pieces = []
for i in range(n):
    state = "cleared" if i < CURRENT else "current" if i == CURRENT else "next" if i == CURRENT + 1 else "ahead"
    pieces.append((i, state, tier_img(i, state)))
# spire above the top tier
sp = Image.alpha_composite(lay("path-spire", "path-spire-stone"), lay("path-spire", "path-spire-glow"))
sp = sp.resize((round(sp.width * k), round(sp.height * k)), Image.LANCZOS)
sax, say = meta["path-spire"]["anchorPx"]
top_foot = base_y - n * STEP + 4
canvas.alpha_composite(sp, (round(cw / 2 - sax * k), round(top_foot - say * k)))
for i, state, im in reversed(pieces):   # higher tiers first, lower ones overlap them
    foot = base_y - i * STEP
    if state == "current":
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([cw / 2 - 90, foot - 60, cw / 2 + 90, foot + 10], fill=(255, 209, 102, 90))
        canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    canvas.alpha_composite(im, (round(cw / 2 - ax * k), round(foot - ay * k)))
    if state == "next":
        mist = lay("path-mist", "path-mist-cloud")
        mist = fade(mist.resize((round(mist.width * k * 0.9), round(mist.height * k * 0.9)), Image.LANCZOS), 0.75)
        canvas.alpha_composite(mist, (round(cw / 2 - mist.width / 2), round(foot - 34 - mist.height / 2)))
canvas.save(os.path.join(OUT, "b3-path-tower.png"))

# the pieces on their own
sheet = Image.new("RGBA", (1400, 330), (32, 28, 44, 255))
x = 10
for name, layers in (("path-tier", ["stone", "tint", "glow"]), ("path-tier-first", ["stone", "tint", "glow"]), ("path-spire", ["stone", "glow"]),
                     ("path-mist", ["cloud"]), ("path-tower-icon", ["icon"])):
    im = None
    for l in layers:
        li = lay(name, f"{name}-{l}")
        if l == "tint": li = mult(li, (70, 180, 80))
        im = li if im is None else Image.alpha_composite(im, li)
    s = min(1.0, 300 / im.height, 260 / im.width)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    sheet.alpha_composite(im, (x, 10)); x += im.width + 12
sheet = sheet.crop((0, 0, min(x, 1400), 330))
sheet.save(os.path.join(OUT, "b3-pieces.png"))
print("wrote previews")
