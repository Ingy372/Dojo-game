"""Dojo Ascent - town v2 previews for Jay (Claude Code, Dec 12 2026).

Composes a town pack from its static.json the way TownScene stacks it (ground, then flat pieces by sortRow, then
standing pieces by sortRow; at night every unlit picture tinted with the night colour, the lit layers on top and a
warm glow round each light), for the old pack (before) and the new one (after).

    python make_previews.py [--stage 5] [--out ../preview]

Writes: before-after-day.png / before-after-night.png (the whole town, old left, new right), crop-cma.png and
crop-statue.png (844 x 390 at the game's 48 px per tile, old above, new below), crop-*-night.png, and the new
town at stages 1, 5 and 10 by day and night in stages/."""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--old", default=os.path.join(HERE, "..", "..", "claude-town", "sprites"))
ap.add_argument("--new", default=os.path.join(HERE, "..", "sprites"))
ap.add_argument("--out", default=os.path.join(HERE, "..", "preview"))
ap.add_argument("--stage", type=int, default=5)
A = ap.parse_args()
os.makedirs(os.path.join(A.out, "stages"), exist_ok=True)

NIGHT = (133, 120, 174)
GAME_PPT = 48


def compose(folder, st, night):
    meta = json.load(open(os.path.join(folder, "static.json")))
    ppt, cols, rows, top = meta["ppt"], meta["cols"], meta["rows"], meta["top"]
    canvas = Image.new("RGBA", (cols * ppt, (rows + top) * ppt), (0, 0, 0, 0))
    items = []
    for sid, s in meta["sprites"].items():
        if s.get("place") == "outside": continue
        if not (s.get("stage", 1) <= st and (s.get("until") is None or st < s["until"])): continue
        lit = s.get("place") in ("lit", "lit-ground")
        if lit and not night: continue
        pl = s.get("place")
        order = 0 if pl == "ground" else (1 if pl in ("flat", "lit-ground") else 2)
        items.append((order, s.get("sortRow", -1 if order == 1 else s["anchorTile"][1]), 1 if lit else 0, sid, s))
    lights = []
    for order, sr, lit, sid, s in sorted(items, key=lambda t: t[:3]):
        im = Image.open(os.path.join(folder, s["files"]["day"])).convert("RGBA")
        ds = s.get("drawScale", 1)
        if ds != 1: im = im.resize((round(im.width * ds), round(im.height * ds)), Image.LANCZOS)
        x = round(s["anchorTile"][0] * ppt - s["anchorPx"][0] * ds); y = round((s["anchorTile"][1] + top) * ppt - s["anchorPx"][1] * ds)
        if night and not lit:
            r, g, b, a = im.split()
            im = Image.merge("RGBA", (r.point(lambda v: v * NIGHT[0] // 255), g.point(lambda v: v * NIGHT[1] // 255), b.point(lambda v: v * NIGHT[2] // 255), a))
        if lit: lights += s.get("glows", [])
        canvas.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 else canvas.paste(im, (x, y), im)
    sky = Image.new("RGBA", canvas.size, (40, 38, 92, 255) if night else (168, 214, 240, 255))
    sky.alpha_composite(canvas); canvas = sky
    if night and lights:
        glow = Image.new("RGB", canvas.size, (0, 0, 0)); d = ImageDraw.Draw(glow)
        for gx, gy, gr in lights:
            cx, cy, rr = gx * ppt, (gy + top) * ppt, gr * ppt * 1.4
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(80, 54, 22))
        glow = glow.filter(ImageFilter.GaussianBlur(ppt * 0.45))
        canvas = Image.merge("RGBA", (*ImageChops.add(canvas.convert("RGB"), glow).split(), canvas.split()[3]))
    return canvas.convert("RGB"), ppt, top


def label(im, text):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", max(14, im.width // 40))
    except Exception: f = ImageFont.load_default()
    d.rectangle((0, 0, d.textlength(text, font=f) + 16, f.size + 12), fill=(20, 18, 28))
    d.text((8, 5), text, fill=(255, 255, 255), font=f)
    return im


def crop(im, ppt, top, c, r, w=844, h=390):
    k = GAME_PPT / ppt
    small = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    cx, cy = c * GAME_PPT, (r + top) * GAME_PPT
    x0, y0 = max(0, min(small.width - w, round(cx - w / 2))), max(0, min(small.height - h, round(cy - h / 2)))
    return small.crop((x0, y0, x0 + w, y0 + h))


CROPS = {"cma": (23.0, 7.2), "statue": (23.0, 19.3)}
for night in (False, True):
    tag = "night" if night else "day"
    old, ppt_o, top_o = compose(A.old, A.stage, night)
    new, ppt_n, top_n = compose(A.new, A.stage, night)
    W = 1400
    a = label(old.resize((W, round(old.height * W / old.width)), Image.LANCZOS), f"before (stage {A.stage}, {tag})")
    b = label(new.resize((W, round(new.height * W / new.width)), Image.LANCZOS), f"after: town v2 (stage {A.stage}, {tag})")
    sbs = Image.new("RGB", (W * 2 + 12, a.height), (255, 255, 255)); sbs.paste(a, (0, 0)); sbs.paste(b, (W + 12, 0))
    sbs.save(os.path.join(A.out, f"before-after-{tag}.png"))
    for nm, (c, r) in CROPS.items():
        co, cn = crop(old, ppt_o, top_o, c, r), crop(new, ppt_n, top_n, c, r)
        cn.save(os.path.join(A.out, f"crop-{nm}{'-night' if night else ''}-after.png"))
        st = Image.new("RGB", (844, 390 * 2 + 8), (255, 255, 255)); st.paste(label(co, "before"), (0, 0)); st.paste(label(cn.copy(), "after"), (0, 398))
        st.save(os.path.join(A.out, f"crop-{nm}{'-night' if night else ''}.png"))
for st_ in (1, 5, 10):
    for night in (False, True):
        im, _, _ = compose(A.new, st_, night)
        im.resize((1840, round(im.height * 1840 / im.width)), Image.LANCZOS).save(os.path.join(A.out, "stages", f"town-v2-stage-{st_}{'-night' if night else ''}.png"))
print("previews in", A.out)
