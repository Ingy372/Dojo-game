"""Red Panda v2: a round russet red panda with a white mask, chocolate legs, a big ringed tail and a golden bell on a
red collar. Trick: it rears up on its back legs with both arms thrown high (the red panda "ta-da!") and wobbles.

    blender -b -P red_panda.py -- --out <abs>/red-panda.blend
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from petkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)

RUST, DEEP, CREAM, CHOC, DARK, PINK, RED, GOLD = "#e8703a", "#c2501f", "#fff3e2", "#4a2a22", "#2c1a1a", "#ff9fb0", "#e23d4b", "#ffd166"
HIP, SHO = (0, 0.10, 0.175), (0, -0.085, 0.19)
SEG = 0.085
TD = Vector((0, math.cos(math.radians(28)), math.sin(math.radians(28))))     # the tail's direction: back and a little up

bones = {"base": ((0, 0, 0), None), "body": (HIP, "base"), "chest": (SHO, "body"), "head": ((0, -0.13, 0.27), "chest"),
         "ear.L": ((0.1, -0.15, 0.4), "head"), "ear.R": ((-0.1, -0.15, 0.4), "head"), "lids": ((0, -0.27, 0.385), "head"),
         "bell": ((0, -0.2, 0.235), "chest"),
         "leg.FL": ((0.066, -0.09, 0.15), "chest"), "leg.FR": ((-0.066, -0.09, 0.15), "chest"),
         "leg.BL": ((0.072, 0.085, 0.14), "base"), "leg.BR": ((-0.072, 0.085, 0.14), "base")}
TROOT = Vector((0, 0.17, 0.19))
for i in range(4):
    bones[f"tail.{i}"] = (tuple(TROOT + TD * SEG * i), "body" if i == 0 else f"tail.{i - 1}")
P = Pet(bones)

# ---- body: russet on top, chocolate underneath
P.E((0, 0.01, 0.19), (0.108, 0.17, 0.108), RUST, "body")
P.E((0, 0.01, 0.15), (0.09, 0.15, 0.07), CHOC, "body", outline=False)
P.E((0, -0.085, 0.2), (0.1, 0.098, 0.108), RUST, "chest")
P.E((0, -0.11, 0.165), (0.078, 0.07, 0.07), CHOC, "chest", outline=False)
# ---- collar and bell
P.E((0, -0.135, 0.245), (0.086, 0.07, 0.022), RED, "chest", rot=(-28, 0, 0))
P.E((0, -0.2, 0.213), (0.027, 0.027, 0.027), GOLD, "bell", glow=0.35)
P.E((0, -0.224, 0.205), (0.006, 0.006, 0.013), DARK, "bell", outline=False, flat=True)
P.halo((0, -0.2, 0.213), 0.06, GOLD, "bell", 0.35)
# ---- legs: chocolate, with round paws
for n in ("FL", "FR", "BL", "BR"):
    x, y, z = bones[f"leg.{n}"][0]
    P.T((x, y, z + 0.02), (x, y, 0.045), 0.045, 0.036, CHOC, f"leg.{n}")
    P.E((x, y - 0.014, 0.032), (0.042, 0.052, 0.032), CHOC, f"leg.{n}")
    for dx in (-0.02, 0, 0.02):
        P.E((x + dx, y - 0.06, 0.03), (0.008, 0.006, 0.009), CREAM, f"leg.{n}", outline=False, flat=True)       # toes
# ---- head: wide and round, a white mask with russet tear marks
P.E((0, -0.17, 0.335), (0.142, 0.118, 0.108), RUST, "head")
for sx in (1, -1):
    for dz, ln, r in ((0.0, 0.07, 0.046), (-0.04, 0.05, 0.036)):
        P.drop((sx * 0.11, -0.165, 0.31 + dz), (sx * (0.11 + ln), -0.15, 0.29 + dz * 1.5), r, CREAM, "head")   # cheek fluff
    P.E((sx * 0.062, -0.262, 0.318), (0.052, 0.03, 0.05), CREAM, "head", rot=(0, 0, sx * 18), outline=False)    # cheek mask
    P.E((sx * 0.06, -0.268, 0.388), (0.022, 0.012, 0.013), CREAM, "head", rot=(0, sx * 20, sx * 18), outline=False, flat=True)  # brow dot
    P.E((sx * 0.098, -0.25, 0.296), (0.013, 0.012, 0.034), DEEP, "head", rot=(0, sx * -22, sx * 30), outline=False, flat=True)  # tear mark
    P.E((sx * 0.104, -0.232, 0.292), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 40), outline=False, flat=True)         # blush
P.E((0, -0.268, 0.298), (0.058, 0.05, 0.042), CREAM, "head")   # muzzle
P.E((0, -0.318, 0.31), (0.02, 0.012, 0.014), DARK, "head", outline=False)
for sx in (1, -1):
    P.E((sx * 0.014, -0.31, 0.283), (0.015, 0.006, 0.006), DARK, "head", outline=False, flat=True)
P.eyes(0.062, -0.274, 0.348, size=0.035, iris="#7a4a22")
P.lids(0.062, -0.274, 0.348, RUST, size=0.035)
for sx in (1, -1):                                              # round ears, white outside, dark inside
    e = f"ear.{'L' if sx > 0 else 'R'}"; b = Vector(bones[e][0])
    P.E(b + Vector((sx * 0.022, 0, 0.03)), (0.062, 0.03, 0.062), CREAM, e, rot=(0, sx * 25, 0))
    P.E(b + Vector((sx * 0.02, -0.02, 0.026)), (0.04, 0.02, 0.04), CHOC, e, rot=(0, sx * 25, 0), outline=False)
# ---- the big ringed tail
for i, (r, col) in enumerate(((0.062, RUST), (0.076, CREAM), (0.078, RUST), (0.07, CREAM))):
    P.along(TROOT + TD * SEG * (i - 0.5), TROOT + TD * SEG * (i + 1.35), r, col, f"tail.{i}")
P.E(TROOT + TD * SEG * 4.25, (0.05, 0.05, 0.05), CHOC, "tail.3")

P.rig.data.pose_position = "POSE"
pb = P.pb
LEGS = (("FL", 0.0), ("BR", 0.0), ("FR", 0.5), ("BL", 0.5))

def tail(u, wave=0.14, speed=1, lift=0.0, curl=0.0):
    for i in range(4):
        pb[f"tail.{i}"].rotation_euler = ((lift if i == 0 else curl) + 0.05 * math.sin(TAU * speed * u - i * 0.8), 0, wave * math.sin(TAU * speed * u - i * 0.9))

def bell(u, k=1.0):
    pb["bell"].rotation_euler = (0, 0.35 * k * math.sin(TAU * 2 * u), 0)

def blink(u, at): P.eyes_open(1 - bump(u, at, at + 0.09))

def idle(u):
    s = math.sin(TAU * u)
    pb["body"].scale = (1 + 0.012 * s, 1, 1 + 0.02 * s); pb["chest"].scale = (1 + 0.02 * s, 1, 1 + 0.025 * s)
    pb["head"].rotation_euler = (0.03 * math.sin(TAU * u + 1), 0.16 * math.sin(TAU * u), 0.05 * math.sin(TAU * u + 2))   # a curious head tilt
    pb["ear.L"].rotation_euler = (0, -0.3 * bump(u, 0.55, 0.68), 0); pb["ear.R"].rotation_euler = (0, 0.3 * bump(u, 0.6, 0.73), 0)
    tail(u); bell(u, 0.3); blink(u, 0.3)

def walk(u):
    pb["base"].location = (0, 0, 0.016 * (0.5 - 0.5 * math.cos(2 * TAU * u)))
    pb["body"].rotation_euler = (0.04 * math.sin(2 * TAU * u), 0.06 * math.sin(TAU * u), 0.07 * math.sin(TAU * u))     # a roly-poly waddle
    pb["head"].rotation_euler = (-0.05 * math.sin(2 * TAU * u + 0.6), 0, -0.06 * math.sin(TAU * u))
    for n, ph in LEGS:
        a = TAU * (u + ph)
        pb[f"leg.{n}"].rotation_euler = (0.6 * math.sin(a), 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.04 * max(0.0, -math.cos(a)))
    tail(u, wave=0.2, lift=-0.2); bell(u, 1)

def sit(u):
    s = math.sin(TAU * u)
    pb["body"].rotation_euler = (-0.78, 0, 0); pb["body"].location = (0, 0, -0.075)
    pb["body"].scale = (1 + 0.012 * s, 1, 1 + 0.02 * s)
    pb["head"].rotation_euler = (0.72 + 0.03 * s, 0.14 * math.sin(TAU * u + 0.5), 0.06 * s)
    for n in ("FL", "FR"):
        pb[f"leg.{n}"].rotation_euler = (0.78, 0, 0); pb[f"leg.{n}"].scale = (1, 1, 1.4)
    for n in ("BL", "BR"):
        pb[f"leg.{n}"].rotation_euler = (-1.25, 0, 0); pb[f"leg.{n}"].location = (0, 0.0, -0.085); pb[f"leg.{n}"].scale = (1.15, 1, 0.7)
    tail(u, wave=0.1, lift=0.6, curl=-0.1); bell(u, 0.2); blink(u, 0.6)

def happy(u):
    crouch = bump(u, 0.0, 0.26) + bump(u, 0.78, 1.0) * 0.7
    air = math.sin(math.pi * (u - 0.2) / 0.6) if 0.2 < u < 0.8 else 0.0
    pb["base"].location = (0, 0, 0.3 * air - 0.03 * crouch)
    pb["base"].scale = (1 + 0.08 * crouch, 1 + 0.08 * crouch, 1 - 0.14 * crouch + 0.06 * air)
    pb["body"].rotation_euler = (-0.3 * air, 0, 0)
    pb["head"].rotation_euler = (0.1 * air, 0.14 * math.sin(TAU * u), 0)
    for n, sx in (("FL", 1), ("FR", -1)): pb[f"leg.{n}"].rotation_euler = (-1.0 * air, sx * -0.5 * air, 0)
    for n in ("BL", "BR"): pb[f"leg.{n}"].rotation_euler = (0.7 * air, 0, 0)
    tail(u, wave=0.25, speed=2, lift=0.3 * air); bell(u, 1.5)
    P.eyes_open(1 - smooth(air * 2.2))

def trick(u):
    """Ta-da!: rears up on its back legs, throws both arms high and wobbles"""
    k = smooth(u / 0.22) * (1 - smooth((u - 0.82) / 0.18))
    wob = math.sin(TAU * 3 * u) * k
    pb["body"].rotation_euler = (-1.15 * k, 0.07 * wob, 0); pb["body"].location = (0, 0.02 * k, -0.03 * k)
    pb["head"].rotation_euler = (1.0 * k, 0.1 * wob, 0)
    for n, sx in (("FL", 1), ("FR", -1)):
        pb[f"leg.{n}"].rotation_euler = (-1.9 * k, sx * (-0.75 * k - 0.12 * wob), 0)
    for n in ("BL", "BR"): pb[f"leg.{n}"].scale = (1 + 0.1 * k, 1, 1)
    for e, sx in (("ear.L", 1), ("ear.R", -1)): pb[e].rotation_euler = (0, sx * 0.2 * k, 0)
    tail(u, wave=0.12, speed=2, lift=0.75 * k, curl=-0.12 * k); bell(u, 1.2 * k)
    P.eyes_open(1 - 0.0 * k); pb["base"].location = (0, 0, 0.02 * abs(wob))

P.action("idle", 24, 12, idle, order=0)
P.action("walk", 12, 16, walk, order=1, stride=0.5)
P.action("sit", 24, 12, sit, order=2)
P.action("happy", 16, 16, happy, loop=False, order=3)
P.action("trick", 30, 15, trick, loop=False, order=4)
P.save(A.out)
print("PET red-panda v2")
