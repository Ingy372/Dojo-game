"""Build the v2 auras and their previews:  python build.py [id ...]
Writes sprites/<id>_*.png, sprites/static.json, preview/<id>.gif (the loop with the hero on three floors) and
preview/<id>-frames.png (8 frames side by side)."""
import importlib, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "claude-fx-b15", "source"))
from fxkit import *
from preview_kit import hero

OUT = os.path.join(HERE, ".."); SP, PV = os.path.join(OUT, "sprites"), os.path.join(OUT, "preview")
AURAS = {"aura-thunder-spark": ("aura_thunder", "build"), "aura-shadow-smoke": ("aura_smoke", "build"),
         "aura-ember-ring": ("aura_more", "ember"), "aura-frost-mist": ("aura_more", "frost"), "aura-leaf-dance": ("aura_more", "leaf"),
         "aura-golden-ki": ("aura_more", "golden"), "aura-sakura-swirl": ("aura_more", "sakura"), "aura-rainbow-halo": ("aura_more", "rainbow"),
         "aura-koi-ripple": ("aura_more", "koi"), "aura-starfall": ("aura_more", "starfall")}
FLOORS = [(34, 29, 46), (112, 150, 96), (214, 200, 172)]       # Tower night, grass, pale stone

def compose(fr, i, bg):
    c = np.zeros((H, W, 3), np.float32) + np.array(bg, np.float32) / 255
    def over(im):
        nonlocal c
        a = np.asarray(im, np.float32) / 255; c = a[..., :3] * a[..., 3:4] + c * (1 - a[..., 3:4])
    def add(im):
        nonlocal c
        a = np.asarray(im, np.float32) / 255; c = c + a[..., :3] * a[..., 3:4]
    over(fr["back"]); add(fr["back-glow"])
    h = Image.new("RGBA", (W, H)); h.alpha_composite(hero(i * 10 // FPS), (AX - 96, AY - 205)); over(h)
    over(fr["front"]); add(fr["front-glow"])
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))

def main():
    ids = sys.argv[1:] or list(AURAS)
    os.makedirs(SP, exist_ok=True); os.makedirs(PV, exist_ok=True)
    jpath = os.path.join(SP, "static.json")
    J = json.load(open(jpath)) if os.path.exists(jpath) else {"sprites": {}}
    for aid in ids:
        frames = getattr(importlib.import_module(AURAS[aid][0]), AURAS[aid][1])()
        J["sprites"][aid] = save_strips(frames, SP, aid)
        gif = []
        for i, fr in enumerate(frames):
            row = Image.new("RGB", (W * 3 + 150, H), (20, 18, 26))
            for b, bg in enumerate(FLOORS): row.paste(compose(fr, i, bg), (b * W, 0))
            small = compose(fr, i, FLOORS[0]).resize((int(W * 0.4), int(H * 0.4)), Image.LANCZOS)   # about phone size
            row.paste(small, (W * 3 + 11, H - small.height - 20))
            gif.append(row)
        p = [g.convert("P", palette=Image.ADAPTIVE, colors=255) for g in gif]
        p[0].save(os.path.join(PV, aid + ".gif"), save_all=True, append_images=p[1:], duration=1000 // FPS, loop=0)
        sheet = Image.new("RGB", (W * 4, H * 2))
        for k in range(8): sheet.paste(compose(frames[k * N // 8 + (1 if aid.endswith("spark") else 0)], k * 4, FLOORS[0 if k < 4 else 1]), ((k % 4) * W, (k // 4) * H))
        sheet.save(os.path.join(PV, aid + "-frames.png"))
        print(aid, "ok")
    json.dump(J, open(jpath, "w"), indent=1)

main()
