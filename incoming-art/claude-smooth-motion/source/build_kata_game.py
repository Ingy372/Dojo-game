"""Builds mapped katas for the game (Claude, Dec 16 2026): the motion at 20 pictures a second, one clip per move, drawn
for both bodies. Run from the repository root with the tracking Python:

    python incoming-art/claude-smooth-motion/source/build_kata_game.py --tracks <folder of <video number>.json> --heroes <folder with hero_drill_a/b.blend> --only basic-form-2,keon [--jobs 8]

A kata is built if its entry in katas.json has "game" (the clip prefix, e.g. mapped_bf2). Renders go to
build/kata/game_full/body-<a|b>/<prefix>_g<N>/ (never committed). Afterwards run merge_kata_game.py, the hair tracks and
the importer (see the README).
"""
import argparse, json, os, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--tracks", required=True); ap.add_argument("--heroes", required=True); ap.add_argument("--only", required=True); ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--bodies", default="ab")
ap.add_argument("--blender", default="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); SM = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(SM, "..", "..")).replace("\\", "/")
K = json.load(open(os.path.join(HERE, "katas.json"), encoding="utf-8")); build = SM + "/build/kata"
LAYERS = "body,skin,gi,belt,belt-sheen,belt-center,belt-center-edge,belt-rim,belt-tape1-edge,belt-tape1,belt-tape2-edge,belt-tape2,face-01,face-02,face-03,face-04,face-05,face-06"
def run(args):
    r = subprocess.run(args, capture_output=True, text=True); out = r.stdout + r.stderr
    if "Traceback" in out or "Error:" in out or r.returncode:
        print(out[-3000:]); sys.exit(1)
    return out
def track_of(c):
    src = os.path.join(A.tracks, c["video"].replace("IMG_", "") + ".json")
    if not c.get("splice"):
        return src
    sys.path.insert(0, HERE); import splice_track
    dst = os.path.join(build, c["video"].replace("IMG_", "") + "_spliced.json")
    out, _ = splice_track.splice(json.load(open(src)), splice_track.parse(c["splice"])); json.dump(out, open(dst, "w"))
    return dst
jobs = []
for kid in A.only.split(","):
    c = K[kid]; pre = c["game"]
    for b in A.bodies:
        blend = "%s/game_%s_%s.blend" % (build, pre, b); curves = "%s/game_%s_%s_curves.json" % (build, pre, b)
        args = [A.blender, "-b", "%s/hero_drill_%s.blend" % (A.heroes, b), "-P", HERE + "/make_from_track.py", "--", "--track", track_of(c),
                "--name", pre, "--t0", str(c["t0"]), "--t1", str(c["t1"]), "--floor", "1", "--hikite", "1", "--strikes", c["strikes"], "--kata", ROOT + "/" + c["kata"], "--fps", "20", "--save", blend, "--dump", curves]
        args += [x for kk in c if kk.startswith("--") for x in (kk, str(c[kk]))]
        print("\n".join(l for l in run(args).splitlines() if l.startswith(("note kata", "note feet", "made"))))
        out = run([A.blender, "-b", blend, "-P", HERE + "/make_kata_clips.py", "--", "--anim", pre, "--curves", curves, "--kata", ROOT + "/" + c["kata"]] + (["--game", ROOT + "/" + c["gamekata"]] if c.get("gamekata") else []))
        clips = [l for l in out.splitlines() if l.startswith("CLIPS ")][0][6:].split(","); print(kid, b, len(clips), "clips")
        G = 4
        for g in range(G):
            jobs.append([A.blender, "-b", blend, "-P", HERE + "/kata_follow.py", "--", curves, ROOT + "/incoming-art/tools/render_sprites.py", "--out", "%s/game_full/body-%s/%s_g%d" % (build, b, pre, g),
                         "--name", "player-" + b, "--size", "192", "--height", "240", "--ortho", "1.6", "--anchor-y", "0.856", "--directions", "N", "--anims", ",".join(clips[g::G]), "--layers", LAYERS])
running = []
while jobs or running:
    while jobs and len(running) < A.jobs:
        running.append(subprocess.Popen(jobs.pop(0), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    p = running.pop(0); rc = p.wait()
    if rc:
        print("a render failed", rc); sys.exit(1)
print("ALLDONE")
