"""Contact sheet of a pet's sheet: python contact.py <sheet.png> <frame px> <out.png> [frames per row list]"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGBA"); S = int(sys.argv[2]); cols = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [0]
rows = im.height // S
out = Image.new("RGBA", (S * len(cols), S * rows), (112, 150, 96, 255))
for r in range(rows):
    for c, f in enumerate(cols):
        out.alpha_composite(im.crop((f * S, r * S, f * S + S, r * S + S)), (c * S, r * S))
out.convert("RGB").save(sys.argv[3])
