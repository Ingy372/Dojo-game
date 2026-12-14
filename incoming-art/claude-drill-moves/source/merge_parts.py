"""Merges the drill render parts (build/parts/body-x/<group>/player-x.json + sheets) into one sprites folder with one
player-x.json (animations from every part; layers = the union, in sprite order). Existing animations in the target
JSON are kept unless a part re-renders them.

    python merge_parts.py <parts dir> <sprites dir> <name>
"""
import json, os, shutil, sys

parts, out, name = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
target = os.path.join(out, name + ".json")
meta = json.load(open(target)) if os.path.exists(target) else None
for g in sorted(os.listdir(parts)):
    p = os.path.join(parts, g, name + ".json")
    if not os.path.exists(p):
        continue
    m = json.load(open(p))
    for anim, info in m["animations"].items():
        for f in info["sheets"].values():
            shutil.copyfile(os.path.join(parts, g, f), os.path.join(out, f))
    if meta is None:
        meta = m
    else:
        have = {l["name"] for l in meta["layers"]}
        meta["layers"] += [l for l in m["layers"] if l["name"] not in have]
        meta["layers"].sort(key=lambda l: l["order"])
        meta["animations"].update(m["animations"])
    shutil.rmtree(os.path.join(parts, g))
meta["animations"] = dict(sorted(meta["animations"].items(), key=lambda kv: (not kv[0].startswith("drill_"), kv[0])))
json.dump(meta, open(target, "w"), indent=2)
print("merged", len(meta["animations"]), "animations ->", target)
