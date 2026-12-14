"""Pets v2, the four-legged ones:  blender -b -P quad_pets.py -- --pet red-panda --out <abs>/red-panda.blend

red-panda    russet, white mask, ringed tail, gold bell.            Trick: rears up, arms high ("ta-da!").
panda-cub    black and white, bamboo sprig.                         Trick: a forward roll.
tiger-cub    orange with stripes, long striped tail.                Trick: wiggle, then a big pounce.
shiba-pup    tan and cream, curled tail, red bandana.               Trick: spins round chasing its tail.
moon-rabbit  white, long ears, glowing crescent, two little stars.  Trick: a high moon hop with a backflip.
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quad import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--pet", required=True); A = ap.parse_args(argv)
CREAM, RED, GOLD, WHITE = "#fff3e2", "#e23d4b", "#ffd166", "#ffffff"


def stripes(P, col, bone, spots):
    """thin dark bands lying on the body: (x, y, z, rx, ry, rz, (rot))"""
    for x, y, z, rx, ry, rz, rot in spots:
        P.E((x, y, z), (rx, ry, rz), col, bone, rot=rot, outline=False)


def red_panda():
    RUST, DEEP, CHOC = "#e8703a", "#c2501f", "#4a2a22"
    Q = Quad(extra={"bell": ((0, -0.2, 0.235), "chest")}); P, pb = Q.P, Q.pb
    Q.body(RUST, CHOC)
    P.E((0, -0.135, 0.245), (0.086, 0.07, 0.022), RED, "chest", rot=(-28, 0, 0))
    P.E((0, -0.2, 0.213), (0.027, 0.027, 0.027), GOLD, "bell", glow=0.35)
    P.E((0, -0.224, 0.205), (0.006, 0.006, 0.013), DARK, "bell", outline=False, flat=True)
    P.halo((0, -0.2, 0.213), 0.06, GOLD, "bell", 0.35)
    Q.legs(CHOC, toes=CREAM); Q.head(RUST); Q.fluff(CREAM)
    for sx in (1, -1):
        P.E((sx * 0.062, -0.262, 0.318), (0.052, 0.03, 0.05), CREAM, "head", rot=(0, 0, sx * 18), outline=False)
        P.E((sx * 0.06, -0.268, 0.388), (0.022, 0.012, 0.013), CREAM, "head", rot=(0, sx * 20, sx * 18), outline=False, flat=True)
        P.E((sx * 0.098, -0.25, 0.296), (0.013, 0.012, 0.034), DEEP, "head", rot=(0, sx * -22, sx * 30), outline=False, flat=True)
    Q.muzzle(CREAM); Q.face("#7a4a22", RUST); Q.ear_round(CREAM, CHOC)
    Q.tail_segs(((0.062, RUST), (0.076, CREAM), (0.078, RUST), (0.07, CREAM)))
    P.E(Q.tail_at(4.25), (0.05, 0.05, 0.05), CHOC, "tail.3")
    Q.extra = lambda u, mode, k: setattr(pb["bell"], "rotation_euler", (0, (0.3 if mode in ("idle", "sit") else 1.0) * 0.35 * math.sin(TAU * 2 * u), 0))
    def trick(u):
        k = smooth(u / 0.22) * (1 - smooth((u - 0.82) / 0.18)); wob = math.sin(TAU * 3 * u) * k
        pb["base"].location = (0, 0, 0.02 * abs(wob))
        pb["body"].rotation_euler = (-1.15 * k, 0.07 * wob, 0); pb["body"].location = (0, 0.02 * k, -0.03 * k)
        pb["head"].rotation_euler = (1.0 * k, 0.1 * wob, 0)
        for n, sx in (("FL", 1), ("FR", -1)): pb[f"leg.{n}"].rotation_euler = (-1.1 * k, sx * (-0.95 * k - 0.15 * wob), 0)
        for e, sx in (("ear.L", 1), ("ear.R", -1)): pb[e].rotation_euler = (0, sx * 0.2 * k, 0)
        Q.tail(u, wave=0.12, speed=2, lift=0.75 * k, curl=-0.12 * k); Q.extra(u, "trick", k)
    return Q, trick


def panda_cub():
    INK, LEAF, STEM = "#2b2630", "#6fc04a", "#9ad06a"
    Q = Quad(tail_n=1, seg=0.03, tail_root=(0, 0.175, 0.2), ears=(0.105, -0.15, 0.405), extra={"sprig": ((0.03, -0.2, 0.44), "head"), "bamboo": ((0, -0.315, 0.29), "head")}); P, pb = Q.P, Q.pb
    Q.body(WHITE, r=(0.118, 0.172, 0.116))
    P.E((0, -0.095, 0.2), (0.114, 0.06, 0.118), INK, "chest", outline=False)                       # the black band over the shoulders
    Q.legs(INK, toes="#6a6272", r=0.05); Q.head(WHITE, size=(0.15, 0.124, 0.116))
    for sx in (1, -1):                                                                             # the eye patches, tilted like a real panda's
        P.E((sx * 0.066, -0.266, 0.342), (0.046, 0.024, 0.056), INK, "head", rot=(0, sx * -28, sx * 18), outline=False)
    Q.muzzle(WHITE, nose=INK, size=(0.05, 0.044, 0.036)); Q.face("#6b4a2e", INK, size=0.03, x=0.064, z=0.346, y=-0.288); Q.ear_round(INK, "#4a4250", r=0.058, tilt=20)
    P.E(Q.TROOT + Vector((0, 0.02, 0.0)), (0.042, 0.04, 0.04), WHITE, "tail.0")
    b = Vector(Q.bones["sprig"][0])                                                                 # a bamboo sprig tucked behind one ear
    P.T(b, b + Vector((0.03, 0.0, 0.09)), 0.008, 0.006, STEM, "sprig")
    for dx, dz, ln in ((0.05, 0.1, 0.07), (-0.01, 0.11, 0.06), (0.03, 0.06, 0.055)):
        P.drop(b + Vector((0.03, 0, 0.09)) * (dz / 0.11), b + Vector((dx * 1.6, 0, dz + ln * 0.5)), 0.016, LEAF, "sprig")
    Q.extra = lambda u, mode, k: setattr(pb["sprig"], "rotation_euler", (0, 0.12 * math.sin(TAU * 2 * u), 0))
    m = Vector(Q.bones["bamboo"][0])                                                               # the bamboo it eats (hidden until the trick)
    e0, e1 = m + Vector((-0.2, -0.012, -0.05)), m + Vector((0.035, -0.012, 0.012))
    P.T(e0, e1, 0.019, 0.019, "#8ccf5a", "bamboo")
    for q in (0.2, 0.5, 0.8): P.E(e0 + (e1 - e0) * q, (0.008, 0.023, 0.023), "#5f9a3c", "bamboo", rot=(0, 13, 0), outline=False)
    for dz, ln in ((0.05, 0.09), (-0.03, 0.08), (0.01, 0.1)):
        P.drop(e0, e0 + Vector((-ln, 0, dz)), 0.02, LEAF, "bamboo")
    old_extra = Q.extra
    def extra2(u, mode, k):
        old_extra(u, mode, k)
        if mode != "trick": pb["bamboo"].scale = (0.01, 0.01, 0.01)
    Q.extra = extra2
    def trick(u):
        """sits back, pulls out a stalk of bamboo and munches it happily"""
        k = smooth(u / 0.16) * (1 - smooth((u - 0.9) / 0.1)); w = math.sin(TAU * u)
        have = smooth((u - 0.16) / 0.1) * (1 - smooth((u - 0.86) / 0.06)); eat = smooth((u - 0.28) / 0.05) * (1 - smooth((u - 0.84) / 0.04))
        chew = math.sin(TAU * 9 * u) * eat
        pb["body"].rotation_euler = (-0.92 * k, 0, 0); pb["body"].location = (0, 0.02 * k, -0.08 * k)
        pb["head"].rotation_euler = (0.8 * k + 0.05 * chew, 0.06 * w * k, 0.08 * math.sin(TAU * 2 * u) * eat); pb["head"].scale = (1 + 0.025 * abs(chew), 1, 1 - 0.02 * abs(chew))
        for n, sx in (("FL", 1), ("FR", -1)):                                                   # both paws hold the stalk up to its mouth
            pb[f"leg.{n}"].rotation_euler = (0.78 * k - 1.75 * have, sx * 0.5 * have, 0); pb[f"leg.{n}"].scale = (1, 1, 1 + 0.4 * k * (1 - have) + 0.15 * have)
        for n, sx in (("BL", 1), ("BR", -1)):
            pb[f"leg.{n}"].rotation_euler = (-1.3 * k, 0, sx * 0.25 * k); pb[f"leg.{n}"].location = (0, 0, -0.085 * k); pb[f"leg.{n}"].scale = (1 + 0.15 * k, 1, 1 - 0.3 * k)
        old_extra(u, "trick", k)
        g = max(0.01, have); short = 1 - 0.5 * smooth((u - 0.3) / 0.52)                          # the stalk gets shorter as it eats
        pb["bamboo"].scale = (g * short, g, g); pb["bamboo"].rotation_euler = (0, 0.1 * chew - 1.2 * (1 - have), 0.25 * (1 - have))
        P.eyes_open(1 - 0.92 * eat)
    trick.n = 50
    return Q, trick


def tiger_cub():
    ORG, STR, BEL = "#ff9a3c", "#3a2418", "#fff3e2"
    Q = Quad(tail_n=5, seg=0.07, tail_deg=40, ears=(0.098, -0.15, 0.405), extra={"yarn": ((0, -0.36, 0.06), None)}); P, pb = Q.P, Q.pb
    Q.body(ORG, BEL)
    stripes(P, STR, "body", [(0, y, 0.287 - abs(y - 0.02) * 0.12, 0.075, 0.011, 0.014, (0, 0, 0)) for y in (-0.03, 0.03, 0.09, 0.14)] +
            [(sx * 0.098, y, 0.215, 0.014, 0.011, 0.045, (0, sx * -12, 0)) for sx in (1, -1) for y in (0.0, 0.06, 0.12)])
    Q.legs(ORG, paw=BEL, r=0.046)
    for n in ("FL", "FR", "BL", "BR"):
        x, y, z = Q.bones[f"leg.{n}"][0]
        for dz in (0.085, 0.115): P.E((x + (0.03 if x > 0 else -0.03), y, dz), (0.02, 0.03, 0.008), STR, f"leg.{n}", outline=False)
    Q.head(ORG); Q.fluff(BEL, tufts=((0.0, 0.06, 0.044), (-0.04, 0.045, 0.034)))
    stripes(P, STR, "head", [(0, -0.2, 0.437, 0.012, 0.05, 0.01, (0, 0, 0)), (0.04, -0.2, 0.43, 0.01, 0.04, 0.01, (0, 0, 14)), (-0.04, -0.2, 0.43, 0.01, 0.04, 0.01, (0, 0, -14)),
                             (0.128, -0.19, 0.35, 0.012, 0.012, 0.03, (0, 30, 0)), (-0.128, -0.19, 0.35, 0.012, 0.012, 0.03, (0, -30, 0)),
                             (0.132, -0.18, 0.31, 0.012, 0.012, 0.022, (0, 50, 0)), (-0.132, -0.18, 0.31, 0.012, 0.012, 0.022, (0, -50, 0))])
    Q.muzzle(BEL, nose="#ff7a8a"); Q.face("#e8a020", ORG); Q.ear_round(ORG, BEL, r=0.052, tilt=22)
    for sx in (1, -1): P.E((sx * 0.12, -0.165, 0.445), (0.018, 0.012, 0.018), STR, f"ear.{'L' if sx > 0 else 'R'}", outline=False)
    Q.tail_segs([(0.03, ORG), (0.032, STR), (0.032, ORG), (0.032, STR), (0.034, ORG)]); P.E(Q.tail_at(5.2), (0.034, 0.034, 0.034), STR, "tail.4")
    Q.rest_curl = 0.16
    yc = Vector(Q.bones["yarn"][0]); YARN, YARN2 = "#ff7aa8", "#e0508a"                              # the ball of yarn (hidden until the trick)
    P.E(yc, (0.06, 0.06, 0.06), YARN, "yarn")
    for rot in ((0, 0, 0), (60, 0, 40), (-55, 20, -30), (90, 0, 80)): P.E(yc, (0.0615, 0.0615, 0.011), YARN2, "yarn", rot=rot, outline=False)
    P.T(yc + Vector((0.04, 0, -0.045)), yc + Vector((0.13, 0.03, -0.052)), 0.008, 0.006, YARN, "yarn")
    def no_yarn(u, mode, k): pb["yarn"].scale = (0.01, 0.01, 0.01)
    Q.extra = no_yarn
    def trick(u):
        """a ball of yarn appears; the cub bats it from paw to paw until it rolls away, then wiggles and pounces after it"""
        play = smooth((u - 0.05) / 0.05) * (1 - smooth((u - 0.4) / 0.04)); t = (u - 0.08) / 0.32
        side = math.sin(TAU * 2.5 * t) * play                                                  # the yarn goes from side to side
        roll = smooth((u - 0.42) / 0.16)                                                      # ... then rolls away
        pop = smooth(u / 0.06) * (1 - smooth((u - 0.53) / 0.05)); ys = max(0.01, pop)
        pb["yarn"].scale = (ys, ys, ys); pb["yarn"].location = (0.1 * side, -0.5 * roll, 0.03 * abs(math.cos(TAU * 2.5 * t)) * play)
        pb["yarn"].rotation_euler = (-9 * roll, 0, 3 * side)
        cr = smooth((u - 0.56) / 0.08) * (1 - smooth((u - 0.76) / 0.05)); wig = math.sin(TAU * 7 * u) * cr
        a0 = (u - 0.78) / 0.2; air = math.sin(math.pi * a0) if 0 < a0 < 1 else 0.0
        pb["base"].location = (0, 0, 0.3 * air)
        pb["body"].rotation_euler = (0.12 * play + 0.3 * cr - (0.45 * air * math.cos(math.pi * a0) if air else 0), 0, 0.1 * wig + 0.08 * side)
        pb["chest"].location = (0, 0, -0.02 * play - 0.05 * cr)
        pb["head"].rotation_euler = (0.25 * play - 0.28 * cr - 0.25 * roll * (1 - cr) * (1 - smooth((u - 0.6) / 0.1)) + 0.1 * air, 0, 0.3 * side - 0.06 * wig)
        for n, sx in (("FL", 1), ("FR", -1)):
            bat = max(0.0, sx * side) ** 0.7                                                  # the paw on the yarn's side swipes at it
            pb[f"leg.{n}"].rotation_euler = (-1.0 * bat - 1.25 * air, sx * (0.35 * bat - 0.3 * air), 0); pb[f"leg.{n}"].location = (0, 0, 0.03 * bat)
            pb[f"leg.{n}"].scale = (1, 1, 1 - 0.3 * cr)
        for n in ("BL", "BR"): pb[f"leg.{n}"].rotation_euler = (0.9 * air, 0, 0)
        for e, sx in (("ear.L", 1), ("ear.R", -1)): pb[e].rotation_euler = (0, sx * 0.2 * play, 0)
        Q.tail(u, wave=0.12 + 0.2 * play + 0.3 * cr, speed=5, lift=0.2 * play + 0.3 * cr + 0.2 * air)
        P.eyes_open(1 - 0.35 * cr)
    trick.n = 54
    return Q, trick


def shiba_pup():
    TAN, DEEP, CRM = "#f0a04a", "#d07c2a", "#fff3e2"
    Q = Quad(tail_n=4, seg=0.05, tail_deg=62, tail_root=(0, 0.16, 0.24), ears=(0.085, -0.15, 0.41), extra={"tongue": ((0, -0.3, 0.285), "head")}); P, pb = Q.P, Q.pb
    Q.body(TAN, CRM)
    P.E((0, -0.135, 0.245), (0.088, 0.07, 0.022), RED, "chest", rot=(-28, 0, 0))                    # bandana
    P.drop((0, -0.185, 0.225), (0, -0.2, 0.13), 0.05, RED, "chest")
    P.E((0, -0.222, 0.19), (0.012, 0.006, 0.012), WHITE, "chest", outline=False, flat=True)
    Q.legs(TAN, paw=CRM, r=0.044); Q.head(TAN, size=(0.138, 0.118, 0.108)); Q.fluff(CRM, tufts=((0.0, 0.055, 0.05), (-0.04, 0.04, 0.038)))
    for sx in (1, -1):
        P.E((sx * 0.066, -0.258, 0.312), (0.055, 0.03, 0.046), CRM, "head", rot=(0, 0, sx * 18), outline=False)       # cream cheeks
        P.E((sx * 0.058, -0.27, 0.392), (0.017, 0.01, 0.012), CRM, "head", rot=(0, sx * 20, sx * 18), outline=False, flat=True)  # brow dots
    Q.muzzle(CRM, size=(0.056, 0.058, 0.042)); Q.face("#5a3a22", TAN); Q.ear_point(TAN, CRM, h=0.11, r=0.058, lean=0.03)
    P.E((0, -0.31, 0.272), (0.016, 0.008, 0.022), "#ff7a8a", "tongue", outline=False)               # the tongue (hidden until happy)
    Q.tail_segs([(0.045, TAN), (0.05, TAN), (0.048, CRM), (0.04, CRM)])
    Q.rest_curl, Q.rest_lift, Q.wag = 0.95, 0.25, 1.6
    def extra(u, mode, k):
        out = 1.0 if mode in ("happy", "trick", "walk") else bump(u, 0.4, 0.95)
        pb["tongue"].scale = (1, 1, 0.05 + 0.95 * out); pb["tongue"].location = (0, 0, 0.004 * math.sin(TAU * 4 * u) * out)
    Q.extra = extra
    def trick(u):
        """chases its tail: two fast spins, then stops, dizzy and pleased"""
        k = smooth(u / 0.12) * (1 - smooth((u - 0.78) / 0.12)); spin = smooth((u - 0.08) / 0.72)
        pb["base"].rotation_euler = (0, 0, TAU * 2 * spin)
        pb["base"].location = (0, 0, 0.03 * abs(math.sin(TAU * 4 * u)) * k)
        pb["body"].rotation_euler = (0, 0.12 * k, 0.5 * k); pb["head"].rotation_euler = (0, 0, 0.55 * k + 0.25 * math.sin(TAU * 3 * u) * (1 - k) * smooth((u - 0.8) / 0.1))
        for n, ph in LEGS:
            a = TAU * (u * 6 + ph); pb[f"leg.{n}"].rotation_euler = (0.55 * math.sin(a) * k, 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.035 * max(0.0, -math.cos(a)) * k)
        Q.tail(u, wave=0.3, speed=5); extra(u, "trick", k)
    return Q, trick


def moon_rabbit():
    FUR, SHADE, MOON, ICE = "#fbfaff", "#cfd6ff", "#ffe98a", "#fffbe0"
    ST = {f"star.{c}": ((0, 0, 0.32), "base") for c in "AB"}; ST["moon"] = ((0, 0, 0), None)
    Q = Quad(tail_n=1, seg=0.03, tail_root=(0, 0.17, 0.215), ears=(0.05, -0.14, 0.425), extra={**ST, "ear2.L": ((0.07, -0.13, 0.56), "ear.L"), "ear2.R": ((-0.07, -0.13, 0.56), "ear.R")}); P, pb = Q.P, Q.pb
    Q.body(FUR, r=(0.104, 0.16, 0.112)); P.E((0, 0.09, 0.2), (0.112, 0.1, 0.116), FUR, "body")      # big round haunches
    Q.legs(FUR, paw=SHADE, r=0.04)
    for n in ("BL", "BR"):                                                                          # long back feet
        x, y, z = Q.bones[f"leg.{n}"][0]; P.E((x, y - 0.04, 0.026), (0.038, 0.085, 0.026), FUR, f"leg.{n}")
    Q.head(FUR, size=(0.132, 0.116, 0.108)); Q.fluff(FUR, x=0.1, tufts=((0.0, 0.05, 0.044), (-0.038, 0.04, 0.034)))
    Q.muzzle(FUR, nose="#ff9fb0", size=(0.046, 0.04, 0.034), nose_size=(0.013, 0.01, 0.01)); Q.face("#e05a8a", FUR, size=0.037)
    for sx in (1, -1):                                                                              # long two-part ears with pink insides
        e, e2 = f"ear.{'L' if sx > 0 else 'R'}", f"ear2.{'L' if sx > 0 else 'R'}"; b = Vector(Q.bones[e][0]); m = Vector(Q.bones[e2][0]); t = m + Vector((sx * 0.02, 0.01, 0.14))
        P.along(b + Vector((0, 0, -0.03)), m + Vector((0, 0, 0.03)), 0.04, FUR, e); P.along(b + Vector((0, -0.022, 0.0)), m + Vector((0, -0.022, 0.02)), 0.022, "#ffc4d6", e, outline=False)
        P.along(m + Vector((0, 0, -0.035)), t, 0.04, FUR, e2); P.along(m + Vector((0, -0.022, -0.02)), t - Vector((0, 0.022, 0.03)), 0.022, "#ffc4d6", e2, outline=False)
    # the crescent on the brow: a gold disc with a bite of fur colour out of it
    P.E((0, -0.283, 0.408), (0.024, 0.008, 0.024), MOON, "head", outline=False, glow=0.9)
    P.E((0.011, -0.288, 0.414), (0.019, 0.008, 0.019), FUR, "head", outline=False, flat=True)
    P.halo((0, -0.285, 0.408), 0.05, MOON, "head", 0.4)
    P.E(Q.TROOT + Vector((0, 0.03, 0.0)), (0.058, 0.055, 0.055), FUR, "tail.0")                       # puff tail
    for c in "AB":                                                                                  # two little stars that circle it
        s0 = Vector((0.26, 0, 0.32))
        for a in range(5):
            ang = TAU * a / 5; P.drop(s0, s0 + Vector((0, 0.0, 0.0)) + Vector((math.sin(ang) * 0.045, 0, math.cos(ang) * 0.045)), 0.016, MOON, f"star.{c}", glow=0.9, outline=False)
        P.E(s0, (0.02, 0.02, 0.02), ICE, f"star.{c}", outline=False, flat=True); P.halo(s0, 0.075, MOON, f"star.{c}", 0.5)
    Q.ear_twitch = 0.0
    def extra(u, mode, k):
        for i, c in enumerate("AB"):
            pb[f"star.{c}"].rotation_euler = (0, 0, TAU * (1 + 2 * (mode == "trick")) * u + i * math.pi)
            pb[f"star.{c}"].location = (0, 0, 0.03 * math.sin(TAU * 2 * u + i * 2) + 0.15 * k)
            sc = 1 + 0.2 * math.sin(TAU * 3 * u + i) + 0.6 * k; pb[f"star.{c}"].scale = (sc, sc, sc)
        flop = {"idle": 0.12, "walk": 0.3, "sit": 0.2, "happy": 0.1, "trick": 0.1}[mode]
        for e, sx in (("L", 1), ("R", -1)):
            w = math.sin(TAU * (2 if mode == "walk" else 1) * u + (0.5 if sx < 0 else 0))
            pb[f"ear.{e}"].rotation_euler = (-0.15 - 0.5 * k, sx * (0.12 + 0.05 * w), 0)
            pb[f"ear2.{e}"].rotation_euler = (-flop * (1 + 0.5 * w) - 0.4 * k, sx * (0.25 * bump(u, 0.5, 0.7) if mode == "idle" and sx > 0 else 0), 0)
        if mode != "trick": pb["moon"].scale = (0.01, 0.01, 0.01)
    Q.extra = extra
    mc = Vector((0, 0, 0.2))                                                                         # the full moon it jumps over (hidden until the trick)
    P.E(mc, (0.17, 0.17, 0.17), "#fff3b4", "moon", glow=0.75, ow=0.008)
    for x, z, r in ((-0.06, 0.05, 0.04), (0.05, -0.04, 0.05), (0.03, 0.09, 0.025), (-0.07, -0.07, 0.028)):
        for sy in (1, -1): P.E(mc + Vector((x, sy * -0.155, z)), (r, 0.012, r), "#f2d98a", "moon", outline=False, flat=True)
    P.halo(mc, 0.3, MOON, "moon", 0.35)
    def trick(u):
        """a full moon rises; the rabbit hops back, leaps right over it among its stars, and hops home as the moon sets"""
        moon = smooth((u - 0.04) / 0.16) * (1 - smooth((u - 0.74) / 0.14)); ms = max(0.01, moon)
        pb["moon"].scale = (ms, ms, ms); pb["moon"].rotation_euler = (0, 0, 0.3 * math.sin(TAU * u))
        D = 0.36
        if u < 0.2:                                                     # hops back
            p = smooth(u / 0.2); y = D * p; z = 0.1 * math.sin(math.pi * p); pitch = 0.0; air = 0.3 * math.sin(math.pi * p)
        elif u < 0.3:                                                   # gathers itself
            y, z, pitch, air = D, 0.0, 0.0, 0.0
        elif u < 0.68:                                                  # the leap over the moon
            p = (u - 0.3) / 0.38; y = D - 2 * D * p; z = 0.56 * math.sin(math.pi * p); pitch = -0.75 * math.cos(math.pi * p); air = math.sin(math.pi * p)
        elif u < 0.8:
            y, z, pitch, air = -D, 0.0, 0.0, 0.0
        else:                                                           # hops home
            p = smooth((u - 0.8) / 0.2); y = -D * (1 - p); z = 0.1 * math.sin(math.pi * p); pitch = 0.0; air = 0.3 * math.sin(math.pi * p)
        cr = bump(u, 0.2, 0.32) + 0.7 * bump(u, 0.66, 0.8)
        pb["base"].location = (0, y, z - 0.03 * cr); pb["base"].rotation_euler = (pitch, 0, 0)
        pb["base"].scale = (1 + 0.08 * cr, 1 + 0.08 * cr, 1 - 0.15 * cr + 0.04 * air)
        for n in ("FL", "FR"): pb[f"leg.{n}"].rotation_euler = (-0.7 * air, 0, 0)
        for n in ("BL", "BR"): pb[f"leg.{n}"].rotation_euler = (0.8 * air, 0, 0)
        pb["head"].rotation_euler = (0.15 * air, 0, 0); P.eyes_open(1 - smooth((air - 0.5) * 3)); extra(u, "trick", air if 0.3 < u < 0.68 else 0)
    trick.n = 52
    return Q, trick


PETS = {"red-panda": red_panda, "panda-cub": panda_cub, "tiger-cub": tiger_cub, "shiba-pup": shiba_pup, "moon-rabbit": moon_rabbit}
Q, trick = PETS[A.pet]()
Q.finish(trick, A.out, A.pet)
