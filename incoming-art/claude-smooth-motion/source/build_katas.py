"""Builds whole katas from their tracked videos (source/katas.json): the hero's motion, the test pictures (camera
following over a floor grid) and the two preview videos. Run from the repository root with the tracking Python:

    python incoming-art/claude-smooth-motion/source/build_katas.py --tracks <folder of <video number>.json> --hero <hero_drill_a.blend>
        [--only basic-form-1,keon] [--no-video]

Everything it makes except the videos in preview/ goes to build/ (never committed).
"""
import argparse, json, os, shutil, subprocess, sys
ap = argparse.ArgumentParser()
ap.add_argument("--tracks", required=True); ap.add_argument("--hero", required=True); ap.add_argument("--only", default=""); ap.add_argument("--no-video", action="store_true")
ap.add_argument("--blender", default="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); SM = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(SM, "..", ".."))
K = {k: v for k, v in json.load(open(os.path.join(HERE, "katas.json"), encoding="utf-8")).items() if not k.startswith("_")}
build = os.path.join(SM, "build", "kata"); os.makedirs(build, exist_ok=True)


def run(args, keep=("note", "source", "made", "strike", "kick", "frames", "wrote")):
    r = subprocess.run(args, capture_output=True, text=True); out = r.stdout + r.stderr
    if "Traceback" in out or "Error:" in out or r.returncode:
        print(out[-3000:]); sys.exit(1)
    return [l for l in out.splitlines() if l.startswith(keep)]


def track_of(c):
    """The kata's tracked video; one filmed in two runs ("splice" in katas.json) is first joined into a single take."""
    src = os.path.join(A.tracks, c["video"].replace("IMG_", "") + ".json")
    if not c.get("splice"):
        return src
    sys.path.insert(0, HERE); import splice_track
    dst = os.path.join(build, c["video"].replace("IMG_", "") + "_spliced.json")
    out, _ = splice_track.splice(json.load(open(src)), splice_track.parse(c["splice"])); json.dump(out, open(dst, "w"))
    return dst


for kid, c in K.items():
    if A.only and kid not in A.only.split(","):
        continue
    name = c["name"]; blend = os.path.join(build, name + ".blend").replace("\\", "/"); curves = os.path.join(build, name + "_curves.json")
    args = [A.blender, "-b", A.hero, "-P", os.path.join(HERE, "make_from_track.py"), "--", "--track", track_of(c),
            "--name", name, "--t0", str(c["t0"]), "--t1", str(c["t1"]), "--floor", "1", "--strikes", c.get("strikes", ""), "--save", blend, "--dump", curves]
    if c.get("strikes"):
        args += ["--hikite", "1"]
    if c.get("kata"):
        args += ["--kata", os.path.join(ROOT, c["kata"])]
    if c.get("open"):
        args += ["--open", c["open"]]
    args += [x for kk in c if kk.startswith("--") for x in (kk, str(c[kk]))]
    print("==", kid); print("\n".join(l for l in run(args) if not l.startswith("strike")))
    stills = os.path.join(build, name + "_st"); shutil.rmtree(stills, ignore_errors=True)
    run([A.blender, "-b", blend, "-P", os.path.join(HERE, "preview_stills.py"), "--", "--out", stills, "--anims", name, "--frames", "all", "--dirs", "S,SW",
         "--ortho", "2.4", "--scale", "2", "--follow", curves])
    if A.no_video:
        continue
    work = os.path.join(build, name + "_vid"); shutil.rmtree(work, ignore_errors=True)
    moves = ",".join(p.split(":")[1].split("@")[0].split(">")[0].rstrip("cwefsxkj") for p in c.get("strikes", "").split(",") if p)
    run([sys.executable, os.path.join(HERE, "make_kata_video.py"), "frames", "--stills", stills, "--curves", curves, "--anim", name, "--title", c["title"], "--moves", moves, "--work", work])
    for fps, tag in ((30, "normal"), (15, "half-speed")):
        print("\n".join(run([A.blender, "-b", "-P", os.path.join(HERE, "make_kata_video.py"), "--", "encode", "--work", work, "--out",
                             os.path.join(SM, "preview", "kata-%s-%s.mp4" % (kid, tag)).replace("\\", "/"), "--fps", str(fps)])))
