"""Smooth motion sample (Claude, Dec 10 2026). NOT in the game: a test Jay judges.

Turns a tracked video of Jay (track_video.py -> JSON of body joints) into a hero animation:

    blender -b incoming-art/claude-drill-moves/build/hero_drill_a.blend -P make_from_track.py -- \
        --track d1_track.json --name smooth_defense_1 --t0 0.2 --t1 7.0 --save build/hero_smooth_a.blend \
        [--speed 1.6] [--fps 30] [--open L:0.3-2.0] [--dump curves.json]

What it does, in order:
  1. stands the tracked skeleton upright (the phone looks down a little) and smooths the jitter out of every joint;
  2. works out how the body travels over the floor from whichever foot is planted, and stops planted feet sliding;
  3. removes the pauses Jay left between the steps and speeds the rest up evenly, so the paths and the order the
     body parts move in stay exactly his;
  4. scales the motion to the hero (short arms and legs, big head), keeps the hands out of the head and body, and
     keys every frame of the same rig channels the kata and drill moves use.
"""
import bpy, sys, json, math, argparse
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--track", required=True); ap.add_argument("--name", required=True); ap.add_argument("--save", required=True)
ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=1e9)
ap.add_argument("--speed", type=float, default=1.6)      # how much faster than Jay's slow demonstration
ap.add_argument("--hold", type=float, default=0.2)       # pauses keep this share of their length
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--end-hold", type=int, default=8)       # frames held on the finished pose
ap.add_argument("--open", default="")                    # open hands by source time: "L:0.3-2.0,R:1.0-1.5"
ap.add_argument("--dump", default="")
ap.add_argument("--snap", type=float, default=0.6)       # a strike takes this share of its (already sped up) time
ap.add_argument("--stick", type=int, default=3)          # frames a strike is held at full reach
ap.add_argument("--strikes", default="")                 # source times strikes land: "L:5.7,R:6.4c,RF:12.1"
ap.add_argument("--depth", type=int, default=1)          # 1 = make the arm bones whole in depth
ap.add_argument("--pin", default="")                     # a hand kept in a set place: "R:20.4-22.1:ear,L:3.3-8.1:hold"
ap.add_argument("--look", default="")                    # the head looks at where a hand is at a moment: "26.9-28.4:R@27.37"
ap.add_argument("--end-stance", type=float, default=0.0)  # the feet finish at least this far apart (hero metres)
ap.add_argument("--tuck", type=float, default=1.0)       # a hand that is not striking keeps this share of how far it is out in front
ap.add_argument("--find-jumps", type=int, default=0)     # 1 = also look for jumps in the picture (can mistake a pivot for one)
ap.add_argument("--plant-gate", type=float, default=0.24)  # a still foot counts as planted if the tracker reads it under this height (m)
ap.add_argument("--foot-bias", type=float, default=0.0)  # seconds either side; takes out a foot's false height (see below), 0 = off
ap.add_argument("--face", type=float, default=0.0)     # degrees the whole take is turned; 999 = turn it so Jay faces forward at the start (a take filmed side-on)
ap.add_argument("--unswap", type=int, default=0)       # 1 = put right the moments the tracker calls the left leg the right one (takes filmed side-on)
ap.add_argument("--guard", type=float, default=0.0)     # 0..1: hands that are not striking are held in a guard (fists up in front of the chest), not traced
ap.add_argument("--leg-depth", type=int, default=0)     # 1 = work out how far each leg bone points at or away from the phone from its length (takes filmed side-on)
ap.add_argument("--reach-up", type=int, default=0)      # 1 = a hand held above the head keeps its height (the hero's arms are short: it gives up reach forward, not height)
ap.add_argument("--floor", type=int, default=0)         # 1 = a kata: where the hero walks is read from where the feet stand in the picture (see "the floor")
ap.add_argument("--hikite", type=int, default=0)        # 1 = a kata: while one hand blocks or punches, the other fist pulls back to its hip and stays there until its own move
ap.add_argument("--kata", default="")                  # a kata's written steps (content/katas/<id>.json): each move is cleaned up to its stance (see "the kata's own shape")
ap.add_argument("--cam", type=float, default=0.0)       # with --floor: degrees the phone looks down; 0 = worked out from the take
ap.add_argument("--center", type=int, default=1)       # with --kata: the floor pattern is set evenly either side of where the kata begins
ap.add_argument("--back-ok", type=int, default=0)      # 1 = a hand may go behind the back (Pinon 3); otherwise, with --floor, it never does
ap.add_argument("--feet-max", type=float, default=0.64)  # with --floor: the feet are never further apart than this on the floor (hero metres)
ap.add_argument("--posture", type=float, default=0.10)   # the most the trunk may lean or tip (radians)
A = ap.parse_args(argv)

# MediaPipe joints
NOSE, EAR_L, EAR_R = 0, 7, 8
SH_L, SH_R, EL_L, EL_R, WR_L, WR_R = 11, 12, 13, 14, 15, 16
HP_L, HP_R, KN_L, KN_R, AN_L, AN_R, HE_L, HE_R, TO_L, TO_R = 23, 24, 25, 26, 27, 28, 29, 30, 31, 32

# The hero rig (metres; world X = the hero's left, -Y = forward, Z = up)
H_HIP, H_ANKLE, H_LEG, H_ARM = 0.55, 0.07, 0.48, 0.36
REST_HAND = {"L": (0.19, 0.01, 0.54), "R": (-0.19, 0.01, 0.54)}          # (left, forward, up)
REST_FOOT_X = {"L": 0.085, "R": -0.085}
HEAD_C, HEAD_R = (0.0, 0.02, 1.13), 0.215                                 # the big head, as a ball the hands stay out of
BODY_R = 0.105                                                            # the trunk, as a post the hands stay out of


def gauss(x, sigma):
    """Smooths along time (axis 0), mirrored at the ends."""
    if sigma <= 0:
        return x
    r = int(math.ceil(sigma * 3))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = [(r, r)] + [(0, 0)] * (x.ndim - 1)
    xp = np.pad(x, pad, mode="edge")
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, xp)


# ------------------------------------------------------------------ 1. load, stand upright, smooth
T = json.load(open(A.track))
fr = [f for f in T["frames"] if f["ok"] and A.t0 <= f["t"] <= A.t1]
t = np.array([f["t"] for f in fr]); t = np.maximum.accumulate(t)
t = t + np.arange(len(t)) * 1e-6
raw = np.array([f["world"] for f in fr])                 # (n, 33, 4): x right in the picture, y down, z away
IMG = np.array([f["img"] for f in fr])[:, :, :2] * np.array(T["size"])   # the same joints in the picture, in pixels
t_raw = t.copy()
# A fast foot can be lost for a few pictures (a blur at the top of a kick): the tracker then puts it somewhere else
# entirely and it jumps back a moment later. No foot moves half a metre in one picture, so such a stretch is bridged
# with a smooth curve from where the leg was going before to where it is going after.
_px = np.median(np.linalg.norm((IMG[:, 11] + IMG[:, 12]) / 2 - (IMG[:, 23] + IMG[:, 24]) / 2, axis=1)) / max(1e-6, np.median(np.linalg.norm((raw[:, 11, :3] + raw[:, 12, :3]) / 2 - (raw[:, 23, :3] + raw[:, 24, :3]) / 2, axis=1)))
# Seen from the side the tracker sometimes names the legs the wrong way round for a while (most often through a
# kick). No leg changes places with the other in one picture. Over the whole take the naming is chosen that makes the
# knees and ankles move the least from picture to picture, leaning toward the tracker's own naming when it is a tie.
if A.unswap:
    LEG_L, LEG_R = (25, 27, 29, 31), (26, 28, 30, 32); m_ = len(t)
    Pk = IMG[:, [25, 26, 27, 28]] / _px; Ps = IMG[:, [26, 25, 28, 27]] / _px; PP = (Pk, Ps)
    cost = np.zeros((m_, 2)); back = np.zeros((m_, 2), int)
    for i in range(1, m_):
        for b_ in (0, 1):
            c_ = [cost[i - 1, a_] + np.minimum(((PP[b_][i] - PP[a_][i - 1]) ** 2).sum(axis=1), 0.5).sum() for a_ in (0, 1)]
            back[i, b_] = int(np.argmin(c_)); cost[i, b_] = min(c_) + 0.01 * b_
    st = np.zeros(m_, int); st[-1] = int(np.argmin(cost[-1]))
    for i in range(m_ - 1, 0, -1):
        st[i - 1] = back[i, st[i]]
    i = 0
    while i < m_:
        if st[i]:
            j = i
            while j < m_ and st[j]:
                j += 1
            print("note legs named the wrong way round %.2f-%.2f s, put right" % (t[i], t[j - 1])); i = j
        else:
            i += 1
    for a_, b_ in zip(LEG_L, LEG_R):
        sw_ = st.astype(bool); tmp = raw[sw_, a_].copy(); raw[sw_, a_] = raw[sw_, b_]; raw[sw_, b_] = tmp
        tmp = IMG[sw_, a_].copy(); IMG[sw_, a_] = IMG[sw_, b_]; IMG[sw_, b_] = tmp
for hp_, js in ((23, (25, 27, 29, 31)), (24, (26, 28, 30, 32))):
    an_ = js[1]; jump = np.concatenate([[0], np.linalg.norm(np.diff(IMG[:, an_], axis=0), axis=1)]) / _px
    idx = [int(i) for i in np.where(jump > 0.42)[0]]; k = 0
    while k + 1 < len(idx):
        ia, ib = idx[k], idx[k + 1]
        if t[ib] - t[ia] < 0.45 and ia >= 4 and ib + 3 < len(t):
            g0, g1 = ia - 2, ib                          # last good picture before, first good after
            for j_ in js:
                R = raw[:, j_, :3] - raw[:, hp_, :3]; m = g1 - g0
                v0 = (R[g0] - R[g0 - 2]) / 2 * m; v1 = (R[g1 + 2] - R[g1]) / 2 * m
                for q_ in range(g0 + 1, g1):
                    u = (q_ - g0) / m; h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
                    raw[q_, j_, :3] = raw[q_, hp_, :3] + h00 * R[g0] + h10 * v0 + h01 * R[g1] + h11 * v1
                    IMG[q_, j_] = IMG[g0, j_] + (IMG[g1, j_] - IMG[g0, j_]) * u
            print("note lost %s foot bridged %.2f-%.2f s" % ("left" if hp_ == 23 else "right", t[g0], t[g1]))
            k += 2
        else:
            k += 1
vis = raw[:, :, 3]
# The tracker flattens depth: an arm pointing at the camera comes out short. Each arm bone has a fixed length, so
# what is missing in the picture plane must be depth. The tracker's own depth is scaled up to make the bone whole
# (never flipped, at most 2.5 times), so punches aimed at the camera reach as far as punches across it.
def whole(v):
    l2 = np.hypot(v[:, 0], v[:, 1]); l3 = np.linalg.norm(v, axis=1)
    Lb = max(np.percentile(l2, 97), np.median(l3))
    g = np.clip(np.sqrt(np.maximum(Lb ** 2 - l2 ** 2, 0)) / np.maximum(np.abs(v[:, 2]), 1e-3), 1.0, 2.5)
    g = np.convolve(np.pad(g, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    out = v.copy(); out[:, 2] *= g
    return out
if A.depth:
    P = raw[:, :, :3].copy()
    for sh_, el_, wr_ in ((11, 13, 15), (12, 14, 16)):
        e2 = P[:, sh_] + whole(P[:, el_] - P[:, sh_]); w2 = e2 + whole(P[:, wr_] - P[:, el_])
        P[:, el_] = e2; P[:, wr_] = w2
    raw = np.concatenate([P, raw[:, :, 3:]], axis=2)
if A.leg_depth:
    # Side-on, the hero's left and right are the phone's depth, which the tracker only guesses: a front kick drifted
    # across the body and the feet crossed. A leg bone that shows its whole length in the picture cannot also point at
    # the phone, so the depth is set from what is missing of the bone's length (the tracker only says which way).
    def whole2(v):
        l2 = np.hypot(v[:, 0], v[:, 1]); Lb = 0.97 * np.percentile(l2, 80)   # a little short of whole: a standing leg reads as no depth at all
        g = np.clip(np.sqrt(np.maximum(Lb ** 2 - l2 ** 2, 0)) / np.maximum(np.abs(v[:, 2]), 1e-3), 0.0, 1.5)
        g = np.convolve(np.pad(g, 4, mode="edge"), np.ones(9) / 9, mode="valid")
        out = v.copy(); out[:, 2] *= g
        return out
    P = raw[:, :, :3].copy()
    for hp_, kn_, an_, he_, to_ in ((23, 25, 27, 29, 31), (24, 26, 28, 30, 32)):
        k2 = P[:, hp_] + whole2(P[:, kn_] - P[:, hp_]); a2 = k2 + whole2(P[:, an_] - P[:, kn_])
        # the tracker also reads the far leg as further off all the time: the usual (standing) offset is taken out
        k2[:, 2] -= np.median(k2[:, 2] - P[:, hp_, 2]); a2[:, 2] -= np.median(a2[:, 2] - P[:, hp_, 2]); sh_ = a2 - P[:, an_]
        P[:, kn_] = k2; P[:, an_] = a2; P[:, he_] += sh_; P[:, to_] += sh_
    raw = np.concatenate([P, raw[:, :, 3:]], axis=2)
# to (left, forward, up): Jay faces the camera at the start, so his left is the picture's right and forward is at us
J = np.stack([raw[:, :, 0], -raw[:, :, 2], -raw[:, :, 1]], axis=2)
dt = float(np.median(np.diff(t)))
# even time steps first
tu = np.arange(t[0], t[-1], dt)
J = np.stack([[np.interp(tu, t, J[:, j, c]) for c in range(3)] for j in range(33)], axis=0).transpose(2, 0, 1)
t = tu; n = len(t)
Jc = J.copy()                                            # the joints as the phone sees them (before the tip is taken out)
# the phone looks down a little: tip everything so the trunk is upright in the first half second
k0 = max(3, int(0.4 / dt))
trunk = ((J[:k0, SH_L] + J[:k0, SH_R]) / 2 - (J[:k0, HP_L] + J[:k0, HP_R]) / 2).mean(axis=0)
tip = math.atan2(trunk[1], trunk[2])                     # lean toward the camera = camera pitch
c, s = math.cos(tip), math.sin(tip)
J = np.stack([J[..., 0], J[..., 1] * c - J[..., 2] * s, J[..., 1] * s + J[..., 2] * c], axis=2)
J = gauss(J, 0.07 / dt)                                  # takes the tracker's jitter out
# A take filmed side-on: the whole take is turned about the upright so the hero starts facing forward. Travel across
# the picture (the tracker's surest reading) then becomes travel forward and back.
FACE = 0.0
if A.face:
    if A.face == 999:
        d_ = (J[:k0, HP_L] - J[:k0, HP_R]).mean(axis=0); FACE = math.atan2(-d_[1], d_[0])
    else:
        FACE = math.radians(A.face)
    c, s = math.cos(FACE), math.sin(FACE)
    J = np.stack([J[..., 0] * c - J[..., 1] * s, J[..., 0] * s + J[..., 1] * c, J[..., 2]], axis=2)
    print("note take turned %.0f deg so the hero starts facing forward" % math.degrees(FACE))
print("frames", n, "dt %.4f" % dt, "camera tip %.1f deg" % math.degrees(tip))

seg = lambda a, b: float(np.median(np.linalg.norm(J[:, a] - J[:, b], axis=1)))
J_LEG = (seg(HP_L, KN_L) + seg(KN_L, AN_L) + seg(HP_R, KN_R) + seg(KN_R, AN_R)) / 2
J_ARM = (seg(SH_L, EL_L) + seg(EL_L, WR_L) + seg(SH_R, EL_R) + seg(EL_R, WR_R)) / 2
S_LEG, S_ARM = H_LEG / J_LEG, H_ARM / J_ARM
print("Jay leg %.3f arm %.3f -> scales %.3f %.3f" % (J_LEG, J_ARM, S_LEG, S_ARM))

# ------------------------------------------------------------------ 2. travel over the floor, planted feet
low = np.minimum(np.minimum(J[:, HE_L, 2], J[:, TO_L, 2]), J[:, AN_L, 2] - 0.06), np.minimum(np.minimum(J[:, HE_R, 2], J[:, TO_R, 2]), J[:, AN_R, 2] - 0.06)
# A foot that is planted does not move in the picture (the phone is fixed). That is a far surer sign than the
# tracker's foot height, which reads a foot further from the camera as lifted (a cross-legged stance, a step back).
Pi = np.stack([[np.interp(tu, t_raw, IMG[:, j, c]) for c in range(2)] for j in range(33)], axis=0).transpose(2, 0, 1)
Pi = gauss(Pi, 0.05 / dt)
legpx = sum(np.linalg.norm(Pi[:, a] - Pi[:, b], axis=1) for a, b in ((HP_L, KN_L), (KN_L, AN_L), (HP_R, KN_R), (KN_R, AN_R))) / 2
ppm = gauss(legpx, 0.5 / dt) / J_LEG                     # pixels per metre where Jay is standing
ispd = lambda j: np.linalg.norm(np.gradient(Pi[:, j], dt, axis=0), axis=1) / ppm
still = []
for a_, he_, to_ in ((AN_L, HE_L, TO_L), (AN_R, HE_R, TO_R)):
    hgt_ = np.minimum(np.minimum(J[:, he_, 2], J[:, to_, 2]), J[:, a_, 2] - 0.06)
    lowest = np.minimum(low[0], low[1])
    # some part of the foot is still (a foot may pivot on its heel or its ball) and it is not held up high
    still.append((gauss(np.minimum(np.minimum(ispd(a_), ispd(he_)), ispd(to_)), 0.04 / dt) < 0.22) & (hgt_ < lowest + A.plant_gate))
sup = np.zeros(n, int)                                   # 0 = left foot carries the body, 1 = right
cur = 0 if low[0][0] <= low[1][0] else 1
for i in range(n):
    other = 1 - cur
    if still[cur][i]:
        pass
    elif still[other][i]:
        cur = other
    elif low[other][i] < low[cur][i] - 0.025:            # neither is still: the clearly lower foot carries the body
        cur = other
    sup[i] = cur
AN = (AN_L, AN_R)
# Jumps: when neither foot is still, the lowest point of either foot is compared in the picture with the floor line
# running from where the feet left it to where they land. Only a clear rise (5 cm or more) counts as a jump. In the
# air the body keeps drifting sideways as the picture shows; toward or away from the camera cannot be seen.
jump = np.zeros(n); lowpx = np.max(np.stack([Pi[:, j, 1] for j in (AN_L, HE_L, TO_L, AN_R, HE_R, TO_R)]), axis=0)
air_ = ~(still[0] | still[1]) & bool(A.find_jumps); i = 1
while i < n - 1:
    if air_[i]:
        b = i
        while b < n - 2 and (air_[b + 1] or (b + 3 < n and air_[b + 2:b + 4].any())):
            b += 1
        if (b - i) * dt >= 0.12:
            floor_ = np.interp(np.arange(i, b + 1), [i - 1, b + 1], [lowpx[i - 1], lowpx[b + 1]])
            h_ = (floor_ - lowpx[i:b + 1]) / ppm[i:b + 1]
            if h_.max() > 0.05:
                jump[i:b + 1] = np.clip(h_ - 0.02, 0, None)
                print("note jump %.2f-%.2f s, %.2f m high" % (t[i], t[b], h_.max()))
        i = b + 1
    i += 1
# A kick marked j is a jumping kick. Jay only hops in his kitchen, and a small hop is easily missed, so the jump is
# drawn: a clean arc 0.5 s long that tops out just before the kick lands, 0.16 m high on the hero.
for part in filter(None, A.strikes.split(",")):
    tm_ = part.split(":")[1].split("@")[0].split(">")[0]
    if "j" in tm_:
        tc_ = float(tm_.rstrip("cwefsxkj")) - 0.04
        jump = np.maximum(jump, (0.16 / S_LEG) * np.clip(1 - ((t - tc_) / 0.25) ** 2, 0, None))
        print("note jump drawn around %.2f s" % tc_)
jump = gauss(jump, 0.04 / dt); pim = (Pi[:, HP_L] + Pi[:, HP_R]) / 2
hip = np.zeros((n, 3))                                   # where the middle of the hips is over the floor
for i in range(1, n):
    a = AN[sup[i]]
    if jump[i] > 0.01:
        d_ = (pim[i, 0] - pim[i - 1, 0]) / ppm[i]
        hip[i, 0] = hip[i - 1, 0] + d_ * math.cos(FACE); hip[i, 1] = hip[i - 1, 1] + d_ * math.sin(FACE)
    else:
        hip[i, :2] = hip[i - 1, :2] - (J[i, a, :2] - J[i - 1, a, :2])
# The floor (--floor 1, for katas). A kata walks toward and away from the phone, which the tracker's own depth cannot
# follow. But the phone is fixed and the floor is flat, so where a planted foot is in the picture says exactly where it
# is on the floor. The phone's height and downward look come from the take itself: the further away Jay stands, the
# smaller he is and the higher up the picture his feet are. How far apart depth is spread (the lens) is set so that a
# stance facing the phone is as long as a stance facing sideways.
G = None
if A.floor:
    cx_, cy_ = T["size"][0] / 2, T["size"][1] / 2
    BON = ((11, 12), (23, 24), (11, 23), (12, 24), (23, 25), (25, 27), (24, 26), (26, 28), (11, 13), (13, 15), (12, 14), (14, 16))
    num_ = sum(np.linalg.norm(Pi[:, a_] - Pi[:, b_], axis=1) for a_, b_ in BON)
    den_ = sum(np.hypot(Jc[:, a_, 0] - Jc[:, b_, 0], Jc[:, a_, 2] - Jc[:, b_, 2]) for a_, b_ in BON)
    ppm2 = gauss(num_ / den_, 0.25 / dt)                 # pixels per metre at Jay, from every bone that shows its length
    CP = [(Pi[:, HE_L] + Pi[:, TO_L]) / 2, (Pi[:, HE_R] + Pi[:, TO_R]) / 2]     # where each foot meets the floor, in the picture
    both = still[0] & still[1]
    vv = ((CP[0][:, 1] + CP[1][:, 1]) / 2 - cy_)[both]; pp = ppm2[both]
    ca, cb = np.polyfit(vv, pp, 1)
    for _ in range(3):                                   # once more without the worst readings
        res = pp - (ca * vv + cb); ok_ = np.abs(res) < 2.0 * np.std(res) + 1e-9; ca, cb = np.polyfit(vv[ok_], pp[ok_], 1)
    def ground(uv, th):
        h_ = math.cos(th) / ca; f_ = cb * h_ / math.sin(th)
        yw = (uv[:, 1] - cy_) * math.cos(th) + f_ * math.sin(th); s_ = h_ / np.maximum(yw, 1e-3)
        return np.stack([s_ * (uv[:, 0] - cx_), -s_ * (-(uv[:, 1] - cy_) * math.sin(th) + f_ * math.cos(th))], axis=1), h_, f_
    def plants(k_):                                      # stretches a foot stands still for a quarter second or more
        out_ = []; i_ = 0
        while i_ < n:
            if still[k_][i_]:
                j_ = i_
                while j_ < n and still[k_][j_]:
                    j_ += 1
                if (j_ - i_) * dt >= 0.25:
                    out_.append((i_, j_))
                i_ = j_
            else:
                i_ += 1
        return out_
    PL = [plants(0), plants(1)]
    d_ = J[:, HP_L] - J[:, HP_R]; yw0 = np.arctan2(-d_[:, 1], d_[:, 0])
    def stance_gap(th):
        g_, _, _ = zip(*[ground(CP[k_], th) for k_ in (0, 1)]); side_, deep_ = [], []
        for a0, a1 in PL[0]:
            for b0, b1 in PL[1]:
                lo_, hi_ = max(a0, b0), min(a1, b1)
                if (hi_ - lo_) * dt >= 0.3:
                    v_ = np.median(g_[0][a0:a1], axis=0) - np.median(g_[1][b0:b1], axis=0); L_ = float(np.linalg.norm(v_))
                    yy = float(np.median(yw0[lo_:hi_]))
                    if L_ > 0.35:                        # a real stance, not feet together
                        (side_ if abs(math.sin(yy)) > 0.8 else deep_ if abs(math.cos(yy)) > 0.8 else []).append(L_)
        return (np.median(side_) if side_ else 0.0), (np.median(deep_) if deep_ else 0.0), len(side_), len(deep_)
    if A.cam > 0:
        TH = math.radians(A.cam)
    else:
        cand = np.radians(np.arange(3.0, 40.01, 0.25)); gaps = [stance_gap(th) for th in cand]
        if gaps[0][2] >= 2 and gaps[0][3] >= 2:
            TH = float(cand[int(np.argmin([abs(g_[0] - g_[1]) for g_ in gaps]))])
        else:
            TH = float(np.clip(tip, math.radians(3), math.radians(40)))
    G = []
    for k_ in (0, 1):
        g_, CAM_H, CAM_F = ground(CP[k_], TH); G.append(g_)
    sg_ = stance_gap(TH)
    print("note floor: phone %.2f m up, looking down %.1f deg, lens %.0f px; stances facing sideways %.2f m (%d), facing the phone %.2f m (%d)" % (CAM_H, math.degrees(TH), CAM_F, sg_[0], sg_[2], sg_[1], sg_[3]))
    # the hips: from each planted foot, the way to the hips is the tracker's; the foot's place on the floor is the picture's
    est = np.zeros((n, 2)); wsum = np.zeros(n)
    for k_, (he_, to_) in enumerate(((HE_L, TO_L), (HE_R, TO_R))):
        pl_ = np.zeros(n); gm_ = np.zeros((n, 2))
        for a0, a1 in PL[k_]:
            pl_[a0:a1] = 1; gm_[a0:a1] = np.median(G[k_][a0:a1], axis=0)
        w_ = gauss(pl_, 0.08 / dt) * pl_
        est += w_[:, None] * (gm_ - (J[:, he_, :2] + J[:, to_, :2]) / 2); wsum += w_
    have = wsum > 0.05
    corr = est[have] / wsum[have][:, None] - hip[have, :2]
    idx_ = np.arange(n)
    hip[:, :2] += gauss(np.stack([np.interp(idx_, idx_[have], corr[:, c_]) for c_ in (0, 1)], axis=1), 0.15 / dt)
hip[:, 2] = -np.minimum(low[0], low[1])                  # hips above the lowest foot
hip[:, :2] = gauss(hip[:, :2], 0.10 / dt)
hip[:, 2] = gauss(hip[:, 2], 0.18 / dt) + jump
W = J + hip[:, None, :]                                  # every joint in the room
stand_ankle = float(np.median(np.minimum(W[:, AN_L, 2], W[:, AN_R, 2])))

feet = {}
for side, (a, he, to) in (("L", (AN_L, HE_L, TO_L)), ("R", (AN_R, HE_R, TO_R))):
    p = W[:, a].copy()
    if A.foot_bias > 0:
        # The foot further from the camera reads as lifted (up to 0.2 m in a fighting stance), and a fighter bouncing
        # on his toes is never still enough to be caught as planted. The lowest the foot reads within a couple of
        # seconds is taken as the floor under it; a kick is over well inside that time.
        r_ = int(A.foot_bias / dt); z_ = np.pad(p[:, 2] - stand_ankle, r_, mode="edge")
        base = np.array([z_[i_:i_ + 2 * r_ + 1].min() for i_ in range(n)])
        p[:, 2] -= np.clip(gauss(base, 0.25 / dt), 0, 0.35)
        # the clip starts and ends standing: both feet on the floor
        p[:, 2] = stand_ankle + (p[:, 2] - stand_ankle) * np.clip((t - t[0]) / 0.2, 0, 1) * np.clip((t[-1] - t) / 0.2, 0, 1)
    free = p.copy()
    sp = np.linalg.norm(np.gradient(p[:, :2], dt, axis=0), axis=1)
    down = ((p[:, 2] < stand_ankle + 0.05) & (gauss(sp, 0.05 / dt) < 0.30)) | (still[0 if side == "L" else 1] & (gauss(sp, 0.05 / dt) < 0.45))
    down &= jump < 0.02                                  # in a jump no foot is planted
    # close one-frame gaps, drop very short contacts
    i = 0; lock = np.zeros(n); segs = []
    while i < n:
        if down[i]:
            j = i
            while j < n and down[j]:
                j += 1
            if (j - i) * dt >= 0.15:
                p[i:j, :2] = np.median(p[i:j, :2], axis=0)
                p[i:j, 2] = stand_ankle
                lock[i:j] = 1
                segs.append((i, j))
            i = j
        else:
            i += 1
    if G is not None and segs:
        # each plant is moved to where the picture puts that foot on the floor, and the steps between plants are
        # stretched to match, so a step toward the phone is as long as it really was
        k_ = 0 if side == "L" else 1; mids, offs = [], []
        for i_, j_ in segs:
            an_off = np.median(J[i_:j_, a, :2] - (J[i_:j_, he, :2] + J[i_:j_, to, :2]) / 2, axis=0)
            o_ = np.median(G[k_][i_:j_], axis=0) + an_off - p[i_, :2]
            mids += [i_, j_ - 1]; offs += [o_, o_]
        offs = np.array(offs); o_all = np.stack([np.interp(np.arange(n), mids, offs[:, c_]) for c_ in (0, 1)], axis=1)
        p[:, :2] += o_all; free[:, :2] += o_all
    w = gauss(lock, 0.05 / dt)[:, None]                  # ease in and out of each plant
    p = free * (1 - w) + p * w
    p = gauss(p, 0.04 / dt)
    p[:, 2] = np.maximum(p[:, 2], stand_ankle)
    d = W[:, to] - W[:, he]
    yaw = np.unwrap(np.arctan2(d[:, 0], d[:, 1]))        # toes: + = turned to the left
    yaw = gauss(yaw, 0.12 / dt)
    pitch = np.clip(np.arctan2(W[:, he, 2] - W[:, to, 2], np.linalg.norm(d[:, :2], axis=1) + 1e-6), 0, 1.0) * (1 - w[:, 0])
    feet[side] = dict(p=p, yaw=yaw, pitch=gauss(pitch, 0.08 / dt), lock=lock)

# The last stance: a step toward or away from the camera comes out short (depth again), so the feet can be told to
# finish a set distance apart. The foot that lands last simply lands further out, and the hips go half way with it.
if A.end_stance > 0:
    dvec = feet["L"]["p"][-1, :2] - feet["R"]["p"][-1, :2]; gap = float(np.linalg.norm(dvec)); want = A.end_stance / S_LEG
    if gap < want:
        land = {}
        for sd in ("L", "R"):
            lk = feet[sd]["lock"]; b = n - 1
            while b > 0 and lk[b] < 0.5:
                b -= 1
            while b > 0 and lk[b - 1] > 0.5:
                b -= 1
            a = b
            while a > 0 and lk[a - 1] < 0.5:
                a -= 1
            land[sd] = (a, b)
        sd = "L" if land["L"][1] >= land["R"][1] else "R"; a, b = land[sd]
        if b > a:
            w = np.clip((np.arange(n) - a) / float(b - a), 0, 1); w = (w * w * (3 - 2 * w))[:, None]
            off = dvec / max(gap, 1e-6) * (want - gap) * (1 if sd == "L" else -1)
            feet[sd]["p"][:, :2] += off * w; hip[:, :2] += 0.5 * off * w
            print("note end stance: %s foot lands %.2f m further out" % (sd, (want - gap) * S_LEG))

# body angles
def yaw_of(l, r, sig):
    d = W[:, l] - W[:, r]
    return gauss(np.unwrap(np.arctan2(-d[:, 1], d[:, 0])), sig / dt)   # + = turned to the left

hips_yaw = yaw_of(HP_L, HP_R, 0.12)
sh_yaw = yaw_of(SH_L, SH_R, 0.10)
ear_yaw = yaw_of(EAR_L, EAR_R, 0.15)
hc = (W[:, HP_L] + W[:, HP_R]) / 2
sc_ = (W[:, SH_L] + W[:, SH_R]) / 2
spine = sc_ - hc
fx, fy = np.sin(hips_yaw), np.cos(hips_yaw)              # the hips' forward, as (left, forward)
lean = gauss(np.arctan2(spine[:, 0] * fx + spine[:, 1] * fy, spine[:, 2]), 0.12 / dt)
tilt = gauss(np.arctan2(spine[:, 0] * fy - spine[:, 1] * fx, spine[:, 2]), 0.12 / dt)   # + = toward the left
lean0, tilt0 = float(np.median(lean[:k0])), float(np.median(tilt[:k0]))
# Posture: a martial artist's trunk stays close to upright, and the hero's big head makes any lean look like a
# hunch. Depth is also the tracker's weakest reading. So leans are slowed, halved and softly capped.
soft = lambda x: A.posture * np.tanh(x / A.posture)
lean_a = soft(gauss(lean - lean0, 0.22 / dt) * 0.5)
tilt_a = soft(gauss(tilt - tilt0, 0.22 / dt) * 0.5)
# Head: stays level and looks steadily where Jay looks, while the hips and shoulders turn under it.
look = gauss(ear_yaw, 0.30 / dt)

# ------------------------------------------------------------------ 3. take out the pauses, speed up evenly
def speed_of(j):
    return np.linalg.norm(np.gradient(W[:, j], dt, axis=0), axis=1)

energy = np.max(np.stack([speed_of(WR_L), speed_of(WR_R), speed_of(AN_L), speed_of(AN_R), speed_of(HP_L) * 2, speed_of(EL_L), speed_of(EL_R)]), axis=0)
rate = np.clip(gauss(energy, 0.08 / dt) / 0.45, A.hold, 1.0)
rate = gauss(rate, 0.10 / dt)
tau = np.concatenate([[0], np.cumsum((rate[1:] + rate[:-1]) / 2 * dt)]) / A.speed

# Strikes. Jay showed these slowly and softly; a strike reads as strong when the hand starts slow, arrives at top
# speed, stops dead for a moment at full reach, and the body is still while it does. The path stays his.
# Which moves are strikes is given by hand (--strikes "L:5.67,R:6.4c,RF:12.1": side and the source time it lands;
# LF/RF are kicks; a "c" means the punch starts from the fist chambered at the hip, which the camera often cannot
# see), because the tracker's depth is too soft to tell a punch from a block on its own.
LIMB = {"L": WR_L, "R": WR_R, "LF": AN_L, "RF": AN_R}
mid_sh = (W[:, SH_L] + W[:, SH_R]) / 2
def limb_path(s_):
    rel = W[:, LIMB[s_]] - (hc if s_.endswith("F") else mid_sh)
    return rel, gauss(np.linalg.norm(np.gradient(rel, dt, axis=0), axis=1), 0.03 / dt)
strikes = []                                             # (side, start index, impact index, from the chamber?)
kicks = []                                               # (side, peak index, peak height wanted on the hero or 0)
for part in filter(None, A.strikes.split(",")):
    s_, tm = part.split(":"); tm, _, kdir = tm.partition(">"); tm, _, high = tm.partition("@"); ch = "c" in tm; swing = "w" in tm
    fl = "".join(ch_ for ch_ in tm if ch_.isalpha()); tm = float(tm.rstrip("cwefsxkj")); rel, v = limb_path(s_)
    if s_.endswith("F"):                                 # a kick: w = a swinging kick (no stop), @0.9 = how high it peaks on the hero
        kicks.append((s_[0], int(np.argmin(np.abs(t - tm))), float(high) if high else 0.0, fl, float(kdir or 0)))
        if swing:
            continue
        if "s" in fl:                                    # a side kick: the thrust is the last 0.3 s before it lands
            j = int(np.argmin(np.abs(t - tm))); strikes.append((s_, max(0, j - int(0.30 / dt)), j, ch, fl))
            continue
    j = int(np.argmin(np.abs(t - tm))); lo = max(0, j - int(0.7 / dt))
    peak = lo + int(np.argmax(v[lo:j + 1]))
    a = peak
    while a > 0 and v[a] > 0.2 * v[peak] and v[a - 1] <= v[a] + 1e-9:
        a -= 1
    b = peak
    while b < min(n - 1, j + 2) and v[b] > 0.2 * v[peak]:    # never later than the marked landing time
        b += 1
    strikes.append((s_, a, b, ch, fl))
strikes.sort(key=lambda x: x[1])
kept = []
for st in strikes:                                       # one at a time: drop any that overlaps the one before
    if not kept or st[1] > kept[-1][2] + 2:
        kept.append(st)
    elif A.kata and st[2] > kept[-1][2] + 6:             # a kata's moves are all kept: one that follows closely starts as the last one lands
        kept.append((st[0], kept[-1][2] + 3, st[2], st[3], st[4]))
    elif A.kata:
        print("note kata: the move marked at %.2f s is too close to the one before and was dropped" % t[st[2]])
strikes = kept
chamber = {"L": np.zeros(n), "R": np.zeros(n)}           # 0..1: how much the fist is drawn to the hip before a punch
env = {"L": np.zeros(n), "R": np.zeros(n)}               # 0..1: how much "strike" each arm has in it
reach = {"L": np.zeros(n), "R": np.zeros(n)}             # 0..1: how much the arm is driven out to full length (not for an elbow)
front = {"L": np.zeros(n), "R": np.zeros(n)}             # 0..1: a straight punch: it goes out in front of the chest
cross = {"L": np.zeros(n), "R": np.zeros(n)}             # 0..1: a hook across the body: the fist stays in front of the chest
tau2 = tau.copy(); xp = []; fp = []; shift = 0.0; last = 0
for s_, a, b, ch, fl in strikes:
    rel, v = limb_path(s_)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rel[a:b + 1], axis=0), axis=1))]); q = q / max(q[-1], 1e-6)
    if s_.endswith("F") and "s" in fl:
        q = np.linspace(0, 1, b - a + 1)
    D = tau[b] - tau[a]; D2 = max(min(D, 4.0 / A.fps), D * A.snap)
    xp += list(tau[last:a] + shift); fp += list(range(last, a))
    xp += list(tau[a] + shift + D2 * np.sqrt(q) + np.arange(b - a + 1) * 1e-7); fp += list(range(a, b + 1))
    shift += D2 - D
    xp.append(tau[b] + shift + A.stick / A.fps); fp.append(b)            # the stick: nothing moves
    shift += A.stick / A.fps
    last = b + 1
    if s_ in env:
        c_ = b                                           # the strike stays out for as long as Jay holds it out
        while c_ < n - 1 and t[c_] - t[b] < 1.5 and np.hypot(*(rel[c_ + 1, [0, 2]] - rel[b, [0, 2]])) < 0.09:
            c_ += 1
        e_ = np.zeros(n); e_[a:b + 1] = q; e_[b:c_ + 1] = 1.0
        k = np.arange(c_ + 1, n); e_[c_ + 1:] = np.clip(1 - (t[k] - t[c_]) / 0.35, 0, 1)
        env[s_] = np.maximum(env[s_], e_)
        if "e" not in fl:
            reach[s_] = np.maximum(reach[s_], e_)
        if "f" in fl:
            front[s_] = np.maximum(front[s_], e_)
        if "x" in fl:
            cross[s_] = np.maximum(cross[s_], e_)
        if ch:
            k = np.arange(0, a); chamber[s_][:a] = np.maximum(chamber[s_][:a], np.clip(1 - (t[a] - t[k]) / 0.45, 0, 1))
            chamber[s_][a:b + 1] = np.maximum(chamber[s_][a:b + 1], (1 - q) ** 2)
    print("strike %s: source %.2f-%.2f s, %.2f s -> %.2f s" % (s_, t[a], t[b], D, D2))
if A.hikite:
    # In a kata every block and punch has the other fist pulling back to the hip. Seen from the front the phone cannot
    # tell a fist at the hip from one held out, so it is drawn: the other fist goes to the hip as the move lands and
    # waits there until its own next move starts (or for a second after the last move).
    hands_ = [st for st in strikes if st[0] in ("L", "R")]
    for k_, (s_, a, b, ch, fl) in enumerate(hands_):
        o_ = "R" if s_ == "L" else "L"; rel, v = limb_path(s_)
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rel[a:b + 1], axis=0), axis=1))]); q = q / max(q[-1], 1e-6)
        nx_ = next((st for st in hands_[k_ + 1:] if st[0] == o_), None)
        nxt = nx_[1] if nx_ else None
        e_ = min(n, nxt if nxt is not None else b + int(1.0 / dt))
        chamber[o_][a:b + 1] = np.maximum(chamber[o_][a:b + 1], q)
        chamber[o_][b:e_] = 1.0
        if nx_ and not nx_[3]:                           # its next move is a block: the fist leaves the hip early to wind up
            k = np.arange(b, e_); chamber[o_][b:e_] = np.minimum(chamber[o_][b:e_], np.clip((t[e_ - 1] - 0.25 - t[k]) / 0.35, 0, 1))
            chamber[o_][b:min(e_, b + int(0.15 / dt))] = 1.0
        if nxt is None:
            k = np.arange(e_, n); chamber[o_][e_:] = np.maximum(chamber[o_][e_:], np.clip(1 - (t[k] - t[e_ - 1]) / 0.4, 0, 1))
for s_ in chamber:
    chamber[s_] = gauss(chamber[s_], 0.05 / dt)
# Kicks: while the foot is in the air around the marked peak, the leg is driven right out and (if asked) the kick is
# raised to the height it is aimed at; the hero's legs are short, so Jay's height scaled down lands too low.
kenv = {"L": np.zeros(n), "R": np.zeros(n)}; kscale = {"L": np.ones(n), "R": np.ones(n)}
# A side kick (s) is drawn the way it is taught: the knee chambers up, the foot shoots out in a straight line at the
# target (>angle: 0 = the way the hero faced at the start, + = to his left), holds, comes back to the chamber, and
# only then follows Jay's leg down again.
side_kick = {}
# A swinging kick marked k (a crescent or spin kick) is fastest, and most blurred, just where the leg is straight: the tracker then reads a bent,
# wobbling knee that is not there. From about 0.2 s before the marked peak to 0.1 s after it the leg is eased straight
# along the line from the hip to where the foot is; outside that the knee bends as tracked.
kwin = {"L": np.zeros(n), "R": np.zeros(n)}
for sd, j, high, fl, kdir in kicks:
    hgt = feet[sd]["p"][:, 2] - stand_ankle
    if "k" in fl:
        w_ = np.clip((t - (t[j] - 0.38)) / 0.20, 0, 1) * np.clip((t[j] + 0.34 - t) / 0.26, 0, 1)
        kwin[sd] = np.maximum(kwin[sd], w_ * w_ * (3 - 2 * w_))
    if "s" in fl:
        a_s = max(0, j - int(0.30 / dt)); c_ = j
        while c_ < n - 1 and t[c_] - t[j] < 1.0 and hgt[c_ + 1] >= 0.85 * hgt[j]:
            c_ += 1
        q_ = np.clip((t - t[a_s]) / max(t[j] - t[a_s], 1e-6), 0, 1) * np.clip(1 - (t - t[c_]) / 0.34, 0, 1)
        up_ = np.clip((t - (t[a_s] - 0.40)) / 0.32, 0, 1); dn_ = np.clip(1 - (t - (t[c_] + 0.36)) / 0.40, 0, 1)
        w_ = np.minimum(np.minimum(up_, dn_), np.clip((t - t[0]) / 0.25, 0, 1)); w_ = w_ * w_ * (3 - 2 * w_)
        side_kick[sd] = dict(w=w_, q=q_, high=high or 0.74, dir=(math.sin(math.radians(kdir)), math.cos(math.radians(kdir))))
        print("note side kick %sF: chamber from %.2f s, out %.2f-%.2f s, held to %.2f s" % (sd, t[a_s] - 0.40, t[a_s], t[j], t[c_]))
    a = j
    while a > 0 and hgt[a] > 0.05:
        a -= 1
    b = j
    while b < n - 1 and hgt[b] > 0.05:
        b += 1
    e = np.clip(hgt[a:b + 1] / max(hgt[j], 1e-3), 0, 1)
    kenv[sd][a:b + 1] = np.maximum(kenv[sd][a:b + 1], e)
    if high > 0:
        kscale[sd][a:b + 1] = np.maximum(kscale[sd][a:b + 1], 1 + e * max(0.0, (high - H_ANKLE) / max(hgt[j] * S_LEG, 1e-3) - 1))
    print("kick %sF: in the air %.2f-%.2f s, peak %.2f m (hero %.2f)" % (sd, t[a], t[b], hgt[j], H_ANKLE + hgt[j] * S_LEG * kscale[sd][j]))
# A straight punch aimed at the camera: the tracker often cannot tell whether the fist is in front of the body or
# behind it. Across and up are sure, the arm's length is known, and a punch goes out in front of the chest.
W2 = W.copy()
for s_, (sh_, wr_) in (("L", (SH_L, WR_L)), ("R", (SH_R, WR_R))):
    if front[s_].max() > 0:
        o = W[:, wr_] - W[:, sh_]
        need = np.sqrt(np.maximum(J_ARM ** 2 - o[:, 0] ** 2 - o[:, 2] ** 2, 0)) * np.sign(np.cos(sh_yaw))
        wf = gauss(front[s_], 0.03 / dt) * np.clip(np.abs(np.cos(sh_yaw)) / 0.3, 0, 1)
        W2[:, wr_, 1] = W[:, sh_, 1] + o[:, 1] + (need - o[:, 1]) * wf
        print("note straight punch %s: depth set from the arm's length" % s_)
    if cross[s_].max() > 0:                              # a hook: never behind or inside the chest
        o = W2[:, wr_] - W2[:, sh_]; f0, f1 = np.sin(sh_yaw), np.cos(sh_yaw)
        lack = np.maximum(0.28 - (o[:, 0] * f0 + o[:, 1] * f1), 0) * gauss(cross[s_], 0.03 / dt)
        W2[:, wr_, 0] += f0 * lack; W2[:, wr_, 1] += f1 * lack
elbow = {s_: gauss(W2[:, el_] - (W2[:, sh_] + W2[:, wr_]) / 2, 0.10 / dt) for s_, (sh_, el_, wr_) in (("L", (SH_L, EL_L, WR_L)), ("R", (SH_R, EL_R, WR_R)))}
xp += list(tau[last:] + shift); fp += list(range(last, n))
xp = np.array(xp); fp = np.array(fp, float)
N = int(round(xp[-1] * A.fps)) + 1
out_tau = np.arange(N) / A.fps
src = np.interp(out_tau, xp, fp)                         # which source frame each game frame shows
tau = None
print("source %.2f s -> game %.2f s, %d frames at %d fps" % (t[-1] - t[0], xp[-1], N + A.end_hold, A.fps))


def samp(x):
    x = np.asarray(x, float)
    i0 = np.clip(np.floor(src).astype(int), 0, n - 2); f = src - i0
    f = f.reshape((-1,) + (1,) * (x.ndim - 1))
    return x[i0] * (1 - f) + x[i0 + 1] * f


open_spans = {"L": [], "R": []}
for part in filter(None, A.open.split(",")):
    side, span = part.split(":"); a, b = span.split("-")
    open_spans[side].append((float(a), float(b)))
t_src = samp(t)

# ------------------------------------------------------------------ 4. onto the hero
rig = bpy.data.objects["MartialArtistRig"]
old = bpy.data.actions.get(A.name)
if old:
    bpy.data.actions.remove(old)
act = bpy.data.actions.new(A.name); act.use_fake_user = True
if rig.animation_data is None:
    rig.animation_data_create()
rig.animation_data.action = act
PB = rig.pose.bones
for pb in PB:
    pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)

g_hip, g_hy, g_sy, g_ey, g_lean, g_tilt = samp(hip), samp(hips_yaw), samp(sh_yaw), samp(look), samp(lean_a), samp(tilt_a)
g_env = {s_: samp(env[s_]) for s_ in ("L", "R")}
g_ch = {s_: samp(chamber[s_]) for s_ in ("L", "R")}
g_ke = {s_: samp(kenv[s_]) for s_ in ("L", "R")}; g_ks = {s_: samp(kscale[s_]) for s_ in ("L", "R")}
g_jump = samp(jump)
g_kw = {s_: samp(kwin[s_]) for s_ in ("L", "R")}
LEG_FULL = rig.data.bones["thigh.L"].length + rig.data.bones["shin.L"].length
g_sk = {s_: dict(side_kick[s_], w=samp(side_kick[s_]["w"]), q=samp(side_kick[s_]["q"])) for s_ in side_kick}
knee = {s_: gauss(W[:, kn_] - (W[:, hp_] + W[:, an_]) / 2, 0.08 / dt) for s_, (hp_, kn_, an_) in (("L", (HP_L, KN_L, AN_L)), ("R", (HP_R, KN_R, AN_R)))}
g_kn = {s_: samp(knee[s_]) for s_ in ("L", "R")}
g_W = samp(W2); g_el = {s_: samp(elbow[s_]) for s_ in ("L", "R")}; g_rc = {s_: samp(reach[s_]) for s_ in ("L", "R")}
for s_ in ("L", "R"):                                    # a crescent or spin kick lands with the toes pulled up, not hanging
    feet[s_]["pitch"] = feet[s_]["pitch"] * (1 - kwin[s_]) - 0.30 * kwin[s_]
g_feet = {s: {k: samp(v) for k, v in feet[s].items()} for s in feet}
origin = np.array([hip[0, 0], hip[0, 1]])                # the hero starts on its own spot
ankle_mid0 = ((feet["L"]["p"][0, :2] + feet["R"]["p"][0, :2]) / 2)
FIST, OPEN = (1.0, 1.0, 1.0), (0.55, 1.75, 0.95)
# The kata's own shape (--kata). The video gives the timing, the turns, the steps and the working hand. What the phone
# reads poorly (how deep the stance is, where the hips sit, how far they turn) comes from the kata's written steps and
# the stance art (claude-kata-moves): every move lands in a front stance facing the way the kata says, front foot 0.30
# ahead and back foot 0.26 behind, 0.20 apart side to side, back foot turned out 35 degrees, hips 0.11 lower, turned as
# the technique is taught, and held still until the next move begins. The foot that did not step stays exactly where
# it was, so the steps add up to the kata's floor pattern. Between moves the filmed motion is kept, bent to fit.
g_dyaw = np.zeros(N); g_hw = np.zeros(N)
# A high block's arm is drawn longer (Jay, Dec 17: "there still isn't much slant on the elbow for the high block ... all high
# blocks should look uniform"). The hero's arm is too short to hold a fist in front of the forehead with the elbow
# bent, so for the block the upper arm and forearm stretch by ARM_HIGH along their length, which lets the elbow rise
# out to the side and the forearm lie on a slant. k_as: how much of that stretch each arm has on each picture.
ARM_HIGH = 1.8
k_as = {"L": np.zeros(N), "R": np.zeros(N)}
for s_ in ("L", "R"):
    rig.data.bones["forearm." + s_].inherit_scale = "NONE"; rig.data.bones["hand." + s_].inherit_scale = "NONE"
k_mw = {"L": np.zeros(N), "R": np.zeros(N)}; k_mt = {"L": np.zeros((N, 3)), "R": np.zeros((N, 3))}
k_ew = {"L": np.zeros(N), "R": np.zeros(N)}; k_el = {"L": np.zeros((N, 3)), "R": np.zeros((N, 3))}
k_pw = {"L": np.zeros(N), "R": np.zeros(N)}; k_pt = {"L": np.zeros((N, 3)), "R": np.zeros((N, 3))}
k_op = {"L": np.zeros(N, bool), "R": np.zeros(N, bool)}
n_reach = [0]
k_fw = {"L": np.zeros(N), "R": np.zeros(N)}; k_fq = {"L": np.zeros(N), "R": np.zeros(N)}; k_fd = {"L": np.zeros(N), "R": np.zeros(N)}   # a front kick's snap
k_sw = {"L": np.zeros(N), "R": np.zeros(N)}              # a foot sweep (Nahanchi): 0..1, how far the foot is drawn up in front of the other knee
e_prev = {}
drawn_legs = []                                          # (side, first frame, last frame): a leg whose step is drawn, not traced
if A.kata:
    KB = [b_ for st_ in json.load(open(A.kata))["steps"] for b_ in st_.get("beats", []) if b_.get("lead")]   # a move with no front foot (feet together) is left as filmed
    HS = sorted(strikes, key=lambda x: x[2])
    # each technique as the stance art draws it, left foot forward: how far the hips turn (+ = right shoulder forward),
    # where the working fist stops (out to its own side, ahead, up) and, for the blocks that need it, where the elbow
    # points (out, ahead, up). "rear" is the same technique done with the back hand.
    ART = {"low-block": (-30, (0.18, 0.31, 0.45), None), "punch": (-14, (0.02, 0.42, 0.69), None), "punch/rear": (22, (0.02, 0.44, 0.69), None),
           "inside-block": (-22, (-0.05, 0.25, 0.93), (0.25, 0.2, -0.9)), "inside-block/rear": (12, (-0.05, 0.27, 0.93), (0.25, 0.2, -0.9)),
           "high-block": (-38, (-0.05, 0.24, 1.07), (0.75, 0.1, 0.35)), "backfist": (-28, (0.15, 0.41, 0.95), (0.6, 0.0, 0.5)),
           "spear-hand": (-18, (0.01, 0.46, 0.71), None)}
    # Techniques that use both hands (Dec 17, the Pinons and Nahanchi): where each hand stops, for the hand on the lead
    # foot's side and for the other one: (out to its own side, ahead, up, open hand?). A beat's own "hands"
    # ({"L": [out, ahead, up, open], ...}) is used before these.
    # A hand may also say where its elbow points (out, ahead, up) as three more numbers. The big head hides a fist held
    # over it, so a high block stops in front of the forehead, where it can be seen.
    HIP_ = (0.17, 0.0, 0.56, 0)
    POSE = {"knife-hand": {"lead": (0.10, 0.31, 0.88, 1, 0.35, 0.0, -0.9), "rear": (0.12, 0.10, 0.68, 1)},          # the free hand palm up at the ribs (Jay, Dec 17)
            "outside-block": {"lead": (0.15, 0.30, 0.86, 0, 0.3, 0.05, -0.9), "rear": (0.02, 0.31, 1.06, 0, 0.8, 0.1, 0.35)},
            "outside-block-hip": {"lead": (0.15, 0.24, 0.94, 0, 0.3, 0.0, -0.9), "rear": HIP_},
            "spear-hand": {"lead": (0.01, 0.46, 0.71, 1), "rear": (-0.05, 0.24, 0.62, 1)},
            "punch": {"lead": (0.02, 0.42, 0.69, 0), "rear": HIP_}, "low-block": {"lead": (0.18, 0.31, 0.45, 0), "rear": HIP_},
            "high-block": {"lead": (0.0, 0.33, 1.16, 0, 0.8, -0.1, 0.5), "rear": HIP_},   # out in front of the forehead, clear of the head (Jay, Dec 17)
            "reinforced-block": {"lead": (0.16, 0.25, 0.96, 0, 0.3, 0.0, -0.9), "rear": (-0.09, 0.17, 0.76, 0)}}
    ART.update({"knife-hand": (-35, None, None), "outside-block": (15, None, None), "outside-block-hip": (-15, None, None), "reinforced-block": (-20, None, None), "body-block": (-25, (0.10, 0.28, 0.92), None),
                "hammer-fist": (-25, (0.10, 0.36, 0.62), None), "face-punch": (-14, (0.02, 0.42, 0.90), None), "face-punch/rear": (22, (0.02, 0.44, 0.90), None)})
    sm_ = lambda u: u * u * (3 - 2 * u)
    last_kick = [None]
    parks = []; beat_fr = []                             # beat_fr: every marked move in order (kicks too), for the game's step cuts
    crescents = []                                       # (side, frame, the hold that follows): stepping crescent kicks that are drawn (Pinon 3)
    if len(KB) != len(HS):
        print("note kata: %d written moves but %d marked moves; the first %d are matched" % (len(KB), len(HS), min(len(KB), len(HS))))
    DIRS = {"F": 0.0, "L": math.pi / 2, "R": -math.pi / 2, "B": math.pi, "FL": math.pi / 4, "FR": -math.pi / 4, "BL": 3 * math.pi / 4, "BR": -3 * math.pi / 4}
    # Stances other than the front stance (a beat's "stance"; Dec 17, for the Pinons and Nahanchi, from Toni Kennerson's
    # written steps): where the lead foot and the other foot stand from the stance's own spot (ahead, to the lead side),
    # where the hips sit (ahead), how far they drop, and how far the lead / other foot turns out (degrees).
    STANCES = {"front": ((0.30, 0.10), (-0.26, -0.10), 0.05, 0.11, 5, 35), "cat": ((0.21, 0.03), (-0.05, -0.06), -0.03, 0.10, 0, 45),
               "horse": ((0.0, 0.29), (0.0, -0.29), 0.0, 0.15, 12, 12), "together": ((0.0, 0.07), (0.0, -0.07), 0.0, 0.0, 8, 8),
               "open": ((0.0, 0.16), (0.0, -0.16), 0.0, 0.0, 8, 8),
               # crossed legs (Pinon 1): the lead foot set down across the other, both knees bent, the back heel up
               "cross": ((0.08, -0.05), (-0.09, 0.05), 0.0, 0.09, 40, 0)}
    x_hxy = (g_hip[:, :2] - ankle_mid0) * S_LEG
    x_hz = np.minimum(H_HIP + g_jump * S_LEG, H_ANKLE + (g_hip[:, 2] - stand_ankle) * S_LEG)
    x_f = {s_: (g_feet[s_]["p"][:, :2] - ankle_mid0) * S_LEG for s_ in ("L", "R")}
    x_up = {s_: (g_feet[s_]["p"][:, 2] - stand_ankle) * S_LEG for s_ in ("L", "R")}
    x_ct = g_sy - g_hy
    near = lambda tgt, ref: tgt + 2 * math.pi * round((ref - tgt) / (2 * math.pi))
    lockb = (feet["L"]["lock"] > 0.5) & (feet["R"]["lock"] > 0.5)
    holds = []; prev = {s_: x_f[s_][0].copy() for s_ in ("L", "R")}; pF = 0
    for k_, (bt, (hs_, a, b, ch, fl)) in enumerate(zip(KB, HS)):
        F = int(np.searchsorted(src, b - 1e-6)); nx = HS[k_ + 1][1] if k_ + 1 < len(HS) else n - 1
        if hs_.endswith("F"):
            # A kick: the legs are the video's (driven out by the kick rules). The hands are the kata's: the fist on
            # the kicking side waits at its hip, and the other hand either stacks on top of it (where the sheet says
            # "catch") or comes in front of the belt.
            if "kick" not in bt["move"]:
                print("note kata: move %d is written %s but a kick is marked there" % (k_ + 1, bt["move"]))
            ks = 1.0 if hs_[0] == "L" else -1.0; ot = "R" if hs_[0] == "L" else "L"
            f0 = holds[-1]["H"] if holds else max(0, F - 20)
            nh = next((st_ for st_ in HS[k_ + 1:] if st_[0] in ("L", "R")), None)
            f1 = int(np.searchsorted(src, nh[1] - 1e-6)) if nh else min(N - 1, F + 15)
            last_kick[0] = F
            if bt.get("hands") == "keep" and holds and holds[-1].get("hp2"):
                # Both hands stay exactly where the last position left them until the foot is down again (Jay, Dec 17:
                # "leave the hand that's getting ready to punch on hip until the foot hits the ground, then let it fire").
                hl_ = holds[-1]; yq_ = hl_["hy"] + hl_["ct"]; lq_ = np.array([math.cos(yq_), -math.sin(yq_)]); fq_ = np.array([math.sin(yq_), math.cos(yq_)])
                for k2, (p2_, _o) in hl_["hp2"].items():
                    parks.append((k2, hl_["H"], min(N - 1, F + 10), np.array([float((p2_[:2] - hl_["hxy"]) @ lq_), float((p2_[:2] - hl_["hxy"]) @ fq_), p2_[2] - hl_["hz"]])))
            elif isinstance(bt.get("hands"), dict):       # this kick has its own hands (a block thrown with the kick): they arrive as the leg goes out
                for k2, v2 in bt["hands"].items():
                    parks.append((k2, max(0, F - 1), f1, np.array([(1.0 if k2 == "L" else -1.0) * v2[0], v2[1], v2[2] - H_HIP])))
            else:
                parks.append((hs_[0], f0, f1, np.array([ks * 0.15, -0.08, 0.145])))
                parks.append((ot, f0, f1, np.array([ks * 0.13, -0.05, 0.24]) if "stacked" in str(bt.get("anim", "")) else np.array([ks * 0.06, 0.05, 0.17])))
            if "front-kick" in bt["move"]:
                # A front kick snaps (Jay, Dec 17: "a bend at the knee and then extension, not just a straight lifting
                # of the leg"): the knee comes up with the foot hanging under it, the foot shoots out, comes back to
                # the bent knee, and only then goes down. q: 0 = knee up and bent, 1 = leg out.
                s0 = hs_[0]; yk = near(DIRS[bt["dir"]], g_hy[F]) if bt.get("dir") else g_hy[F]
                for i_ in range(max(0, F - 13), min(N, F + 15)):
                    u_ = i_ - F
                    w_ = sm_((u_ + 13) / 6.0) if u_ < -7 else (1.0 if u_ <= 8 else 1 - sm_((u_ - 8) / 6.0))
                    q_ = 0.0 if u_ <= -4 else (((u_ + 4) / 4.0) ** 2 if u_ < 0 else (1.0 if u_ <= 2 else max(0.0, 1 - (u_ - 2) / 4.0)))
                    if w_ > k_fw[s0][i_]:
                        k_fw[s0][i_] = w_; k_fq[s0][i_] = q_; k_fd[s0][i_] = yk
                g_ke[s0][max(0, F - 16):min(N, F + 18)] = 0.0
            if "crescent-kick" in bt["move"]:
                # A stepping crescent kick (Pinon 3, Dec 17: the step into each wing block). Coming at the phone it is
                # read as a shuffle, so it is drawn: the foot leaves the last stance's spot, lifts with the knee bent,
                # swings round in an arc and comes down on its spot in the stance that follows.
                crescents.append((hs_[0], F, len(holds), bt.get("lift", 0.26), bt.get("arc", 0.20)))   # a beat may say how high and how wide
                g_ke[hs_[0]][max(0, F - 16):min(N, F + 18)] = 0.0; g_ks[hs_[0]][max(0, F - 16):min(N, F + 18)] = 1.0
            if "sweep" in bt["move"]:
                # Nahanchi's foot sweep (Dec 17): the foot is drawn up in front of the other knee, the knee out to its
                # own side, and set down again; the video's own lift is small on the hero's short legs and is flattened
                # between two positions that share a stance. "sweep": [frames up, held, down] changes its timing.
                s0 = hs_[0]; su_, sh_, sd_ = bt.get("sweep", (8, 4, 8))
                for i_ in range(max(0, F - su_ - 1), min(N, F + sh_ + sd_ + 1)):
                    u_ = i_ - F
                    w_ = sm_(max(0.0, (u_ + su_) / float(su_))) if u_ < 0 else (1.0 if u_ <= sh_ else 1 - sm_(min(1.0, (u_ - sh_) / float(sd_))))
                    k_sw[s0][i_] = max(k_sw[s0][i_], w_)
                g_ke[s0][max(0, F - su_ - 3):min(N, F + sh_ + sd_ + 3)] = 0.0
            beat_fr.append(dict(F=F, H=min(N - 1, F + 3)))
            continue
        if "kick" in bt["move"]:
            print("note kata: move %d is written as a kick but a hand move is marked there" % (k_ + 1))
        he = b + 2
        while he < min(nx - 1, b + int(2.0 / dt)) and lockb[he] and abs(hips_yaw[he] - hips_yaw[b]) < 0.25:
            he += 1
        H = max(F + A.stick, int(np.searchsorted(src, he, side="right")) - 1)
        if bt.get("hold"):                                # the video's legs could not show how long it is held: the steps say (seconds)
            H = max(H, F + int(round(bt["hold"] * A.fps)))
        yT = near(DIRS[bt["dir"]], g_hy[F]); sg = 1.0 if bt["lead"] == "L" else -1.0
        if abs(yT - g_hy[F]) > 1.0:
            print("note kata: move %d is written facing %s but the video reads %.0f deg off that" % (k_ + 1, bt["dir"], math.degrees(g_hy[F] - yT)))
        d_ = np.array([math.sin(yT), math.cos(yT)]); l_ = np.array([math.cos(yT), -math.sin(yT)])
        stn = bt.get("stance", "front"); SF, SB, s_fw, s_drop, s_yf, s_yb = STANCES[stn]
        offs = {"front": SF[0] * d_ + sg * SF[1] * l_, "back": SB[0] * d_ + sg * SB[1] * l_}
        fs_, bs_ = ("L", "R") if sg > 0 else ("R", "L")
        seen = float((x_f[fs_][F] - x_f[bs_][F]) @ d_)
        if seen < 0 and stn in ("front", "cat"):
            print("note kata: move %d is written %s foot forward but the video reads the other foot in front" % (k_ + 1, bt["lead"]))
        mv = {s_: float(np.linalg.norm(x_f[s_][F] - x_f[s_][pF])) for s_ in ("L", "R")}
        an = bt.get("anchor") or ("L" if mv["L"] <= mv["R"] else "R"); an_ = an; an = an if an in ("L", "R") else "L"   # the foot that stayed where it was ("anchor" names it when the video cannot tell)
        O = prev[an] - offs["front" if an == fs_ else "back"]
        if an_ == "mid":                                  # neither foot stays: both go out evenly from the middle (the inward posture)
            O = 0.5 * (prev["L"] + prev["R"]) - 0.5 * (offs["front"] + offs["back"])
        if bt.get("travel") and holds:                    # both feet moved (a cross step): the stance is this far on from the last one
            O = holds[-1]["O"] + bt["travel"][1] * np.array([math.sin(DIRS[bt["travel"][0]]), math.cos(DIRS[bt["travel"][0]])])
        elif bt.get("travel"):
            O = x_hxy[0] + bt["travel"][1] * np.array([math.sin(DIRS[bt["travel"][0]]), math.cos(DIRS[bt["travel"][0]])])
        base = bt["move"].replace("reverse-", "")
        art = ART.get(base + "/rear") if hs_ != bt["lead"] else ART.get(base)
        art = art or ART.get(base) or ((-20 if stn == "front" else 0), None, None)
        if "twist" in bt:
            art = (bt["twist"], art[1], art[2])
        if stn in ("horse", "together", "open"):          # square stances: the hips face the way the beat says
            art = (0, art[1], art[2])
        tw = -math.radians(art[0]) * sg                  # + = turned to the left
        # where the working fist stops, from the stance art, the same every time (Jay, Dec 16): a low block out over the
        # front knee, a punch on the middle line at the solar plexus
        hsg = 1.0 if hs_ == "L" else -1.0
        hp3 = np.array([*(O + hsg * art[1][0] * l_ + art[1][1] * d_), art[1][2]]) if art[1] else None
        hel = np.array(art[2], float) / np.linalg.norm(art[2]) if art[2] else None
        Fs = max(0, int(np.searchsorted(src, a - 1e-6)))
        if last_kick[0] is not None:                      # the move after a kick does not start before the kicking foot is down
            Fs = max(Fs, min(F - 3, last_kick[0] + 10)); last_kick[0] = None
        if bt.get("wind"):                                # the hands set off at least this many pictures before they land (a move the video's speed reads as only a flick)
            Fs = min(Fs, max(holds[-1]["F"] + 2 if holds else 0, F - int(bt["wind"])))
            if holds:
                holds[-1]["H"] = max(holds[-1]["F"] + 1, min(holds[-1]["H"], Fs))
        tgt = dict(O=O.copy(), dir=bt["dir"], F=F, H=H, Fs=Fs, hand=hs_, hp=hp3, el=hel, hxy=O + s_fw * d_, hz=H_HIP - s_drop, hy=yT - tw, ct=-0.45 * tw, ey=near(DIRS[bt["look"]], yT) if bt.get("look") else yT,
                   f={fs_: O + offs["front"], bs_: O + offs["back"]}, fy={fs_: yT + sg * math.radians(s_yf), bs_: yT - sg * math.radians(s_yb)})
        ph = {}
        # "lead" is the hand that does the technique (the marked one); "rear" is the other hand
        for nm_, side_ in (("lead", hs_), ("rear", "R" if hs_ == "L" else "L")):
            if nm_ in POSE.get(base if bt.get("pose", 1) else "", {}):
                ph[side_] = POSE[base][nm_]
        ph.update({k2: tuple(v2) for k2, v2 in bt.get("hands", {}).items()})
        tgt["hp2"] = {k2: (np.array([*(O + (1.0 if k2 == "L" else -1.0) * v2[0] * l_ + v2[1] * d_), v2[2]]), bool(v2[3]) if len(v2) > 3 else False) for k2, v2 in ph.items()}
        tgt["early"] = bt.get("early", ""); tgt["move"] = bt["move"]
        if bt.get("step"):                                # "step": lift (m): the foot that moves goes straight to its new spot, drawn (the filmed legs crossed)
            crescents.append(("R" if an == "L" else "L", F - 10, len(holds), float(bt["step"]), 0.0))
        tgt["wind"] = int(bt.get("wind", 0))
        tgt["el2"] = {k2: np.array(v2[4:7], float) / np.linalg.norm(v2[4:7]) for k2, v2 in ph.items() if len(v2) >= 7}
        if tgt["hp2"]:
            tgt["hp"] = None; tgt["el"] = None
        if bt.get("reach"):
            # Both hands reach back over the other side before the block snaps forward (Jay, Dec 17, the knife hands:
            # "my hands reach behind me before snapping forward"). Until then they stay where the last block left them,
            # so the free hand does not drop to the hip between two knife hands.
            if holds and holds[-1].get("hp2") and "knife-hand" in KB[k_ - 1]["move"]:
                hl_ = holds[-1]; yq_ = hl_["hy"] + hl_["ct"]; lq_ = np.array([math.cos(yq_), -math.sin(yq_)]); fq_ = np.array([math.sin(yq_), math.cos(yq_)])
                for k2, (p2_, _o) in hl_["hp2"].items():
                    parks.append((k2, hl_["H"], max(hl_["H"] + 2, F - 24), np.array([float((p2_[:2] - hl_["hxy"]) @ lq_), float((p2_[:2] - hl_["hxy"]) @ fq_), p2_[2] - hl_["hz"]])))
            ot_ = "R" if hs_ == "L" else "L"
            parks.append((hs_, F - 14, F - 8, np.array([-hsg * 0.12, 0.14, 0.31])))
            parks.append((ot_, F - 14, F - 8, np.array([-hsg * 0.27, -0.10, 0.29])))
        holds.append(tgt); beat_fr.append(tgt); prev = {s_: tgt["f"][s_].copy() for s_ in ("L", "R")}; pF = F
    if not holds:
        raise SystemExit("kata: no hand moves marked")
    if A.center:
        # The floor pattern sits evenly either side of the starting spot (Jay, Dec 16: the hero drifted to one side).
        # Which foot stays put on the first move decides where the whole pattern lies, and the phone often reads the
        # wrong one. The line the kata walks up and down (its moves facing front and back) is put through the spot the
        # hero starts on; every move shifts together. (Front to back is left alone: a kata starts at one end of its line.)
        for ax_, ds_ in ((0, ("F", "B")),):
            on_ = [h_["hxy"][ax_] for h_ in holds if h_["dir"] in ds_]
            if on_:
                # A kata whose first move faces the front starts on that line, so that move stays over the start (no slide).
                sh_ = float(x_hxy[0][ax_] - (on_[0] if holds[0]["dir"] == "F" else (min(on_) + max(on_)) / 2))
                for h_ in holds:
                    h_["hxy"] = h_["hxy"].copy(); h_["hxy"][ax_] += sh_
                    for s_ in ("L", "R"):
                        h_["f"][s_] = h_["f"][s_].copy(); h_["f"][s_][ax_] += sh_
                    if h_["hp"] is not None:
                        h_["hp"] = h_["hp"].copy(); h_["hp"][ax_] += sh_
                    h_["O"][ax_] += sh_
                    for k2 in h_.get("hp2", {}):
                        h_["hp2"][k2][0][ax_] += sh_
                print("note kata: the floor pattern moved %.2f m %s to sit evenly about the start" % (abs(sh_), (("right", "left"), ("back", "forward"))[ax_][sh_ > 0]))
    for k_ in range(len(holds) - 1):                     # a hold never runs into the next move
        holds[k_]["H"] = max(holds[k_]["F"] + 1, min(holds[k_]["H"], holds[k_ + 1]["F"] - 6))
    sm_ = lambda u: u * u * (3 - 2 * u)
    def fit(x, key, sub=None, wrap=False, pin=False):
        """The filmed curve x bent so that it is exactly the written value through every hold. pin: between two holds
        that stand on the same spot (a block, a trap and a punch in one stance) it does not leave the written value
        at all, and after the last hold it keeps its place instead of drifting back to the filmed one, so the feet
        do not slide."""
        same_ = lambda k_: pin and k_ > 0 and all(np.allclose(holds[k_]["f"][q_], holds[k_ - 1]["f"][q_], atol=0.02) for q_ in ("L", "R"))
        x = np.array(x, float); out_ = x.copy(); val = lambda h_: (h_[key][sub] if sub else h_[key])
        T_ = [np.asarray(near(val(h_), x[h_["F"]]) if wrap else val(h_), float) for h_ in holds]
        for k_, h_ in enumerate(holds):
            out_[h_["F"]:h_["H"] + 1] = T_[k_]
            a0, o0 = (0, 0.0) if k_ == 0 else (holds[k_ - 1]["H"], T_[k_ - 1] - x[holds[k_ - 1]["H"]])
            o1 = T_[k_] - x[h_["F"]]
            for i_ in range(a0 + 1, h_["F"]):
                u_ = sm_((i_ - a0) / (h_["F"] - a0)); out_[i_] = (T_[k_ - 1] * (1 - u_) + T_[k_] * u_) if same_(k_) else x[i_] + o0 * (1 - u_) + o1 * u_
        hl = holds[-1]; o0 = T_[-1] - x[hl["H"]]
        for i_ in range(hl["H"] + 1, N):
            out_[i_] = x[i_] + o0 * (1.0 if pin else 1 - sm_(min(1.0, (i_ - hl["H"]) / max(1, min(N - 1 - hl["H"], 45)))))
        return out_
    old_yc = g_sy.copy()
    k_hxy = fit(x_hxy, "hxy", pin=True); k_hz = fit(x_hz, "hz"); k_hy = fit(g_hy, "hy", wrap=True); k_ct = fit(x_ct, "ct"); g_ey = fit(g_ey, "ey", wrap=True)
    g_hip = g_hip.copy(); g_hip[:, :2] = k_hxy / S_LEG + ankle_mid0; g_hip[:, 2] = (k_hz - H_ANKLE) / S_LEG + stand_ankle
    g_hy = k_hy; g_sy = k_hy + k_ct / (1 + 0.2 * np.maximum(g_env["L"], g_env["R"]))
    g_dyaw = (k_hy + k_ct) - old_yc
    for h_ in holds:
        g_hw[h_["F"]:h_["H"] + 1] = 1.0
    g_hw = gauss(g_hw, 2.0); g_lean = g_lean * (1 - g_hw); g_tilt = g_tilt * (1 - g_hw)
    zero = [dict(h_, z=0.0) for h_ in holds]
    for s_ in ("L", "R"):
        ft = g_feet[s_]; ft["p"] = ft["p"].copy()
        ft["p"][:, :2] = fit(x_f[s_], "f", s_, pin=True) / S_LEG + ankle_mid0
        ft["yaw"] = fit(ft["yaw"], "fy", s_, wrap=True, pin=True)
        holds, keep_ = zero, holds
        ft["p"][:, 2] = np.maximum(fit(x_up[s_], "z", pin=True), 0.0) / S_LEG + stand_ankle; ft["pitch"] = fit(ft["pitch"], "z", pin=True)
        holds = keep_
    for sd_, Fk, kn, lift_, arc_ in crescents:                        # the drawn crescent kicks (see above)
        if 0 < kn < len(holds):
            hp_, hn_ = holds[kn - 1], holds[kn]; p0, p1 = hp_["f"][sd_], hn_["f"][sd_]; ot_ = "R" if sd_ == "L" else "L"
            f0 = max(hp_["H"], Fk - 9); f1 = max(f0 + 6, min(Fk + 9, hn_["F"] - 2))
            m_ = (p1 - p0) / max(1e-6, float(np.linalg.norm(p1 - p0))); o_ = (1.0 if sd_ == "L" else -1.0) * np.array([m_[1], -m_[0]])
            stays = bool(np.allclose(hp_["f"][ot_], hn_["f"][ot_], atol=0.03))
            drawn_legs.append((sd_, hp_["H"], min(N - 1, max(hn_["F"], f1))))
            for i_ in range(hp_["H"], min(N, max(hn_["F"], f1) + 1)):
                u_ = sm_(min(1.0, max(0.0, (i_ - f0) / (f1 - f0)))); a_ = math.sin(math.pi * u_)
                g_feet[sd_]["p"][i_, :2] = (p0 + (p1 - p0) * u_ + o_ * arc_ * a_) / S_LEG + ankle_mid0
                g_feet[sd_]["p"][i_, 2] = stand_ankle + lift_ * a_ ** 0.8 / S_LEG
                # the hips go from the one stance to the next with the step, and the foot he turns on stays on its spot
                v_ = sm_(min(1.0, max(0.0, (i_ - (f0 - 4)) / (f1 + 2 - (f0 - 4)))))
                k_hxy[i_] = hp_["hxy"] + (hn_["hxy"] - hp_["hxy"]) * v_; k_hz[i_] = hp_["hz"] + (hn_["hz"] - hp_["hz"]) * v_ + 0.27 * lift_ * a_
                g_hip[i_, 2] = (k_hz[i_] - H_ANKLE) / S_LEG + stand_ankle
                if stays:
                    g_feet[ot_]["p"][i_, :2] = hp_["f"][ot_] / S_LEG + ankle_mid0; g_feet[ot_]["p"][i_, 2] = stand_ankle
    # A standing foot stays where it stands (Jay, Dec 17: "sliding around like crazy"). Where the hips, bent to the
    # written stances on their own, end up further from a standing foot than the short leg reaches (through a kick,
    # mostly), it is the hips that come over the foot, eased over a few pictures, never the foot that is dragged.
    for _ in range(2):
        sh_ = np.zeros((N, 2))
        for i_ in range(N):
            need = []
            for q_, sg_ in (("L", 1.0), ("R", -1.0)):
                fz_ = (g_feet[q_]["p"][i_, 2] - stand_ankle) * S_LEG
                if fz_ <= 0.03:
                    j_ = k_hxy[i_] + sg_ * 0.085 * np.array([math.cos(k_hy[i_]), -math.sin(k_hy[i_])])
                    mx_ = math.sqrt(max(1e-6, (H_LEG * 0.97) ** 2 - (k_hz[i_] - 0.02 - fz_ - H_ANKLE) ** 2))
                    v_ = (g_feet[q_]["p"][i_, :2] - ankle_mid0) * S_LEG - j_; hd_ = float(np.linalg.norm(v_))
                    if hd_ > mx_:
                        need.append(v_ / hd_ * (hd_ - mx_))
            if need:
                sh_[i_] = np.mean(need, axis=0)
        if not sh_.any():
            break
        k_hxy = k_hxy + gauss(sh_, 2.5) * 1.15
    g_hip[:, :2] = k_hxy / S_LEG + ankle_mid0
    # A foot that travels is in the air: one the video reads as dragged along the floor is lifted into a low step.
    for q_ in ("L", "R"):
        pq_ = g_feet[q_]["p"]; v_ = np.concatenate([[0.0], np.linalg.norm(np.diff(pq_[:, :2], axis=0), axis=1)]) * S_LEG
        lift_ = gauss(np.clip((v_ - 0.006) / 0.02, 0, 1), 1.5) * 0.045
        pq_[:, 2] = np.maximum(pq_[:, 2], stand_ankle + lift_ / S_LEG)
    # the hands stay where the move landed for as long as it is held (the filmed hand keeps wobbling), then catch up
    src_h = src.copy()
    for h_ in holds:
        m_ = h_["H"] - h_["F"]
        if m_ > 1:
            u_ = np.arange(m_ + 1) / m_; src_h[h_["F"]:h_["H"] + 1] = src[h_["F"]] + (src[h_["H"]] - src[h_["F"]]) * u_ ** 3
    def samp_h(x):
        x = np.asarray(x, float); i0 = np.clip(np.floor(src_h).astype(int), 0, n - 2); f_ = (src_h - i0).reshape((-1,) + (1,) * (x.ndim - 1))
        return x[i0] * (1 - f_) + x[i0 + 1] * f_
    g_W = samp_h(W2); g_el = {s_: samp_h(elbow[s_]) for s_ in ("L", "R")}
    # the working hand follows the video on its way, and is drawn onto its set stopping place as it lands
    for hi_, h_ in enumerate(holds):
        s_ = h_["hand"]; F, H, Fs = h_["F"], h_["H"], min(h_["Fs"], h_["F"] - 1)
        if h_.get("wind") and hi_ > 0:                    # "wind": each hand glides from where the last position set it to its new place, with no jump between the two
            for s2_, (p2_, op_) in h_.get("hp2", {}).items():
                if s2_ in holds[hi_ - 1].get("hp2", {}):
                    q0_ = holds[hi_ - 1]["hp2"][s2_][0]
                    for i_ in range(Fs, F):
                        u_ = sm_((i_ - Fs) / float(F - Fs)); k_mw[s2_][i_] = 1.0; k_mt[s2_][i_] = q0_ * (1 - u_) + p2_ * u_
        w_ = np.zeros(N); w_[Fs:F + 1] = ((np.arange(Fs, F + 1) - Fs) / max(1, F - Fs)) ** 2; w_[F:H + 1] = 1.0
        r_ = np.arange(H + 1, min(N, H + 9)); w_[r_] = 1 - sm_((r_ - H) / 9.0)
        if "high-block" in h_.get("move", ""):
            k_as[s_] = np.maximum(k_as[s_], w_)
        if h_["hp"] is not None:
            better = w_ > k_mw[s_]; k_mw[s_][better] = w_[better]; k_mt[s_][better] = h_["hp"]
        for s2_, (p2_, op_) in h_.get("hp2", {}).items():
            w2_ = w_
            if s2_ in h_.get("early", ""):                # a hand that is in place before the strike and stays there (the parry under a spear hand)
                w2_ = w_.copy(); w2_[Fs:F + 1] = 1.0; r_ = np.arange(max(0, Fs - 8), Fs); w2_[r_] = np.maximum(w2_[r_], sm_((r_ - (Fs - 8)) / 8.0))
            better = w2_ > k_mw[s2_]; k_mw[s2_][better] = w2_[better]; k_mt[s2_][better] = p2_
            if op_:
                k_op[s2_][max(0, Fs + (F - Fs) // 2):min(N, H + 5)] = True
        for s2_, e2_ in h_.get("el2", {}).items():
            better = w_ > k_ew[s2_]; k_ew[s2_][better] = w_[better]; k_el[s2_][better] = e2_
        if h_["el"] is not None:
            better = w_ > k_ew[s_]; k_ew[s_][better] = w_[better]; k_el[s_][better] = h_["el"]
    for s_, f0, f1, loc_ in parks:
        w_ = np.zeros(N); f1 = max(f1, f0 + 2); w_[f0:f1 + 1] = 1.0
        r_ = np.arange(max(0, f0 - 8), f0); w_[r_] = sm_((r_ - (f0 - 8)) / 8.0)
        r_ = np.arange(f1 + 1, min(N, f1 + 5)); w_[r_] = 1 - sm_((r_ - f1) / 5.0)
        better = w_ > k_pw[s_]; k_pw[s_][better] = w_[better]; k_pt[s_][better] = loc_
    print("note kata: %d moves set in their stances; the floor pattern ends %.2f m from where it began" % (len(holds), float(np.linalg.norm(holds[-1]["hxy"] - x_hxy[0]))))
if A.floor and A.feet_max > 0:
    # Legs too wide (Jay, Dec 16). Between moves the feet read from the picture can spread into a split. The feet are
    # never further apart on the floor than a front stance is long: the foot that is moving is drawn in toward the
    # one that is standing. A raised foot (a kick) is given room for its height.
    c_p = {s_: (g_feet[s_]["p"][:, :2] - ankle_mid0) * S_LEG for s_ in ("L", "R")}
    c_v = {s_: gauss(np.concatenate([[0.0], np.linalg.norm(np.diff(c_p[s_], axis=0), axis=1)]), 3.0) + 1e-4 for s_ in ("L", "R")}
    c_up = sum(np.maximum((g_feet[s_]["p"][:, 2] - stand_ankle) * S_LEG * g_ks[s_], 0.0) for s_ in ("L", "R"))
    c_d = c_p["L"] - c_p["R"]; c_s = np.linalg.norm(c_d, axis=1) + 1e-6
    c_x = gauss(np.maximum(c_s - (A.feet_max + 1.5 * c_up), 0.0), 1.5)
    c_x = np.minimum(c_x, np.maximum(c_s - 0.9 * A.feet_max, 0.0)); c_u = c_d / c_s[:, None]
    if not A.kata:
        # A kata with no written steps yet: every long stance is made the same length as the written katas' front
        # stance (0.59 m between the feet). Feet closer than 0.40 m are left alone; from there the gap grows quickly
        # to 0.59 and stays there, so a stance filmed a little short or long comes out the same every time.
        c_t = np.where(c_s <= 0.40, c_s, np.minimum(0.40 + (c_s - 0.40) * (0.19 / 0.10), 0.59))
        c_x = gauss((c_s - c_t) * np.clip(1 - c_up / 0.08, 0, 1) + c_x * np.clip(c_up / 0.08, 0, 1), 1.5)
    c_wl = gauss(c_v["L"] / (c_v["L"] + c_v["R"]), 4.0)
    if np.abs(c_x).max() > 0:
        print("note feet: drawn in on %d frames (the widest was %.2f m, now at most %.2f)" % (int((c_x > 0.005).sum()), float(c_s.max()), A.feet_max))
        for s_, sg_, w_ in (("L", -1.0, c_wl), ("R", 1.0, 1 - c_wl)):
            g_feet[s_]["p"] = g_feet[s_]["p"].copy(); g_feet[s_]["p"][:, :2] += sg_ * c_u * (c_x * w_)[:, None] / S_LEG
        g_hip = g_hip.copy(); g_hip[:, :2] += c_u * (c_x * (0.5 - c_wl))[:, None] / S_LEG      # the hips stay between the feet
def turn(v, a_):
    """A (left, forward, up) direction turned a_ radians to the left."""
    return np.array([v[0] * math.cos(a_) + v[1] * math.sin(a_), -v[0] * math.sin(a_) + v[1] * math.cos(a_), v[2]])
dump = []


def to_world(left, fwd, up):
    return Vector((left, -fwd, up))


def set_pos(name, v):
    pb = PB[name]
    m = pb.matrix.copy(); m.translation = v
    pb.matrix = m


def key(name, *props, frame):
    for p in props:
        PB[name].keyframe_insert(p, frame=frame)


def push_out(p, hips_xy, fwd=(0.0, 1.0)):
    """Keeps a hand target outside the head (a ball) and the trunk (a post under it)."""
    hx, hy, hz = hips_xy[0] + HEAD_C[0], hips_xy[1] + HEAD_C[1], HEAD_C[2] + hips_xy[2]
    d = np.array([p[0] - hx, p[1] - hy, p[2] - hz]); L = np.linalg.norm(d)
    if L < HEAD_R:                                       # pushed out level, so a hand by the face stays at face height
        flat = math.sqrt(max(HEAD_R ** 2 - d[2] ** 2, 1e-6)); h = math.hypot(d[0], d[1])
        bias = 0.10 * max(0.0, 1 - h / 0.10)             # a hand over or under the head comes out in front; one beside it stays beside it
        d[0] += fwd[0] * bias; d[1] += fwd[1] * bias; h = math.hypot(d[0], d[1])
        if h < 1e-4:
            d[0], d[1] = fwd[0], fwd[1]; h = 1.0
        p = np.array([hx + d[0] / h * flat, hy + d[1] / h * flat, p[2]])
    if 0.50 + hips_xy[2] < p[2] < 0.90 + hips_xy[2]:
        d = np.array([p[0] - hips_xy[0], p[1] - hips_xy[1]]); L = np.linalg.norm(d)
        if L < BODY_R:
            d = d / (L + 1e-6) * BODY_R; p = np.array([hips_xy[0] + d[0], hips_xy[1] + d[1], p[2]])
    return p


total = N + A.end_hold
# Pins and looks are read from the first pass (where the hands end up), then the frames are made again with them.
pins = []
for part in filter(None, A.pin.split(",")):
    sd, span, kind = part.split(":"); a_, b_ = span.split("-"); pins.append(dict(s=sd, a=float(a_), b=float(b_), kind=kind))
looks = []
for part in filter(None, A.look.split(",")):
    span, what = part.split(":"); a_, b_ = span.split("-"); sd, _, at = what.partition("@"); looks.append(dict(a=float(a_), b=float(b_), s=sd, at=float(at)))
smooth01 = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))
EASE = 0.18
def span_w(tm, a_, b_):
    w = smooth01((tm - (a_ - EASE)) / EASE)
    return w if b_ >= t[-1] - 0.05 else w * (1 - smooth01((tm - b_) / EASE))
def to_local(v, hips3, yw):
    d0, d1 = v[0] - hips3[0], v[1] - hips3[1]
    return np.array([d0 * math.cos(yw) - d1 * math.sin(yw), d0 * math.sin(yw) + d1 * math.cos(yw), v[2] - hips3[2]])
def from_local(v, hips3, yw):
    return np.array([hips3[0] + v[0] * math.cos(yw) + v[1] * math.sin(yw), hips3[1] - v[0] * math.sin(yw) + v[1] * math.cos(yw), hips3[2] + v[2]])
# A kata's knees (Jay, Dec 17: "wobble specifically in the knees ... jelly legs"). The tracked knee direction shakes a
# little on every picture, even while the hero stands still in a stance. A foot that is on the floor has its knee over
# its toes, which is how a stance is taught and does not shake; only a leg in the air (a kick, a step) follows the
# video's knee, and that is smoothed harder.
g_kl = {s_: np.ones(N) for s_ in ("L", "R")}
if A.kata:
    for s_ in ("L", "R"):
        g_kl[s_] = gauss(np.clip(((g_feet[s_]["p"][:, 2] - stand_ankle) * S_LEG - 0.03) / 0.06, 0, 1), 2.0)
        g_kn[s_] = gauss(g_kn[s_], 2.5)
        cy_, sy_ = gauss(np.cos(g_feet[s_]["yaw"]), 2.0), gauss(np.sin(g_feet[s_]["yaw"]), 2.0)
        g_feet[s_]["yaw"] = np.arctan2(sy_, cy_)
    for s_, a_, b_ in drawn_legs:                        # a drawn step's knee goes with its toes: the video's knee belongs to another foot path
        w_ = np.zeros(N); w_[a_:b_ + 1] = 1.0; g_kl[s_] = g_kl[s_] * (1 - gauss(w_, 2.0))
ksm_sides = [s_ for s_ in ("L", "R") if kwin[s_].max() > 0]; ksm = {}
for PASS in (0, 1):
    e_prev = {}
    if PASS == 1:
        if not pins and not looks and not ksm_sides:
            break
        # a swinging kick's leg is fast and blurred in the video, so its foot path and knee direction are noisy from
        # one picture to the next: while that foot is in the air both are smoothed a little more (about 0.1 s)
        for s_ in ksm_sides:
            w_ = gauss((g_ke[s_][[min(r["f"] - 1, N - 1) for r in dump]] > 0.02).astype(float), 2.0)[:, None]
            F0 = np.array([r["ft" + s_] for r in dump]); K0 = np.array([r["kd" + s_] for r in dump])
            # while the leg is straight the knee's direction cannot be seen; it turns steadily from where it pointed
            # going in to where it points coming out, so the knee does not swing round as the leg folds again
            kw_ = g_kw[s_][[min(r["f"] - 1, N - 1) for r in dump]] > 0.02; q_ = 1
            while q_ < len(dump) - 1:
                if kw_[q_]:
                    e_ = q_
                    while e_ < len(dump) - 2 and kw_[e_ + 1]:
                        e_ += 1
                    for m_ in range(q_, e_ + 1):
                        u_ = (m_ - q_ + 1) / (e_ - q_ + 2); u_ = u_ * u_ * (3 - 2 * u_)
                        K0[m_] = K0[q_ - 1] * (1 - u_) + K0[e_ + 1] * u_
                    q_ = e_ + 1
                q_ += 1
            ksm[s_] = (F0 + (gauss(F0, 1.6) - F0) * w_, K0 + (gauss(K0, 2.2) - K0) * w_)
        for pn in pins:
            if pn["kind"] == "hold":                     # stays where it is, measured from the chest, for the whole span
                rs = [r for r in dump if pn["a"] <= r["src_t"] <= pn["b"]]
                pn["hand"] = np.median([to_local(r["hand" + pn["s"]], r["hips"], r["cy"]) for r in rs], axis=0)
                pn["pole"] = np.median([to_local(r["pole" + pn["s"]], r["hips"], r["cy"]) for r in rs], axis=0)
        for lk in looks:
            lk["p"] = np.array(min(dump, key=lambda r: abs(r["src_t"] - lk["at"]) + r["f"] * 1e-5)[("foot" + lk["s"][0]) if lk["s"].endswith("F") else ("hand" + lk["s"])][:3])
    dump = []
    for f in range(1, total + 1):
        i = min(f - 1, N - 1)
        # hips: where, how high, turned, leaning
        hx, hy = (g_hip[i, :2] - ankle_mid0) * S_LEG
        hz = min(H_HIP + g_jump[i] * S_LEG, H_ANKLE + (g_hip[i, 2] - stand_ankle) * S_LEG)
        drop = H_HIP - hz
        ln, tl = g_lean[i], g_tilt[i]
        PB["hips"].location = (hx, -drop, hy)
        PB["hips"].rotation_euler = (0.07 + ln, g_hy[i], -tl)
        ct = (g_sy[i] - g_hy[i]) * (1 + 0.2 * max(g_env["L"][i], g_env["R"][i]))     # a little more twist into a strike
        PB["chest"].rotation_euler = (0.035, ct, 0.0)
        hyaw = float(np.clip(g_ey[i] - (g_hy[i] + ct), -1.3, 1.3)); nod = 0.0
        if PASS == 1:
            for lk in looks:
                w = span_w(t_src[i], lk["a"], lk["b"])
                if w > 0:
                    dx, dy = lk["p"][0] - hx, lk["p"][1] - hy
                    want = math.atan2(dx, dy) - (g_hy[i] + ct); want = (want + math.pi) % (2 * math.pi) - math.pi
                    hyaw += (float(np.clip(want, -1.3, 1.3)) - hyaw) * w
                    nod += w * float(np.clip((0.45 if lk["s"].endswith("F") else 0.7) * math.atan2(HEAD_C[2] - drop - lk["p"][2], math.hypot(dx, dy) + 1e-6), -0.2, 0.5))
        PB["head"].rotation_euler = (-0.297 - ln + nod, hyaw, tl)
        row = {"f": f}
        # feet
        if g_kw["L"][i] > 0 or g_kw["R"][i] > 0 or any(g_sk[s_]["w"][i] > 0 for s_ in g_sk):
            bpy.context.view_layer.update()
        for s in ("L", "R"):
            ft = g_feet[s]
            px, py = (ft["p"][i, :2] - ankle_mid0) * S_LEG
            up = (ft["p"][i, 2] - stand_ankle) * S_LEG * g_ks[s][i]
            if up > 0.03:                                    # a raised foot never leaves the leg; a kick drives the leg right out
                sg = 1.0 if s == "L" else -1.0
                jx, jy, jz = hx + sg * 0.085 * math.cos(g_hy[i]), hy - sg * 0.085 * math.sin(g_hy[i]), hz - 0.02
                v = np.array([px - jx, py - jy, up + H_ANKLE - jz]); Lv = np.linalg.norm(v); full = H_LEG * 0.97
                Ln = min(Lv + g_ke[s][i] * 0.85 * max(0.0, full - Lv), H_LEG * 0.995)
                if Lv > 1e-4 and abs(Ln - Lv) > 1e-5:
                    v = v / Lv * Ln; px, py, up = jx + v[0], jy + v[1], max(0.0, jz + v[2] - H_ANKLE)
            if s in ksm:
                px, py, up = (float(v) for v in ksm[s][0][f - 1])
            if k_fw[s][i] > 0:                                # a front kick's snap: knee up and bent, out, back, down
                sg = 1.0 if s == "L" else -1.0; yk = k_fd[s][i]; q_ = k_fq[s][i]
                jx, jy, jz = hx + sg * 0.085 * math.cos(g_hy[i]), hy - sg * 0.085 * math.sin(g_hy[i]), hz - 0.02
                a_ = 0.20 + (0.45 - 0.20) * q_; u_ = -0.16 + (0.10 + 0.16) * q_
                tx, ty, tz = jx + math.sin(yk) * a_, jy + math.cos(yk) * a_, jz + u_
                px += (tx - px) * k_fw[s][i]; py += (ty - py) * k_fw[s][i]; up += (max(0.0, tz - H_ANKLE) - up) * k_fw[s][i]
            if k_sw[s][i] > 0:                                # a foot sweep: up in front of the other knee and down again
                sg = 1.0 if s == "L" else -1.0; yk = g_hy[i]; w_ = k_sw[s][i]
                tx = hx - sg * 0.02 * math.cos(yk) + 0.11 * math.sin(yk); ty = hy + sg * 0.02 * math.sin(yk) + 0.11 * math.cos(yk)
                px += (tx - px) * w_; py += (ty - py) * w_; up = max(up, 0.24 * math.sin(min(1.0, w_ * 1.15) * math.pi / 2))
            if A.kata and up <= 0.03:                        # a standing foot never leaves its leg either: one out of reach comes in under the hip
                sg = 1.0 if s == "L" else -1.0
                jx, jy, jz = hx + sg * 0.085 * math.cos(g_hy[i]), hy - sg * 0.085 * math.sin(g_hy[i]), hz - 0.02
                mx = math.sqrt(max(1e-6, (H_LEG * 0.985) ** 2 - (jz - up - H_ANKLE) ** 2)); hd = math.hypot(px - jx, py - jy)
                if hd > mx:
                    n_reach[0] += 1
                    n_reach.append((f, s, round(hd - mx, 2)))
                    px, py = jx + (px - jx) * mx / hd, jy + (py - jy) * mx / hd
            if g_kw[s][i] > 0:                               # the straight part of a swinging kick
                th = PB["thigh." + s].head; j3 = np.array([th.x, -th.y, th.z])
                v = np.array([px, py, up + H_ANKLE]) - j3; Lv = np.linalg.norm(v)
                if Lv > 1e-4:
                    v = v / Lv * (Lv + g_kw[s][i] * max(0.0, LEG_FULL * 0.995 - Lv))
                    px, py, up = j3[0] + v[0], j3[1] + v[1], max(0.0, j3[2] + v[2] - H_ANKLE)
            if s in g_sk and g_sk[s]["w"][i] > 0:
                sk = g_sk[s]; sg = 1.0 if s == "L" else -1.0; d0, d1 = sk["dir"]
                th = PB["thigh." + s].head; jx, jy, jz = th.x, -th.y, th.z      # the real hip joint, so the leg ends straight
                hor = math.sqrt(max((LEG_FULL * 0.99) ** 2 - (sk["high"] - jz) ** 2, 0.01))
                tgt = np.array([jx + d0 * hor, jy + d1 * hor, sk["high"]]); chm = np.array([jx + d0 * 0.15, jy + d1 * 0.15, jz - 0.20])
                q = float(sk["q"][i])                        # the strike's own timing already makes it land fast
                pos = chm + (tgt - chm) * q; w = sk["w"][i]
                px, py, up = px + (pos[0] - px) * w, py + (pos[1] - py) * w, up + (pos[2] - H_ANKLE - up) * w
            row["ft" + s] = [float(px), float(py), float(up)]
            PB["foot_ik." + s].location = (px - REST_FOOT_X[s], up, py)
            PB["foot_ik." + s].rotation_euler = (ft["pitch"][i], ft["yaw"][i], 0.0)
        bpy.context.view_layer.update()
        for s, (sh, el, wr, hp, kn, an) in (("L", (SH_L, EL_L, WR_L, HP_L, KN_L, AN_L)), ("R", (SH_R, EL_R, WR_R, HP_R, KN_R, AN_R))):
            # hand: Jay's wrist from his shoulder, scaled to the hero's arm, from the hero's shoulder
            hs = PB["upper_arm." + s].head
            off = turn((g_W[i, wr] - g_W[i, sh]) * S_ARM, g_dyaw[i])
            if A.tuck < 1:                                   # a guard held at the camera reads as arms straight out: draw it in
                bf = np.array([math.sin(g_hy[i] + ct), math.cos(g_hy[i] + ct), 0.0]); fc = float(off @ bf)
                if fc > 0:
                    off = off - bf * fc * (1 - A.tuck) * (1 - min(1.0, g_env[s][i] + g_rc[s][i]))
            L = np.linalg.norm(off)
            full = H_ARM * 0.985
            if g_rc[s][i] > 0 and L > 1e-4:                                    # a strike lands with the arm driven right out
                off = off * (1 + g_rc[s][i] * 0.85 * max(0.0, full / L - 1)); L = np.linalg.norm(off)
            if L > full:
                off = off / L * full
            p = np.array([hs.x + off[0], -hs.y + off[1], hs.z + off[2]])       # (left, forward, up)
            # near the head the hand is placed from the head instead (the hero's head is much bigger than his arms are
            # long), so "by the cheek" or "in front of the face" stays true
            jh = (g_W[i, EAR_L] + g_W[i, EAR_R]) / 2
            dj = turn(g_W[i, wr] - jh, g_dyaw[i])
            wgt = float(np.clip((0.33 - np.linalg.norm(dj)) / 0.13, 0, 1)); wgt = wgt * wgt * (3 - 2 * wgt)
            hb = PB["head"]; hcn = hb.head + (hb.tail - hb.head) * 0.5
            ph = np.array([hcn.x, -hcn.y, hcn.z]) + dj * 1.6
            p = p * (1 - wgt) + ph * wgt
            if g_ch[s][i] > 0:                                                 # fist drawn back to the hip before a punch
                sg = 1.0 if s == "L" else -1.0; yw = g_hy[i]
                cp = np.array([hx + sg * 0.15 * math.cos(yw) + (-0.03) * math.sin(yw), hy - sg * 0.15 * math.sin(yw) + (-0.03) * math.cos(yw), hz + 0.10])
                if A.kata:                                                     # the stance art's fist at the hip, squarely by the belt
                    yw = g_hy[i] + ct; cp = np.array([hx + sg * 0.17 * math.cos(yw) + (-0.03) * math.sin(yw), hy - sg * 0.17 * math.sin(yw) + (-0.03) * math.cos(yw), hz + 0.145])
                p = p + (cp - p) * g_ch[s][i] * (1.0 if A.kata else 0.9)
            gw = A.guard * (1 - min(1.0, g_env[s][i] + g_rc[s][i]))
            if gw > 0:                                                         # kicks filmed side-on: the arms cannot be read, so a guard is drawn
                yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0]); sg = 1.0 if s == "L" else -1.0
                gp = np.array([hs.x, -hs.y, hs.z]) - lc * sg * 0.035 + fc * 0.17 + np.array([0, 0, 0.005])
                p = p + (gp - p) * gw
            row["pre" + s] = [float(v) for v in p] + [wgt] + [float(v) for v in dj] + [float(v) for v in off]
            look_dir = (math.sin(g_hy[i] + ct + hyaw), math.cos(g_hy[i] + ct + hyaw)); shp = np.array([hs.x, -hs.y, hs.z])
            p = push_out(p, (hx, hy, -drop), look_dir)
            for _ in range(3):                                                 # outside the head AND within the arm's reach
                v = p - shp; Lv = np.linalg.norm(v)
                if Lv <= full + 1e-4:
                    break
                if A.reach_up and 0 < v[2] and p[2] > hcn.z - 0.05:              # up by the head: keep the height, come in closer
                    vz = min(v[2], full * 0.97); hh = math.hypot(v[0], v[1]) + 1e-6; hr = math.sqrt(full ** 2 - vz ** 2)
                    v = np.array([v[0] / hh * hr, v[1] / hh * hr, vz]); Lv = full
                p = push_out(shp + v / Lv * full, (hx, hy, -drop), look_dir)
            is_open = any(a <= t_src[i] <= b for a, b in open_spans[s]) or bool(k_op[s][i])
            PB["hand." + s].scale = OPEN if is_open else FIST
            # elbow: points where Jay's elbow points
            e = turn(g_el[s][i], g_dyaw[i])
            bend = np.linalg.norm(e) / (J_ARM / 2)
            e = e / (np.linalg.norm(e) + 1e-6)
            side_sign = 1.0 if s == "L" else -1.0
            fb = np.array([side_sign * math.cos(g_sy[i]) * 0.5 - math.sin(g_sy[i]) * -0.5, -side_sign * math.sin(g_sy[i]) * 0.5 - math.cos(g_sy[i]) * 0.5, -0.7])   # out, back and down
            fb /= np.linalg.norm(fb)
            k = float(np.clip((bend - 0.12) / 0.25, 0, 1))
            e = e * k + fb * (1 - k); e /= np.linalg.norm(e)
            mid = np.array([hs.x, -hs.y, hs.z]) + off / 2
            pole = mid + e * 0.5
            if gw > 0:
                pole = pole + ((np.array([hs.x, -hs.y, hs.z]) + p) / 2 + (lc * sg * 0.3 - fc * 0.2 + np.array([0, 0, -0.9])) * 0.5 - pole) * gw
            if A.kata and g_ch[s][i] > 0:                                      # fist at the hip: the elbow points straight back
                yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0])
                pole = pole + ((shp + p) / 2 + (-fc * 0.9 + lc * side_sign * 0.15 + np.array([0, 0, -0.2])) * 0.5 - pole) * g_ch[s][i]
            if PASS == 1:
                for pn in pins:
                    w = span_w(t_src[i], pn["a"], pn["b"]) if pn["s"] == s else 0.0
                    if w > 0 and pn["kind"] == "hold":
                        p = p + (from_local(pn["hand"], (hx, hy, hz), g_hy[i] + ct) - p) * w
                        pole = pole + (from_local(pn["pole"], (hx, hy, hz), g_hy[i] + ct) - pole) * w
                    elif w > 0 and pn["kind"] == "elbow":                      # an elbow strike out to the side: fist at its own chest, elbow level
                        yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0])
                        pt = shp + lc * side_sign * 0.01 + fc * 0.15 + np.array([0, 0, -0.02])
                        pl = (shp + pt) / 2 + (lc * side_sign - fc * 0.15) * 0.5
                        p = p + (pt - p) * w; pole = pole + (pl - pole) * w
                    elif w > 0 and pn["kind"] == "high":                       # a high block: the forearm over the forehead, as high as the short arm goes
                        yh = g_hy[i] + ct + hyaw; lf = np.array([math.cos(yh), -math.sin(yh), 0.0]); fw = np.array([math.sin(yh), math.cos(yh), 0.0])
                        pt = np.array([hcn.x, -hcn.y, hcn.z]) + lf * side_sign * 0.18 + fw * 0.04 + np.array([0, 0, 0.11])
                        pl = (shp + pt) / 2 + (lf * side_sign * 0.9 + fw * 0.2 + np.array([0, 0, 0.3])) * 0.5
                        p = p + (pt - p) * w; pole = pole + (pl - pole) * w
                    elif w > 0 and pn["kind"] == "ear":                        # the fist by the ear, the elbow out to the side
                        yh = g_hy[i] + ct + hyaw; lf = np.array([math.cos(yh), -math.sin(yh), 0.0]); fw = np.array([math.sin(yh), math.cos(yh), 0.0])
                        pt = np.array([hcn.x, -hcn.y, hcn.z]) + lf * side_sign * (HEAD_R + 0.045) + fw * 0.04 + np.array([0, 0, -0.01])
                        yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0])
                        pl = (shp + pt) / 2 + (lc * side_sign * 0.9 - fc * 0.25 + np.array([0, 0, 0.15])) * 0.5
                        p = p + (pt - p) * w; pole = pole + (pl - pole) * w
            if k_pw[s][i] > 0:                                                 # through a kick: fists parked at the hip
                yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0]); q_ = k_pt[s][i]
                p = p + (np.array([hx, hy, hz]) + lc * q_[0] + fc * q_[1] + np.array([0, 0, q_[2]]) - p) * k_pw[s][i]
            if k_mw[s][i] > 0:                                                 # the kata's set stopping place, within the arm's reach
                full = full * (1 + (ARM_HIGH - 1) * k_as[s][i])
                p = p + (k_mt[s][i] - p) * k_mw[s][i]; v = p - shp; Lv = np.linalg.norm(v)
                if Lv > full:
                    p = shp + v / Lv * full
            if A.floor:
                # Arms (Jay, Dec 16). A hand is never behind the back (unless --back-ok): one the phone reads behind the
                # body is brought round to the side of it. And the arm never folds flat on itself: the fist keeps at
                # least a third of the arm's length from its own shoulder.
                yc = g_hy[i] + ct; fc = np.array([math.sin(yc), math.cos(yc), 0.0]); lc = np.array([math.cos(yc), -math.sin(yc), 0.0])
                if not A.back_ok:
                    bk = float((p - np.array([hx, hy, p[2]])) @ fc)
                    if bk < -0.04:
                        p = p + fc * (-0.04 - bk)
                        od = float((p - np.array([hx, hy, p[2]])) @ lc) * side_sign
                        if od < 0.16 and p[2] < shp[2]:                         # beside the body, not inside it
                            p = p + lc * side_sign * (0.16 - od)
                v = p - shp; Lv = np.linalg.norm(v)
                if Lv > full:
                    p = shp + v / Lv * full
                elif Lv < 0.34 * full:
                    v = v + fc * 1e-3; p = shp + v / np.linalg.norm(v) * 0.34 * full
            if A.floor:
                # Elbows (Jay, Dec 16: "broken arms at times"). An elbow only ever points out to its own side, back or
                # down from the chest, never forward, across the body or far up; and it does not jump from one picture
                # to the next. The filmed elbow direction is kept inside that range and eased over a few pictures.
                yc = g_hy[i] + ct; lc = np.array([math.cos(yc), -math.sin(yc), 0.0]); fc = np.array([math.sin(yc), math.cos(yc), 0.0])
                pd = pole - (shp + p) / 2; pd /= np.linalg.norm(pd) + 1e-6
                loc = np.array([float(pd @ lc) * side_sign, float(pd @ fc), pd[2]])        # (out, forward, up)
                loc = np.array([max(loc[0], 0.10), min(loc[1], 0.05), min(loc[2], 0.15)])
                if k_ew[s][i] > 0:                                             # a block whose elbow is part of its shape (high, inside, backfist)
                    loc = loc + (k_el[s][i] - loc) * k_ew[s][i]
                if f > 1 and s in e_prev:
                    loc = e_prev[s] * 0.65 + loc * 0.35
                loc /= np.linalg.norm(loc) + 1e-6; e_prev[s] = loc
                pole = (shp + p) / 2 + (lc * side_sign * loc[0] + fc * loc[1] + np.array([0, 0, loc[2]])) * 0.5
            r = REST_HAND[s]
            PB["hand_ik." + s].location = (p[0] - r[0], p[2] - r[2], p[1] - r[1])
            row["hand" + s] = [float(v) for v in p]
            row["pole" + s] = [float(v) for v in pole]
            # knee: points where Jay's knee points
            kd = g_kn[s][i]
            kb = np.linalg.norm(kd) / (J_LEG / 2)
            kd = kd / (np.linalg.norm(kd) + 1e-6)
            fy_ = g_feet[s]["yaw"][i]
            kf = np.array([math.sin(fy_), math.cos(fy_), 0.0])                 # straight leg: the knee follows the toes
            k = float(np.clip((kb - 0.10) / 0.2, 0, 1))
            th = PB["thigh." + s].head; fk = PB["foot_ik." + s].head
            ax = np.array([fk.x - th.x, -fk.y + th.y, fk.z - th.z]); ax /= np.linalg.norm(ax) + 1e-6
            # the knee can only bend across the leg: a direction along the leg says nothing, and made the knee flop
            # when the leg pointed forwards. Then the knee bends upwards, as a raised leg's does.
            kf = kf - ax * float(kf @ ax); upv = np.array([0.0, 0.0, 1.0]); upv = upv - ax * float(upv @ ax)
            kf = kf + upv * max(0.0, 1 - np.linalg.norm(kf)); kf /= np.linalg.norm(kf) + 1e-6
            k *= 1 - g_kw[s][i]
            k *= g_kl[s][i]
            kd = kd - ax * float(kd @ ax); kd = kd / (np.linalg.norm(kd) + 1e-6) if np.linalg.norm(kd) > 0.25 else kf
            kd = kd * k + kf * (1 - k); kd /= np.linalg.norm(kd)
            if s in g_sk and g_sk[s]["w"][i] > 0:                              # side kick: the knee comes up at the target
                kv = upv / (np.linalg.norm(upv) + 1e-6)                        # the knee bends upwards, across the leg
                kd = kd * (1 - g_sk[s]["w"][i]) + kv * g_sk[s]["w"][i]; kd /= np.linalg.norm(kd)
            if k_sw[s][i] > 0:                                                 # a foot sweep: the knee opens out to its own side
                sg_ = 1.0 if s == "L" else -1.0; kv = np.array([sg_ * math.cos(g_hy[i]) * 0.85 + math.sin(g_hy[i]) * 0.5, -sg_ * math.sin(g_hy[i]) * 0.85 + math.cos(g_hy[i]) * 0.5, 0.15])
                kv = kv - ax * float(kv @ ax); kv /= np.linalg.norm(kv) + 1e-6
                kd = kd * (1 - k_sw[s][i]) + kv * k_sw[s][i]; kd /= np.linalg.norm(kd) + 1e-6
            row["kd" + s] = [float(v) for v in kd]
            if s in ksm:
                k2 = ksm[s][1][f - 1]; k2 = k2 - ax * float(k2 @ ax)
                if np.linalg.norm(k2) > 0.05:
                    kd = k2 / np.linalg.norm(k2)
            kmid = (np.array([th.x, -th.y, th.z]) + np.array([fk.x, -fk.y, fk.z])) / 2
            row["knee" + s] = [float(v) for v in (kmid + kd * 0.6)]
            fkw = PB["foot_ik." + s].head; shn = PB["shin." + s].tail
            row["foot" + s] = [float(fkw.x), float(-fkw.y), float(fkw.z), float(shn.z), float(g_feet[s]["p"][i, 2] - stand_ankle)]
            kj = PB["shin." + s].head; row["leg" + s] = [float(th.x), float(-th.y), float(th.z), float(kj.x), float(-kj.y), float(kj.z), float(shn.x), float(-shn.y), float(shn.z)]
        bpy.context.view_layer.update()
        for s in ("L", "R"):
            set_pos("elbow_pole." + s, to_world(*row["pole" + s]))
            set_pos("knee_pole." + s, to_world(*row["knee" + s]))
        for name in ("hips",):
            key(name, "location", "rotation_euler", frame=f)
        key("chest", "rotation_euler", frame=f); key("head", "rotation_euler", frame=f)
        key("root", "location", "rotation_euler", frame=f)
        for s in ("L", "R"):
            key("foot_ik." + s, "location", "rotation_euler", frame=f)
            key("hand_ik." + s, "location", frame=f)
            a_ = 1 + (ARM_HIGH - 1) * float(k_as[s][i])
            PB["upper_arm." + s].scale = (1, a_, 1); PB["forearm." + s].scale = (1, a_, 1)
            key("upper_arm." + s, "scale", frame=f); key("forearm." + s, "scale", frame=f)
            key("hand." + s, "scale", "rotation_euler", frame=f)
            key("elbow_pole." + s, "location", frame=f); key("knee_pole." + s, "location", frame=f)
        for prop in ("broom", "rag", "stick"):
            if prop in PB:
                PB[prop].scale = (0.0, 0.0, 0.0); PB[prop].keyframe_insert("scale", frame=f)
        row.update(hips=[float(hx), float(hy), float(hz)], yaw=float(g_hy[i]), src_t=float(t_src[i]), cy=float(g_hy[i] + ct), lean=float(ln), tilt=float(tl), sy=float(g_sy[i]), ey=float(g_ey[i]), head=hyaw)
        dump.append(row)

act.frame_range = (1, total); act.use_frame_range = True
act["sprite_fps"] = A.fps; act["sprite_loop"] = False; act["sprite_tags"] = ""; act["sprite_order"] = 900
act["sprite_info"] = json.dumps({"holdLastFrame": True, "note": "From Jay's reference video (smooth motion sample)"})
if A.dump:
    if n_reach[0]:
        print("note feet: a standing foot was out of the leg's reach and brought in on %d foot-frames" % n_reach[0])
        r0_ = None
        for q_ in sorted(set(n_reach[1:]), key=lambda z_: (z_[1], z_[0])) + [(10 ** 9, "", 0)]:
            if r0_ and (q_[1] != r0_[1] or q_[0] > r1_[0] + 2):
                print("note reach %s foot frames %d-%d, at most %.2f m" % (r0_[1], r0_[0], r1_[0], mxr_)); r0_ = None
            if r0_ is None:
                r0_ = q_; mxr_ = 0.0
            r1_ = q_; mxr_ = max(mxr_, q_[2])
    json.dump({"fps": A.fps, "frames": dump, "holds": [[h_["F"] + 1, h_["H"] + 1] for h_ in holds] if A.kata else [], "beats": [[h_["F"] + 1, h_["H"] + 1] for h_ in beat_fr] if A.kata else []}, open(A.dump, "w"))   # holds: the pictures each kata move lands on and is held to
bpy.ops.wm.save_as_mainfile(filepath=A.save)
print("made", A.name, total, "frames; saved", A.save)
