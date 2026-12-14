"""Pets v2, the birds and the fish:  blender -b -P other_pets.py -- --pet wise-owl --out <abs>/wise-owl.blend

wise-owl       a round owl with big golden eyes, gold spectacles and ear tufts.     Trick: turns its head all the way round and winks.
crane          a tall white crane with a red crown and black wing tips.            Trick: the crane stance, one leg up and wings spread wide.
phoenix-chick  a fluffy golden chick with a flame crest and flame tail (the rare one). Trick: rises in a swirl of fire, wings wide.
lucky-koi      a gold, white and red koi that swims in the air inside a ring of water drops. Trick: leaps and turns a loop with a splash.
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from petkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--pet", required=True); A = ap.parse_args(argv)
DARK, PINK, GOLD, WHITE = "#2c1a1a", "#ff9fb0", "#ffd166", "#ffffff"


class Bird:
    """body, (neck), head, eyelids, two wings, two legs, a tail; shared idle / walk / sit / happy"""
    def __init__(s, hip=0.13, body_c=(0, 0.0, 0.2), head_c=(0, -0.05, 0.36), neck=None, wing=(0.1, 0.0, 0.25), leg_x=0.05, tail=(0, 0.11, 0.18), eye_z=0.37, eye_y=-0.15, extra=None):
        s.hip, s.body_c, s.head_c = hip, Vector(body_c), Vector(head_c)
        b = {"base": ((0, 0, 0), None), "body": ((0, 0.0, hip), "base")}
        if neck: b["neck"] = (neck, "body")
        b["head"] = ((head_c[0], head_c[1] + 0.02, head_c[2] - 0.06), "neck" if neck else "body")
        b["lids"] = ((0, eye_y, eye_z + 0.04), "head")
        for sx, n in ((1, "L"), (-1, "R")):
            b[f"wing.{n}"] = ((sx * wing[0], wing[1], wing[2]), "body"); b[f"leg.{n}"] = ((sx * leg_x, 0.0, hip), "base")
        b["tail"] = (tail, "body"); b.update(extra or {})
        s.bones = b; s.P = Pet(b); s.pb = s.P.pb
        s.extra = lambda u, mode, k: None
        s.head_bob, s.flap_rest, s.hop = 0.05, 0.0, 0.02

    def legs(s, col, r=0.014, toe=0.045):
        for sx, n in ((1, "L"), (-1, "R")):
            x, y, z = s.bones[f"leg.{n}"][0]
            s.P.T((x, y, z + 0.02), (x, y, 0.012), r, r * 0.9, col, f"leg.{n}")
            for a in (-0.5, 0, 0.5): s.P.drop((x, y, 0.012), (x + math.sin(a) * toe, y - math.cos(a) * toe, 0.008), r * 1.15, col, f"leg.{n}")
            s.P.drop((x, y, 0.012), (x, y + toe * 0.6, 0.008), r * 1.1, col, f"leg.{n}")

    def wings(s, up=0.0, k=0.0, spread=0.0):
        """up: flap raise (radians), spread: swing the wings out sideways and open"""
        for sx, n in ((1, "L"), (-1, "R")):
            s.pb[f"wing.{n}"].rotation_euler = (0, -sx * (up + s.flap_rest), sx * -spread)

    def blink(s, u, at): s.P.eyes_open(1 - bump(u, at, at + 0.09))

    def idle(s, u):
        pb = s.pb; w = math.sin(TAU * u)
        pb["body"].scale = (1 + 0.015 * w, 1, 1 + 0.022 * w)
        pb["head"].rotation_euler = (0.03 * math.sin(TAU * u + 1), 0.16 * smooth(bump(u, 0.45, 0.95)), 0.2 * bump(u, 0.05, 0.4))
        s.wings(0.1 * bump(u, 0.7, 0.9) * math.sin(TAU * 8 * u) ** 2); pb["tail"].rotation_euler = (0.08 * w, 0, 0.06 * math.sin(TAU * 2 * u))
        s.blink(u, 0.3); s.extra(u, "idle", 0)

    def walk(s, u):
        pb = s.pb
        pb["base"].location = (0, 0, s.hop * abs(math.sin(TAU * u)))
        pb["body"].rotation_euler = (0.05 * math.sin(2 * TAU * u), 0, 0.07 * math.sin(TAU * u))
        pb["head"].location = (0, -s.head_bob * (0.5 + 0.5 * math.sin(2 * TAU * u)), 0)
        for n, ph in (("L", 0.0), ("R", 0.5)):
            a = TAU * (u + ph); pb[f"leg.{n}"].rotation_euler = (0.55 * math.sin(a), 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.035 * max(0.0, -math.cos(a)))
        s.wings(0.06 * math.sin(2 * TAU * u)); pb["tail"].rotation_euler = (0.1 * math.sin(2 * TAU * u), 0, 0.1 * math.sin(TAU * u)); s.extra(u, "walk", 0)

    def sit(s, u):
        pb = s.pb; w = math.sin(TAU * u); d = s.hip - 0.045
        pb["base"].location = (0, 0, -d)
        for n in ("L", "R"): pb[f"leg.{n}"].scale = (1, 1, 0.045 / s.hip * 1.4); pb[f"leg.{n}"].location = (0, 0, 0.0)
        pb["body"].scale = (1.05 + 0.015 * w, 1.03, 0.96 + 0.02 * w)
        pb["head"].rotation_euler = (0.05, 0.12 * math.sin(TAU * u + 0.5), 0.05 * w)
        s.wings(0.0); pb["tail"].rotation_euler = (0.15, 0, 0); s.blink(u, 0.6); s.extra(u, "sit", 0)

    def happy(s, u):
        pb = s.pb
        crouch = bump(u, 0.0, 0.26) + bump(u, 0.78, 1.0) * 0.7; air = math.sin(math.pi * (u - 0.2) / 0.6) if 0.2 < u < 0.8 else 0.0
        pb["base"].location = (0, 0, 0.3 * air - 0.03 * crouch); pb["base"].scale = (1 + 0.08 * crouch, 1 + 0.08 * crouch, 1 - 0.14 * crouch + 0.05 * air)
        pb["head"].rotation_euler = (-0.15 * air, 0.12 * math.sin(TAU * u), 0)
        for n in ("L", "R"): pb[f"leg.{n}"].rotation_euler = (0.5 * air, 0, 0)
        s.wings((0.9 + 0.5 * math.sin(TAU * 5 * u)) * smooth(air * 3), spread=0.2 * air); pb["tail"].rotation_euler = (0.3 * air, 0, 0)
        s.P.eyes_open(1 - smooth(air * 2.2)); s.extra(u, "happy", air)

    def finish(s, trick, out, name):
        s.P.rig.data.pose_position = "POSE"
        s.P.action("idle", 24, 12, s.idle, order=0); s.P.action("walk", 12, 16, s.walk, order=1, stride=0.5)
        s.P.action("sit", 24, 12, s.sit, order=2); s.P.action("happy", 16, 16, s.happy, loop=False, order=3)
        s.P.action("trick", getattr(trick, "n", 30), 15, trick, loop=False, order=4)
        s.P.save(out); print("PET", name, "v2")


def wise_owl():
    BRN, DEEP, CRM, BEAK = "#a8743c", "#7a4e26", "#fff0d2", "#f2a23a"
    B = Bird(hip=0.07, body_c=(0, 0, 0.19), head_c=(0, -0.03, 0.36), wing=(0.115, 0.01, 0.25), leg_x=0.05, tail=(0, 0.12, 0.13), eye_z=0.375, eye_y=-0.15,
             extra={"tuft.L": ((0.08, -0.03, 0.455), "head"), "tuft.R": ((-0.08, -0.03, 0.455), "head")}); P, pb = B.P, B.pb
    P.E((0, 0, 0.19), (0.135, 0.125, 0.14), BRN, "body")
    P.E((0, -0.045, 0.175), (0.105, 0.095, 0.115), CRM, "body", outline=False)                        # cream front
    for i, (x, z) in enumerate(((0, 0.2), (-0.045, 0.165), (0.045, 0.165), (0, 0.13), (-0.04, 0.1), (0.04, 0.1))):     # little V feathers
        P.E((x, -0.138 + abs(x) * 0.25 + (0.2 - z) * 0.12, z), (0.018, 0.006, 0.01), DEEP, "body", outline=False, flat=True)
    B.legs(BEAK, r=0.016, toe=0.04)
    P.E((0, -0.03, 0.375), (0.15, 0.125, 0.115), BRN, "head")
    for sx in (1, -1):                                                                                # the face discs, spectacles and tufts
        P.E((sx * 0.062, -0.128, 0.372), (0.07, 0.03, 0.068), CRM, "head", rot=(0, 0, sx * 16), outline=False)
        P.E((sx * 0.064, -0.152, 0.374), (0.057, 0.012, 0.059), GOLD, "head", rot=(0, 0, sx * 16), outline=False, flat=True)
        P.E((sx * 0.064, -0.155, 0.374), (0.049, 0.012, 0.051), CRM, "head", rot=(0, 0, sx * 16), outline=False, flat=True)
        P.E((sx * 0.135, -0.07, 0.345), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 60), outline=False, flat=True)
        t = f"tuft.{'L' if sx > 0 else 'R'}"; b = Vector(B.bones[t][0])
        P.drop(b + Vector((0, 0, -0.02)), b + Vector((sx * 0.06, 0.01, 0.085)), 0.04, DEEP, t)
        w = f"wing.{'L' if sx > 0 else 'R'}"; wb = Vector(B.bones[w][0])                               # wings: folded leaf shapes with darker tips
        P.E(wb + Vector((sx * 0.015, 0.02, -0.065)), (0.035, 0.085, 0.1), DEEP, w, rot=(0, sx * 8, 0))
        for dy in (-0.03, 0.02, 0.07): P.drop(wb + Vector((sx * 0.02, dy, -0.11)), wb + Vector((sx * 0.03, dy + 0.02, -0.19)), 0.026, BRN, w)
    P.E((0, -0.16, 0.374), (0.012, 0.008, 0.006), GOLD, "head", outline=False, flat=True)             # the bridge of the spectacles
    P.eyes(0.064, -0.16, 0.374, size=0.04, iris="#ffb020", yaw=16); P.lids(0.064, -0.16, 0.374, BRN, size=0.04, yaw=16)
    P.drop((0, -0.165, 0.345), (0, -0.2, 0.31), 0.02, BEAK, "head")
    for dx in (-0.045, 0, 0.045): P.drop((dx, 0.11, 0.13), (dx * 1.5, 0.2, 0.09), 0.035, DEEP, "tail")
    def extra(u, mode, k):
        for sx, n in ((1, "L"), (-1, "R")): pb[f"tuft.{n}"].rotation_euler = (0, sx * (0.25 * bump(u, 0.55, 0.7) if mode == "idle" else 0.3 * k), 0)
    B.extra = extra; B.hop = 0.035
    def trick(u):
        """turns its head all the way round, then winks"""
        k = smooth(u / 0.15) * (1 - smooth((u - 0.88) / 0.12)); turn = smooth((u - 0.12) / 0.5)
        pb["head"].rotation_euler = (0, 0, TAU * turn); pb["head"].location = (0, 0, 0.015 * k)
        pb["body"].scale = (1 + 0.04 * k, 1, 1 + 0.03 * k); B.wings(0.35 * k * (1 + 0.2 * math.sin(TAU * 4 * u)), spread=0.1 * k)
        wink = bump(u, 0.66, 0.86); P.eyes_open(1 - 0.9 * wink); extra(u, "trick", k)
        pb["head"].rotation_euler = (0, 0.2 * wink, TAU * turn)
    return B, trick


def crane():
    WH, INK, REDC, BEAK, LEG = "#ffffff", "#2b2630", "#e23d4b", "#f2c94c", "#5a5560"
    B = Bird(hip=0.24, body_c=(0, 0.02, 0.3), head_c=(0, -0.14, 0.56), neck=(0, -0.09, 0.33), wing=(0.085, 0.0, 0.345), leg_x=0.04, tail=(0, 0.14, 0.3), eye_z=0.565, eye_y=-0.215,
             extra={"knee.L": ((0.04, 0, 0.12), "leg.L"), "knee.R": ((-0.04, 0, 0.12), "leg.R"), "tip.L": ((0.1, 0.1, 0.3), "wing.L"), "tip.R": ((-0.1, 0.1, 0.3), "wing.R")}); P, pb = B.P, B.pb
    P.E((0, 0.02, 0.3), (0.1, 0.15, 0.095), WH, "body")
    P.along((0, -0.08, 0.31), (0, -0.135, 0.5), 0.034, WH, "neck", fat=1.15)                          # the long neck, black down its front
    P.along((0, -0.105, 0.34), (0, -0.155, 0.48), 0.022, INK, "neck", fat=1.05, outline=False)
    P.E((0, -0.15, 0.555), (0.07, 0.078, 0.064), WH, "head")
    P.E((0, -0.14, 0.607), (0.04, 0.045, 0.02), REDC, "head", outline=False, glow=0.25)               # the red crown
    P.T((0, -0.21, 0.545), (0, -0.37, 0.52), 0.02, 0.004, BEAK, "head")
    for sx in (1, -1): P.E((sx * 0.055, -0.19, 0.535), (0.014, 0.006, 0.009), PINK, "head", rot=(0, 0, sx * 50), outline=False, flat=True)
    P.eyes(0.036, -0.214, 0.565, size=0.022, iris="#7a4a22", yaw=38); P.lids(0.036, -0.214, 0.565, WH, size=0.022, yaw=38)
    for sx, n in ((1, "L"), (-1, "R")):                                                               # two-part legs
        x = sx * 0.04
        P.T((x, 0, 0.26), (x, 0, 0.12), 0.013, 0.011, LEG, f"leg.{n}"); P.E((x, 0, 0.12), (0.016, 0.016, 0.016), LEG, f"leg.{n}", outline=False)
        P.T((x, 0, 0.12), (x, 0, 0.012), 0.011, 0.01, LEG, f"knee.{n}")
        for a in (-0.5, 0, 0.5): P.drop((x, 0, 0.012), (x + math.sin(a) * 0.05, -math.cos(a) * 0.05, 0.008), 0.012, LEG, f"knee.{n}")
        w, t = f"wing.{n}", f"tip.{n}"; wb = Vector(B.bones[w][0])                                      # wings: white, with long black tip feathers
        P.E(wb + Vector((sx * 0.012, 0.055, -0.04)), (0.03, 0.115, 0.075), WH, w, rot=(8, 0, 0))
        for i, dy in enumerate((0.1, 0.14, 0.18)):
            P.drop(wb + Vector((sx * 0.016, dy, -0.05)), wb + Vector((sx * 0.02, dy + 0.11, -0.1 - i * 0.012)), 0.03, INK, t)
    for dx in (-0.035, 0, 0.035): P.drop((dx, 0.14, 0.3), (dx * 1.6, 0.25, 0.27), 0.034, WH, "tail")
    B.head_bob, B.hop = 0.04, 0.012
    def extra(u, mode, k):
        if mode == "walk":                                                                            # long legs fold at the knee as they lift
            for n, ph in (("L", 0.0), ("R", 0.5)): pb[f"knee.{n}"].rotation_euler = (0.9 * max(0.0, -math.cos(TAU * (u + ph))), 0, 0)
        if mode == "sit":                                                                             # a resting crane tucks its neck back
            pb["neck"].rotation_euler = (-0.5, 0, 0); pb["head"].rotation_euler = (0.5, 0.1 * math.sin(TAU * u), 0)
            for n in ("L", "R"): pb[f"knee.{n}"].scale = (1, 1, 0.3)
        if mode == "idle": pb["neck"].rotation_euler = (0.06 * math.sin(TAU * u), 0, 0.05 * math.sin(TAU * u + 1))
    B.extra = extra
    def trick(u):
        """the crane stance (one leg up, wings high), then the jumping front kick off the standing leg, and a small bow"""
        k = smooth(u / 0.16) * (1 - smooth((u - 0.82) / 0.1)); bow = bump(u, 0.86, 1.0); hold = math.sin(TAU * 2.5 * u) * k * (1 if u < 0.5 else 0)
        dip = bump(u, 0.46, 0.58)                                                     # sinks on the standing leg to spring
        air = math.sin(math.pi * (u - 0.56) / 0.24) if 0.56 < u < 0.8 else 0.0
        snap = smooth((u - 0.62) / 0.04) * (1 - smooth((u - 0.74) / 0.05))             # the kick itself
        chamber = smooth((u - 0.55) / 0.07) * (1 - smooth((u - 0.76) / 0.06))          # the kicking knee comes up first
        land = smooth((u - 0.56) / 0.1)                                               # the raised leg comes down to land on
        pb["base"].location = (0, 0, 0.012 * hold - 0.03 * dip + 0.3 * air)
        pb["body"].rotation_euler = (-0.12 * air + 0.1 * dip, 0, 0)
        pb["leg.R"].rotation_euler = (-1.15 * k * (1 - land) + 0.25 * air, 0, 0); pb["knee.R"].rotation_euler = (1.9 * k * (1 - land) + 0.5 * air * (1 - snap), 0, 0)
        pb["leg.L"].rotation_euler = (-1.25 * chamber - 0.4 * snap, 0, 0); pb["knee.L"].rotation_euler = (1.7 * chamber * (1 - snap), 0, 0)
        pb["neck"].rotation_euler = (-0.18 * k + 0.5 * bow, 0, 0); pb["head"].rotation_euler = (0.15 * k + 0.2 * bow, 0, 0)
        for sx, n in ((1, "L"), (-1, "R")):
            up = 1.35 * k + 0.06 * hold + 0.25 * air - 0.5 * dip
            pb[f"wing.{n}"].rotation_euler = (-0.25 * k, -sx * up, sx * -1.25 * k); pb[f"tip.{n}"].rotation_euler = (0, -sx * 0.25 * k, sx * -0.2 * k)
        pb["tail"].rotation_euler = (0.25 * k, 0, 0); P.eyes_open(1 - 0.85 * bow)
    trick.n = 48
    return B, trick


def phoenix_chick():
    FLUFF, WARM, FIRE, HOT, BEAK, DEEP = "#ffd75e", "#ffb23a", "#ff6a2a", "#fff2a0", "#f08a2a", "#e8552a"
    ex = {"crest": ((0, -0.03, 0.44), "head"), "flame.0": ((0, 0.12, 0.17), "tail"), "flame.1": ((0.05, 0.11, 0.16), "tail"), "flame.2": ((-0.05, 0.11, 0.16), "tail"),
          "ember.A": ((0, 0, 0.26), "base"), "ember.B": ((0, 0, 0.26), "base"), "aura": ((0, 0, 0.2), "base"),
          "pyre.A": ((0, 0, 0), None), "pyre.B": ((0, 0, 0), None), "ash": ((0, 0, 0), None)}
    B = Bird(hip=0.06, body_c=(0, 0, 0.17), head_c=(0, -0.04, 0.33), wing=(0.105, 0.0, 0.215), leg_x=0.045, tail=(0, 0.1, 0.15), eye_z=0.345, eye_y=-0.15, extra=ex); P, pb = B.P, B.pb
    P.E((0, 0, 0.17), (0.125, 0.12, 0.12), FLUFF, "body"); P.E((0, -0.04, 0.15), (0.095, 0.09, 0.09), HOT, "body", outline=False)
    for sx in (1, -1):
        for dz, ln, r in ((0, 0.05, 0.04), (-0.04, 0.035, 0.03)): P.drop((sx * 0.105, 0.0, 0.16 + dz), (sx * (0.105 + ln), 0.02, 0.135 + dz), r, FLUFF, "body")
    B.legs(BEAK, r=0.014, toe=0.036)
    P.E((0, -0.04, 0.34), (0.13, 0.118, 0.108), FLUFF, "head")
    for sx in (1, -1):
        for dz, ln, r in ((0.0, 0.05, 0.04), (-0.035, 0.035, 0.03)): P.drop((sx * 0.105, -0.04, 0.325 + dz), (sx * (0.105 + ln), -0.03, 0.305 + dz * 1.5), r, FLUFF, "head")
        P.E((sx * 0.092, -0.128, 0.31), (0.022, 0.008, 0.013), "#ff8a70", "head", rot=(0, 0, sx * 40), outline=False, flat=True)
        w = f"wing.{'L' if sx > 0 else 'R'}"; wb = Vector(B.bones[w][0])                               # little wings with fire-tipped feathers
        P.E(wb + Vector((sx * 0.012, 0.02, -0.045)), (0.03, 0.065, 0.07), WARM, w)
        for dy in (-0.02, 0.02, 0.06): P.drop(wb + Vector((sx * 0.018, dy, -0.08)), wb + Vector((sx * 0.03, dy + 0.02, -0.15)), 0.022, FIRE, w, glow=0.5)
    P.eyes(0.056, -0.15, 0.345, size=0.036, iris="#ff5a2a"); P.lids(0.056, -0.15, 0.345, FLUFF, size=0.036)
    P.drop((0, -0.15, 0.315), (0, -0.2, 0.295), 0.022, BEAK, "head")
    c = Vector(B.bones["crest"][0])                                                                    # the flame crest
    for dx, h, r, col, o in ((0, 0.15, 0.04, FIRE, True), (0.04, 0.1, 0.03, FIRE, True), (-0.04, 0.1, 0.03, FIRE, True), (0, 0.09, 0.02, HOT, False)):
        P.drop(c + Vector((dx, 0, 0)), c + Vector((dx * 1.7, 0.03, h)), r, col, "crest", glow=0.9, outline=o, flat=not o)
    P.halo(c + Vector((0, 0, 0.06)), 0.1, FIRE, "crest", 0.5)
    for i, (dx, ln) in enumerate(((0, 0.2), (0.05, 0.16), (-0.05, 0.16))):                              # three flame tail feathers
        f = Vector(B.bones[f"flame.{i}"][0]); tip = f + Vector((dx * 2.2, ln * 0.75, ln * 0.7))
        P.drop(f, tip, 0.042, FIRE if i else DEEP, f"flame.{i}", glow=0.85); P.drop(f + (tip - f) * 0.25, f + (tip - f) * 0.75, 0.02, HOT, f"flame.{i}", outline=False, flat=True)
        P.halo(f + (tip - f) * 0.7, 0.09, FIRE, f"flame.{i}", 0.5)
    for n in ("ember.A", "ember.B"):                                                                    # two embers that circle it
        e = Vector((0.24, 0, 0.26)); P.E(e, (0.022, 0.022, 0.022), HOT, n, outline=False, flat=True); P.drop(e, e + Vector((0, 0, 0.06)), 0.02, FIRE, n, glow=0.9); P.halo(e, 0.07, FIRE, n, 0.55)
    a = Vector(B.bones["aura"][0]); P.halo(a + Vector((0, 0.06, 0)), 0.34, FIRE, "aura", 0.3)   # the blaze for the trick
    B.hop = 0.04
    def extra(u, mode, k):
        for i in range(3):
            sc = 1 + 0.18 * math.sin(TAU * 2 * u + i * 2) + 0.9 * k
            pb[f"flame.{i}"].scale = (sc, sc, sc); pb[f"flame.{i}"].rotation_euler = (0.1 * math.sin(TAU * u + i), 0, 0.12 * math.sin(TAU * 2 * u + i * 2))
        sc = 1 + 0.15 * math.sin(TAU * 3 * u) + 0.8 * k; pb["crest"].scale = (1 + 0.3 * k, 1, sc); pb["crest"].rotation_euler = (0, 0.08 * math.sin(TAU * 2 * u), 0)
        for i, n in enumerate(("ember.A", "ember.B")):
            pb[n].rotation_euler = (0, 0, TAU * (1 + 2 * (mode == "trick")) * u + i * math.pi); pb[n].location = (0, 0, 0.03 * math.sin(TAU * 2 * u + i * 2) + 0.14 * k)
            e = 1 + 0.25 * math.sin(TAU * 3 * u + i) + 0.7 * k; pb[n].scale = (e, e, e)
        g = max(0.01, k if mode == "trick" else 0.0); pb["aura"].scale = (g, g, g * 1.2)
    B.extra = extra
    for bn, n, rad, h0, ph in (("pyre.A", 6, 0.1, 0.3, 0.0), ("pyre.B", 5, 0.055, 0.42, 0.5)):       # the fire it burns up in: two rings of flames
        for i in range(n):
            an = TAU * (i + ph) / n; x, y = math.sin(an) * rad, math.cos(an) * rad; hh = h0 * (0.75 + 0.25 * ((i * 7) % 3) / 2)
            P.drop((x, y, 0.03), (x * 1.25, y * 1.25, hh), 0.05 if bn == "pyre.A" else 0.045, FIRE if bn == "pyre.A" else WARM, bn, glow=0.9)
            P.drop((x, y, 0.04), (x * 1.1, y * 1.1, hh * 0.55), 0.024, HOT, bn, outline=False, flat=True)
    P.halo((0, 0, 0.16), 0.3, FIRE, "pyre.A", 0.35)
    P.E((0, 0, 0.022), (0.12, 0.12, 0.04), "#8f857c", "ash"); P.E((0.03, -0.02, 0.05), (0.06, 0.06, 0.03), "#a59b92", "ash")   # the little heap of ashes
    for x, y in ((0.06, -0.06), (-0.05, -0.04), (0.0, -0.09), (-0.03, 0.05)): P.E((x, y, 0.05), (0.012, 0.012, 0.01), FIRE, "ash", outline=False, glow=0.9)
    P.halo((0, 0, 0.05), 0.1, FIRE, "ash", 0.3)
    def hide_extras():
        for n in ("pyre.A", "pyre.B", "ash"): pb[n].scale = (0.01, 0.01, 0.01)
    old_extra = extra
    def extra2(u, mode, k):
        old_extra(u, mode, k)
        if mode != "trick": hide_extras()
    B.extra = extra2
    def trick(u):
        """burns up in a blaze, leaves a little heap of ashes, then bursts back out of them, rising and spinning with its flames flaring"""
        burn = smooth((u - 0.06) / 0.2) * (1 - smooth((u - 0.34) / 0.1))                 # the blaze
        gone = smooth((u - 0.2) / 0.12) * (1 - smooth((u - 0.52) / 0.05))                # the chick is burnt away
        ash = smooth((u - 0.3) / 0.06) * (1 - smooth((u - 0.52) / 0.04))
        v = max(0.0, (u - 0.52) / 0.48); k = math.sin(math.pi * v) ** 0.7 if 0 < v < 1 else 0.0   # the rebirth: its rise, spin and flare
        flash = bump(u, 0.5, 0.64)
        pb["base"].location = (0, 0, 0.22 * k + 0.012 * math.sin(TAU * 5 * u) * k); pb["base"].rotation_euler = (0, 0, TAU * smooth((v - 0.15) / 0.6))
        pb["body"].rotation_euler = (-0.25 * k - 0.2 * burn, 0, 0); pb["head"].rotation_euler = (-0.1 * k - 0.3 * burn * (1 - gone), 0, 0)
        B.wings((1.0 + 0.25 * math.sin(TAU * 6 * u)) * k + 0.6 * burn, spread=0.5 * k)
        for n in ("L", "R"): pb[f"leg.{n}"].rotation_euler = (0.6 * k, 0, 0)
        pb["tail"].rotation_euler = (0.3 * k, 0, 0); P.eyes_open(1 - smooth(bump(v, 0.1, 0.7) * 1.5) if v > 0 else 1 - 0.9 * burn)
        old_extra(u, "trick", max(k, 0.6 * burn))
        sc = max(0.01, (1 - gone) * (1 + 0.25 * bump(u, 0.52, 0.66)))                   # shrinks into the fire; pops back out a little too big
        pb["body"].scale = (sc, sc, sc)
        for n in ("L", "R"): pb[f"leg.{n}"].scale = (sc, sc, sc)
        for n in ("ember.A", "ember.B"):
            e = pb[n].scale[0] * (1 - gone); pb[n].scale = (max(0.01, e),) * 3
        for i, n in enumerate(("pyre.A", "pyre.B")):
            f = max(0.01, burn + 1.2 * flash); w = TAU * (5 + i) * u
            pb[n].scale = (f * (1 + 0.1 * math.sin(w)), f * (1 + 0.1 * math.cos(w)), f * (1.0 + 0.22 * math.sin(w * 1.7 + i)) * (1 + 0.5 * flash))
            pb[n].rotation_euler = (0, 0, (1 if i else -1) * TAU * 1.5 * u)
        a2 = max(0.01, ash); pb["ash"].scale = (a2, a2, a2 * (1 + 0.5 * bump(u, 0.44, 0.52) * abs(math.sin(TAU * 14 * u))))   # the ashes tremble before the burst
    trick.n = 56
    return B, trick


class Fish:
    def __init__(s): pass


def lucky_koi():
    WH, REDK, GOLDK, FIN, WATER, ICE = "#fffaf0", "#f0503c", "#ffc83c", "#ffd9a0", "#6fd0ff", "#e6f9ff"
    Z = 0.27
    bones = {"base": ((0, 0, 0), None), "body": ((0, 0.0, Z), "base"), "head": ((0, -0.07, Z), "body"), "lids": ((0, -0.2, Z + 0.065), "head"),
             "tail.0": ((0, 0.09, Z), "body"), "tail.1": ((0, 0.17, Z), "tail.0"), "fan": ((0, 0.23, Z), "tail.1"),
             "fin.L": ((0.075, -0.04, Z - 0.03), "body"), "fin.R": ((-0.075, -0.04, Z - 0.03), "body"), "dorsal": ((0, 0.0, Z + 0.085), "body"),
             "ring": ((0, 0, Z - 0.02), "base"), "splash": ((0, 0, 0.03), "base"), "river": ((0, 0, 0), None), "ripple": ((0, 0, 0), None)}
    P = Pet(bones); pb = P.pb
    P.E((0, 0.0, Z), (0.092, 0.14, 0.092), WH, "body")
    P.E((0, 0.02, Z + 0.05), (0.07, 0.07, 0.05), REDK, "body", outline=False)                          # red saddle and a gold patch
    P.E((0.045, 0.07, Z + 0.035), (0.05, 0.05, 0.045), GOLDK, "body", outline=False)
    P.E((-0.06, -0.02, Z + 0.02), (0.035, 0.04, 0.04), GOLDK, "body", outline=False)
    P.E((0, -0.105, Z), (0.094, 0.1, 0.09), WH, "head")
    P.E((0, -0.1, Z + 0.062), (0.05, 0.05, 0.034), REDK, "head", outline=False)                        # the red cap of a lucky koi
    P.E((0, -0.118, Z + 0.091), (0.016, 0.016, 0.008), GOLD, "head", outline=False, glow=0.9); P.halo((0, -0.118, Z + 0.09), 0.05, GOLD, "head", 0.45)
    P.E((0, -0.2, Z - 0.022), (0.03, 0.016, 0.02), "#ffb8a8", "head")                                  # lips and whiskers
    for sx in (1, -1):
        P.drop((sx * 0.03, -0.195, Z - 0.03), (sx * 0.075, -0.215, Z - 0.075), 0.01, GOLDK, "head")
        P.E((sx * 0.078, -0.15, Z - 0.02), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 50), outline=False, flat=True)
        f = f"fin.{'L' if sx > 0 else 'R'}"; b = Vector(bones[f][0])
        P.drop(b, b + Vector((sx * 0.11, 0.06, -0.06)), 0.04, FIN, f)
    P.eyes(0.05, -0.183, Z + 0.022, size=0.034, iris="#3a8ad6", yaw=28); P.lids(0.05, -0.183, Z + 0.022, WH, size=0.034, yaw=28)
    P.drop((0, -0.03, Z + 0.07), (0, 0.07, Z + 0.15), 0.036, REDK, "dorsal")
    P.along((0, 0.06, Z), (0, 0.17, Z), 0.066, WH, "tail.0"); P.E((0, 0.12, Z + 0.03), (0.04, 0.04, 0.035), REDK, "tail.0", outline=False)
    P.along((0, 0.14, Z), (0, 0.24, Z), 0.045, WH, "tail.1")
    for dz, ln in ((0.09, 0.15), (-0.09, 0.15), (0.03, 0.12), (-0.03, 0.12)):                           # a flowing fan tail
        P.drop((0, 0.22, Z + dz * 0.2), (0, 0.22 + ln, Z + dz), 0.04, FIN if abs(dz) > 0.05 else GOLDK, "fan")
    for i in range(8):                                                                                 # the ring of water drops it swims in
        a = TAU * i / 8; r = 0.03 if i % 2 == 0 else 0.019; c = Vector((math.sin(a) * 0.3, math.cos(a) * 0.3, Z - 0.02 + (0.03 if i % 2 else -0.02)))
        P.E(c, (r, r, r), WATER, "ring", glow=0.5, outline=False); P.E(c + Vector((-r * 0.3, -r * 0.3, r * 0.35)), (r * 0.3, r * 0.3, r * 0.3), ICE, "ring", outline=False, flat=True)
        P.halo(c, r * 2.2, WATER, "ring", 0.4)
    for i in range(7):                                                                                 # splash drops for the trick
        a = TAU * i / 7; P.drop(Vector((math.sin(a) * 0.07, math.cos(a) * 0.07, 0.03)), Vector((math.sin(a) * 0.2, math.cos(a) * 0.2, 0.2)), 0.026, WATER, "splash", glow=0.5, outline=False)
    RL = 0.44                                                                                         # the little winding river (half its length)
    def rpath(q): return Vector((0.13 * math.sin(TAU * q), RL - 2 * RL * q, 0.0))
    for i in range(15):
        c = rpath(i / 14); P.E(c + Vector((0, 0, 0.008)), (0.1, 0.075, 0.012), "#3aa8ee", "river", outline=False, glow=0.25)
    for i in range(15):
        c = rpath(i / 14); P.E(c + Vector((0, 0, 0.014)), (0.078, 0.065, 0.01), WATER, "river", outline=False, glow=0.35)
    for i in range(9):                                                                                # light ripples that run down it
        c = rpath((i + 0.5) / 9); P.E(c + Vector((0.03 * (1 if i % 2 else -1), 0, 0.024)), (0.03, 0.012, 0.004), ICE, "ripple", outline=False, flat=True)
    for q in (0.0, 1.0):
        c = rpath(q); P.halo(c + Vector((0, 0, 0.02)), 0.09, WATER, "river", 0.3)
    P.rig.data.pose_position = "POSE"

    def swim(u, amp=0.22, speed=1.0, fins=0.25):
        w = TAU * speed * u
        pb["body"].rotation_euler = (0, 0, amp * 0.35 * math.sin(w)); pb["head"].rotation_euler = (0, 0, -amp * 0.5 * math.sin(w - 0.4))
        pb["tail.0"].rotation_euler = (0, 0, amp * math.sin(w - 1.0)); pb["tail.1"].rotation_euler = (0, 0, amp * 1.3 * math.sin(w - 1.8)); pb["fan"].rotation_euler = (0, 0, amp * 1.5 * math.sin(w - 2.6))
        for sx, n in ((1, "L"), (-1, "R")): pb[f"fin.{n}"].rotation_euler = (0, sx * fins * math.sin(w * 2 + (0 if sx > 0 else 1)), sx * 0.15 * math.sin(w))
        pb["dorsal"].rotation_euler = (0, 0.12 * math.sin(w - 0.6), 0)
    def ring(u, turns=1, wide=1.0, lift=0.0):
        pb["ring"].rotation_euler = (0, 0, TAU * turns * u); pb["ring"].scale = (wide, wide, 1); pb["ring"].location = (0, 0, lift)
        pb["splash"].scale = (0.01, 0.01, 0.01); pb["river"].scale = (0.01, 0.01, 0.01); pb["ripple"].scale = (0.01, 0.01, 0.01)
    def blink(u, at): P.eyes_open(1 - bump(u, at, at + 0.09))
    def idle(u):
        pb["base"].location = (0, 0, 0.02 * math.sin(TAU * u)); swim(u); ring(u); blink(u, 0.3)
    def walk(u):
        pb["base"].location = (0, 0, 0.012 * math.sin(TAU * 2 * u)); pb["base"].rotation_euler = (0.06 * math.sin(TAU * 2 * u), 0, 0); swim(u, amp=0.36, fins=0.4); ring(u, wide=0.95)
    def sit(u):
        pb["base"].location = (0, 0, -0.13 + 0.008 * math.sin(TAU * u)); pb["base"].rotation_euler = (-0.12, 0, 0); swim(u, amp=0.1, fins=0.12); ring(u, wide=1.05, lift=0.02); blink(u, 0.6)
    def happy(u):
        air = math.sin(math.pi * (u - 0.2) / 0.6) if 0.2 < u < 0.8 else 0.0
        pb["base"].location = (0, 0, 0.24 * air - 0.03 * bump(u, 0, 0.24)); pb["base"].rotation_euler = (-0.5 * math.cos(math.pi * (u - 0.2) / 0.6) * (1 if air else 0), 0, 0)
        swim(u, amp=0.4, speed=3, fins=0.5); ring(u, turns=2, wide=1 + 0.15 * air); P.eyes_open(1 - smooth(air * 2.2))
    def trick(u):
        """a little winding river appears; the koi hops to the top, slides all the way down it, and leaps back with a splash"""
        riv = smooth(u / 0.14) * (1 - smooth((u - 0.86) / 0.12))
        swim(u, amp=0.3, speed=4, fins=0.45); ring(u, turns=1)
        pb["river"].scale = (max(0.01, riv), max(0.01, riv), 1); pb["ripple"].scale = (max(0.01, riv), max(0.01, riv), 1)
        pb["ripple"].location = (0, -0.06 * ((u * 9) % 1), 0)
        low = -(Z - 0.085); top = rpath(0); bot = rpath(1)
        if u < 0.18:
            pos = Vector((0, 0, 0)); yaw = 0; pitch = 0.0; small = 0.0
        elif u < 0.3:                                                    # hops back to the top of the river
            p = smooth((u - 0.18) / 0.12); pos = Vector((0, top.y * p, low * p + 0.16 * math.sin(math.pi * p))); yaw = 0; pitch = 0.5 * math.sin(math.pi * p); small = p
        elif u < 0.74:                                                   # slides down
            q = (u - 0.3) / 0.44; q = q * q * (3 - 2 * q) * 0.5 + q * 0.5; c = rpath(q)
            pos = Vector((c.x, c.y, low + 0.01 * math.sin(TAU * 6 * u))); yaw = math.atan(0.13 * TAU * math.cos(TAU * q) / (2 * RL)); pitch = 0.0; small = 1.0
        else:                                                            # leaps back to the middle and turns a loop
            p = smooth((u - 0.74) / 0.16); pos = Vector((0, bot.y * (1 - p), low * (1 - p) + 0.3 * math.sin(math.pi * p))); yaw = math.pi * p * 2 if False else 0; pitch = -TAU * p; small = 1 - p
        pb["base"].location = tuple(pos); pb["base"].rotation_euler = (0, 0, yaw)
        pb["body"].rotation_euler = (pitch, 0, pb["body"].rotation_euler[2])
        rs = 1 - 0.75 * small; pb["ring"].scale = (rs, rs, rs)
        if u > 0.86:
            g = (u - 0.86) / 0.14; pb["splash"].scale = (0.6 + g, 0.6 + g, max(0.01, math.sin(math.pi * g)) * 1.3)
        P.eyes_open(1 - (0.9 if 0.34 < u < 0.7 else 0.0))
    trick.n = 46
    class F:
        pass
    f = F(); f.P = P
    def finish(trick_fn, out, name):
        P.action("idle", 24, 12, idle, order=0); P.action("walk", 12, 16, walk, order=1, stride=0.5); P.action("sit", 24, 12, sit, order=2)
        P.action("happy", 16, 16, happy, loop=False, order=3); P.action("trick", getattr(trick_fn, "n", 30), 15, trick_fn, loop=False, order=4); P.save(out); print("PET", name, "v2")
    f.finish = finish
    return f, trick


PETS = {"wise-owl": wise_owl, "crane": crane, "phoenix-chick": phoenix_chick, "lucky-koi": lucky_koi}
Q, trick = PETS[A.pet]()
Q.finish(trick, A.out, A.pet)
