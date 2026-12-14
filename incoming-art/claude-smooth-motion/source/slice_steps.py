"""Cuts whole rendered techniques into the game's tap steps, without rendering again (Claude, Dec 14 2026).

Each technique is rendered once, whole, at 20 pictures a second (build/full20/body-x/d<N>/, by render_sprites.py, no
hair: the hair is pinned, see hair_pin.py). Where the steps divide is kept in game_steps.json, so a cut can be moved
later without drawing anything again.

    python slice_steps.py merge <full dir> <name>
        -> <full dir>/<name>.json listing every whole technique (run hair_pin.py track on it next)
    python slice_steps.py slice <full dir> <sprites dir> <name> [--only 3,4]
        -> <sprites dir>/<name>_<layer>_smooth_defense_<N>_s<i>.png and the animations in <sprites dir>/<name>.json

A step is "a-b": frames a to b of the technique, counted from 1. The next step starts on the picture the one before
ended on, and each step holds its last picture (as make_game_clips.py did for the #16 test).
"""
import json, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
job, full, rest = sys.argv[1], sys.argv[2], sys.argv[3:]


def parts(name):
    for d in sorted(os.listdir(full)):
        p = os.path.join(full, d, name + ".json")
        if os.path.isdir(os.path.join(full, d)) and os.path.exists(p):
            yield d, json.load(open(p))


if job == "merge":
    name = rest[0]; meta = None
    for d, m in parts(name):
        for info in m["animations"].values():
            info["sheets"] = {k: d + "/" + v for k, v in info["sheets"].items()}
        if meta is None:
            meta = m
        else:
            meta["animations"].update(m["animations"])
    json.dump(meta, open(os.path.join(full, name + ".json"), "w", newline="\n"), indent=2)
    print("merged", len(meta["animations"]), "whole techniques")

if job == "slice":
    out, name = rest[0], rest[1]
    only = rest[rest.index("--only") + 1].split(",") if "--only" in rest else None
    steps = {k: v for k, v in json.load(open(os.path.join(HERE, "game_steps.json"), encoding="utf-8")).items() if not k.startswith("_")}
    src = json.load(open(os.path.join(full, name + ".json")))
    target = os.path.join(out, name + ".json")
    meta = json.load(open(target)) if os.path.exists(target) else {**src, "animations": {}}
    W = src["frameWidth"]; made = 0
    for k, st in steps.items():
        anim = "smooth_defense_" + k
        if (only and k not in only) or anim not in src["animations"]:
            continue
        whole = src["animations"][anim]
        for old in [a for a in meta["animations"] if a.startswith(anim + "_s")]:
            for f in meta["animations"].pop(old)["sheets"].values():
                if os.path.exists(os.path.join(out, f)):
                    os.remove(os.path.join(out, f))
        for i, span in enumerate(st["cuts"].split(","), 1):
            a, b = (int(v) for v in span.split("-")); n = b - a + 1
            assert 1 <= a < b <= whole["frames"], (k, span, whole["frames"])
            sheets = {}
            for layer, f in whole["sheets"].items():
                im = Image.open(os.path.join(full, f))
                fn = "%s_%s_%s_s%d.png" % (name, layer, anim, i)
                im.crop(((a - 1) * W, 0, b * W, im.height)).save(os.path.join(out, fn)); sheets[layer] = fn
            info = {**whole, "frames": n, "durationSec": round(n / whole["fps"], 3), "sheets": sheets, "holdLastFrame": True,
                    "note": "Step %d of %s, from Jay's video" % (i, anim)}
            if i > 1:
                info["startsFrom"] = "the end of %s_s%d" % (anim, i - 1)
            if "headTrack" in whole:
                info["headTrack"] = [row[a - 1:b] for row in whole["headTrack"]]
            meta["animations"]["%s_s%d" % (anim, i)] = info; made += 1
    for key in ("hairPinFrame",):
        if key in src:
            meta[key] = src[key]
    json.dump(meta, open(target, "w", newline="\n"), indent=2)
    print("sliced", made, "steps ->", target, "(%d animations in all)" % len(meta["animations"]))
