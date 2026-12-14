"""Preview sheets + GIFs for batch B10: python incoming-art/claude-tower-b10/source/make_preview.py"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SP, PV = os.path.join(H, "sprites"), os.path.join(H, "preview")
os.makedirs(PV, exist_ok=True)
DARK, LIGHT, FLOOR = (34, 29, 46), (244, 236, 220), (42, 37, 54)       # FLOOR = the Tower floor colour (COLORS.floorA)
RARITY = {"common": 0xd8d2c4, "uncommon": 0x5cd65c, "rare": 0x4ea3ff, "epic": 0xb46cff, "legendary": 0xffb02e}
GAME_PX = {"icons": 48, "world": 48, "gate": 48}                      # icon size / tile size in the game

def load(group):
    p = os.path.join(SP, group, "static.json")
    return json.load(open(p)) if os.path.exists(p) else None

def tint(im, hexc):
    a = np.asarray(im).astype(np.float32)
    c = np.array([(hexc >> 16) & 255, (hexc >> 8) & 255, hexc & 255], np.float32) / 255
    a[..., :3] *= c
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")

def frames(group, meta, name, tints=None, skip=()):
    s = meta["sprites"][name]; n = s.get("frames", 1) or 1; w = s["size"][0]
    out = []
    for i in range(n):
        im = Image.new("RGBA", tuple(s["size"]), (0, 0, 0, 0))
        for ln in s["layers"]:
            if ln in skip: continue
            L = Image.open(os.path.join(SP, group, s["files"][ln])).convert("RGBA").crop((i * w, 0, (i + 1) * w, s["size"][1]))
            if tints and ln in tints: L = tint(L, tints[ln])
            im.alpha_composite(L)
        out.append(im)
    return out

def sheet(group, meta, names, bg, fname, scale_note):
    ppt = meta["pixelsPerTile"]; gp = GAME_PX[group]
    cells = []
    for k in names:
        f = frames(group, meta, k)[0]
        g = gp / (f.width if group == "icons" else ppt)
        small = f.resize((max(1, round(f.width * g)), max(1, round(f.height * g))), Image.LANCZOS)
        cells.append((k, f, small))
    W = sum(max(f.width, 150) + 20 for _, f, _ in cells); Hh = max(f.height for _, f, _ in cells) + max(s.height for _, _, s in cells) + 50
    im = Image.new("RGBA", (W, Hh), bg + (255,)); d = ImageDraw.Draw(im); x = 10
    for k, f, s in cells:
        cw = max(f.width, 150)
        im.alpha_composite(f, (x + (cw - f.width) // 2, 10))
        im.alpha_composite(s, (x + (cw - s.width) // 2, Hh - s.height - 22))
        d.text((x, Hh - 16), k, fill=(210, 210, 210) if sum(bg) < 300 else (60, 50, 40))
        x += cw + 20
    d.text((6, Hh - 30 - max(s.height for _, _, s in cells)), scale_note, fill=(150, 150, 150))
    im.save(os.path.join(PV, fname)); return im

def gif(group, meta, names, fname, scale=1.0, bg=DARK, tints_for=None, pad=8):
    seqs = []
    for k in names:
        s = meta["sprites"][k]
        seq = frames(group, meta, k, tints=(tints_for or {}).get(k))
        if scale != 1: seq = [f.resize((round(f.width * scale), round(f.height * scale)), Image.LANCZOS) for f in seq]
        seqs.append((s, seq))
    n = max(len(q) for _, q in seqs); fps = max(s.get("fps", 12) for s, _ in seqs)
    total = max(n + fps // 2, 2 * n)
    W = sum(q[0].width + pad for _, q in seqs) + pad; Hh = max(q[0].height for _, q in seqs) + 2 * pad
    out = []
    for t in range(total):
        im = Image.new("RGBA", (W, Hh), bg + (255,)); x = pad
        for s, q in seqs:
            f = q[t % len(q)] if s.get("loop") else q[min(t, len(q) - 1)]
            im.alpha_composite(f, (x, pad)); x += q[0].width + pad
        out.append(im.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255))
    out[0].save(os.path.join(PV, fname), save_all=True, append_images=out[1:], duration=round(1000 / fps), loop=0)

def strip(group, meta, name, fname, scale=1.0, bg=DARK, cols=None, tints=None):
    q = frames(group, meta, name, tints=tints)
    if scale != 1: q = [f.resize((round(f.width * scale), round(f.height * scale)), Image.LANCZOS) for f in q]
    cols = cols or len(q); rows = (len(q) + cols - 1) // cols; w, h = q[0].size
    im = Image.new("RGBA", (cols * (w + 4) + 4, rows * (h + 4) + 4), bg + (255,))
    for i, f in enumerate(q): im.alpha_composite(f, (4 + (i % cols) * (w + 4), 4 + (i // cols) * (h + 4)))
    im.save(os.path.join(PV, fname))

ic = load("icons")
if ic:
    stills = [k for k, s in ic["sprites"].items() if (s.get("frames") or 1) == 1]
    for bg, nm in ((DARK, "dark"), (LIGHT, "light")):
        sheet("icons", ic, stills, bg, f"b10-icons-{nm}.png", "below: at game size (48 px)")
    gif("icons", ic, [k for k, s in ic["sprites"].items() if (s.get("frames") or 1) > 1], "b10-icons-animations.gif")
    # the badge the game puts them on: a dark disc with a cream ring, at the size the Tower shows (34 and 48 px)
    im = Image.new("RGBA", (3 * 230 + 20, 240), FLOOR + (255,)); d = ImageDraw.Draw(im)
    for i, k in enumerate(["twist-lantern", "twist-ice", "twist-bell"]):
        for j, sz in enumerate((140, 48, 34)):
            cx, cy = 20 + i * 230 + (70 if j == 0 else 170), (90 if j == 0 else 60 + j * 0 + (0 if j == 1 else 70))
            big = Image.new("RGBA", (sz * 4, sz * 4), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
            bd.ellipse((0, 0, sz * 4 - 1, sz * 4 - 1), fill=(20, 18, 28, 217), outline=(242, 233, 216, 255), width=12)
            f = frames("icons", ic, k)[0].resize((int(sz * 4 * 0.86), int(sz * 4 * 0.86)), Image.LANCZOS)
            big.alpha_composite(f, ((sz * 4 - f.width) // 2, (sz * 4 - f.height) // 2))
            big = big.resize((sz, sz), Image.LANCZOS); im.alpha_composite(big, (cx - sz // 2, cy - sz // 2))
        d.text((20 + i * 230, 220), k + " on the twist badge (140 / 48 / 34 px)", fill=(200, 200, 200))
    im.save(os.path.join(PV, "b10-twist-badges.png"))

wd = load("world")
if wd:
    ppt = wd["pixelsPerTile"]
    stills = ["spool-fly", "loot-idle", "bow-mat", "hold-ring"]
    for bg, nm in ((FLOOR, "floor"), (LIGHT, "light")):
        sheet("world", wd, stills, bg, f"b10-world-{nm}.png", f"rendered at {ppt} px per tile; below: game size (48 px per tile)")
    gif("world", wd, ["spool-fly", "loot-drop", "loot-idle"], "b10-world-animations.gif", scale=0.6, bg=FLOOR)
    # rarity versions (the cloth layer is tinted, the gold cord is not)
    seqs = [frames("world", wd, "loot-drop", tints={"loot-cloth": c}) for c in RARITY.values()]
    out = []
    w, h = seqs[0][0].size
    for t in range(len(seqs[0]) + 12):
        im = Image.new("RGBA", (5 * (w // 2 + 10) + 10, h // 2 + 30), FLOOR + (255,)); d = ImageDraw.Draw(im)
        for i, q in enumerate(seqs):
            f = q[min(t, len(q) - 1)].resize((w // 2, h // 2), Image.LANCZOS); im.alpha_composite(f, (10 + i * (w // 2 + 10), 6))
            d.text((10 + i * (w // 2 + 10), h // 2 + 12), list(RARITY)[i], fill=(220, 220, 220))
        out.append(im.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255))
    out[0].save(os.path.join(PV, "b10-loot-rarities.gif"), save_all=True, append_images=out[1:], duration=42, loop=0)
    still = Image.new("RGBA", (5 * (w + 10) + 10, h + 40), FLOOR + (255,)); d = ImageDraw.Draw(still)
    for i, c in enumerate(RARITY.values()):
        f = frames("world", wd, "loot-idle", tints={"loot-cloth": c})[0]; still.alpha_composite(f, (10 + i * (w + 10), 6))
        g = f.resize((round(w * 48 / ppt), round(h * 48 / ppt)), Image.LANCZOS); still.alpha_composite(g, (10 + i * (w + 10), h - g.height + 4))
        d.text((10 + i * (w + 10), h + 18), list(RARITY)[i], fill=(220, 220, 220))
    still.save(os.path.join(PV, "b10-loot-rarities.png"))
    strip("world", wd, "loot-drop", "b10-loot-drop-frames.png", 0.5, FLOOR, cols=8)
    strip("world", wd, "spool-fly", "b10-spool-fly-frames.png", 1.0, FLOOR)

gt = load("gate")
if gt and "gate-doors" in gt["sprites"]:
    # phones load textures up to 4096 px wide: the 30-frame door strip is repacked into a 6 x 5 grid
    s = gt["sprites"]["gate-doors"]; n, (w, h) = s["frames"], s["size"]; cols = 6; rows = (n + cols - 1) // cols
    st = Image.open(os.path.join(SP, "gate", s["files"]["gate-doors"])).convert("RGBA")
    grid = Image.new("RGBA", (cols * w, rows * h), (0, 0, 0, 0))
    for i in range(n): grid.paste(st.crop((i * w, 0, (i + 1) * w, h)), ((i % cols) * w, (i // cols) * h))
    grid.save(os.path.join(SP, "gate", "gate-doors_grid.png"))
    s["grid"] = {"file": "gate-doors_grid.png", "columns": cols, "rows": rows, "frameWidth": w, "frameHeight": h,
                 "note": "use this sheet in the game (frames left to right, then down); the long strip is kept for the import tool"}
    json.dump(gt, open(os.path.join(SP, "gate", "static.json"), "w"), indent=2)
if gt:
    s = gt["sprites"]
    light, frame = frames("gate", gt, "gate-light")[0], frames("gate", gt, "gate-frame")[0]
    doors = frames("gate", gt, "gate-doors")
    belts = [0xffd23f, 0xff8c1a, 0x3cb44b, 0x3a7bd5]
    def comp(fd, belt, scale=1.0):
        im = Image.new("RGBA", frame.size, (20, 16, 30, 255))
        # code layer stand-ins: belt-colour wash behind the light, as the ceremony does today
        im.alpha_composite(tint(light, belt))
        fa, da = s["gate-frame"]["anchorPx"], s["gate-doors"]["anchorPx"]
        im.alpha_composite(fd, (round(fa[0] - da[0]), round(fa[1] - da[1]))); im.alpha_composite(frame)
        return im if scale == 1 else im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    out = []
    for t in range(len(doors) + 18):
        out.append(comp(doors[min(t, len(doors) - 1)], belts[0], 0.75).convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255))
    out[0].save(os.path.join(PV, "b10-gate-open.gif"), save_all=True, append_images=out[1:], duration=round(1000 / s["gate-doors"].get("fps", 24)), loop=0)
    picks = [0, 6, 12, 15, 18, 21, 25, len(doors) - 1]
    w, h = frame.size; sc = 0.5
    im = Image.new("RGBA", (len(picks) * (round(w * sc) + 6) + 6, round(h * sc) + 12), DARK + (255,))
    for i, p in enumerate(picks): im.alpha_composite(comp(doors[p], belts[0], sc), (6 + i * (round(w * sc) + 6), 6))
    im.save(os.path.join(PV, "b10-gate-frames.png"))
    im = Image.new("RGBA", (4 * (round(w * sc) + 6) + 6, round(h * sc) + 12), DARK + (255,))
    for i, b in enumerate(belts): im.alpha_composite(comp(doors[-1], b, sc), (6 + i * (round(w * sc) + 6), 6))
    im.save(os.path.join(PV, "b10-gate-belts.png"))
    comp(doors[0], belts[0]).save(os.path.join(PV, "b10-gate-closed-full.png"))
    comp(doors[-1], belts[0]).save(os.path.join(PV, "b10-gate-open-full.png"))
print("previews in", os.path.abspath(PV))
