"""One review sheet of several auras: python sheet.py out.png id id ..."""
import sys
from PIL import Image
W, H = 320, 352
ids = sys.argv[2:]
out = Image.new("RGB", (W * 4, H * len(ids)))
for r, a in enumerate(ids):
    im = Image.open(f"../preview/{a}-frames.png")
    for c, (sx, sy) in enumerate(((0, 0), (2, 0), (1, 1), (3, 1))):
        out.paste(im.crop((sx * W, sy * H, sx * W + W, sy * H + H)), (c * W, r * H))
out.save(sys.argv[1])
