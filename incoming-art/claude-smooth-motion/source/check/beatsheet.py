import json, sys, glob, os
from PIL import Image, ImageDraw
st, curves, steps, out = sys.argv[1:5]
C = json.load(open(curves)); B = [b for s in json.load(open(steps, encoding="utf-8"))["steps"] for b in s["beats"]]
cells = []
for b, (F, H) in zip(B, C["beats"]):
    f = min(H, F + 4)
    for d in ("S", "SW"):
        g = [os.path.join(st, "%s__%s__%02d.png" % (os.path.basename(st)[:-3], d, f))]
        im = Image.open(g[0]).convert("RGBA"); bg = Image.new("RGBA", im.size, (235, 235, 235, 255)); bg.alpha_composite(im); w, h = bg.size
        im = bg.convert("RGB").crop((int(w * 0.2), int(h * 0.1), int(w * 0.8), int(h * 0.95))).resize((150, 212))
        if d == "S":
            dr = ImageDraw.Draw(im); dr.text((3, 2), "#%s %s %s %s" % (b["n"], b["dir"], b["lead"], b["stance"]), fill=(0, 0, 0)); dr.text((3, 14), b["move"], fill=(160, 0, 0))
        cells.append(im)
cols = 12; S = Image.new("RGB", (150 * cols, 212 * ((len(cells) + cols - 1) // cols)), (255, 255, 255))
for k, c in enumerate(cells): S.paste(c, ((k % cols) * 150, (k // cols) * 212))
S.save(out, quality=82); print(S.size)
