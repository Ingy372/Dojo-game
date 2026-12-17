import json, sys, os
from PIL import Image, ImageDraw
st, curves, out = sys.argv[1:4]; which = [int(x) for x in sys.argv[4].split(",")]; off = int(sys.argv[5]) if len(sys.argv) > 5 else 4
C = json.load(open(curves)); cells = []
for k in which:
    F, H = C["beats"][k]; f = min(H, F + off) if off >= 0 else max(1, F + off)
    for d in ("S", "SW", "W") if os.path.exists(os.path.join(st, "%s__W__%02d.png" % (os.path.basename(st)[:-3], f))) else ("S", "SW"):
        im = Image.open(os.path.join(st, "%s__%s__%02d.png" % (os.path.basename(st)[:-3], d, f))).convert("RGBA"); bg = Image.new("RGBA", im.size, (235, 235, 235, 255)); bg.alpha_composite(im); w, h = bg.size
        im = bg.convert("RGB").crop((int(w * 0.22), int(h * 0.08), int(w * 0.78), int(h * 0.92))).resize((300, 450)); ImageDraw.Draw(im).text((4, 3), "beat %d  frame %d %s" % (k, f, d), fill=(0, 0, 0)); cells.append(im)
cols = 6; S = Image.new("RGB", (300 * cols, 450 * ((len(cells) + cols - 1) // cols)), (255, 255, 255))
for k, c in enumerate(cells): S.paste(c, ((k % cols) * 300, (k // cols) * 450))
S.save(out, quality=82); print(S.size, [C["beats"][k] for k in which])
