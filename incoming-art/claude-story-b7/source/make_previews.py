"""
Dojo Ascent - art audit B7 previews (Claude Code, Dec 12 2026). Uses the rendered sheets (no re-render).

    python make_previews.py [--root <incoming-art/claude-story-b7>]

Writes into preview/:
  contact-sheet.png       every frame of every animation (layers stacked in order) on the game floor colour
  <sprite>_<anim>.gif     each animation at its own fps, 2x, loops play twice, one-shots hold the last frame
  phone-size.png          everything at the size the game draws it (48 px per tile) next to a 2x zoom, on day and
                          night backgrounds, with the code stand-ins' sizes for comparison
Needs Python 3 with Pillow and numpy.
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BG = (47, 42, 61, 255)          # the game floor behind sprites (style guide)
DAY = (201, 193, 178, 255)      # Tier 1 floor stone
NIGHT = (36, 40, 66, 255)       # the intro's dusk sky
SPRITES = ["masked-shade", "little-shade-a", "little-shade-b", "little-shade-c", "light-shard", "tower-light"]


def font(sz):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def load(root, name):
    d = os.path.join(root, "sprites", name)
    meta = json.load(open(os.path.join(d, name + ".json")))
    return d, meta


def frames(d, meta, an, skip=()):
    """List of RGBA frames for one animation, layers stacked in order (soft halos composited normally)."""
    info = meta["animations"][an]
    W, H = meta["frameWidth"], meta["frameHeight"]
    sheets = []
    for l in sorted(meta["layers"], key=lambda l: l["order"]):
        if l["name"] in skip or l["name"] not in info["sheets"]:
            continue
        sheets.append(Image.open(os.path.join(d, info["sheets"][l["name"]])).convert("RGBA"))
    out = []
    for f in range(info["frames"]):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for sh in sheets:
            im = Image.alpha_composite(im, sh.crop((f * W, 0, (f + 1) * W, H)))
        out.append(im)
    return out


def on(bg, im):
    base = Image.new("RGBA", im.size, bg)
    return Image.alpha_composite(base, im)


def contact(root):
    rows = []
    for name in SPRITES:
        d, meta = load(root, name)
        for an, info in meta["animations"].items():
            skip = () if name != "masked-shade" else ("belt",)
            fr = frames(d, meta, an, skip)
            rows.append((f"{name}  {an}  ({info['frames']} frames, {info['fps']} fps, {'loop' if info['loop'] else 'once'})", fr))
            if name == "masked-shade" and an == "idle":
                rows.append((f"{name}  idle + belt overlay (optional, for the story hint)", frames(d, meta, an)))
    cell = 120
    maxn = max(len(f) for _, f in rows)
    Wd = 20 + maxn * (cell + 4)
    Ht = sum(cell + 34 for _ in rows) + 20
    sheet = Image.new("RGBA", (Wd, Ht), (24, 22, 32, 255))
    dr = ImageDraw.Draw(sheet); ft = font(15)
    y = 10
    for label, fr in rows:
        dr.text((12, y), label, fill=(255, 230, 170), font=ft)
        y += 22
        for i, im in enumerate(fr):
            k = cell / max(im.size)
            t = on(BG, im).resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            sheet.paste(t, (12 + i * (cell + 4), y))
        y += cell + 12
    p = os.path.join(root, "preview", "contact-sheet.png")
    sheet.convert("RGB").save(p)
    print("wrote", p)


def gifs(root, scale=2):
    for name in SPRITES:
        d, meta = load(root, name)
        for an, info in meta["animations"].items():
            skip = ("belt",) if name == "masked-shade" else ()
            fr = [on(BG, im) for im in frames(d, meta, an, skip)]
            k = scale if max(fr[0].size) <= 200 else 1.25
            fr = [f.resize((round(f.width * k), round(f.height * k)), Image.LANCZOS) for f in fr]
            dur = round(1000 / info["fps"])
            seq = fr * 2 if info["loop"] else fr
            durs = [dur] * len(seq)
            if not info["loop"]:
                durs[-1] = 700
            pal = [f.convert("RGB").quantize(colors=192, method=Image.Quantize.MEDIANCUT) for f in seq]
            p = os.path.join(root, "preview", f"{name}_{an}.gif")
            pal[0].save(p, save_all=True, append_images=pal[1:], duration=durs, loop=0, disposal=1)
            print("wrote", p)


def phone(root):
    """Game size = 48 px per tile (renders are 160 px per tile, so x0.3)."""
    k = 48 / 160
    picks = [("masked-shade", "idle", 0), ("masked-shade", "vanish", 7), ("little-shade-a", "idle", 0), ("little-shade-b", "idle", 4),
             ("little-shade-c", "idle", 8), ("light-shard", "spin", 6), ("tower-light", "lit", 0), ("tower-light", "crack", 9),
             ("tower-light", "cracked", 0)]
    ims = []
    for name, an, f in picks:
        d, meta = load(root, name)
        im = frames(d, meta, an, ("belt",))[f]
        if name == "light-shard":
            k2 = k * 1.4          # chapterOneEnd scales the shard up to 1.4
        else:
            k2 = k
        ims.append((f"{name} {an}", im.resize((round(im.width * k2), round(im.height * k2)), Image.LANCZOS)))
    Wd = 40 + sum(i.width + 24 for _, i in ims)
    rowh = max(i.height for _, i in ims) + 30
    sheet = Image.new("RGBA", (Wd, rowh * 2 + 70), (24, 22, 32, 255))
    dr = ImageDraw.Draw(sheet); ft = font(13)
    dr.text((12, 8), "Actual phone size (48 px per tile, as the game draws them): Tier 1 floor and the intro's dusk", fill=(255, 230, 170), font=font(15))
    for r, bg in enumerate((DAY, NIGHT)):
        y0 = 36 + r * rowh
        sheet.paste(Image.new("RGBA", (Wd - 24, rowh - 6), bg), (12, y0))
        x = 24
        for label, im in ims:
            sheet.alpha_composite(im, (x, y0 + rowh - 10 - im.height))
            x += im.width + 24
    p = os.path.join(root, "preview", "phone-size.png")
    big = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    big.convert("RGB").save(p)
    print("wrote", p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(HERE))
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    if a.only:
        SPRITES[:] = [s for s in SPRITES if s in a.only.split(",")]
    contact(a.root)
    gifs(a.root)
    if not a.only:
        phone(a.root)
