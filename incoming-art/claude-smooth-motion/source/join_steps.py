"""Joins two neighbouring tap steps of a smooth technique into one, without drawing anything again (Claude, Dec 20 2026).

    python join_steps.py <sprites/body-a> player-a smooth_defense_29 1

Step k and step k+1 of <anim> become step k: its pictures are step k's followed by step k+1's (whose first picture is
the one step k ended on, so it is left out), and so are its hair track rows. Later steps move down one number. Each
layer's sheet is one row of pictures, so the sheets are simply set side by side. Jay, Dec 20: "Hands Up" is no longer
a tapped step in #29 and #30 (it plays as the start of the next step), and #27's Leg Sweep and Slam are one step.
"""
import json, os, sys
from PIL import Image
d, name, anim, k = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
p = os.path.join(d, name + ".json"); J = json.load(open(p)); A = J["animations"]; W = J["frameWidth"]
a, b = A["%s_s%d" % (anim, k)], A["%s_s%d" % (anim, k + 1)]
assert b.get("startsFrom", "").endswith("_s%d" % k) and a["fps"] == b["fps"] and set(a["sheets"]) == set(b["sheets"])
for layer, f in a["sheets"].items():
    ia, ib = Image.open(os.path.join(d, f)).convert("RGBA"), Image.open(os.path.join(d, b["sheets"][layer])).convert("RGBA")
    assert ia.width == a["frames"] * W and ib.width == b["frames"] * W and ia.height == ib.height
    out = Image.new("RGBA", (ia.width + ib.width - W, ia.height)); out.paste(ia, (0, 0)); out.paste(ib.crop((W, 0, ib.width, ib.height)), (ia.width, 0))
    out.save(os.path.join(d, f)); os.remove(os.path.join(d, b["sheets"][layer]))
a["frames"] += b["frames"] - 1; a["durationSec"] = round(a["frames"] / a["fps"], 3)
for key in ("headTrack", "rootTrack"):
    if key in a:
        a[key] = [ra + rb[1:] for ra, rb in zip(a[key], b[key])] if key == "headTrack" else a[key] + b[key][1:]
a["note"] = a.get("note", "") + " (joined with the step after it, Dec 20)"
gone = "%s_s%d" % (anim, k + 1); n = k + 2; out = {}
for key, c in A.items():                              # later steps move down one number; the order in the file stays
    if key == gone:
        continue
    if key.startswith(anim + "_s") and int(key.rsplit("_s", 1)[1]) > k + 1:
        m = int(key.rsplit("_s", 1)[1]); t = "%s_s%d" % (anim, m - 1)
        for layer, f in list(c["sheets"].items()):
            nf = f.replace(key + ".png", t + ".png"); os.replace(os.path.join(d, f), os.path.join(d, nf)); c["sheets"][layer] = nf
        if "startsFrom" in c: c["startsFrom"] = "the end of %s_s%d" % (anim, m - 2)
        key = t
    out[key] = c
J["animations"] = out
json.dump(J, open(p, "w", newline="\n"), indent=2); print("joined", anim, k, "->", a["frames"], "pictures")
