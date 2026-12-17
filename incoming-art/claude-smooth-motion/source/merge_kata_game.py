"""Gathers a mapped kata's step renders (drawn in several folders at once) into one sprite folder (Claude, Dec 16 2026).

    python merge_kata_game.py <build/kata/game_full/body-a> <sprites-kata/body-a> player-a

Each folder in <in> holds render_sprites.py output for some of the steps of some kata. The pictures are copied into <out>, the animations
joined into <out>/<name>.json, and each step's rootTrack turned from frame pixels into tiles (the game moves the hero
in tiles). Run hair_pin.py track on the result next (through kata_follow.py).
Dec 17: an existing <out>/<name>.json is kept and the new steps are added to it (other katas' steps stay listed).
"""
import json, os, shutil, sys
src, out, name = sys.argv[1:4]; os.makedirs(out, exist_ok=True); meta = None
old = os.path.join(out, name + ".json")
if os.path.exists(old):
    meta = json.load(open(old))
for d in sorted(os.listdir(src)):
    p = os.path.join(src, d, name + ".json")
    if not os.path.exists(p):
        continue
    m = json.load(open(p)); ppt = m["pixelsPerTile"]
    for a in m["animations"].values():
        for f in a["sheets"].values():
            shutil.copyfile(os.path.join(src, d, f), os.path.join(out, f))
        a["rootTrack"] = [[round(x / ppt, 4), round(y / ppt, 4)] for x, y in a["rootTrack"]]
    if meta is None:
        meta = m
    else:
        meta["animations"].update(m["animations"])
meta["animations"] = dict(sorted(meta["animations"].items(), key=lambda kv: (kv[0].rsplit("_s", 1)[0], int(kv[0].rsplit("_s", 1)[1]))))
json.dump(meta, open(os.path.join(out, name + ".json"), "w", newline="\n"), indent=2)
print("merged", len(meta["animations"]), "steps ->", out)
