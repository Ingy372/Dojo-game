"""Packs the title layers (renders/*.png from build_title.py) for the game: each layer is cropped to what it shows
and saved as WebP in assets/art/title-alive/, with title-alive.json saying where each crop sits in the full picture.

    python pack_title.py [--quality 88]
"""
import argparse, json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "renders")
DST = os.path.join(HERE, "..", "..", "..", "assets", "art", "title-alive")
ORDER = ["far", "cloud0", "cloud1", "cloud2", "mid", "mid-glow", "tower", "tower-glow", "near", "near-glow", "treeL", "treeR"]

ap = argparse.ArgumentParser(); ap.add_argument("--quality", type=int, default=88)
A = ap.parse_args()
os.makedirs(DST, exist_ok=True)
meta = json.load(open(os.path.join(SRC, "title_meta.json")))
layers = {}
total = 0
# Whatever of the far layers sits below the valley's top edge is always covered by the valley: cut it off.
mid_a = Image.open(os.path.join(SRC, "mid.png")).getchannel("A")
cover = next(y for y in range(mid_a.height) if mid_a.crop((0, y, mid_a.width, y + 1)).getextrema()[0] == 255)
for name in ORDER:
    im = Image.open(os.path.join(SRC, f"{name}.png")).convert("RGBA")
    if name in ("far",): im = im.crop((0, 0, im.width, cover + 4))
    box = im.getchannel("A").point(lambda a: 255 if a > 2 else 0).getbbox()
    if not box: continue
    pad = 2
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
    crop = im.crop(box)
    path = os.path.join(DST, f"{name}.webp")
    crop.save(path, "WEBP", quality=A.quality, method=6, alpha_quality=90)
    size = os.path.getsize(path); total += size
    layers[name] = {"file": f"title-alive/{name}.webp", "x": box[0], "y": box[1], "w": crop.width, "h": crop.height}
    print(f"{name:11s} {crop.width:5d} x {crop.height:4d}  {size / 1024:6.0f} KB  memory {crop.width * crop.height * 4 / 1e6:5.1f} MB")
meta["layers"] = layers
json.dump(meta, open(os.path.join(DST, "title-alive.json"), "w"), indent=1)
mem = sum(l["w"] * l["h"] * 4 for l in layers.values()) / 1e6
print(f"total {total / 1024:.0f} KB download, {mem:.1f} MB phone memory")
