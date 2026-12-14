"""
Home Dojo v3: finish the moving-part sprites and make the previews (Claude Code, Dec 12, 2026).

    python incoming-art/claude-home-dojo-v3/source/pack_home_dojo_v3.py [--before <screenshot>]

1. dojo3-leaves: the rendered leaf silhouettes become a soft warm shadow (about 30 %), kept only where the shoji paper
   shows (the dojo3-pmask helper render, which is then deleted from sprites/ and static.json).
2. dojo3-door-light: the rendered patch becomes warm sunlight that fades from the door into the room.
3. preview/: after-full.png, after.png (the game's 844 x 390 framing at the spawn spot), after-backwall.png (the same
   framing walked up to the back wall), after-decorated*.png (starter gifts and a few earned decorations from the
   current sprites, placed by the game's anchor rules), before-after.png, after-anim.gif.

Run it once after each render (render into an empty sprites/ folder; this step rewrites the two moving sprites).
"""
import json, os, sys, argparse
from PIL import Image, ImageFilter, ImageDraw
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.normpath(os.path.join(HERE, ".."))
ART = os.path.normpath(os.path.join(V3, ".."))
SPR = os.path.join(V3, "sprites")
PRE = os.path.join(V3, "preview")
os.makedirs(PRE, exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument("--before", default=os.path.join(PRE, "before-in-game.jpg"))
A = ap.parse_args()

meta_p = os.path.join(SPR, "static.json")
META = json.load(open(meta_p))
S = META["sprites"]
BG = (20, 18, 29, 255)

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- 1. leaves -> soft shadow on the paper
if "dojo3-pmask" in S:
    lv = S["dojo3-leaves"]; fw, fh = lv["frameWidth"], lv["size"][1]; n = lv["frames"]
    sheet = np.asarray(Image.open(os.path.join(SPR, lv["files"]["leaves"])).convert("RGBA")).astype(np.float32) / 255
    mask = np.asarray(Image.open(os.path.join(SPR, S["dojo3-pmask"]["files"]["pmask"])).convert("RGBA")).astype(np.float32)[..., 3] / 255
    out = np.zeros_like(sheet)
    col = np.array(rgb("#8f6434"), np.float32) / 255
    for f in range(n):
        a = sheet[:, f * fw:(f + 1) * fw, 3]
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
        out[:, f * fw:(f + 1) * fw, 3] = a * mask * 0.5
        out[:, f * fw:(f + 1) * fw, :3] = col
    Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(os.path.join(SPR, lv["files"]["leaves"]))
    os.remove(os.path.join(SPR, S["dojo3-pmask"]["files"]["pmask"]))
    del S["dojo3-pmask"]
    # ---------------------------------------------------------------- 2. door light -> warm sunlight fading into the room
    dl = S["dojo3-door-light"]; fw, fh = dl["frameWidth"], dl["size"][1]; n = dl["frames"]
    sheet = np.asarray(Image.open(os.path.join(SPR, dl["files"]["doorlight"])).convert("RGBA")).astype(np.float32) / 255
    out = np.zeros_like(sheet)
    ys = np.linspace(0, 1, fh, dtype=np.float32)[:, None]               # 0 at the top (into the room), 1 at the door
    fade = np.clip((ys - 0.02) / 0.75, 0, 1) ** 1.2
    for f in range(n):
        a = sheet[:, f * fw:(f + 1) * fw, 3]
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255
        out[:, f * fw:(f + 1) * fw, 3] = a * fade * 0.42
        out[:, f * fw:(f + 1) * fw, :3] = np.array(rgb("#ffe3a6"), np.float32) / 255
    Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(os.path.join(SPR, dl["files"]["doorlight"]))
    json.dump(META, open(meta_p, "w"), indent=2)
    print("packed leaves and door light")

# ---------------------------------------------------------------- 3. previews
PPT = 80
ROOM = S["room"]; RW, RH = ROOM["size"]; OX, OY = ROOM["anchorPx"]       # tile (0,0) in the room picture

def frame_of(folder, s, layer, f=0):
    im = Image.open(os.path.join(folder, s["files"][layer])).convert("RGBA")
    if s.get("frames", 1) > 1:
        fw = s.get("frameWidth", s["size"][0]); im = im.crop((f * fw, 0, (f + 1) * fw, im.height))
    return im

def paste(canvas, folder, s, x, y, f=0):
    """put sprite s (all layers) with its anchorPx on room-picture pixel (x, y)"""
    ax, ay = s["anchorPx"]
    for layer in s["layers"]:
        canvas.alpha_composite(frame_of(folder, s, layer, f), (int(round(x - ax)), int(round(y - ay))))

def find(folder, name):
    return json.load(open(os.path.join(folder, "static.json")))["sprites"][name]

HD = os.path.join(ART, "home-dojo", "sprites"); T1 = os.path.join(ART, "decor-tier1-a6", "sprites")
V2 = os.path.join(ART, "claude-decor-v2", "sprites"); ST = os.path.join(ART, "claude-dojo-v2", "sprites")
# (folder, id, col, row, width, height, place) - 0-based like the game; starter spots from content/dojo/home-dojo.json
DECOR = [
    (HD, "training-mat", 6, 3, 2, 2, "floor"), (HD, "weapon-rack", 1, 1, 2, 1, "floor"), (HD, "dojo-banner", 4, 0, 1, 1, "wall"),
    (HD, "calligraphy-scroll", 2, 0, 1, 1, "wall"), (V2, "decor-v2-mountain-painting", 5, 0, 1, 1, "wall"),
    (T1, "decor-a6-class-scroll-bow", 9, 0, 1, 1, "wall"), (T1, "decor-a6-folding-screen", 9, 1, 2, 1, "floor"),
    (V2, "decor-v2-grand-bonsai", 2, 5, 1, 1, "floor"), (HD, "stone-lantern", 11, 6, 1, 1, "floor"),
    (V2, "decor-v2-lucky-cat", 4, 6, 1, 1, "floor"),
]
STATION = (13, 3)

def room_picture(frame=0, decor=False, moving=True):
    c = Image.new("RGBA", (RW, RH), BG)
    c.alpha_composite(frame_of(SPR, ROOM, "floor"))
    c.alpha_composite(frame_of(SPR, ROOM, "notice-board"))
    if moving:
        for nm in ("dojo3-door-light", "dojo3-leaves"):
            paste(c, SPR, S[nm], OX, OY, frame)
    stand = []
    if decor:
        for folder, nm, col, row, w, h, place in DECOR:
            s = find(folder, nm)
            x, y = OX + (col + w / 2) * PPT, OY + (row + h) * PPT
            if place == "wall" or nm.endswith("mat"):
                paste(c, folder, s, x, y)
            else:
                stand.append((row + h, folder, s, x, y))
    stand.append((STATION[1], ST, find(ST, "training-station"), OX + STATION[0] * PPT, OY + STATION[1] * PPT))
    for _, folder, s, x, y in sorted(stand, key=lambda t: t[0]):
        paste(c, folder, s, x, y)
    c.alpha_composite(frame_of(SPR, ROOM, "wall-front"))
    return c

# the game's framing (DojoScene.layout/updateCamera): 844 x 390, 48 px tiles x zoom (390-48)/(7.6*48) -> 45 px per tile
GW, GH, TOPBAR = 844, 390, 48
TPX = (GH - TOPBAR) / 7.6
def game_view(pic, cam_y):
    s = TPX / PPT
    view_h = GH / TPX
    lo, hi = view_h / 2 - TOPBAR / TPX, 10 - view_h / 2
    cy = max(lo, min(hi, cam_y))
    offx, offy = GW / 2 - 7.5 * TPX, GH / 2 - cy * TPX
    small = pic.resize((round(RW * s), round(RH * s)), Image.LANCZOS)
    v = Image.new("RGBA", (GW, GH), BG)
    v.alpha_composite(small, (round(offx - OX * s), round(offy - OY * s)))
    return v

def label(im, text):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 7 * len(text), 18), fill=(20, 18, 28)); d.text((5, 3), text, fill=(255, 246, 224))
    return im

full = room_picture(0)
full.save(os.path.join(PRE, "after-full.png"))
after = game_view(full, 8.5); after.save(os.path.join(PRE, "after.png"))
game_view(full, 1.5).save(os.path.join(PRE, "after-backwall.png"))
dec = room_picture(0, decor=True)
dec.save(os.path.join(PRE, "after-decorated-full.png"))
game_view(dec, 8.5).save(os.path.join(PRE, "after-decorated.png"))
game_view(dec, 1.5).save(os.path.join(PRE, "after-decorated-backwall.png"))
if os.path.exists(A.before):
    b = Image.open(A.before).convert("RGBA").resize((GW, GH), Image.LANCZOS)
    ba = Image.new("RGBA", (GW, GH * 2 + 8), BG)
    ba.alpha_composite(label(b, "BEFORE (in game today)"), (0, 0))
    ba.alpha_composite(label(after.copy(), "AFTER (same framing, no code light or UI)"), (0, GH + 8))
    ba.save(os.path.join(PRE, "before-after.png"))
# the moving parts: the whole room at the game's size, looping
n = S["dojo3-leaves"]["frames"]
frames = [room_picture(f).resize((round(RW * TPX / PPT), round(RH * TPX / PPT)), Image.LANCZOS).convert("RGB") for f in range(n)]
frames[0].save(os.path.join(PRE, "after-anim.gif"), save_all=True, append_images=frames[1:], duration=1000 // S["dojo3-leaves"]["fps"], loop=0)
# a close-up of the leaves on the paper, 2x
crop = (60, 0, 620, 120)
zs = [room_picture(f).crop(crop).resize(((crop[2] - crop[0]) * 2, (crop[3] - crop[1]) * 2), Image.LANCZOS).convert("RGB") for f in range(n)]
zs[0].save(os.path.join(PRE, "after-anim-wall-2x.gif"), save_all=True, append_images=zs[1:], duration=1000 // S["dojo3-leaves"]["fps"], loop=0)
print("previews in", PRE)
