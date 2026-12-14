"""Spirit Fox v2: a small white fox with three flowing tails tipped in blue foxfire, a glowing mark on its brow and
two little foxfire lights that circle it. Trick: it floats up, fans its tails and the foxfire flares and spirals.

    blender -b -P spirit_fox.py -- --out <abs>/spirit-fox.blend
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from petkit import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); A = ap.parse_args(argv)

CREAM, LILAC, DEEP, BLUE, ICE, DARK, PINK = "#f8f4ff", "#d6c8ff", "#a78df0", "#5cc8ff", "#dcf7ff", "#33264a", "#ffb8d0"
HIP, SHO = (0, 0.10, 0.175), (0, -0.085, 0.19)
TAILS = [(0, 0.0, 52), (1, 40, 40), (2, -40, 40)]             # (index, swing left/right in degrees, lift in degrees)
SEG = 0.095

def tail_dir(yaw, lift):
    y, l = math.radians(yaw), math.radians(lift)
    return Vector((math.sin(y) * math.cos(l), math.cos(y) * math.cos(l), math.sin(l)))

bones = {"base": ((0, 0, 0), None), "body": (HIP, "base"), "chest": (SHO, "body"), "head": ((0, -0.13, 0.27), "chest"),
         "ear.L": ((0.075, -0.15, 0.405), "head"), "ear.R": ((-0.075, -0.15, 0.405), "head"), "lids": ((0, -0.27, 0.39), "head"),
         "leg.FL": ((0.062, -0.09, 0.15), "base"), "leg.FR": ((-0.062, -0.09, 0.15), "base"),
         "leg.BL": ((0.068, 0.085, 0.14), "base"), "leg.BR": ((-0.068, 0.085, 0.14), "base"),
         "wisp.A": ((0, 0, 0.3), "base"), "wisp.B": ((0, 0, 0.3), "base")}
TROOT = Vector((0, 0.165, 0.2))
for t, yaw, lift in TAILS:
    d = tail_dir(yaw, lift); p = TROOT + Vector((0.035 * (1 if yaw > 0 else -1 if yaw < 0 else 0), 0, 0))
    for i in range(3):
        bones[f"tail{t}.{i}"] = (tuple(p + d * SEG * i), "body" if i == 0 else f"tail{t}.{i - 1}")
    bones[f"flame{t}"] = (tuple(p + d * SEG * 3), f"tail{t}.2")
P = Pet(bones)

# ---- body
P.E((0, 0.01, 0.185), (0.098, 0.165, 0.1), CREAM, "body")
P.E((0, -0.085, 0.2), (0.094, 0.095, 0.105), CREAM, "chest")
for sx in (1, -1):                                              # lilac swirl on each haunch
    P.E((sx * 0.09, 0.075, 0.205), (0.012, 0.05, 0.042), LILAC, "body", rot=(20, 0, 0), outline=False)
    P.E((sx * 0.094, 0.062, 0.2), (0.012, 0.024, 0.02), CREAM, "body", outline=False)
for x, z, r, ln in ((0, 0.165, 0.04, 0.085), (0.045, 0.185, 0.034, 0.07), (-0.045, 0.185, 0.034, 0.07), (0.022, 0.215, 0.03, 0.05), (-0.022, 0.215, 0.03, 0.05)):
    P.drop((x, -0.155, z), (x * 1.2, -0.185, z - ln), r, LILAC if x == 0 else CREAM, "chest")      # the chest ruff
# ---- legs
for n, (x, y, z) in (("FL", bones["leg.FL"][0]), ("FR", bones["leg.FR"][0]), ("BL", bones["leg.BL"][0]), ("BR", bones["leg.BR"][0])):
    P.T((x, y, z + 0.02), (x, y, 0.045), 0.04, 0.031, CREAM, f"leg.{n}")
    P.E((x, y - 0.014, 0.032), (0.037, 0.047, 0.031), LILAC, f"leg.{n}")
# ---- head
P.E((0, -0.17, 0.335), (0.128, 0.116, 0.106), CREAM, "head")
for sx in (1, -1):                                              # cheek fluff
    for dz, ln, r in ((0.0, 0.075, 0.04), (-0.035, 0.06, 0.034), (0.032, 0.05, 0.03)):
        P.drop((sx * 0.1, -0.165, 0.31 + dz), (sx * (0.1 + ln), -0.15, 0.295 + dz * 1.6), r, CREAM, "head")
P.E((0, -0.268, 0.3), (0.052, 0.055, 0.04), CREAM, "head")     # muzzle
P.E((0, -0.322, 0.312), (0.017, 0.012, 0.012), DARK, "head", outline=False)
for sx in (1, -1):
    P.E((sx * 0.013, -0.313, 0.287), (0.014, 0.006, 0.0055), DARK, "head", outline=False, flat=True)       # a small smile
    P.E((sx * 0.092, -0.245, 0.3), (0.02, 0.008, 0.012), PINK, "head", rot=(0, 0, sx * 35), outline=False, flat=True)  # blush
P.eyes(0.06, -0.272, 0.35, size=0.037)
P.lids(0.06, -0.272, 0.35, CREAM, size=0.037)
P.E((0, -0.272, 0.412), (0.015, 0.008, 0.026), BLUE, "head", outline=False, glow=0.9)                     # the brow mark
P.E((0, -0.277, 0.41), (0.007, 0.006, 0.014), ICE, "head", outline=False, flat=True)
P.halo((0, -0.275, 0.412), 0.045, BLUE, "head", 0.4)
for sx in (1, -1):
    P.E((sx * 0.034, -0.27, 0.402), (0.008, 0.006, 0.011), BLUE, "head", outline=False, flat=True)
    e = f"ear.{'L' if sx > 0 else 'R'}"; b = Vector(bones[e][0]); tip = b + Vector((sx * 0.05, -0.012, 0.17))
    P.drop(b + Vector((0, 0, -0.012)), tip, 0.068, CREAM, e)
    P.drop(b + Vector((sx * 0.006, -0.036, 0.0)), b + Vector((sx * 0.04, -0.04, 0.125)), 0.042, LILAC, e, outline=False)
    P.T(tip - (tip - b) * 0.34, tip + (tip - b) * 0.02, 0.0275, 0.0, BLUE, e, glow=0.8)                       # blue ear tips
# ---- three tails
for t, yaw, lift in TAILS:
    d = tail_dir(yaw, lift); p = Vector(bones[f"tail{t}.0"][0])
    for i, r in enumerate((0.046, 0.064, 0.062)):
        P.along(p + d * SEG * (i - 0.55), p + d * SEG * (i + 1.5), r, CREAM, f"tail{t}.{i}")
    tip = p + d * SEG * 3
    P.drop(tip - d * 0.03, tip + d * 0.07, 0.056, LILAC, f"tail{t}.2")
    side = Vector((d.y, -d.x, 0)).normalized() * 0.02
    P.drop(tip + d * 0.03, tip + d * 0.15 + side, 0.043, BLUE, f"flame{t}", glow=0.85)
    P.drop(tip + d * 0.035 - side * 1.4, tip + d * 0.1 - side * 2.6, 0.026, BLUE, f"flame{t}", glow=0.85)
    P.drop(tip + d * 0.04, tip + d * 0.1 + side * 0.5, 0.022, ICE, f"flame{t}", outline=False, flat=True)
    P.halo(tip + d * 0.07, 0.11, BLUE, f"flame{t}", 0.5)
# ---- foxfire lights
for k, n in enumerate(("wisp.A", "wisp.B")):
    c = Vector((0.27, 0, 0.3))
    P.E(c, (0.033, 0.033, 0.033), BLUE, n, glow=0.9)
    P.drop(c + Vector((0.012, 0, 0.02)), c + Vector((0.03, 0, 0.075)), 0.018, BLUE, n, glow=0.9)
    P.E(c + Vector((0, -0.012, 0.0)), (0.019, 0.019, 0.019), ICE, n, outline=False, flat=True)
    P.halo(c, 0.085, BLUE, n, 0.55)

P.rig.data.pose_position = "POSE"
pb = P.pb
LEGS = (("FL", 0.0), ("BR", 0.0), ("FR", 0.5), ("BL", 0.5))

def tails(u, wave=0.16, speed=1, spread=0.0, droop=0.0, side=0.0):
    for t, yaw, lift in TAILS:
        sgn = 1 if yaw > 0 else -1 if yaw < 0 else 0
        for i in range(3):
            pb[f"tail{t}.{i}"].rotation_euler = (
                (droop if i == 0 else 0) + 0.07 * math.sin(TAU * speed * u - i * 0.9 + t),
                0,
                wave * math.sin(TAU * speed * u - i * 0.9 + t * 2.1) - (spread * sgn if i == 0 else 0) + side * (0.5 if i == 0 else 1))
        s = 1 + 0.2 * math.sin(TAU * 2 * u + t * 2)
        pb[f"flame{t}"].scale = (s, s, s)

def wisps(u, turns=1, lift=0.0, wide=1.0):
    for k, n in enumerate(("wisp.A", "wisp.B")):
        pb[n].rotation_euler = (0, 0, TAU * turns * u + k * math.pi)
        pb[n].location = (0, 0, 0.03 * math.sin(TAU * 2 * u + k * 2) + lift)
        f = 1 + 0.25 * math.sin(TAU * 3 * u + k)
        pb[n].scale = (wide, wide, f)

def blink(u, at):
    P.eyes_open(1 - bump(u, at, at + 0.09))

def idle(u):
    s = math.sin(TAU * u)
    pb["body"].scale = (1 + 0.012 * s, 1, 1 + 0.02 * s)
    pb["chest"].scale = (1 + 0.02 * s, 1, 1 + 0.025 * s)
    pb["head"].rotation_euler = (0.04 * math.sin(TAU * u + 1), 0.09 * s, 0.05 * math.sin(TAU * u + 2))
    pb["head"].location = (0, 0, 0.004 * s)
    fl = bump(u, 0.58, 0.7)
    pb["ear.L"].rotation_euler = (0, -0.4 * fl, 0); pb["ear.R"].rotation_euler = (0, 0.12 * bump(u, 0.62, 0.74), 0)
    tails(u); wisps(u); blink(u, 0.3)

def walk(u):
    pb["base"].location = (0, 0, 0.016 * (0.5 - 0.5 * math.cos(2 * TAU * u)))
    pb["body"].rotation_euler = (0.045 * math.sin(2 * TAU * u), 0, 0.05 * math.sin(TAU * u))
    pb["head"].rotation_euler = (-0.05 * math.sin(2 * TAU * u + 0.6), 0, -0.04 * math.sin(TAU * u))
    for n, ph in LEGS:
        a = TAU * (u + ph)
        pb[f"leg.{n}"].rotation_euler = (0.6 * math.sin(a), 0, 0)
        pb[f"leg.{n}"].location = (0, 0, 0.04 * max(0.0, -math.cos(a)))
    for e in ("ear.L", "ear.R"): pb[e].rotation_euler = (-0.18 + 0.06 * math.sin(2 * TAU * u), 0, 0)
    tails(u, wave=0.22, droop=-0.28); wisps(u)

def sit(u):
    s = math.sin(TAU * u)
    pb["body"].rotation_euler = (-0.78, 0, 0); pb["body"].location = (0, 0, -0.075)
    pb["body"].scale = (1 + 0.012 * s, 1, 1 + 0.02 * s)
    pb["head"].rotation_euler = (0.72 + 0.03 * s, 0.12 * math.sin(TAU * u + 0.5), 0.06 * s)
    for n in ("FL", "FR"):
        pb[f"leg.{n}"].location = (0, 0.036, 0.036); pb[f"leg.{n}"].scale = (1, 1, 1.3)
    for n in ("BL", "BR"):
        pb[f"leg.{n}"].rotation_euler = (-1.25, 0, 0); pb[f"leg.{n}"].location = (0, 0.0, -0.085); pb[f"leg.{n}"].scale = (1.15, 1, 0.7)
    pb["ear.L"].rotation_euler = (0, -0.35 * bump(u, 0.15, 0.27), 0)
    tails(u, wave=0.12, droop=0.55, side=0.32); wisps(u); blink(u, 0.6)

def happy(u):
    crouch = bump(u, 0.0, 0.26) + bump(u, 0.78, 1.0) * 0.7
    air = math.sin(math.pi * (u - 0.2) / 0.6) if 0.2 < u < 0.8 else 0.0
    pb["base"].location = (0, 0, 0.34 * air - 0.03 * crouch)
    pb["base"].scale = (1 + 0.08 * crouch, 1 + 0.08 * crouch, 1 - 0.14 * crouch + 0.06 * air)
    pb["body"].rotation_euler = (-0.32 * air, 0, 0)
    pb["head"].rotation_euler = (0.1 * air, 0.12 * math.sin(TAU * u), 0)
    for n in ("FL", "FR"): pb[f"leg.{n}"].rotation_euler = (-0.9 * air, 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.07 * air)
    for n in ("BL", "BR"): pb[f"leg.{n}"].rotation_euler = (0.7 * air, 0, 0)
    for e, sx in (("ear.L", 1), ("ear.R", -1)): pb[e].rotation_euler = (-0.3 * air, sx * 0.25 * air, 0)
    tails(u, wave=0.2, speed=2, spread=0.45 * air, droop=0.2 * air)
    for t, _, _ in TAILS:
        s = 1 + 0.9 * air; pb[f"flame{t}"].scale = (s, s, s)
    wisps(u, turns=2, lift=0.12 * air, wide=1 + 0.2 * air)
    P.eyes_open(1 - smooth(air * 2.2))                          # eyes squeezed shut with joy in the air

def trick(u):
    """Foxfire: floats up, fans the tails, the flames flare and the lights spiral round"""
    k = math.sin(math.pi * u) ** 0.8 if 0 < u < 1 else 0.0
    pb["base"].location = (0, 0, 0.13 * k + 0.012 * math.sin(TAU * 3 * u) * k)
    pb["body"].rotation_euler = (-0.22 * k, 0, 0)
    pb["head"].rotation_euler = (-0.16 * k, 0, 0.1 * math.sin(TAU * u) * k)
    for n, ph in LEGS:
        pb[f"leg.{n}"].rotation_euler = ((0.35 if n[0] == "B" else -0.3) * k + 0.08 * math.sin(TAU * 2 * u + ph * TAU) * k, 0, 0)
    for e, sx in (("ear.L", 1), ("ear.R", -1)): pb[e].rotation_euler = (-0.15 * k, sx * 0.2 * k, 0)
    tails(u, wave=0.14, speed=2, spread=0.6 * k, droop=0.25 * k)
    for t, _, _ in TAILS:
        s = 1 + 1.5 * k * (0.85 + 0.15 * math.sin(TAU * 4 * u + t * 2)); pb[f"flame{t}"].scale = (s, s, s * 1.15)
    wisps(u, turns=3, lift=0.2 * k, wide=1 + 0.35 * k)
    for n in ("wisp.A", "wisp.B"):
        sc = pb[n].scale; pb[n].scale = (sc[0], sc[1], sc[2] * (1 + 0.8 * k))
    P.eyes_open(1 - smooth(bump(u, 0.05, 0.6) * 1.6))

P.action("idle", 24, 12, idle, order=0)
P.action("walk", 12, 16, walk, order=1, stride=0.5)
P.action("sit", 24, 12, sit, order=2)
P.action("happy", 16, 16, happy, loop=False, order=3)
P.action("trick", 30, 15, trick, loop=False, order=4)
P.save(A.out)
print("PET spirit-fox v2")
