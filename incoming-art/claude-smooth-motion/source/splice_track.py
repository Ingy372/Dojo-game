"""Joins parts of one tracked video into a single take, so a kata filmed twice (once facing each way) can use, for
every part, the run in which Jay faces the phone. A part taken from the run filmed the other way round is turned half
a circle so it lines up with the rest.

    python splice_track.py <track.json> <out.json> "2.5:40.02:0,104.63:117.45:180,53.56:66.5:0"

Each part is from:to:turn (seconds of the video; turn 0 or 180). The joins belong inside a held position that both
runs share. The new take's clock starts at the first part's own time and runs on without gaps; the tool prints where
each part now starts, for the marks in katas.json.
"""
import json, sys
import numpy as np

def splice(track, parts, blend=0.25):
    fr = [f for f in track["frames"] if f["ok"]]; T = np.array([f["t"] for f in fr]); dt = float(np.median(np.diff(T)))
    out_t, out_w, out_i, starts = [], [], [], []
    for k, (a, b, turn) in enumerate(parts):
        sel = [f for f in fr if a - 1e-6 <= f["t"] <= b + 1e-6]
        t = np.array([f["t"] for f in sel]); w = np.array([f["world"] for f in sel], float); im = np.array([f["img"] for f in sel], float)
        if turn == 180:                                   # half a turn about the upright: left-right and near-far both flip
            w[:, :, 0] *= -1; w[:, :, 2] *= -1; im[:, :, 0] *= -1; im[:, :, 2] *= -1
        if out_t:
            # the picture: the body carries on from where the last part left it (the phone pans, so only this matters),
            # at the size it had there
            pi, pw, pt_ = out_i[-1], out_w[-1], out_t[-1]
            hip = lambda x: (x[23, :2] + x[24, :2]) / 2; tor = lambda x: np.linalg.norm((x[11, :2] + x[12, :2]) / 2 - hip(x))
            s = tor(pi[-1]) / max(1e-6, tor(im[0])); h0 = hip(im[0]).copy()
            im[:, :, :2] = hip(pi[-1]) + (im[:, :, :2] - h0) * s
            # the body: the two runs never read exactly alike, so the difference is eased away on both sides of the join
            m = max(2, int(blend / dt)); dW = w[0] - pw[-1]; dI = im[0] - pi[-1]
            r = np.linspace(0, 1, min(m, len(pw)))[:, None, None]; pw[-len(r):] += dW * 0.5 * r ** 2; pi[-len(r):] += dI * 0.5 * r ** 2
            r = np.linspace(1, 0, min(m, len(w)))[:, None, None]; w[:len(r)] -= dW * 0.5 * r ** 2; im[:len(r)] -= dI * 0.5 * r ** 2
            t = t - t[0] + pt_[-1] + dt
        starts.append((a, float(t[0]))); out_t.append(t); out_w.append(w); out_i.append(im)
    frames = [{"t": float(t), "ok": True, "world": w.tolist(), "img": i.tolist()} for tt, ww, ii in zip(out_t, out_w, out_i) for t, w, i in zip(tt, ww, ii)]
    return dict(track, frames=frames), starts

def parse(spec):
    return [(float(a), float(b), int(c)) for a, b, c in (p.split(":") for p in spec.split(","))]

if __name__ == "__main__":
    src, dst, spec = sys.argv[1:4]
    out, starts = splice(json.load(open(src)), parse(spec))
    json.dump(out, open(dst, "w"))
    for a, s in starts:
        print("video %.2f s is now %.2f s (add %+.2f)" % (a, s, s - a))
