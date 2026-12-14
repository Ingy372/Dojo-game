"""Preview sheet of pieces, by set: python sheet.py <name> <set names, comma separated> -> ../preview/<name>.png"""
import sys
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = json.load(open(os.path.join(H, "sprites-2x", "static.json")))["sprites"]
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26); F2 = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19)
sets = {}
WANT = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for k, v in J.items():
    if WANT and v.get("info", {}).get("setName") not in WANT: continue
    sets.setdefault(v.get("info", {}).get("setName", "?"), []).append(k)
CW, CH, TOP = 330, 380, 56
COLS = max(len(v) for v in sets.values())
im = Image.new("RGB", (CW * COLS, (CH + TOP) * len(sets)), (176, 138, 98)); d = ImageDraw.Draw(im)
for r, (title, names) in enumerate(sets.items()):
    y0 = r * (CH + TOP); d.rectangle((0, y0, im.width, y0 + TOP - 8), fill=(120, 86, 58)); d.text((16, y0 + 8), title, font=F, fill="#fff3d8")
    for i, n in enumerate(names):
        s = Image.open(os.path.join(H, "sprites-2x", J[n]["files"][n])).convert("RGBA")
        if s.width > CW - 10: s = s.resize((CW - 10, int(s.height * (CW - 10) / s.width)), Image.LANCZOS)
        x = i * CW + (CW - s.width) // 2; y = y0 + TOP + CH - 40 - s.height
        im.paste(s, (x, y), s)
        label = n.replace("decor-v3-", "").replace("-", " ").title() + ("  (wall)" if J[n].get("place") == "wall" else "")
        d.text((i * CW + CW // 2, y0 + TOP + CH - 30), label, font=F2, fill="#2a1c12", anchor="ma")
os.makedirs(os.path.join(H, "preview"), exist_ok=True); im.save(os.path.join(H, "preview", (sys.argv[1] if len(sys.argv) > 1 else "decor-v3-batch1") + ".png")); print(im.size)
