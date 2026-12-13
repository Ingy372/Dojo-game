"""Stacks the Sensei badge passes from render_badge.py (back, portrait cut to a circle, gold rim) into the sprites:
sprites/sensei-badge.png (128 x 128), sprites/sensei-badge-idle.png (12 frames of 128 x 128, left to right, 6 fps, loop),
and the same at 256 x 256 in sprites-2x/. Writes the entries into each folder's static.json."""
import json, os
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(H, "source", "parts")
back = Image.open(os.path.join(P, "back.png")).convert("RGBA")
rim = Image.open(os.path.join(P, "rim.png")).convert("RGBA")
S = back.width
# circle mask just inside the rim (anti-aliased: drawn 4x and scaled down)
R = S / 2 * 0.9 - 0.03 / 1.0 * S   # 0.03 = the rim tube radius, 1.0 = ORTHO in render_badge.py
m = Image.new("L", (S * 4, S * 4), 0); ImageDraw.Draw(m).ellipse((S * 2 - R * 4, S * 2 - R * 4, S * 2 + R * 4, S * 2 + R * 4), fill=255)
mask = m.resize((S, S), Image.LANCZOS)
frames = []
for f in range(1, 13):
    por = Image.open(os.path.join(P, f"portrait_{f:02d}.png")).convert("RGBA")
    a = Image.composite(por.getchannel("A"), Image.new("L", por.size, 0), mask); por.putalpha(a)
    im = Image.alpha_composite(Image.alpha_composite(back, por), rim)
    frames.append(im)
for folder, size in (("sprites", 128), ("sprites-2x", 256)):
    out = os.path.join(H, folder); os.makedirs(out, exist_ok=True)
    fr = [f.resize((size, size), Image.LANCZOS) for f in frames]
    fr[0].save(os.path.join(out, "sensei-badge.png"))
    strip = Image.new("RGBA", (size * 12, size), (0, 0, 0, 0))
    for i, f in enumerate(fr): strip.alpha_composite(f, (i * size, 0))
    strip.save(os.path.join(out, "sensei-badge-idle.png"))
    jp = os.path.join(out, "static.json")
    meta = json.load(open(jp)) if os.path.exists(jp) else {"sprites": {}}
    note = ("Round Sensei portrait badge made from Jay's staff model (the Sensei pack the game already uses): head and shoulders on a "
            "sky-blue medallion with a gold rim. Replaces the code-drawn face in ui/senseiCalls.ts senseiBadge(); the 'Sensei' label under it stays text")
    meta["sprites"]["sensei-badge"] = {"size": [size, size], "files": {"sensei-badge": "sensei-badge.png"}, "anchorPx": [size / 2, size / 2],
                                       "anchorNote": "centre", "note": note}
    meta["sprites"]["sensei-badge-idle"] = {"size": [size * 12, size], "files": {"sensei-badge-idle": "sensei-badge-idle.png"}, "anchorPx": [size / 2, size / 2],
                                            "anchorNote": "centre of each frame", "frames": 12, "frameWidth": size, "fps": 6, "loop": True,
                                            "note": note + ". Idle loop: the Sensei breathes gently (the model's own npc_idle, 2 s)"}
    json.dump(meta, open(jp, "w"), indent=2)
print("badge ok", S)
