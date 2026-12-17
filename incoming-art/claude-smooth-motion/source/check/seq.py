import sys, os
from PIL import Image, ImageDraw
st, out, a, b, step = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); view = sys.argv[6] if len(sys.argv) > 6 else "SW"
cells = []
for f in range(a, b + 1, step):
    im = Image.open(os.path.join(st, "%s__%s__%02d.png" % (os.path.basename(st)[:-3], view, f))).convert("RGBA"); bg = Image.new("RGBA", im.size, (235, 235, 235, 255)); bg.alpha_composite(im); w, h = bg.size
    im = bg.convert("RGB").crop((int(w * 0.2), int(h * 0.1), int(w * 0.8), int(h * 0.95))).resize((180, 255)); ImageDraw.Draw(im).text((3, 2), str(f), fill=(0, 0, 0)); cells.append(im)
cols = 10; S = Image.new("RGB", (180 * cols, 255 * ((len(cells) + cols - 1) // cols)), (255, 255, 255))
for k, c in enumerate(cells): S.paste(c, ((k % cols) * 180, (k // cols) * 255))
S.save(out, quality=80); print(S.size)
