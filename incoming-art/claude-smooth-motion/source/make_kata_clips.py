"""Cuts a whole mapped kata into the game's tap steps, one per move (Claude, Dec 16 2026; a test for Jay).

    blender -b build/kata/game_bf1_a.blend -P make_kata_clips.py -- --anim mapped_bf1 --curves build/kata/game_bf1_a_curves.json --kata content/katas/basic-form-1.json [--dir N]

The curves file (make_from_track.py --dump) lists, for every marked move in order (kicks too), the picture it lands on
and the picture it is held to ("beats"). The game taps one step per written beat, so step k is that beat's clip: from
the last held picture of the move before (picture 1 for the first) to three pictures after its own move lands. It
holds its last picture. The pictures in between, where the hero only stands still, are left out, so the motion starts
the moment the move is tapped.

A written beat with no front foot (feet together: Break the Hold) has no mark in the video. Before a marked move its
clip is the first part of the motion leading up to that move, cut at the stillest picture; after the last marked move
it is the rest of the take.

Dec 17 (Pinon 1-3, Nahanchi): with --game <content/katas/<id>.json>, --kata is the motion's steps file (one marked move
per beat, wind-ups and catches included) and the game file says which of them each tap plays: a tap's "motion" lists
the marked moves' names in order (missing = just its own move). A tap's clip runs from the last held picture before its
first move to three pictures after its last one lands, so neighbouring clips still join. The first clip starts on the
last still picture before the hero first moves.

A kata walks over the floor and a sprite frame is small, so the hero is drawn with its hips kept over the frame's feet
point (kata_follow.py) and each step carries "rootTrack": per picture, how far (frame pixels: right, down) the game
must shift the sprite so the hero is where it really is on the floor, measured from the kata's first picture.

Dec 20 (Nahanchi, Jay): the game file's "ready" lists the marked moves of the kata's ready position (the salutation).
They are no tap: they become clip 0 (<anim>_s0), which the game plays by itself before the pad shows. A tap with
"into": true runs on into the first part of the next marked move, cut at the stillest picture (Check the Kick carries
the step to the right), and the next tap starts there.
"""
import bpy, sys, json, math, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--anim", required=True); ap.add_argument("--curves", required=True); ap.add_argument("--kata", required=True); ap.add_argument("--dir", default="N")
ap.add_argument("--game", default="")
ap.add_argument("--ppt", type=float, default=120.0); ap.add_argument("--elev", type=float, default=35.0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
C = json.load(open(A.curves)); FR = C["frames"]; hips = [r["hips"][:2] for r in FR]; marks = C.get("beats") or C["holds"]; total = len(FR)
written = [b for st in json.load(open(A.kata, encoding="utf-8"))["steps"] for b in st.get("beats", [])]
assert sum(1 for b in written if b.get("lead")) == len(marks), "the written moves and the marked moves do not match"
th = math.radians({"N": 180, "S": 0}[A.dir])
def shift(f):                                            # frame f (from 1) -> sprite shift in frame pixels
    l, fw = hips[f - 1][0] - hips[0][0], hips[f - 1][1] - hips[0][1]; x, y = l, -fw
    wx, wy = x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)
    return [round(wx * A.ppt, 2), round(-wy * A.ppt * math.sin(math.radians(A.elev)), 2)]
def still(a, b):                                         # the stillest picture in the middle of a..b
    lo, hi = a + max(2, int((b - a) * 0.25)), b - max(2, int((b - a) * 0.35))
    sp = lambda f: sum(math.dist(FR[f - 1][k][:3], FR[f - 2][k][:3]) + math.dist(FR[f][k][:3], FR[f - 1][k][:3]) for k in ("hips", "handL", "handR"))
    return min(range(lo, max(lo + 1, hi)), key=sp)
def first_move():                                       # the last still picture before the hero first moves
    sp = lambda f: sum(math.dist(FR[f - 1][k][:3], FR[f - 2][k][:3]) for k in ("hips", "handL", "handR"))
    return next((f - 1 for f in range(2, marks[0][0] + 1) if sp(f) > 0.004), 1)
cuts = []; prev = 1; m = 0; FIRST = 1
if A.game:
    names = [b["move"] for b in written]; at = 0; taps = []; G = json.load(open(A.game, encoding="utf-8"))
    ready = G.get("ready") or []
    if ready:
        assert names[:len(ready)] == ready, "the ready position %s does not match the marked moves %s" % (ready, names[:len(ready)])
        at = len(ready); cuts.append((first_move(), min(marks[at - 1][0] + 3, marks[at - 1][1]))); FIRST = 0
    for st in G["steps"]:
        for b in st.get("beats", []):
            want = b.get("motion") or [b["move"]]
            assert names[at:at + len(want)] == want, "tap %d (count %d): %s does not match the marked moves %s" % (len(taps) + 1, st["n"], want, names[at:at + len(want)])
            taps.append((at, at + len(want) - 1, bool(b.get("into")))); at += len(want)
    assert at == len(names), "the taps play %d of the %d marked moves" % (at, len(names))
    carry = None
    for i, j, into in taps:
        a = carry if carry is not None else (marks[i - 1][1] if i else first_move()); carry = None
        if into:                                         # runs on into the first part of the next marked move
            carry = still(marks[j][1], marks[j + 1][0]); cuts.append((a, carry))
        else:
            cuts.append((a, min(marks[j][0] + 3, marks[j][1])))
for b in ([] if A.game else written):
    if b.get("lead"):
        F, H = marks[m]; m += 1; cuts.append((prev, min(F + 3, H))); prev = H
    elif m < len(marks):
        e = still(prev, marks[m][0]); cuts.append((prev, e)); prev = e
    else:
        cuts.append((prev, total)); prev = total
src = bpy.data.actions[A.anim]; out = []
for i, (a, b) in enumerate(cuts, FIRST):
    b = max(b, a + 1); name = "%s_s%d" % (A.anim, i)
    if name in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[name])
    act = src.copy(); act.name = name; act.use_fake_user = True; act.frame_range = (a, b); act.use_frame_range = True
    act["sprite_fps"] = int(src["sprite_fps"]); act["sprite_loop"] = False; act["sprite_tags"] = ""; act["sprite_order"] = 900 + i
    act["sprite_info"] = json.dumps({"holdLastFrame": True, "note": "Move %d of %s, from Jay's video" % (i, A.anim), "rootTrack": [shift(f) for f in range(a, b + 1)]})
    print("clip", name, a, b); out.append(name)
bpy.ops.wm.save_mainfile()
print("CLIPS " + ",".join(out))
