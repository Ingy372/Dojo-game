"""Quick contact check for paired moves: overlays a hero still (facing E) and a partner still (facing W) from
quick_stills.py output, the partner PARTNER_DISTANCE tiles ahead (160 px per tile at quick-still size).

    python pair_check.py <stills dir> <out.png> hero_anim:frame:partner_anim:frame[:slide] ...
(slide = tiles the partner is moved towards the hero, e.g. for the floor moves)
"""
import sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
PX, DIST = 160, 0.9
cells = []
for spec in sys.argv[3:]:
    p = spec.split(":")
    ha, hf, pa, pf = p[0], int(p[1]), p[2], int(p[3])
    slide = float(p[4]) if len(p) > 4 else 0.0
    h = Image.open(os.path.join(src, f"{ha}__E__{hf:02d}.png")).convert("RGBA")
    q = Image.open(os.path.join(src, f"{pa}__W__{pf:02d}.png")).convert("RGBA")
    off = int(round((DIST - slide) * PX))
    c = Image.new("RGBA", (h.width + off, h.height), (226, 214, 190, 255))
    c.alpha_composite(q, (off, 0)); c.alpha_composite(h, (0, 0))
    ImageDraw.Draw(c).text((6, 6), f"{ha} {hf} + {pa} {pf}" + (f" (slide {slide})" if slide else ""), fill=(30, 20, 40, 255))
    cells.append(c)
W = max(c.width for c in cells); cols = 3; rows = (len(cells) + cols - 1) // cols
sheet = Image.new("RGB", (W * cols, cells[0].height * rows), (245, 240, 230))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * W, (i // cols) * c.height), c)
sheet.save(out); print("saved", out)
