"""Preview sheets + GIFs for batch B13: python make_preview.py (after render.sh rendered sprites/ and sprites-2x/)."""
import json, os
from PIL import Image, ImageDraw, ImageChops
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PV = os.path.join(H, "preview")
TINTS = {"yellow": (255, 216, 74), "sky": (122, 184, 255), "pink": (255, 156, 207), "white": (255, 255, 255)}

def load(folder, k, tint=None):
    J = json.load(open(os.path.join(H, folder, "static.json")))["sprites"]; s = J[k]; im = None
    for ln, fn in s["files"].items():
        L = Image.open(os.path.join(H, folder, fn)).convert("RGBA")
        if tint and ln.endswith("wings"):         # Phaser tint = multiply
            rgb = ImageChops.multiply(L.convert("RGB"), Image.new("RGB", L.size, tint)); rgb.putalpha(L.getchannel("A")); L = rgb
        im = L if im is None else Image.alpha_composite(im, L)
    n = s.get("frames", 1) or 1; w = im.width // n
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]

rows = [("bird-hop", None), ("bird-fly", None)] + [("butterfly-fly", t) for t in TINTS]
for bg, name in (((34, 29, 46), "dark"), ((244, 236, 220), "light"), ((118, 168, 98), "grass")):
    seqs = [load("sprites-2x", k, TINTS.get(t)) for k, t in rows]
    small = [load("sprites", k, TINTS.get(t)) for k, t in rows]
    cw = max(f.width for s in seqs for f in s) * 2 + 8; ch = max(f.height for s in seqs for f in s) * 2 + 8
    sheet = Image.new("RGBA", (cw * 8 + 230, sum(max(f.height for f in s) * 2 + 18 for s in seqs) + 300), bg + (255,)); d = ImageDraw.Draw(sheet)
    y = 6
    for (k, t), seq, sm in zip(rows, seqs, small):
        h = max(f.height for f in seq) * 2
        d.text((6, y + 4), k + (f" ({t} tint)" if t else ""), fill=(220, 220, 220) if name != "light" else (60, 50, 40))
        for i, f in enumerate(seq): sheet.alpha_composite(f.resize((f.width * 2, f.height * 2), Image.NEAREST), (150 + i * cw, y))
        for i, f in enumerate(sm[:3]): sheet.alpha_composite(f, (6 + i * 44, y + 24))      # true game size (80 px per tile)
        y += h + 18
    badge = Image.open(os.path.join(H, "sprites-2x", "sensei-badge.png")); sheet.alpha_composite(badge, (150, y + 10))
    b1 = Image.open(os.path.join(H, "sprites", "sensei-badge.png")); sheet.alpha_composite(b1, (430, y + 74))
    sheet.alpha_composite(b1.resize((52, 52), Image.LANCZOS), (580, y + 112))
    d.text((6, y + 14), "sensei-badge", fill=(220, 220, 220) if name != "light" else (60, 50, 40))
    d.text((580, y + 170), "Sensei", fill=(255, 209, 102))
    sheet.save(os.path.join(PV, f"b13-town-life-{name}.png"))

# GIFs (2x art, shown twice as big), each at its own fps
def gif(name, seqs, fps, bg=(118, 168, 98)):
    W = sum(s[0].width * 2 + 20 for s in seqs); Hh = max(s[0].height * 2 for s in seqs) + 20; out = []
    n = max(len(s) for s in seqs) * 4
    for t in range(n):
        im = Image.new("RGBA", (W, Hh), bg + (255,)); x = 10
        for s in seqs:
            f = s[t % len(s)]; im.alpha_composite(f.resize((f.width * 2, f.height * 2), Image.NEAREST), (x, 10)); x += f.width * 2 + 20
        out.append(im.convert("P", palette=Image.ADAPTIVE))
    out[0].save(os.path.join(PV, name), save_all=True, append_images=out[1:], duration=round(1000 / fps), loop=0, disposal=2)
gif("b13-bird-hop.gif", [load("sprites-2x", "bird-hop")], 12)
gif("b13-bird-fly.gif", [load("sprites-2x", "bird-fly")], 16)
gif("b13-butterflies.gif", [load("sprites-2x", "butterfly-fly", TINTS[t]) for t in ("yellow", "sky", "pink")], 16)
idle = load("sprites-2x", "sensei-badge-idle")
gif("b13-sensei-badge-idle.gif", [[f.resize((128, 128), Image.LANCZOS) for f in idle]], 6, bg=(28, 24, 38))
print("ok")
