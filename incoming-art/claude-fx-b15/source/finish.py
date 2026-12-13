"""
B15 finishing step: turns the raw Blender renders (render_static.py output folders) into the delivered sprites and
sprites/static.json. Icons are rendered @2x (256) and shrunk here to 1x (128); the elite star renders at 96 and is
shrunk to 24 (@2x) and 12 (1x); the 16 effect shapes are packed into one sheet (rows = shapes, columns = frames).

    python finish.py --auras <raw auras dir> --fx <raw fx dir> --icons <raw icons dir>
"""
import argparse, json, os, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, "..", "sprites")
ap = argparse.ArgumentParser(); ap.add_argument("--auras"); ap.add_argument("--fx"); ap.add_argument("--icons"); A = ap.parse_args()
OUT = os.path.join(SP, "static.json")
meta = json.load(open(OUT)) if os.path.exists(OUT) else {}
meta["note"] = ("Art audit batch B15 (Claude Code, Dec 12, 2026): modelled replacements for code drawings. WAITING FOR JAY'S OK. "
                "See ../README.md for what each sprite replaces and how the game uses it.")
S = meta.setdefault("sprites", {})

def shrink(im, size):
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
def shrink_strip(im, n, fw):
    """shrink each frame of a strip to fw x fw"""
    w = im.width // n; out = Image.new("RGBA", (fw * n, fw))
    for i in range(n): out.paste(shrink(im.crop((i * w, 0, (i + 1) * w, im.height)), (fw, fw)), (i * fw, 0))
    return out
def raw(d, name):
    return Image.open(glob.glob(os.path.join(d, f"{name}_*.png"))[0]).convert("RGBA")

if A.auras:
    J = json.load(open(os.path.join(A.auras, "static.json")))["sprites"]
    os.makedirs(os.path.join(SP, "auras"), exist_ok=True)
    ids = sorted({k.split("--")[0] for k in J if "--" in k})
    for aid in ids:
        files = {}
        for ln in ("back", "front"):
            e = J[f"{aid}--{ln}"]; im = raw(A.auras, f"{aid}--{ln}")
            fn = f"auras/{aid}_{ln}.png"; im.save(os.path.join(SP, fn)); files[ln] = fn
        e = J[f"{aid}--back"]
        S[aid] = {"kind": "hero-aura", "files": files, "layers": ["back", "front"], "size": e["size"], "anchorPx": e["anchorPx"],
                  "frames": e["frames"], "fps": e["fps"], "loop": True, "pixelsPerTile": 120,
                  "drawOrder": "back -> hero -> front", "note": e.get("note", "").split(":")[0] +
                  ": 256 x 256 frame, feet at (128, 216), 120 px per tile (the hero's scale, not the hero's frame): put the feet point on the hero's feet and scale by tile/120 like the hero"}

if A.fx:
    J = json.load(open(os.path.join(A.fx, "static.json")))["sprites"]
    order = ['petal', 'leaf', 'ink', 'star', 'bubble', 'confetti', 'dot', 'sparkle', 'ribbon', 'heart', 'puff', 'blob', 'ring', 'spark', 'lantern', 'firework']
    n = J[order[0]]["frames"]; sheet = Image.new("RGBA", (64 * n, 64 * len(order)))
    for r, k in enumerate(order): sheet.paste(raw(A.fx, k), (0, r * 64))
    sheet.save(os.path.join(SP, "fx-shapes.png"))
    S["fx-shapes"] = {"kind": "fx-shape-sheet", "file": "fx-shapes.png", "frameSize": [64, 64], "frames": n, "fps": 12, "loop": True,
                      "rows": {k: i for i, k in enumerate(order)}, "anchorPx": [32, 32], "shapeRadiusPx": 26,
                      "tint": "white shapes with a 45% grey edge: setTint(recipe colour) gives the code's colour + edgeOf() edge",
                      "note": "rows = shape ids (FX_SHAPES order), columns = frames; frame 0 alone is a fine still. "
                              "Scale = (recipe size x tile) / 26 to match drawShape's radius r"}

if A.icons:
    J = json.load(open(os.path.join(A.icons, "static.json")))["sprites"]
    for k, e in J.items():
        im = raw(A.icons, k)
        if k == "elite-star":
            shrink(im, (24, 24)).save(os.path.join(SP, "elite-star@2x.png")); shrink(im, (12, 12)).save(os.path.join(SP, "elite-star.png"))
            S[k] = {"kind": "icon", "files": {"1x": "elite-star.png", "2x": "elite-star@2x.png"}, "size": [12, 12], "anchorPx": [6, 6], "note": e["note"]}
            continue
        n = e.get("frames", 1) or 1
        im.save(os.path.join(SP, f"{k}@2x.png")); shrink_strip(im, n, 128).save(os.path.join(SP, f"{k}.png"))
        ent = {"kind": "icon", "files": {"1x": f"{k}.png", "2x": f"{k}@2x.png"}, "size": [128, 128], "anchorPx": [64, 64], "note": e["note"]}
        if n > 1: ent.update(frames=n, fps=e["fps"], loop=True)
        if k.startswith("seal-medallion-") and k[-1].isdigit(): ent["discRadiusPx"] = 44
        S[k] = ent

json.dump(meta, open(OUT, "w"), indent=2)
print("wrote", OUT, len(S), "sprites")
