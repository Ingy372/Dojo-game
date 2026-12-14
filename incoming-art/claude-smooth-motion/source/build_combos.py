"""Builds the kick combos in kick_combos.json from Jay's tracked videos and renders the quick white test pictures.
Run from the repository root:

    python incoming-art/claude-smooth-motion/source/build_combos.py --tracks <folder of track_<video>.json> --work <scratch folder> [--only 2] [--no-render]
"""
import argparse, json, os, subprocess, sys
ap = argparse.ArgumentParser()
ap.add_argument("--tracks", required=True); ap.add_argument("--work", required=True); ap.add_argument("--only", default=""); ap.add_argument("--no-render", action="store_true")
ap.add_argument("--blender", default="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); SM = os.path.dirname(HERE)
T = {k: v for k, v in json.load(open(os.path.join(HERE, "kick_combos.json"))).items() if not k.startswith("_")}
ids = [k for k in T if not A.only or k in A.only.split(",")]
build = os.path.join(SM, "build"); blend = os.path.join(build, "hero_smooth_a.blend").replace("\\", "/")
stills = os.path.join(A.work, "stills"); os.makedirs(stills, exist_ok=True)


def run(args):
    r = subprocess.run(args, capture_output=True, text=True); out = r.stdout + r.stderr
    if "Traceback" in out or "Error:" in out:
        print(out[-3000:]); sys.exit(1)
    return out


for k in ids:
    c = T[k]; name = "smooth_kick_" + k
    out = run([A.blender, "-b", blend, "-P", os.path.join(HERE, "make_from_track.py"), "--", "--track", os.path.join(A.tracks, "track_%s.json" % c["video"]),
               "--name", name, "--t0", str(c["t0"]), "--t1", str(c["t1"]), "--open", c["open"], "--strikes", c["strikes"], "--save", blend,
               "--dump", os.path.join(build, "k%s_curves.json" % k)] + [x for kk in c if kk.startswith("--") for x in (kk, str(c[kk]))])
    print("combo " + k, "\n  ".join(l for l in out.splitlines() if l.startswith(("strike", "source", "kick", "note", "frames", "Jay"))))
    for f in os.listdir(stills):
        if f.startswith(name + "__"):
            os.remove(os.path.join(stills, f))
if not A.no_render:
    run([A.blender, "-b", blend, "-P", os.path.join(HERE, "preview_stills.py"), "--", "--out", os.path.abspath(stills), "--anims", ",".join("smooth_kick_" + k for k in ids), "--frames", "all", "--dirs", "S,SW,E"])
