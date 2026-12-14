"""Preview sheets + GIF for batch B8: python make_preview.py"""
import json, os
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP, PV = os.path.join(H, "sprites"), os.path.join(H, "preview")
J = json.load(open(os.path.join(SP, "static.json")))["sprites"]
def frames(k):
    s = J[k]; im = None
    for ln, fn in s["files"].items():          # stack the layers; shadow layers at 25% alpha
        L = Image.open(os.path.join(SP, fn)).convert("RGBA")
        if "shadow" in ln: L.putalpha(L.getchannel("A").point(lambda a: a // 4))
        im = L if im is None else Image.alpha_composite(im, L)
    n = s.get("frames", 1) or 1; w = im.width // n
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]
stills = [k for k in J if (J[k].get("frames") or 1) == 1]
anims = [k for k in J if (J[k].get("frames") or 1) > 1]
cell = 150
for bg, name in (((34, 29, 46), "dark"), ((244, 236, 220), "light")):
    sheet = Image.new("RGBA", (cell * len(stills), cell + 60), bg + (255,)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(stills):
        f = frames(k)[0]; sheet.alpha_composite(f, (i * cell + (cell - 128) // 2, 10))
        for j, sz in enumerate((64, 32)):
            sheet.alpha_composite(f.resize((sz, sz), Image.LANCZOS), (i * cell + 14 + j * 74, cell + (64 - sz) // 2 - 6))
        d.text((i * cell + 6, cell - 10), k, fill=(200, 200, 200) if name == "dark" else (60, 50, 40))
    sheet.save(os.path.join(PV, f"b8-props-{name}.png"))
# the badge wall as the Street House shows it (64 px badges on the dark card)
wall = Image.new("RGBA", (460, 170), (36, 30, 52, 255)); d = ImageDraw.Draw(wall)
for i, (k, lab) in enumerate((("badge-none", "Not yet"), ("badge-earned", "Earned"), ("badge-gold", "Gold"), ("badge-earned", "Earned"), ("badge-none", "Not yet"))):
    x = 30 + i * 86; wall.alpha_composite(frames(k)[0].resize((64, 64), Image.LANCZOS), (x, 40)); d.text((x + 10, 112), lab, fill=(255, 209, 102) if k == "badge-gold" else (207, 216, 255))
wall.save(os.path.join(PV, "b8-badge-wall.png"))
fs = {k: frames(k) for k in anims}; n = 24; out = []
for t in range(n):
    im = Image.new("RGBA", (160 * len(anims), 160), (34, 29, 46, 255))
    for i, k in enumerate(anims): im.alpha_composite(fs[k][t % len(fs[k])].resize((150, 150), Image.LANCZOS), (i * 160 + 5, 5))
    out.append(im.convert("P", palette=Image.ADAPTIVE))
out[0].save(os.path.join(PV, "b8-animations.gif"), save_all=True, append_images=out[1:], duration=83, loop=0, disposal=2)
strip = Image.new("RGBA", (130 * 12, 135 * len(anims)), (34, 29, 46, 255))
for r, k in enumerate(anims):
    for c, f in enumerate(fs[k]): strip.alpha_composite(f, (c * 130, r * 135))
strip.save(os.path.join(PV, "b8-animation-frames.png"))
print("ok", stills, anims)
