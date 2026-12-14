"""
Seam checks for the v2 ground tiles.

1. Variant agreement: the 3-pixel strip along each edge must be the same in every variant of a tile type (that is
   what lets the game put any variant next to any other). Prints the worst difference (0-255 per channel).
2. A seam-test picture (preview/seam-test-*.png): random mixes of tiles at 3x, with small ticks outside the patch
   marking where the tile edges are, so a reviewer can look for any line or jump at those places.

    python incoming-art/claude-tower-floors-v2/source/check_seams.py
"""
import json, os, random
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, "..", "sprites"); OUT = os.path.join(HERE, "..", "preview")

def load(folder, k):
    m = json.load(open(os.path.join(SP, folder, "static.json")))["sprites"][k]
    return np.asarray(Image.open(os.path.join(SP, folder, m["files"][k])).convert("RGB"), dtype=np.float64)
def agreement(folder, keys):
    A = [load(folder, k) for k in keys]
    worst = {}
    for side, sl in (("left", np.s_[:, :3]), ("right", np.s_[:, -3:]), ("top", np.s_[:3, :]), ("bottom", np.s_[-3:, :])):
        worst[side] = max(np.abs(a[sl] - A[0][sl]).max() for a in A[1:]) if len(A) > 1 else 0.0
    return worst

def seam_test(folder, name, columns, rows=4, seed=1):
    """columns: list of lists of tile ids allowed in that column (left to right)"""
    rnd = random.Random(seed); T = 80; Z = 3; pad = 14
    W, H = len(columns) * T, rows * T
    cv = Image.new("RGB", (W, H))
    for c, opts in enumerate(columns):
        for r in range(rows):
            k = rnd.choice(opts)
            cv.paste(Image.fromarray(load(folder, k).astype(np.uint8)), (c * T, r * T))
    big = Image.new("RGB", (W * Z + 2 * pad, H * Z + 2 * pad), (30, 28, 40)); big.paste(cv.resize((W * Z, H * Z), Image.NEAREST), (pad, pad))
    d = ImageDraw.Draw(big)
    for c in range(len(columns) + 1):
        x = pad + c * T * Z; d.line([x, 0, x, pad - 4], fill=(255, 210, 90), width=2); d.line([x, big.height - pad + 4, x, big.height], fill=(255, 210, 90), width=2)
    for r in range(rows + 1):
        y = pad + r * T * Z; d.line([0, y, pad - 4, y], fill=(255, 210, 90), width=2); d.line([big.width - pad + 4, y, big.width, y], fill=(255, 210, 90), width=2)
    big.save(os.path.join(OUT, name))

if __name__ == "__main__":
    G = ["grass", "grass-flowers", "grass-2", "grass-3", "grass-4"]
    P = ["path", "path-2", "path-3"]; EW = ["path-edge-w", "path-edge-w-2"]; EE = ["path-edge-e", "path-edge-e-2"]
    F = ["floor-big", "floor-quad", "floor-worn", "floor-big-2", "floor-big-3", "floor-quad-2"]
    print("worst difference along each edge between variants (0 = identical):")
    for folder, nm, keys in (("tutorial", "grass", G), ("tutorial", "path", P), ("tutorial", "path-edge-w", EW), ("tutorial", "path-edge-e", EE), ("t1", "floor", F)):
        if not os.path.exists(os.path.join(SP, folder, "static.json")): continue
        w = agreement(folder, keys)
        print(f"  {folder:9} {nm:12} " + "  ".join(f"{k} {v:4.0f}" for k, v in w.items()))
    seam_test("tutorial", "seam-test-tutorial-3x.png", [G, G, EW, P, EE, G], rows=3)
    if os.path.exists(os.path.join(SP, "t1", "static.json")):
        seam_test("t1", "seam-test-t1-floor-3x.png", [F] * 5, rows=3)
    print("seam tests written to", OUT)
