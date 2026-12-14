"""
GIFs of the animated props (torch, banner, lantern) in place on the v2 wall and floor, and a sheet of every new
piece at 2x.   python incoming-art/claude-tower-floors-v2/source/make_prop_gifs.py
"""
import os
from PIL import Image, ImageDraw
from make_previews import Pack, V2, ART, OUT, T, font, BG

P = Pack(os.path.join(V2, "sprites", "t1"), os.path.join(ART, "tower-rooms", "sprites"))
TU = Pack(os.path.join(V2, "sprites", "tutorial"))

def wall_scene(n_cols=3, rows_floor=2):
    cv = Image.new("RGBA", (n_cols * T, (1 + rows_floor) * T + 60), BG)
    oy = 60
    for c in range(n_cols):
        for r in range(1, 1 + rows_floor): P.draw(cv, ["floor-big", "floor-big-2", "floor-quad"][(c + r) % 3], c * T, oy + r * T)
    for c in range(n_cols): P.draw(cv, ["wall-face", "wall-face-2", "wall-face-3"][c % 3], c * T, oy)
    return cv, oy

def gif(name, k, frames, fps, scene, at, scale=3, extra=None):
    out = []
    for f in range(frames):
        cv, oy = scene()
        if extra: extra(cv, oy, f)
        P.draw(cv, k, at[0], oy + at[1], frame=f)
        out.append(cv.resize((cv.width * scale, cv.height * scale), Image.LANCZOS).convert("RGB"))
    out[0].save(os.path.join(OUT, name), save_all=True, append_images=out[1:], duration=round(1000 / fps), loop=0)

if __name__ == "__main__":
    gif("anim-torch.gif", "torch", P.frames("torch"), 12, lambda: wall_scene(3, 1), (1.5 * T, T))
    gif("anim-banner.gif", "banner", P.frames("banner"), 10, lambda: wall_scene(3, 1), (1.5 * T, T))
    def lantern_scene():
        cv, oy = wall_scene(3, 2); return cv, oy
    gif("anim-lantern.gif", "lantern", P.frames("lantern"), 8, lantern_scene, (1.5 * T, 2 * T))

    # sheet of every new piece (2x), each on a little patch of its own floor
    items = [("floor-big", P), ("floor-quad", P), ("floor-worn", P), ("floor-big-2", P), ("floor-big-3", P), ("floor-quad-2", P),
             ("wall-face", P), ("wall-face-2", P), ("wall-face-3", P), ("wall-block", P), ("wall-block-2", P), ("wall-block-3", P),
             ("pillar", P), ("torch", P), ("banner", P), ("lantern", P), ("door-light", P), ("crack-a", P), ("crack-b", P),
             ("grass", TU), ("grass-flowers", TU), ("grass-2", TU), ("grass-3", TU), ("grass-4", TU),
             ("path", TU), ("path-2", TU), ("path-3", TU), ("path-edge-w", TU), ("path-edge-w-2", TU), ("path-edge-e", TU), ("path-edge-e-2", TU),
             ("hedge-face", TU), ("hedge-face-2", TU), ("hedge-face-3", TU), ("hedge-block", TU), ("hedge-block-2", TU), ("hedge-block-3", TU)]
    cw, ch = 220, 400; cols = 8
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (40, 38, 52, 255)); d = ImageDraw.Draw(sheet)
    for i, (k, pk) in enumerate(items):
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        cell = Image.new("RGBA", (cw // 2, (ch - 24) // 2), (52, 50, 66, 255))
        e = pk.s[k][1]; ax, ay = e["anchorPx"]; w, h = e["size"]
        px = (cell.width - w) / 2 + ax; py = (cell.height - h) / 2 + ay
        pk.draw(cell, k, px, py)
        sheet.alpha_composite(cell.resize((cell.width * 2, cell.height * 2), Image.LANCZOS), (x0, y0 + 24))
        d.text((x0 + 6, y0 + 4), k, font=font(14), fill=(255, 255, 255))
    sheet.convert("RGB").save(os.path.join(OUT, "pieces-sheet-2x.png"))
    print("gifs and sheet written to", OUT)
