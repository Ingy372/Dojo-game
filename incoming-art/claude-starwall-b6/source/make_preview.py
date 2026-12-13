"""Preview sheets + GIFs for batch B6: python incoming-art/claude-starwall-b6/source/make_preview.py"""
import json, os, random
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP, PV = os.path.join(H, "sprites"), os.path.join(H, "preview")
os.makedirs(PV, exist_ok=True)
J = json.load(open(os.path.join(SP, "static.json")))["sprites"]
DARK = (18, 12, 8)

def frames(k):
    s = J[k]; im = Image.open(os.path.join(SP, list(s["files"].values())[0])).convert("RGBA"); n = s.get("frames", 1) or 1; w = s["size"][0]
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]

# 1. a mock of the game screen on a landscape phone (844 x 390), drawn at 2x like a phone screen
SC = 2; W, Hh = 844 * SC, 390 * SC
top, bottom = 84 * SC, Hh - 50 * SC
side = max(16 * SC, (W - (bottom - top) * 2.6) / 2)
x0, x1, y0, y1 = side, W - side, top, bottom
im = Image.new("RGBA", (W, Hh), DARK + (255,)); d = ImageDraw.Draw(im)
wall = frames("wall")[0]; ir = J["wall"]["info"]["innerRectPx"]
kx, ky = (x1 - x0) / ir[2], (y1 - y0) / ir[3]
wim = wall.resize((round(wall.width * kx), round(wall.height * ky)), Image.LANCZOS)
im.alpha_composite(wim, (round(x0 - ir[0] * kx), round(y0 - ir[1] * ky)))
cw, ch = (x1 - x0) / 6, (y1 - y0) / 2; s = min(cw * 0.78, ch * 0.62)
states = ["idle"] * 12; states[3] = "lit"; states[8] = "gold"
rnd = random.Random(3)
star = frames("star")[0]
for r in range(2):
    for c in range(6):
        x = x0 + cw * (c + 0.5); y = y0 + ch * (r + 0.55)
        t = frames(f"target-{states[r * 6 + c]}")[0]; k = s / 128
        ti = t.resize((round(t.width * k), round(t.height * k)), Image.LANCZOS)
        if states[r * 6 + c] != "idle":
            col = (255, 209, 102) if states[r * 6 + c] == "gold" else (255, 255, 255)
            d.ellipse((x - s * 0.78, y - s * 0.78, x + s * 0.78, y + s * 0.78), outline=col + (230,), width=5 * SC // 2)
        im.alpha_composite(ti, (round(x - ti.width / 2), round(y - ti.height / 2)))
        if r * 6 + c in (1, 3, 10):
            st = star.rotate(rnd.uniform(0, 90), Image.BICUBIC).resize((24 * SC, 24 * SC), Image.LANCZOS)
            im.alpha_composite(st, (round(x - 12 * SC + rnd.uniform(-6, 6)), round(y + s * 0.62 * 0.15 * 0 - 12 * SC + s * 0.1)))
d.text((12, 12), "Star Wall mock (phone 844 x 390 at 2x): wall stretched to the code's rect, targets at size s, lit + gold rings stay code", fill=(220, 220, 220))
im.save(os.path.join(PV, "b6-starwall-mock.png"))

# 2. sheet of the stills at full size and at game size
stills = ["target-idle", "target-lit", "target-gold", "star"]
sheet = Image.new("RGBA", (len(stills) * 190 + 10, 260), (90, 62, 34, 255)); d = ImageDraw.Draw(sheet)
for i, k in enumerate(stills):
    f = frames(k)[0]; sheet.alpha_composite(f, (10 + i * 190, 8))
    g = f.resize((64, 64) if k != "star" else (32, 32), Image.LANCZOS); sheet.alpha_composite(g, (10 + i * 190 + 160 - g.width, 175))
    d.text((10 + i * 190, 242), k, fill=(250, 240, 220))
sheet.save(os.path.join(PV, "b6-sprites.png"))

# 3. hit frames + GIF of the animations
hit = frames("target-hit") + frames("target-hit-gold")
st = Image.new("RGBA", (10 * 158 + 4, 2 * 158 + 4), (216, 168, 104, 255))
for i, f in enumerate(hit): st.alpha_composite(f, (4 + (i % 10) * 158, 4 + (i // 10) * 158))
st.save(os.path.join(PV, "b6-target-hit-frames.png"))
spin = frames("star-spin"); h1, h2 = frames("target-hit"), frames("target-hit-gold")
out = []
for t in range(24):
    f = Image.new("RGBA", (3 * 160 + 10, 170), (216, 168, 104, 255))
    f.alpha_composite(h1[min(t, 9)], (5, 8)); f.alpha_composite(h2[min(t, 9)], (165, 8)); f.alpha_composite(spin[t % 6], (330 + 13, 21))
    out.append(f.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255))
out[0].save(os.path.join(PV, "b6-animations.gif"), save_all=True, append_images=out[1:], duration=42, loop=0)
print("previews in", os.path.abspath(PV))
