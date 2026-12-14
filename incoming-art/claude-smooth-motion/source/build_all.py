"""Builds every technique in techniques.json from Jay's tracked videos, renders the quick white test pictures and the
review pages. Run from the repository root:

    python incoming-art/claude-smooth-motion/source/build_all.py --tracks <folder of track_<video>.json> --work <scratch folder>
        [--only 3,4] [--videos <folder with Jay's .mov files>] [--skip-old]

--videos also writes build/defense-N-with-video.html (Jay's PC only; build/ is never committed).
"""
import argparse, json, os, subprocess, shutil, sys
ap = argparse.ArgumentParser()
ap.add_argument("--tracks", required=True); ap.add_argument("--work", required=True)
ap.add_argument("--only", default=""); ap.add_argument("--videos", default=""); ap.add_argument("--skip-old", action="store_true")
ap.add_argument("--blender", default="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); SM = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(SM, "..", ".."))
T = {k: v for k, v in json.load(open(os.path.join(HERE, "techniques.json"))).items() if not k.startswith("_")}
ids = [k for k in T if not A.only or k in A.only.split(",")]
build = os.path.join(SM, "build"); os.makedirs(build, exist_ok=True)
blend = os.path.join(build, "hero_smooth_a.blend").replace("\\", "/")
drill = os.path.join(ROOT, "incoming-art/claude-drill-moves/build/hero_drill_a.blend").replace("\\", "/")
stills = os.path.join(A.work, "stills"); os.makedirs(stills, exist_ok=True)
KEY = lambda n: "kata_inside_block" if n == "inside-block" else "drill_" + n.replace("-", "_")


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    out = r.stdout + r.stderr
    if "Traceback" in out or "Error:" in out:
        print(out[-3000:]); sys.exit(1)
    return out


for k in ids:
    c = T[k]; name = "smooth_defense_" + k
    out = run([A.blender, "-b", blend if os.path.exists(blend) else drill, "-P", os.path.join(HERE, "make_from_track.py"), "--",
               "--track", os.path.join(A.tracks, "track_%s.json" % c["video"]), "--name", name, "--t0", str(c["t0"]), "--t1", str(c["t1"]),
               "--open", c["open"], "--strikes", c["strikes"], "--save", blend, "--dump", os.path.join(build, "d%s_curves.json" % k)] + [x for kk in c if kk.startswith("--") for x in (kk, str(c[kk]))])
    print("#" + k, " | ".join(l for l in out.splitlines() if l.startswith(("strike", "source", "kick", "note"))))
    for f in os.listdir(stills):
        if f.startswith(name + "__"):
            os.remove(os.path.join(stills, f))
news = ",".join("smooth_defense_" + k for k in ids)
run([A.blender, "-b", blend, "-P", os.path.join(HERE, "preview_stills.py"), "--", "--out", stills, "--anims", news, "--frames", "all", "--dirs", "S,SW"])
if not A.skip_old:
    have = {f.split("__")[0] for f in os.listdir(stills)}
    olds = sorted({KEY(n) for k in ids for n in T[k]["old"].split(",")} - have)
    if olds:
        run([A.blender, "-b", drill, "-P", os.path.join(HERE, "preview_stills.py"), "--", "--out", stills, "--anims", ",".join(olds), "--frames", "all", "--dirs", "S,SW"])
for k in ids:
    c = T[k]
    base = [sys.executable, os.path.join(HERE, "make_compare_page.py"), "--stills", stills, "--curves", os.path.join(build, "d%s_curves.json" % k),
            "--new", "smooth_defense_" + k, "--old", ",".join(KEY(n) for n in c["old"].split(",")), "--old-shift-after", c.get("shift", "none:0"),
            "--title", "Self-Defense #" + k]
    print(run(base + ["--out", os.path.join(SM, "preview", "defense-%s-compare.html" % k)]).strip())
    if A.videos:
        print(run(base + ["--out", os.path.join(build, "defense-%s-with-video.html" % k), "--video", os.path.join(A.videos, c["video"] + ".mov")]).strip())
