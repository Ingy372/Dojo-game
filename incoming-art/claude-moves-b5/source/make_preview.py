"""Preview sheets + GIFs for batch B5 (python make_preview.py). Also builds sprites/by-id/: one ready-made 128 x 128
picture per practicePad icon id (base icon + its direction tag), so the game can load an icon by the id it already uses."""
import json, os
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP, PV = os.path.join(H, "sprites"), os.path.join(H, "preview")
J = json.load(open(os.path.join(SP, "static.json")))["sprites"]
MAP = json.load(open(os.path.join(H, "source", "icon_map.json")))

def frames(k):
    s = J[k]; im = Image.open(os.path.join(SP, list(s["files"].values())[0])).convert("RGBA"); n = s.get("frames", 1) or 1; w = im.width // n
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]

def compose(base, tag):
    im = frames(base)[0].copy()
    if tag: im.alpha_composite(frames("tag-" + tag)[0])
    return im

BY = os.path.join(SP, "by-id"); os.makedirs(BY, exist_ok=True)
for k, v in MAP["ids"].items():
    compose(v["base"], v.get("tag")).save(os.path.join(BY, f"{k}.png"))

FAM = {"block": (47, 111, 181), "punch": (184, 67, 47), "backfist": (138, 63, 176), "spear": (138, 63, 176), "kick": (201, 122, 22), "break": (42, 138, 106), "step": (31, 127, 138)}
stills = [k for k in J if (J[k].get("frames") or 1) == 1]
anims = [k for k in J if (J[k].get("frames") or 1) > 1]
cell = 150
for bg, name in (((34, 29, 46), "dark"), ((244, 236, 220), "light")):
    cols = 7; rows = (len(stills) + cols - 1) // cols
    sheet = Image.new("RGBA", (cell * cols, (cell + 60) * rows), bg + (255,)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(stills):
        x, y = (i % cols) * cell, (i // cols) * (cell + 60)
        f = frames(k)[0]; sheet.alpha_composite(f, (x + (cell - 128) // 2, y + 10))
        for j, sz in enumerate((48, 36)):
            sheet.alpha_composite(f.resize((sz, sz), Image.LANCZOS), (x + 30 + j * 60, y + cell + (48 - sz) // 2))
        d.text((x + 6, y + cell - 10), k, fill=(200, 200, 200) if name == "dark" else (60, 50, 40))
    sheet.save(os.path.join(PV, f"b5-icons-{name}.png"))

# every practicePad id as it would sit on its step card (card colour by family, icon at ~36 px and at 2x)
ids = list(MAP["ids"].keys()); cols = 6; cw, ch = 230, 64
sheet = Image.new("RGBA", (cols * cw, ((len(ids) + cols - 1) // cols) * ch + 10), (28, 24, 38, 255)); d = ImageDraw.Draw(sheet)
for i, k in enumerate(ids):
    x, y = (i % cols) * cw + 6, (i // cols) * ch + 6
    col = FAM.get(k.split("-")[0], FAM["punch"])
    d.rounded_rectangle((x, y, x + cw - 12, y + ch - 10), 12, fill=col + (255,), outline=(255, 255, 255, 190), width=2)
    ov = Image.new("RGBA", sheet.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x + 6, y + 4, x + 52, y + 50), fill=(0, 0, 0, 64)); sheet.alpha_composite(ov)
    im = Image.open(os.path.join(BY, f"{k}.png")).resize((46, 46), Image.LANCZOS)
    sheet.alpha_composite(im, (x + 6, y + 4))
    d.text((x + 60, y + 12), k, fill=(255, 246, 224)); d.text((x + 60, y + 30), MAP["ids"][k]["base"] + (" + " + MAP["ids"][k]["tag"] if MAP["ids"][k].get("tag") else ""), fill=(255, 230, 180))
sheet.save(os.path.join(PV, "b5-step-cards.png"))

fs = {k: frames(k) for k in anims}; n = 24
out = []
for t in range(n):
    im = Image.new("RGBA", (160 * len(anims), 160), (34, 29, 46, 255))
    for i, k in enumerate(anims):
        seq = fs[k]; im.alpha_composite(seq[t % len(seq)].resize((150, 150), Image.LANCZOS), (i * 160 + 5, 5))
    out.append(im.convert("P", palette=Image.ADAPTIVE))
out[0].save(os.path.join(PV, "b5-animations.gif"), save_all=True, append_images=out[1:], duration=83, loop=0, disposal=2)
strip = Image.new("RGBA", (130 * 12, 135 * len(anims)), (34, 29, 46, 255))
for r, k in enumerate(anims):
    for c, f in enumerate(fs[k]): strip.alpha_composite(f, (c * 130, r * 135))
strip.save(os.path.join(PV, "b5-animation-frames.png"))
print("ok", len(stills), "stills", anims, len(ids), "ids")
