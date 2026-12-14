"""Preview sheet + GIFs for batch B1: python make_preview.py (from this folder's parent)."""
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
cell = 150
for bg, name in (((34, 29, 46), "dark"), ((244, 236, 220), "light")):
    sheet = Image.new("RGBA", (cell * len(stills), cell + 60), bg + (255,)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(stills):
        f = frames(k)[0]; sheet.alpha_composite(f, (i * cell + (cell - 128) // 2, 10))
        small = f.resize((48, 48), Image.LANCZOS); sheet.alpha_composite(small, (i * cell + 51, cell))
        d.text((i * cell + 6, cell - 10), k, fill=(200, 200, 200) if name == "dark" else (60, 50, 40))
    sheet.save(os.path.join(PV, f"b1-icons-{name}.png"))
# one GIF with all animations side by side, 12 fps
fs = {k: frames(k) for k in anims}; n = max(len(v) for v in fs.values()) * 2
out = []
for t in range(n):
    im = Image.new("RGBA", (160 * len(anims), 160), (34, 29, 46, 255))
    for i, k in enumerate(anims):
        seq = fs[k]; f = seq[t % len(seq)] if J[k].get("loop") else seq[min(t, len(seq) - 1)]
        im.alpha_composite(f.resize((150, 150), Image.LANCZOS), (i * 160 + 5, 5))
    out.append(im.convert("P", palette=Image.ADAPTIVE))
out[0].save(os.path.join(PV, "b1-animations.gif"), save_all=True, append_images=out[1:], duration=83, loop=0, disposal=2)
print("ok", stills, anims)
