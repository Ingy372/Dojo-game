"""Pets v2: the shared four-legged pet (body, chest, head, ears, eyelids, four legs, a tail chain) and its shared
idle / walk / sit / happy animations. Each pet adds its own colours, markings, ears, tail and trick (quad_pets.py)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from petkit import *

DARK, PINK = "#2c1a1a", "#ff9fb0"
LEGS = (("FL", 0.0), ("BR", 0.0), ("FR", 0.5), ("BL", 0.5))


class Quad:
    def __init__(s, tail_n=4, tail_deg=28, seg=0.085, tail_root=(0, 0.17, 0.19), ears=(0.1, -0.15, 0.4), extra=None, leg_z=0.15, leg_x=0.066):
        s.TD = Vector((0, math.cos(math.radians(tail_deg)), math.sin(math.radians(tail_deg))))
        s.SEG, s.TROOT, s.tail_n = seg, Vector(tail_root), tail_n
        b = {"base": ((0, 0, 0), None), "body": ((0, 0.10, 0.175), "base"), "chest": ((0, -0.085, 0.19), "body"), "head": ((0, -0.13, 0.27), "chest"),
             "ear.L": (ears, "head"), "ear.R": ((-ears[0], ears[1], ears[2]), "head"), "lids": ((0, -0.27, 0.385), "head"),
             "leg.FL": ((leg_x, -0.09, leg_z), "chest"), "leg.FR": ((-leg_x, -0.09, leg_z), "chest"),
             "leg.BL": ((leg_x + 0.006, 0.085, leg_z - 0.01), "base"), "leg.BR": ((-leg_x - 0.006, 0.085, leg_z - 0.01), "base")}
        for i in range(tail_n):
            b[f"tail.{i}"] = (tuple(s.TROOT + s.TD * seg * i), "body" if i == 0 else f"tail.{i - 1}")
        b.update(extra or {})
        s.bones = b; s.P = Pet(b); s.pb = s.P.pb
        s.rest_curl, s.rest_lift, s.wag = 0.0, 0.0, 1.0
        s.extra = lambda u, mode, k: None
        s.ear_twitch = 0.3

    # ---- pieces
    def body(s, top, under=None, r=(0.108, 0.17, 0.108)):
        P = s.P
        P.E((0, 0.01, 0.19), r, top, "body")
        P.E((0, -0.085, 0.2), (r[0] * 0.93, 0.098, r[2]), top, "chest")
        if under:
            P.E((0, 0.01, 0.15), (r[0] * 0.83, 0.15, 0.07), under, "body", outline=False)
            P.E((0, -0.11, 0.165), (r[0] * 0.72, 0.07, 0.07), under, "chest", outline=False)

    def legs(s, col, paw=None, toes=None, r=0.045, front=None):
        P = s.P
        for n in ("FL", "FR", "BL", "BR"):
            x, y, z = s.bones[f"leg.{n}"][0]; c = front if (front and n[0] == "F") else col
            P.T((x, y, z + 0.02), (x, y, 0.045), r, r * 0.8, c, f"leg.{n}")
            P.E((x, y - 0.014, 0.032), (r * 0.93, r * 1.15, 0.032), paw or c, f"leg.{n}")
            if toes:
                for dx in (-0.02, 0, 0.02):
                    P.E((x + dx, y - r * 1.33, 0.03), (0.008, 0.006, 0.009), toes, f"leg.{n}", outline=False, flat=True)

    def head(s, col, size=(0.142, 0.118, 0.108)):
        s.P.E((0, -0.17, 0.335), size, col, "head")

    def fluff(s, col, x=0.11, tufts=((0.0, 0.07, 0.046), (-0.04, 0.05, 0.036))):
        for sx in (1, -1):
            for dz, ln, r in tufts:
                s.P.drop((sx * x, -0.165, 0.31 + dz), (sx * (x + ln), -0.15, 0.29 + dz * 1.5), r, col, "head")

    def muzzle(s, col, nose=DARK, size=(0.058, 0.05, 0.042), smile=True, blush=PINK, nose_size=(0.02, 0.012, 0.014)):
        P = s.P
        P.E((0, -0.268, 0.298), size, col, "head")
        P.E((0, -0.268 - size[1], 0.31), nose_size, nose, "head", outline=False)
        for sx in (1, -1):
            if smile: P.E((sx * 0.014, -0.26 - size[1], 0.283), (0.015, 0.006, 0.006), DARK, "head", outline=False, flat=True)
            if blush: P.E((sx * 0.104, -0.232, 0.292), (0.02, 0.008, 0.012), blush, "head", rot=(0, 0, sx * 40), outline=False, flat=True)

    def face(s, iris, lid, size=0.035, x=0.062, z=0.348, y=-0.274):
        s.P.eyes(x, y, z, size=size, iris=iris); s.P.lids(x, y, z, lid, size=size)

    def ear_round(s, outer, inner, r=0.062, tilt=25):
        for sx in (1, -1):
            e = f"ear.{'L' if sx > 0 else 'R'}"; b = Vector(s.bones[e][0])
            s.P.E(b + Vector((sx * 0.022, 0, 0.03)), (r, r * 0.5, r), outer, e, rot=(0, sx * tilt, 0))
            s.P.E(b + Vector((sx * 0.02, -r * 0.33, 0.026)), (r * 0.64, r * 0.32, r * 0.64), inner, e, rot=(0, sx * tilt, 0), outline=False)

    def ear_point(s, outer, inner, h=0.15, r=0.066, lean=0.05, tip=None):
        for sx in (1, -1):
            e = f"ear.{'L' if sx > 0 else 'R'}"; b = Vector(s.bones[e][0]); t = b + Vector((sx * lean, -0.012, h))
            s.P.drop(b + Vector((0, 0, -0.012)), t, r, outer, e)
            s.P.drop(b + Vector((sx * 0.006, -r * 0.53, 0.0)), b + Vector((sx * lean * 0.8, -0.04, h * 0.74)), r * 0.62, inner, e, outline=False)
            if tip: s.P.T(t - (t - b) * 0.34, t + (t - b) * 0.02, r * 0.4, 0.0, tip, e)

    def tail_at(s, i): return s.TROOT + s.TD * s.SEG * i

    def tail_segs(s, segs):
        """segs: [(radius, colour)] one per tail bone, overlapping sausages"""
        for i, (r, col) in enumerate(segs):
            s.P.along(s.tail_at(i - 0.5), s.tail_at(i + 1.35), r, col, f"tail.{i}")

    # ---- animation
    def tail(s, u, wave=0.14, speed=1, lift=0.0, curl=0.0):
        for i in range(s.tail_n):
            s.pb[f"tail.{i}"].rotation_euler = ((lift + s.rest_lift if i == 0 else curl + s.rest_curl) + 0.05 * math.sin(TAU * speed * u - i * 0.8), 0,
                                                wave * s.wag * math.sin(TAU * speed * u - i * 0.9))

    def blink(s, u, at): s.P.eyes_open(1 - bump(u, at, at + 0.09))

    def idle(s, u):
        pb = s.pb; w = math.sin(TAU * u)
        pb["body"].scale = (1 + 0.012 * w, 1, 1 + 0.02 * w); pb["chest"].scale = (1 + 0.02 * w, 1, 1 + 0.025 * w)
        pb["head"].rotation_euler = (0.03 * math.sin(TAU * u + 1), 0.14 * w, 0.05 * math.sin(TAU * u + 2))
        pb["ear.L"].rotation_euler = (0, -s.ear_twitch * bump(u, 0.55, 0.68), 0); pb["ear.R"].rotation_euler = (0, s.ear_twitch * bump(u, 0.6, 0.73), 0)
        s.tail(u); s.blink(u, 0.3); s.extra(u, "idle", 0)

    def walk(s, u):
        pb = s.pb
        pb["base"].location = (0, 0, 0.016 * (0.5 - 0.5 * math.cos(2 * TAU * u)))
        pb["body"].rotation_euler = (0.04 * math.sin(2 * TAU * u), 0.05 * math.sin(TAU * u), 0.06 * math.sin(TAU * u))
        pb["head"].rotation_euler = (-0.05 * math.sin(2 * TAU * u + 0.6), 0, -0.05 * math.sin(TAU * u))
        for n, ph in LEGS:
            a = TAU * (u + ph)
            pb[f"leg.{n}"].rotation_euler = (0.6 * math.sin(a), 0, 0); pb[f"leg.{n}"].location = (0, 0, 0.04 * max(0.0, -math.cos(a)))
        s.tail(u, wave=0.2, lift=-0.2); s.extra(u, "walk", 0)

    def sit(s, u):
        pb = s.pb; w = math.sin(TAU * u)
        pb["body"].rotation_euler = (-0.78, 0, 0); pb["body"].location = (0, 0, -0.075)
        pb["body"].scale = (1 + 0.012 * w, 1, 1 + 0.02 * w)
        pb["head"].rotation_euler = (0.72 + 0.03 * w, 0.14 * math.sin(TAU * u + 0.5), 0.06 * w)
        for n in ("FL", "FR"):
            pb[f"leg.{n}"].rotation_euler = (0.78, 0, 0); pb[f"leg.{n}"].scale = (1, 1, 1.4)
        for n in ("BL", "BR"):
            pb[f"leg.{n}"].rotation_euler = (-1.25, 0, 0); pb[f"leg.{n}"].location = (0, 0.0, -0.085); pb[f"leg.{n}"].scale = (1.15, 1, 0.7)
        pb["ear.L"].rotation_euler = (0, -s.ear_twitch * bump(u, 0.15, 0.27), 0)
        s.tail(u, wave=0.1, lift=0.6, curl=-0.1); s.blink(u, 0.6); s.extra(u, "sit", 0)

    def happy(s, u):
        pb = s.pb
        crouch = bump(u, 0.0, 0.26) + bump(u, 0.78, 1.0) * 0.7
        air = math.sin(math.pi * (u - 0.2) / 0.6) if 0.2 < u < 0.8 else 0.0
        pb["base"].location = (0, 0, 0.3 * air - 0.03 * crouch)
        pb["base"].scale = (1 + 0.08 * crouch, 1 + 0.08 * crouch, 1 - 0.14 * crouch + 0.06 * air)
        pb["body"].rotation_euler = (-0.3 * air, 0, 0)
        pb["head"].rotation_euler = (0.1 * air, 0.14 * math.sin(TAU * u), 0)
        for n, sx in (("FL", 1), ("FR", -1)): pb[f"leg.{n}"].rotation_euler = (-1.0 * air, sx * -0.5 * air, 0)
        for n in ("BL", "BR"): pb[f"leg.{n}"].rotation_euler = (0.7 * air, 0, 0)
        s.tail(u, wave=0.25, speed=2, lift=0.3 * air)
        s.P.eyes_open(1 - smooth(air * 2.2)); s.extra(u, "happy", air)

    def finish(s, trick, out, name):
        s.P.rig.data.pose_position = "POSE"
        def tr(u):
            trick(u)
        s.P.action("idle", 24, 12, s.idle, order=0)
        s.P.action("walk", 12, 16, s.walk, order=1, stride=0.5)
        s.P.action("sit", 24, 12, s.sit, order=2)
        s.P.action("happy", 16, 16, s.happy, loop=False, order=3)
        s.P.action("trick", getattr(trick, "n", 30), 15, tr, loop=False, order=4)
        s.P.save(out)
        print("PET", name, "v2")
