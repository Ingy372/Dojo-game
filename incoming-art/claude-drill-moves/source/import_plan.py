"""The import step for the drill art, once Jay approves it.

    python incoming-art/claude-drill-moves/source/import_plan.py snippet   # writes approved-snippet.json (the packs to add)
    python incoming-art/claude-drill-moves/source/import_plan.py measure <scratch dir>
        # packs them with tools/art-import/import_art.py into <scratch dir> (NOT assets/) and prints the added size

Packs (the same split as the kata packs, loaded only in the Action Zone): player-<body>-drill (base layers and the
padded stick), player-<body>-drill-faces, player-<body>-drill-hair-01..18. The partner is drawn from the same packs
with its own look (gi tint, face and hair).
"""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BASE = ["body", "skin", "gi", "belt", "belt-sheen", "belt-center", "belt-rim", "belt-tape1-edge", "belt-tape1",
        "belt-tape2-edge", "belt-tape2", "prop-stick"]
NOTE = "Action Zone practice drills and the training partner (Claude, Dec 3 2026; approved by Jay on <date>). Loaded only in the Action Zone."


def packs():
    out = {}
    for b in ("a", "b"):
        js = f"incoming-art/claude-drill-moves/sprites/body-{b}/player-{b}.json"
        src = lambda layers: [{"id": "player", "type": "character", "json": js, "layers": layers}]
        out[f"player-{b}-drill"] = {"note": NOTE + " Base layers and the padded stick.", "sources": src(BASE), "res": 1.5}
        out[f"player-{b}-drill-faces"] = {"note": NOTE + " Faces.", "sources": src([f"face-{i:02d}" for i in range(1, 7)]), "res": 1.5}
        for h in range(1, 19):
            out[f"player-{b}-drill-hair-{h:02d}"] = {"note": NOTE + f" hair-{h:02d}.", "sources": src([f"hair-{h:02d}"]), "res": 1.5}
    return out


if sys.argv[1] == "snippet":
    p = os.path.join(HERE, "..", "approved-snippet.json")
    json.dump({"packs": packs()}, open(p, "w"), indent=2)
    print("wrote", os.path.normpath(p))
elif sys.argv[1] == "measure":
    tmp = os.path.abspath(sys.argv[2])
    os.makedirs(tmp, exist_ok=True)
    cfg = json.load(open(os.path.join(ROOT, "tools", "art-import", "approved.json")))
    cfg["outDir"] = os.path.join(tmp, "art")
    cfg["packs"] = packs()
    cp = os.path.join(tmp, "approved-drill.json")
    json.dump(cfg, open(cp, "w"), indent=2)
    spec = importlib.util.spec_from_file_location("import_art", os.path.join(ROOT, "tools", "art-import", "import_art.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.CONFIG = cp
    sys.argv = ["import_art.py"]
    mod.main()
    tot = {}
    for f in os.listdir(cfg["outDir"]):
        body = f.split("-")[1]
        tot[body] = tot.get(body, 0) + os.path.getsize(os.path.join(cfg["outDir"], f))
    for b, n in sorted(tot.items()):
        print(f"body {b}: {n / 1e6:.1f} MB")
    print(f"all: {sum(tot.values()) / 1e6:.1f} MB")
