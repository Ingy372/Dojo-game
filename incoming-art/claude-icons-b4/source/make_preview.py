"""Preview sheets + GIF for batch B4/B9/B11/B14: python make_preview.py (any folder)."""
import json, os
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP, PV = os.path.join(H, "sprites"), os.path.join(H, "preview")
J = json.load(open(os.path.join(SP, "static.json")))["sprites"]
def frames(k):
    s = J[k]; im = Image.open(os.path.join(SP, list(s["files"].values())[0])).convert("RGBA"); n = s.get("frames", 1) or 1; w = im.width // n
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]
stills = [k for k in J if (J[k].get("frames") or 1) == 1]
anims = [k for k in J if (J[k].get("frames") or 1) > 1]
cell, cols = 150, 9
rows = (len(stills) + cols - 1) // cols
for bg, name in (((34, 29, 46), "dark"), ((244, 236, 220), "light")):
    sheet = Image.new("RGBA", (cell * cols, rows * (cell + 62)), bg + (255,)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(stills):
        x0, y0 = (i % cols) * cell, (i // cols) * (cell + 62)
        f = frames(k)[0]; sheet.alpha_composite(f, (x0 + (cell - 128) // 2, y0 + 6))
        sheet.alpha_composite(f.resize((48, 48), Image.LANCZOS), (x0 + 30, y0 + cell))
        sheet.alpha_composite(f.resize((32, 32), Image.LANCZOS), (x0 + 90, y0 + cell + 8))
        d.text((x0 + 6, y0 + cell - 14), k, fill=(200, 200, 200) if name == "dark" else (60, 50, 40))
    sheet.save(os.path.join(PV, f"b4-icons-{name}.png"))
# all animations side by side, 12 fps, two loops
fs = {k: frames(k) for k in anims}; n = max(len(v) for v in fs.values()) * 2
out = []
for t in range(n):
    im = Image.new("RGBA", (140 * len(anims), 140), (34, 29, 46, 255))
    for i, k in enumerate(anims):
        seq = fs[k]; f = seq[t % len(seq)] if J[k].get("loop") else seq[min(t, len(seq) - 1)]
        im.alpha_composite(f, (i * 140 + 6, 6))
    out.append(im.convert("P", palette=Image.ADAPTIVE))
out[0].save(os.path.join(PV, "b4-animations.gif"), save_all=True, append_images=out[1:], duration=83, loop=0, disposal=2)
# every frame of every animation in one strip sheet, for checking
strip = Image.new("RGBA", (12 * 100, 100 * len(anims)), (34, 29, 46, 255))
for i, k in enumerate(anims):
    for j, f in enumerate(fs[k]): strip.alpha_composite(f.resize((100, 100), Image.LANCZOS), (j * 100, i * 100))
strip.save(os.path.join(PV, "b4-animation-frames.png"))
print("ok", len(stills), "stills,", len(anims), "animations")
