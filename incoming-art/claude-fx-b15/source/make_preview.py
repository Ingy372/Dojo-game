"""B15 previews (dark + light contact sheets and GIFs of the loops): python make_preview.py (after finish.py)."""
import json, os
from PIL import Image, ImageDraw
from preview_kit import *
J = json.load(open(os.path.join(SP, "static.json")))["sprites"]
CAT = json.load(open(os.path.join(ROOT, "content", "shop", "catalog.json"), encoding="utf8"))
AUR = [(it["id"], it["name"]) for it in CAT["items"] if "aura" in it]
FXC = {}
for it in CAT["items"]:
    if "fx" in it: FXC.setdefault(it["fx"]["shape"], it["fx"]["colors"])
FXC.setdefault("spark", ["#ffe14a", "#8fd8ff"])
def hx(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def tint(im, c):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: v * c[0] // 255), g.point(lambda v: v * c[1] // 255), b.point(lambda v: v * c[2] // 255), a))
def gif(frames, path, ms):
    fr = [f.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255) for f in frames]
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=ms, loop=0, disposal=2)

# ---------------------------------------------------------------- auras
def aura_frames(aid):
    e = J[aid]; n = e["frames"]
    return strip(os.path.join(SP, e["files"]["back"]), n), strip(os.path.join(SP, e["files"]["front"]), n)
AF = {a: aura_frames(a) for a, _ in AUR}
FLOOR = {"dark": DARK, "light": LIGHT}
def aura_cell(aid, f, bg, scale=1.0):
    b, fr = AF[aid]; c = Image.new("RGBA", (256, 256), bg + (255,))
    c.alpha_composite(b[f % len(b)]); c.alpha_composite(hero(f // 2), (128 - 96, 216 - 205))   # hero feet on the aura's feet point
    c.alpha_composite(fr[f % len(fr)])
    return c if scale == 1 else c.resize((int(256 * scale), int(256 * scale)), Image.LANCZOS)
for name, bg in FLOOR.items():
    sheet = Image.new("RGBA", (5 * 360, 2 * 300 + 40), bg + (255,)); d = ImageDraw.Draw(sheet)
    label(d, (8, 6), "B15 hero auras (back layer, hero, front layer) - 1:1 at 120 px per tile (frame 256 x 256, outlined), and at phone size beside each", bg, True)
    for i, (aid, nm) in enumerate(AUR):
        x, y = (i % 5) * 360, 34 + (i // 5) * 300
        sheet.alpha_composite(aura_cell(aid, 0, bg), (x + 6, y)); label(d, (x + 10, y + 262), nm, bg, True)
        d.rectangle((x + 5, y - 1, x + 6 + 256, y + 256), outline=(90, 84, 110) if bg == DARK else (190, 176, 150))
        sheet.alpha_composite(aura_cell(aid, 6, bg, 0.34), (x + 270, y + 160))
    sheet.save(os.path.join(PV, f"auras-{name}.png"))
    frames = []
    for f in range(20):
        im = Image.new("RGBA", (5 * 192, 2 * 192), bg + (255,))
        for i, (aid, nm) in enumerate(AUR): im.alpha_composite(aura_cell(aid, f, bg, 0.75), ((i % 5) * 192, (i // 5) * 192))
        frames.append(im)
    gif(frames, os.path.join(PV, f"auras-{name}.gif"), 100)

# ---------------------------------------------------------------- fx shapes
e = J["fx-shapes"]; sheet_im = Image.open(os.path.join(SP, e["file"])).convert("RGBA"); n = e["frames"]
rows = e["rows"]
def fxf(k, f): r = rows[k]; return sheet_im.crop((f * 64, r * 64, f * 64 + 64, r * 64 + 64))
for name, bg in FLOOR.items():
    W = 16 * 110; sheet = Image.new("RGBA", (W, 330), bg + (255,)); d = ImageDraw.Draw(sheet)
    label(d, (8, 6), "B15 effect shapes: white (as delivered), tinted with a shop recipe's colours, and at game size", bg, True)
    for i, k in enumerate(rows):
        x = i * 110 + 6; cols = [hx(c) for c in FXC.get(k, ["#ffffff"])]
        sheet.alpha_composite(fxf(k, 0).resize((96, 96), Image.LANCZOS), (x, 30))
        sheet.alpha_composite(tint(fxf(k, 0), cols[0]).resize((96, 96), Image.LANCZOS), (x, 130))
        for j, c in enumerate(cols[:3]): sheet.alpha_composite(tint(fxf(k, 2 * j + 1), c).resize((28, 28), Image.LANCZOS), (x + j * 32, 236))
        label(d, (x + 4, 280), k, bg, True)
    sheet.save(os.path.join(PV, f"fx-shapes-{name}.png"))
frames = []
for f in range(n * 3):
    im = Image.new("RGBA", (8 * 100, 2 * 100), DARK + (255,))
    for i, k in enumerate(rows):
        c = hx(FXC.get(k, ["#ffffff"])[0]); im.alpha_composite(tint(fxf(k, f % n), c).resize((96, 96), Image.LANCZOS), ((i % 8) * 100 + 2, (i // 8) * 100 + 2))
    frames.append(im)
gif(frames, os.path.join(PV, "fx-shapes.gif"), 83)

# ---------------------------------------------------------------- icons
def still(k, two=False): return Image.open(os.path.join(SP, J[k]["files"]["2x" if two else "1x"])).convert("RGBA").crop((0, 0, 256 if two else 128, 256 if two else 128))
OLD = os.path.join(ROOT, "incoming-art", "icons-slots", "sprites")
for name, bg in FLOOR.items():
    sheet = Image.new("RGBA", (1400, 700), bg + (255,)); d = ImageDraw.Draw(sheet)
    label(d, (8, 6), "Seal slot pictures: the drawn set (left of the bar) and the three new modelled ones; 128 px and 48 px", bg, True)
    x = 8
    for k in ("counter", "guard", "disarm", "lock"):
        im = Image.open(os.path.join(OLD, k + ".png")).convert("RGBA"); sheet.alpha_composite(im, (x, 30)); sheet.alpha_composite(im.resize((48, 48), Image.LANCZOS), (x + 40, 164)); label(d, (x + 30, 216), k, bg); x += 136
    d.rectangle((x, 30, x + 3, 230), fill=(150, 140, 130)); x += 14
    for k in ("slot-escape", "slot-throw", "slot-advancing", "style-stance", "style-virtue"):
        im = still(k); sheet.alpha_composite(im, (x, 30)); sheet.alpha_composite(im.resize((48, 48), Image.LANCZOS), (x + 40, 164)); label(d, (x + 20, 216), k, bg, True); x += 136
    label(d, (8, 250), "Seal medallion stages 1-4 with a family picture on top (the Counter picture at 1.6 x r) and the shine frame 3", bg, True)
    icon = Image.open(os.path.join(OLD, "counter@2x.png")).convert("RGBA").resize((141, 141), Image.LANCZOS)
    sh = strip(os.path.join(SP, J["seal-medallion-shine"]["files"]["2x"]), 16)
    for s in range(1, 5):
        md = strip(os.path.join(SP, J[f"seal-medallion-{s}"]["files"]["2x"]), 16)
        for j, f in enumerate((0, 3)):
            c = md[f].copy(); c.alpha_composite(icon, (58, 58))
            if f: c.alpha_composite(sh[f])
            sheet.alpha_composite(c.resize((128, 128), Image.LANCZOS), (8 + (s - 1) * 300 + j * 136, 276))
        label(d, (8 + (s - 1) * 300, 410), f"stage {s}", bg, True)
    label(d, (8, 450), "Elite rank star: 12 px (1x) and 24 px (@2x), over a health bar (1-3 stars), and 4x zoom", bg, True)
    st1, st2 = Image.open(os.path.join(SP, "elite-star.png")).convert("RGBA"), Image.open(os.path.join(SP, "elite-star@2x.png")).convert("RGBA")
    for j, (st, sc) in enumerate(((st1, 1), (st2, 2))):
        x0, y0 = 20 + j * 260, 500
        d.rectangle((x0, y0 + 14 * sc, x0 + 80 * sc, y0 + 22 * sc), fill=(0, 0, 0)); d.rectangle((x0 + 2 * sc, y0 + 16 * sc, x0 + 60 * sc, y0 + 20 * sc), fill=(230, 80, 60))
        for k in range(3): sheet.alpha_composite(st, (x0 + 40 * sc - 18 * sc + k * 12 * sc - st.width // 2 + 6 * sc, y0))
    sheet.alpha_composite(st2.resize((96, 96), Image.NEAREST), (600, 480)); sheet.alpha_composite(st1.resize((96, 96), Image.NEAREST), (720, 480))
    sheet.save(os.path.join(PV, f"icons-{name}.png"))
frames = []
for f in range(16):
    im = Image.new("RGBA", (4 * 140, 140), DARK + (255,))
    for s in range(1, 5):
        md = strip(os.path.join(SP, J[f"seal-medallion-{s}"]["files"]["1x"]), 16)[f].copy()
        md.alpha_composite(icon.resize((70, 70), Image.LANCZOS), (29, 29)); md.alpha_composite(strip(os.path.join(SP, J["seal-medallion-shine"]["files"]["1x"]), 16)[f])
        im.alpha_composite(md, ((s - 1) * 140 + 6, 6))
    frames.append(im)
gif(frames, os.path.join(PV, "seal-medallion.gif"), 83)
print("previews written to", PV)
