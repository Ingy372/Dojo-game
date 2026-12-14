"""Pets v2, more four-legged ones:  blender -b -P quad_pets2.py -- --pet little-turtle --out <abs>/little-turtle.blend

little-turtle  a green turtle with a patterned shell and a blossoming sprout growing on it.  Trick: tucks in and spins like a top.
baby-dragon    a teal dragon with gold horns, small wings and a flame on its tail.            Trick: rears up, wings wide, breathes a puff of fire.
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quad import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--pet", required=True); A = ap.parse_args(argv)
CREAM, GOLD = "#fff3e2", "#ffd166"


def little_turtle():
    SKIN, SKIN2, SHELL, PLATE, RIM, LEAF, BLOOM = "#8fd66a", "#6dbb4e", "#3f9a6a", "#8fe0a8", "#f3e2a8", "#6fc04a", "#ff9ec4"
    Q = Quad(tail_n=1, seg=0.03, tail_root=(0, 0.19, 0.13), ears=(0.04, -0.15, 0.36), leg_x=0.105,
             extra={"sprout": ((0, 0.03, 0.31), "body"), "lids": ((0, -0.288, 0.3), "head")}); P, pb = Q.P, Q.pb
    P.E((0, 0.02, 0.15), (0.16, 0.185, 0.05), RIM, "body")                                           # the shell's pale rim
    P.E((0, 0.02, 0.185), (0.148, 0.172, 0.125), SHELL, "body")                                      # the dome
    P.E((0, 0.02, 0.297), (0.05, 0.055, 0.016), PLATE, "body", outline=False)                        # plates
    for i in range(6):
        a = TAU * i / 6 + 0.52; x, y = math.sin(a) * 0.09, 0.02 + math.cos(a) * 0.105
        P.E((x, y, 0.262), (0.04, 0.045, 0.016), PLATE, "body", rot=(math.degrees(math.cos(a)) * -0.55, math.degrees(math.sin(a)) * 0.55, 0), outline=False)
    P.E((0, -0.085, 0.16), (0.07, 0.06, 0.06), SKIN, "chest")                                        # neck
    Q.legs(SKIN, paw=SKIN2, r=0.05)
    P.E((0, -0.2, 0.25), (0.112, 0.1, 0.092), SKIN, "head")                                          # a round head held forward
    for sx in (1, -1):
        P.E((sx * 0.085, -0.265, 0.222), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 40), outline=False, flat=True)
        P.E((sx * 0.012, -0.297, 0.212), (0.014, 0.006, 0.006), DARK, "head", outline=False, flat=True)
        P.E((sx * 0.02, -0.296, 0.238), (0.005, 0.004, 0.005), SKIN2, "head", outline=False, flat=True)
    P.eyes(0.052, -0.288, 0.262, size=0.033, iris="#3a8a5a"); P.lids(0.052, -0.288, 0.262, SKIN, size=0.033)
    P.drop(Q.TROOT, Q.TROOT + Vector((0, 0.07, -0.02)), 0.028, SKIN, "tail.0")
    b = Vector(Q.bones["sprout"][0])                                                                 # the sprout on its shell, with a glowing blossom
    P.T(b - Vector((0, 0, 0.02)), b + Vector((0, 0, 0.085)), 0.01, 0.008, "#7a5a3a", "sprout")
    for sx in (1, -1): P.drop(b + Vector((0, 0, 0.05)), b + Vector((sx * 0.085, 0, 0.075)), 0.024, LEAF, "sprout")
    top = b + Vector((0, 0, 0.105))
    for i in range(5):
        a = TAU * i / 5; P.E(top + Vector((math.sin(a) * 0.026, math.cos(a) * 0.026, 0)), (0.022, 0.022, 0.014), BLOOM, "sprout", outline=False, glow=0.3)
    P.E(top + Vector((0, 0, 0.008)), (0.013, 0.013, 0.012), GOLD, "sprout", outline=False, glow=0.8); P.halo(top, 0.07, BLOOM, "sprout", 0.4)
    Q.ear_twitch = 0
    Q.extra = lambda u, mode, k: setattr(pb["sprout"], "rotation_euler", (0.08 * math.sin(TAU * 2 * u + 1), 0.14 * math.sin(TAU * (2 if mode == "walk" else 1) * u), 0))
    def sit(u):                                                                                      # a turtle "sits" by settling down flat
        w = math.sin(TAU * u)
        pb["base"].location = (0, 0, -0.035); pb["body"].scale = (1 + 0.01 * w, 1, 1 + 0.02 * w)
        for n, sx in (("FL", 1), ("FR", -1), ("BL", 1), ("BR", -1)):
            pb[f"leg.{n}"].rotation_euler = (-0.9 if n[0] == "F" else 0.9, 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.035)
        pb["head"].rotation_euler = (0.1 + 0.03 * w, 0.12 * math.sin(TAU * u + 0.5), 0); pb["head"].location = (0, 0, -0.02)
        Q.blink(u, 0.6); Q.extra(u, "sit", 0)
    Q.sit = sit
    def trick(u):
        """tucks head and legs into the shell and spins like a top, then pops back out"""
        k = smooth(u / 0.16) * (1 - smooth((u - 0.8) / 0.16)); spin = smooth((u - 0.1) / 0.72)
        pb["base"].rotation_euler = (0, 0, TAU * 3 * spin); pb["base"].location = (0, 0, -0.03 * k + 0.02 * k * abs(math.sin(TAU * 3 * u)))
        pb["body"].rotation_euler = (0.1 * k * math.sin(TAU * 6 * u), 0.1 * k * math.cos(TAU * 6 * u), 0)
        t = 1 - 0.92 * k
        pb["head"].scale = (t, t, t); pb["head"].location = (0, 0.1 * k, -0.06 * k); pb["chest"].scale = (t, t, t)
        for n in ("FL", "FR", "BL", "BR"): pb[f"leg.{n}"].scale = (t, t, t); pb[f"leg.{n}"].location = (0, 0, 0.04 * k)
        pb["tail.0"].scale = (t, t, t); Q.extra(u, "trick", k)
        pop = bump(u, 0.82, 1.0); pb["head"].rotation_euler = (-0.25 * pop, 0, 0)
    return Q, trick


def baby_dragon():
    TEAL, DEEP, BEL, HORN, FIRE, HOT, WING = "#3cc8b4", "#1f9a8c", "#fff0c8", "#ffd166", "#ff7a2a", "#fff2a0", "#ff9a6a"
    ex = {"wing.L": ((0.07, -0.03, 0.275), "chest"), "wing.R": ((-0.07, -0.03, 0.275), "chest"), "fire": ((0, -0.335, 0.3), "head")}
    Q = Quad(tail_n=5, seg=0.075, tail_deg=18, ears=(0.07, -0.13, 0.42), extra=ex); P, pb = Q.P, Q.pb
    ex2 = Q.tail_at(5)
    Q.body(TEAL, BEL); Q.legs(TEAL, paw=DEEP, toes=CREAM, r=0.046)
    for i, y in enumerate((-0.06, 0.0, 0.06, 0.12)):                                                 # back spikes
        P.drop((0, y, 0.285 - abs(y - 0.02) * 0.15), (0, y + 0.02, 0.35 - abs(y - 0.02) * 0.15), 0.022, HORN, "body" if y > -0.04 else "chest")
    Q.head(TEAL, size=(0.136, 0.118, 0.106))
    P.E((0, -0.272, 0.298), (0.07, 0.066, 0.05), TEAL, "head")                                       # a longer snout
    P.E((0, -0.29, 0.275), (0.056, 0.048, 0.03), BEL, "head", outline=False)
    for sx in (1, -1):
        P.E((sx * 0.024, -0.334, 0.315), (0.007, 0.005, 0.009), DARK, "head", outline=False, flat=True)                  # nostrils
        P.E((sx * 0.018, -0.332, 0.268), (0.016, 0.006, 0.006), DARK, "head", outline=False, flat=True)
        P.E((sx * 0.104, -0.232, 0.3), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 40), outline=False, flat=True)
        P.E((sx * 0.035, -0.325, 0.262), (0.007, 0.006, 0.012), "#ffffff", "head", outline=False, flat=True)             # two tiny fangs
        e = f"ear.{'L' if sx > 0 else 'R'}"; b = Vector(Q.bones[e][0])
        P.drop(b, b + Vector((sx * 0.03, 0.05, 0.12)), 0.032, HORN, e)                                                   # gold horns
        P.drop(Vector((sx * 0.128, -0.15, 0.36)), Vector((sx * 0.21, -0.1, 0.39)), 0.034, DEEP, "head")                 # frill fins at the cheeks
    Q.face("#ff9a2a", TEAL, size=0.036, z=0.36)
    for sx in (1, -1):                                                                               # small wings: an arm and a warm membrane
        w = f"wing.{'L' if sx > 0 else 'R'}"; b = Vector(Q.bones[w][0])
        P.T(b, b + Vector((sx * 0.13, 0.03, 0.12)), 0.02, 0.012, DEEP, w)
        P.E(b + Vector((sx * 0.1, 0.06, 0.05)), (0.1, 0.012, 0.075), WING, w, rot=(0, sx * -35, sx * -18))
        for dx, dz in ((0.06, -0.015), (0.115, 0.005), (0.165, 0.045)):
            P.drop(b + Vector((sx * dx, 0.065, dz + 0.02)), b + Vector((sx * (dx + 0.02), 0.075, dz - 0.045)), 0.022, WING, w)
    segs = [(0.058, TEAL), (0.05, TEAL), (0.042, TEAL), (0.034, TEAL), (0.026, TEAL)]; Q.tail_segs(segs)
    P.drop(ex2 - Q.TD * 0.01, ex2 + Q.TD * 0.02 + Vector((0, 0, 0.12)), 0.04, FIRE, "tail.4", glow=0.9)        # the flame on its tail
    P.drop(ex2 + Vector((0, 0, 0.015)), ex2 + Vector((0, 0.01, 0.075)), 0.022, HOT, "tail.4", outline=False, flat=True)
    P.halo(ex2 + Vector((0, 0, 0.04)), 0.1, FIRE, "tail.4", 0.5)
    f = Vector(Q.bones["fire"][0])                                                                    # the fire breath (hidden until the trick)
    # one clean jet: a bright yellow flame (narrow at the mouth, swelling, then a pointed tip) inside a soft orange glow of the same shape
    def jet(k, col, soft=None):
        obs = [P.T(f + Vector((0, -0.015, 0)), f + Vector((0, -0.14, 0)), 0.012 * k, 0.05 * k, col, "fire", outline=False, flat=True),
               P.E(f + Vector((0, -0.16, 0)), (0.054 * k, 0.07, 0.054 * k), col, "fire", outline=False, flat=True),
               P.drop(f + Vector((0, -0.19, 0)), f + Vector((0, -0.2 - 0.11 * k, 0)), 0.04 * k, col, "fire", outline=False, flat=True)]
        if soft:
            P.halo(f, 0.001, col, "fire", soft); m = bpy.data.materials[f"HALO_{col}_{soft}"]
            for ob in obs: ob.data.materials.clear(); ob.data.materials.append(m)
    jet(0.7, HOT); jet(1.05, FIRE, 0.5); jet(1.5, FIRE, 0.3)
    P.halo(f + Vector((0, -0.16, 0)), 0.12, FIRE, "fire", 0.35)
    Q.rest_curl = 0.1; Q.ear_twitch = 0
    def extra(u, mode, k):
        fl = {"idle": 0.12, "walk": 0.3, "sit": 0.1, "happy": 0.9, "trick": 0.2}[mode]; sp = 4 if mode in ("happy", "walk") else 1
        for e, sx in (("L", 1), ("R", -1)):
            pb[f"wing.{e}"].rotation_euler = (0, -sx * (fl * math.sin(TAU * sp * u) + (0.5 * k if mode == "trick" else 0.15)), sx * -0.5 * (k if mode == "trick" else 0))
        if mode != "trick": pb["fire"].scale = (0.01, 0.01, 0.01)
        s = 1 + 0.2 * math.sin(TAU * 3 * u); pb["tail.4"].scale = (1, 1, s)
    Q.extra = extra
    def trick(u):
        """rears up, spreads its wings, takes a breath and blows a long roaring jet of fire, sweeping it from side to side"""
        k = smooth(u / 0.14) * (1 - smooth((u - 0.88) / 0.12)); inhale = bump(u, 0.1, 0.26)
        breath = smooth((u - 0.22) / 0.07) * (1 - smooth((u - 0.76) / 0.1)); sweep = math.sin(TAU * 1.5 * (u - 0.22) / 0.6) * breath
        pb["body"].rotation_euler = (-0.75 * k - 0.12 * inhale, 0, 0); pb["body"].location = (0, 0.02 * k, -0.02 * k)
        pb["chest"].scale = (1 + 0.1 * inhale, 1, 1 + 0.1 * inhale)
        pb["head"].rotation_euler = (0.6 * k - 0.3 * inhale, 0, 0.4 * sweep)
        for n, sx in (("FL", 1), ("FR", -1)): pb[f"leg.{n}"].rotation_euler = (-0.5 * k, sx * -0.4 * k, 0)
        Q.tail(u, wave=0.12, speed=3, lift=0.5 * k); extra(u, "trick", k)
        pb["tail.4"].scale = (1 + 0.6 * breath, 1 + 0.6 * breath, 1.4 + 0.9 * breath)
        fs = max(0.01, breath); pb["fire"].scale = (fs * 2.0, fs * 1.85 * (1 + 0.07 * math.sin(TAU * 8 * u)), fs * 2.0 * (1 + 0.04 * math.sin(TAU * 8 * u + 1)))
        P.eyes_open(1 - 0.85 * smooth(breath * 2))
    trick.n = 44
    return Q, trick


PETS = {"little-turtle": little_turtle, "baby-dragon": baby_dragon}
Q, trick = PETS[A.pet]()
Q.finish(trick, A.out, A.pet)
