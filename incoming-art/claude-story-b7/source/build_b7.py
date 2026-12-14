"""
Dojo Ascent - art audit B7: story characters (Claude Code, Dec 12 2026). DRAFT, waiting for Jay's OK.

Builds, saves (.blend) and renders:
  masked-shade      the Masked Shade (idle, vanish, appear)          replaces ui/maskedShade.ts addMaskedShade
  little-shade-a/b/c three little Home Dojo shades (idle, poof)     replaces ui/maskedShade.ts addLittleShade
  light-shard       the piece of light (spin)                        replaces ui/chapterOneEnd.ts lightShard
  tower-light       the Tower's light in its gold cage (lit, crack, cracked)  replaces ui/introCutscene.ts:148-156

    blender -b -P build_b7.py -- --root <ABSOLUTE path of incoming-art/claude-story-b7> [--what shade,little,shard,orb]
            [--samples 24] [--no-render]

All at 160 px per tile (twice the house 80, like the Shades v2 monsters), so the import tool packs them at 0.3.
"""
import bpy, sys, os, math, argparse, json
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b7_kit import *  # noqa: F401,F403
from b7_kit import Mats, Builder, reset_scene, remesh, lathe, torus, curve_tube, bipyramid, star4, setp, setp_tree, \
    render_sprite, ground_target, ease, clamp01, ellipsoid, tube, box, strip  # noqa: E402

PPT = 160
FACE_CAM = 55          # rotate a flat XY shape this much about X so it faces the house camera


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--what", default="shade,little,shard,orb")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--no-render", action="store_true")
    return ap.parse_args(argv)


def rnd(seed):
    """Tiny deterministic random numbers (so every rebuild is identical)."""
    x = [seed * 9301 + 49297]

    def r():
        x[0] = (x[0] * 9301 + 49297) % 233280
        return x[0] / 233280.0
    return r


def save_blend(root, name):
    p = os.path.join(root, "source", name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)


# ============================================================== the Masked Shade
SH = dict(cloak="#3f3178", cloak_in="#2c2257", trim="#7a66c9", face="#1a1433", mask="#f4f0e6", crack="#6b6478",
          eye="#d4c6ff", eye_core="#ffffff", belt="#d8d2c4", smoke=("#55459a", "#7462b4"), rim="#8f74ff",
          spark="#efe6ff", halo="#9b7cff")


def build_shade(a):
    reset_scene()
    m = Mats(zlo=0.0, zhi=1.45, edge_hex="#b9a6ff", noise_scale=3.2)
    b = Builder(m)
    b.layer("halo", 0, soft=True)
    b.layer("rim", 1)
    b.layer("body", 2)
    b.layer("belt", 3, overlay=True)
    b.layer("glow", 4)
    root = b.empty("SHADE")
    breathe = b.empty("BREATHE", parent=root)

    # cloak: a soft bell that ends in five rounded smoky points (he floats; no feet). The points sway in the idle loop.
    def make_cloak(t=0.0, trim=False):
        sway = 0.10 * math.sin(2 * math.pi * t)

        def hem(th, ri, x, y, z):
            k = ((1 + math.cos(5 * (th + math.pi / 2 + sway))) / 2) ** 1.6
            wave = 0.018 * math.sin(3 * th + 2 * math.pi * t)
            if ri == 0:
                s = 1 + 0.11 * k
                return x * s, y * s, z - 0.11 * k + wave
            if ri == 1:
                s = 1 + 0.045 * k
                return x * s, y * s, z - 0.04 * k + wave * 0.5
            if ri == 2:
                return x, y, z + wave * 0.2
            return x, y, z
        prof = [(0.37, 0.15), (0.36, 0.21), (0.325, 0.32), (0.275, 0.46), (0.24, 0.6), (0.212, 0.69), (0.18, 0.765),
                (0.14, 0.83), (0.095, 0.885), (0.05, 0.92), (0.01, 0.935)]
        if trim:   # the robe's lighter hem band, following the same swaying points
            prof = [(0.374, 0.145), (0.368, 0.19)]
            return lathe(prof, segs=40, sy=0.845, disp=hem, cap_bottom=False, cap_top=False)
        return lathe(prof, segs=40, sy=0.84, disp=hem)
    cloak = b.add("cloak", make_cloak(0.0), m.toon(SH["cloak"]), "body", parent=breathe, rim=("rim", SH["rim"]))
    hemtrim = b.add("hemtrim", make_cloak(0.0, True), m.toon(SH["trim"]), "body", outline=False, parent=breathe)
    # the robe's front opening: a trim line from under the sleeves to the hem
    def front_r(z):
        pts = [(0.37, 0.15), (0.36, 0.21), (0.325, 0.32), (0.275, 0.46), (0.24, 0.6)]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return pts[0][0]
    seam = [(0.0, -front_r(z) * 0.84 * (1.11 if z < 0.16 else 1.0) - 0.006, z) for z in (0.58, 0.46, 0.34, 0.22, 0.16)]
    seam.append((0.0, -0.37 * 0.84 * 1.1 - 0.006, 0.05))
    for i, (p0, p1) in enumerate(zip(seam, seam[1:])):
        b.add(f"seam{i}", strip(p0, p1, 0.026, 0.008, normal_hint=(0, -1, 0.25)), m.toon(SH["trim"]), "body", outline=False, parent=breathe)
    # sleeves meeting in front (hands tucked in, like a monk)
    for side in (-1, 1):
        b.add(f"sleeve{side}", curve_tube([(side * 0.135, -0.02, 0.775), (side * 0.17, -0.14, 0.72), (side * 0.075, -0.25, 0.645)],
                                          [0.07, 0.085, 0.096], segs=14), m.toon(SH["cloak"]), "body", parent=breathe, rim=("rim", SH["rim"]))
        b.add(f"cuff{side}", curve_tube([(side * 0.098, -0.236, 0.652), (side * 0.058, -0.268, 0.636)], [0.102, 0.102], segs=14),
              m.toon(SH["trim"]), "body", parent=breathe)

    # hood with a soft floppy tip, a trimmed opening, a dark face shadow
    b.add("hood", ellipsoid((0, 0.035, 1.04), (0.245, 0.232, 0.24), segs=28, rings=18), m.toon(SH["cloak"]), "body", parent=root, rim=("rim", SH["rim"]))
    tip = b.empty("TIP", loc=(0, 0.06, 1.2), parent=root)
    b.add("hoodtip", curve_tube([(0, 0.07, 1.18), (0, 0.18, 1.27), (0.035, 0.28, 1.29), (0.085, 0.34, 1.24), (0.11, 0.36, 1.17)],
                                [0.12, 0.088, 0.06, 0.035, 0.012], segs=14), m.toon(SH["cloak"]), "body", parent=tip, rim=("rim", SH["rim"]))
    b.add("face", ellipsoid((0, -0.135, 1.035), (0.165, 0.08, 0.172), segs=24, rings=12), m.toon(SH["face"], 0.85, 1.0), "body", outline=False, parent=root)
    tr = torus((0, -0.17, 1.035), 0.168, 0.022, rot=(82, 0, 0), segs=32, ring_segs=10)
    b.add("hoodtrim", tr, m.toon(SH["trim"]), "body", parent=root)

    # the mask: a smooth white oval with one crack (the story's cracked mask), tilted up a touch to meet the camera
    MC = Vector((0, -0.185, 1.03)); MA, MB, MCZ = 0.122, 0.05, 0.148
    mk = ellipsoid(MC, (MA, MB, MCZ), rot=(-8, 0, 0), segs=28, rings=16)
    for v in mk.verts:   # a gentle chin: the lower half a little longer and narrower
        if v.co.z < MC.z:
            dz = (MC.z - v.co.z) / MCZ
            v.co.z = MC.z - (MC.z - v.co.z) * 1.1
            v.co.x *= 1 - 0.2 * dz ** 1.5
    b.add("mask", mk, m.toon(SH["mask"], 0.80, 1.06), "body", parent=root)

    def on_mask(x, z, lift=0.004):
        q = 1 - (x / MA) ** 2 - ((z - MC.z) / MCZ) ** 2
        y = MC.y - MB * math.sqrt(max(0.0, q)) - lift
        # undo the small tilt approximately (tilt -8 deg about X: top leans back)
        y += (z - MC.z) * math.tan(math.radians(8))
        return (x, y, z)
    crack = [(0.026, 1.172), (0.01, 1.135), (0.03, 1.105), (0.016, 1.083)]
    for i, (p0, p1) in enumerate(zip(crack, crack[1:])):
        b.add(f"crack{i}", strip(on_mask(*p0), on_mask(*p1), 0.011, 0.006, normal_hint=(0, -1, 0.2)), m.flat(SH["crack"]), "body", outline=False, parent=root)
    b.add("crackb", strip(on_mask(0.01, 1.135), on_mask(-0.013, 1.12), 0.008, 0.006, normal_hint=(0, -1, 0.2)), m.flat(SH["crack"]), "body", outline=False, parent=root)

    # eyes: two soft glowing ovals with a white shine (mysterious, friendly; no brows, no frown)
    eyes, eyeglows = [], []
    for side in (-1, 1):
        x, z = side * 0.052, 1.04
        piv = b.empty(f"EYE{side}", loc=on_mask(x, z, 0.0), parent=root)
        b.add(f"socket{side}", ellipsoid(on_mask(x, z, -0.004), (0.036, 0.012, 0.03), rot=(-8, 0, side * 8), segs=18, rings=10),
              m.flat("#241a40"), "body", outline=False, parent=root)
        e = b.add(f"eye{side}", ellipsoid(on_mask(x, z - 0.002, 0.002), (0.021, 0.008, 0.024), rot=(-8, 0, 0), segs=16, rings=10),
                  m.flat(SH["eye"]), "glow", outline=False, parent=piv, origin=on_mask(x, z, 0.0))
        b.add(f"eyeshine{side}", ellipsoid(on_mask(x - 0.007, z + 0.009, 0.007), (0.007, 0.003, 0.008), segs=10, rings=6),
              m.flat(SH["eye_core"]), "glow", outline=False, parent=e)
        b.add(f"eyeglow{side}", ellipsoid(on_mask(x, z, -0.004), (0.05, 0.03, 0.048), segs=16, rings=10),
              m.soft(SH["eye"], power=2.6, strength=0.4), "glow", outline=False, parent=e)
        eyeglows.append(b.objs[f"eyeglow{side}"])
        eyes.append(e)

    # the faded white belt (only where the story hints at who he was): an optional overlay layer
    bt = torus((0, 0, 0.5), 0.283, 0.026, segs=40, ring_segs=10)
    bmesh_scale_y(bt, 0.84)
    b.add("belt", bt, m.toon(SH["belt"], 0.78), "belt", parent=breathe)
    b.add("beltknot", ellipsoid((0.0, -0.245, 0.5), (0.045, 0.03, 0.035), segs=14, rings=8), m.toon(SH["belt"], 0.78), "belt", parent=breathe)
    for side in (-1, 1):
        b.add(f"belttail{side}", strip((side * 0.012, -0.252, 0.49), (side * 0.05, -0.262, 0.36), 0.04, 0.012, normal_hint=(0, -1, 0)),
              m.toon(SH["belt"], 0.78), "belt", parent=breathe)

    # idle smoke curling off the hem
    wisps = []
    for k in range(0):
        w = b.add(f"wisp{k}", ellipsoid((0, 0, 0), (0.07, 0.06, 0.05), segs=14, rings=8), m.toon(SH["smoke"][k % 2]), "body", parent=root)
        wisps.append(w)
    # vanish: smoke puffs and sparkles
    r = rnd(7)
    puffs = []
    NP = 20
    for k in range(NP):
        p = b.add(f"puff{k}", ellipsoid((0, 0, 0), (0.085, 0.075, 0.075), segs=16, rings=10), m.toon(SH["smoke"][k % 2]), "body", parent=root)
        th = -math.pi / 2 + (r() - 0.5) * 3.0
        z0 = 0.12 + (k / (NP - 1)) * 1.1
        rad = (0.3 - 0.12 * (z0 / 1.25)) * (0.85 + 0.3 * r())
        p["_start"] = (math.cos(th) * rad, math.sin(th) * rad * 0.8 - 0.05, z0)
        p["_dir"] = (math.cos(th) * (0.08 + 0.1 * r()), math.sin(th) * 0.06, 0.2 + 0.14 * r())
        p["_t0"] = 1.6 + (z0 - 0.12) / 1.1 * 7.6 + (r() - 0.5) * 0.8    # starts as the dissolve passes its height
        p["_s"] = 0.8 + 0.6 * r()
        puffs.append(p)
    sparks = []
    for k in range(9):
        s = b.add(f"spark{k}", star4((0, 0, 0), 0.05, rot=(FACE_CAM, 0, 0)), m.flat(SH["spark"]), "glow", outline=False, parent=root)
        th = (r() - 0.5) * 2.4
        s["_start"] = (math.sin(th) * 0.32, -0.25, 0.25 + r() * 1.0)
        s["_t0"] = 3 + k * 0.95
        sparks.append(s)
    halo = b.add("halo", ellipsoid((0, 0, 0.72), (0.62, 0.62, 0.72), segs=32, rings=20), m.soft(SH["halo"], power=1.8, strength=0.42), "halo", outline=False, parent=root)

    rest = {}

    def pose_base():
        root.location = (0, 0, 0); breathe.scale = (1, 1, 1); tip.rotation_euler = (0, 0, 0)
        for e in eyes:
            e.scale = (1, 1, 1)
        for o in b.objs.values():
            if o.type == "MESH":
                setp(o, fade=1.0, dis=-1.0)
        for w in wisps + puffs:
            setp(w, fade=0.0)
        for s in sparks:
            setp(s, fade=0.0)
        setp(halo, fade=1.0)

    def pose_wisps(t, strength=1.0):
        for k, w in enumerate(wisps):
            tk = (t + k / len(wisps)) % 1.0
            th = -math.pi / 2 + (k - 2) * 0.55 + 0.25 * math.sin(2 * math.pi * tk)
            rr = 0.3 + 0.12 * tk
            w.location = (math.cos(th) * rr, math.sin(th) * rr * 0.8, 0.13 - 0.08 * tk + 0.02 * math.sin(2 * math.pi * tk))
            s = 0.55 + 0.6 * math.sin(math.pi * tk)
            w.scale = (s, s, s * 0.9)
            setp(w, fade=strength * clamp01(math.sin(math.pi * tk) * 1.6))

    def idle(i, n):
        pose_base()
        t = i / n
        root.location.z = 0.035 * math.sin(2 * math.pi * t)
        s = 1 + 0.018 * math.sin(2 * math.pi * t + 0.9)
        breathe.scale = (s, s, 1 - 0.008 * math.sin(2 * math.pi * t + 0.9))
        tip.rotation_euler = (math.radians(5 * math.sin(2 * math.pi * t + 1.2)), math.radians(7 * math.sin(2 * math.pi * t + 0.4)), 0)
        blink = {12: 0.45, 13: 0.12, 14: 0.5}.get(i, 1.0)
        for e in eyes:
            e.scale = (1, 1, blink)
        remesh(cloak, make_cloak(t)); remesh(hemtrim, make_cloak(t, True), smooth=True)
        for k, sp in enumerate(sparks[:3]):     # three tiny motes drifting up around him
            u = (t + k / 3) % 1.0
            th = -math.pi / 2 + (k - 1) * 1.1
            sp.location = (math.cos(th) * 0.34, math.sin(th) * 0.3, 0.25 + 0.75 * u)
            sp.scale = (0.45 * math.sin(math.pi * u),) * 3
            setp(sp, fade=1.0)
        setp(halo, fade=0.9 + 0.1 * math.sin(2 * math.pi * t))

    def vanish(i, n):
        pose_base()
        remesh(cloak, make_cloak(0.0)); remesh(hemtrim, make_cloak(0.0, True))
        # 0-1: a small lift and the eyes hold; 2-11: he dissolves upward into smoke; 12-15: the smoke clears
        root.location.z = 0.035 * min(i, 3) / 3
        dis = -1.0 if i < 2 else -0.08 + (i - 2) / 8.0 * 1.16
        for o in b.objs.values():
            if o.type == "MESH" and o not in wisps + puffs + sparks and o is not halo:
                setp(o, dis=dis)
        pose_wisps(i / n, strength=clamp01(1 - (i - 2) / 6))
        for g in eyeglows:
            setp(g, fade=1.0 if dis < 0.5 else 0.0)
        for p in puffs:
            # cartoon smoke: pops up at the dissolving edge, swells, drifts up and out, then shrinks away
            u = (i - p["_t0"]) / 5.0
            if u < 0 or u >= 1:
                setp(p, fade=0.0); continue
            st, d = Vector(p["_start"]), Vector(p["_dir"])
            p.location = st + d * ease(u)
            grow = clamp01(u / 0.3)
            sc = p["_s"] * (0.35 + 0.75 * grow) * (1 - ease(clamp01((u - 0.45) / 0.55)))
            p.scale = (max(sc, 0.01), max(sc, 0.01), max(sc, 0.01) * 0.9)
            setp(p, fade=1.0 if sc > 0.15 else 0.0)     # tiny puffs would be all outline
        for s in sparks:
            u = (i - s["_t0"]) / 4.0
            if u < 0 or u > 1:
                setp(s, fade=0.0); continue
            st = Vector(s["_start"])
            s.location = st + Vector((0, 0, 0.18 * u))
            k = math.sin(math.pi * u)
            s.scale = (0.4 + 0.8 * k,) * 3
            setp(s, fade=1.0)
        setp(halo, fade=clamp01(1 - max(0, i - 2) / 9))

    meta = dict(story=dict(
        replaces=["apps/client/src/ui/maskedShade.ts addMaskedShade (code stand-in)"],
        use="Place the anchor where the code draws his feet (0,0). The game already bobs him with a tween: drop that tween "
            "(the idle loop floats). Vanish replaces smokePuff (removeAfter). Appear is vanish played backwards.",
        draftNote="DRAFT, waiting for Jay's OK"))
    anims = [
        dict(name="idle", frames=16, fps=10, loop=True, pose=idle, info=dict(keyFrames={"blink": 13})),
        dict(name="vanish", frames=16, fps=14, loop=False, pose=vanish, info=dict(removeAfter=True, keyFrames={"dissolveStart": 2, "gone": 12})),
        dict(name="appear", frames=16, fps=14, loop=False, reverse_of="vanish", info=dict(holdLastFrame=True, then="idle", note="vanish played backwards")),
    ]
    idle(0, 16)
    save_blend(a.root, "masked_shade")
    if not a.no_render:
        W = H = 320
        render_sprite("masked-shade", os.path.join(a.root, "sprites", "masked-shade"), W, H, PPT, ground_target(W, H, PPT, 0.86), (0, 0, 0),
                      anims, meta, a.samples, "the ground point under him (where the code puts his feet), from the frame's top-left")


def bmesh_scale_y(bm, k):
    for v in bm.verts:
        v.co.y *= k


# ============================================================== little shades
LITTLE = {
    "a": dict(body="#3b2c72", belly="#5a4aa3", top="curl"),
    "b": dict(body="#33337e", belly="#5257ad", top="ears"),
    "c": dict(body="#47307c", belly="#6a4aa8", top="flame"),
}


def build_little(a, v):
    reset_scene()
    cfg = LITTLE[v]
    m = Mats(zlo=0.0, zhi=0.6)
    b = Builder(m)
    b.layer("rim", 0)
    b.layer("body", 1)
    b.layer("glow", 2)
    root = b.empty("LITTLE")
    sq = b.empty("SQUASH", parent=root)

    def hem(th, ri, x, y, z):
        k = ((1 + math.cos(4 * (th + math.pi / 2) + math.pi)) / 2) ** 2     # four soft points, none dead centre
        if ri == 0:
            return x * (1 + 0.1 * k), y * (1 + 0.1 * k), z - 0.045 * k
        return x, y, z
    prof = [(0.15, 0.07), (0.19, 0.12), (0.208, 0.2), (0.195, 0.28), (0.158, 0.35), (0.1, 0.405), (0.035, 0.432)]
    body = b.add("body", lathe(prof, segs=32, sy=0.92, disp=hem), m.toon(cfg["body"]), "body", parent=sq, rim=("rim", "#8f74ff"))
    b.add("belly", ellipsoid((0, -0.13, 0.14), (0.095, 0.07, 0.07), segs=18, rings=10), m.toon(cfg["belly"]), "body", outline=False, parent=sq)
    top = b.empty("TOP", loc=(0, 0, 0.4), parent=sq)
    if cfg["top"] == "curl":
        b.add("tip", curve_tube([(0, 0.0, 0.39), (0, 0.02, 0.48), (0.035, 0.035, 0.545), (0.08, 0.03, 0.55), (0.1, 0.02, 0.515), (0.085, 0.015, 0.49)],
                                [0.065, 0.048, 0.036, 0.027, 0.02, 0.014], segs=12), m.toon(cfg["body"]), "body", parent=top, rim=("rim", "#8f74ff"))
    elif cfg["top"] == "ears":
        for side in (-1, 1):
            b.add(f"tip{side}", curve_tube([(side * 0.07, 0.0, 0.36), (side * 0.11, 0.01, 0.44), (side * 0.15, 0.03, 0.49)],
                                           [0.058, 0.035, 0.01], segs=12), m.toon(cfg["body"]), "body", parent=top, rim=("rim", "#8f74ff"))
    else:
        b.add("tip", curve_tube([(0, 0.0, 0.38), (0.02, 0.02, 0.5), (0.065, 0.04, 0.585), (0.1, 0.05, 0.6)],
                                [0.085, 0.05, 0.022, 0.008], segs=12), m.toon(cfg["body"]), "body", parent=top, rim=("rim", "#8f74ff"))
    def front(x, z, lift=0.0):
        # point on the body's front surface (radius ~0.205 at z 0.22, squeezed 0.92 in y)
        rr = 0.205
        y = -math.sqrt(max(0.0, rr * rr - x * x)) * 0.92 - lift
        return (x, y, z)
    eyes = []
    for side in (-1, 1):
        x, z = side * 0.072, 0.235
        e = b.add(f"eye{side}", ellipsoid(front(x, z, -0.006), (0.043, 0.016, 0.056), rot=(0, 0, side * -6), segs=16, rings=10),
                  m.flat("#bff6ff"), "glow", outline=False, parent=sq, origin=front(x, z))
        b.add(f"shine{side}", ellipsoid(front(x - 0.014, z + 0.022, 0.006), (0.013, 0.005, 0.016), segs=10, rings=6), m.flat("#ffffff"), "glow", outline=False, parent=e)
        b.add(f"cheek{side}", ellipsoid(front(side * 0.135, 0.165, -0.012), (0.034, 0.012, 0.02), segs=12, rings=6), m.flat("#7a5fc4"), "body", outline=False, parent=sq)
        eyes.append(e)
    arms = []
    for side in (-1, 1):
        piv = b.empty(f"ARM{side}", loc=(side * 0.17, -0.02, 0.2), parent=sq)
        b.add(f"arm{side}", ellipsoid((side * 0.215, -0.03, 0.17), (0.05, 0.042, 0.04), rot=(0, side * 30, 0), segs=14, rings=8),
              m.toon(cfg["body"]), "body", parent=piv)
        arms.append(piv)
    r = rnd({"a": 3, "b": 5, "c": 11}[v])
    puffs = []
    for k in range(9):
        p = b.add(f"puff{k}", ellipsoid((0, 0, 0), (0.07, 0.06, 0.065), segs=14, rings=8), m.toon(("#6d5a91", "#8a78c0")[k % 2]), "body", parent=root)
        th = 2 * math.pi * k / 9 + r() * 0.4
        p["_dir"] = (math.cos(th) * 0.26, -0.05 - 0.05 * r(), math.sin(th) * 0.2 + 0.05)
        p["_s"] = 0.8 + 0.5 * r()
        puffs.append(p)
    sparks = []
    for k in range(5):
        s = b.add(f"spark{k}", star4((0, 0, 0), 0.045, rot=(FACE_CAM, 0, 0)), m.flat("#efe6ff"), "glow", outline=False, parent=root)
        th = 2 * math.pi * k / 5 + 0.5
        s["_pos"] = (math.cos(th) * 0.24, -0.15, 0.24 + math.sin(th) * 0.2)
        sparks.append(s)

    def base():
        root.location = (0, 0, 0); sq.scale = (1, 1, 1); top.rotation_euler = (0, 0, 0)
        for o in b.objs.values():
            if o.type == "MESH":
                setp(o, fade=1.0, dis=-1.0)
        for p in puffs + sparks:
            setp(p, fade=0.0)
        for e in eyes:
            e.scale = (1, 1, 1)
        for arm in arms:
            arm.rotation_euler = (0, 0, 0)

    ph = {"a": 0.0, "b": 0.33, "c": 0.66}[v]

    def idle(i, n):
        base()
        t = i / n
        w = 2 * math.pi * t
        root.location.z = 0.035 + 0.035 * math.sin(w)
        sq.scale = (1 - 0.03 * math.sin(w + 1.3), 1 - 0.03 * math.sin(w + 1.3), 1 + 0.045 * math.sin(w + 1.3))
        top.rotation_euler = (0, math.radians(9 * math.sin(w + 0.6)), 0)
        for side, arm in zip((-1, 1), arms):
            arm.rotation_euler = (0, math.radians(side * 14 * math.sin(w + 0.3)), 0)
        if i in (8, 9):
            for e in eyes:
                e.scale = (1, 1, 0.15 if i == 8 else 0.55)

    def poof(i, n):
        base()
        body_parts = [o for o in b.objs.values() if o.type == "MESH" and o not in puffs + sparks]
        if i == 0:
            sq.scale = (1.14, 1.14, 0.8)
        elif i == 1:
            sq.scale = (0.86, 0.86, 1.22); root.location.z = 0.05
        elif i == 2:
            sq.scale = (0.5, 0.5, 0.5); root.location.z = 0.12
        else:
            for o in body_parts:
                setp(o, fade=0.0)
        for p in puffs:
            u = (i - 1.5) / 8.0
            if u <= 0:
                continue
            if u >= 1:
                continue
            p.location = Vector((0, 0, 0.22)) + Vector(p["_dir"]) * ease(min(1, u * 1.4))
            sc = p["_s"] * (0.5 + 0.9 * clamp01(u / 0.35)) * (1 - ease(clamp01((u - 0.4) / 0.6)))
            p.scale = (max(sc, 0.01),) * 2 + (max(sc, 0.01) * 0.9,)
            setp(p, fade=1.0 if sc > 0.15 else 0.0)
        for k, s in enumerate(sparks):
            u = (i - 3 - k * 0.5) / 4.0
            if 0 <= u <= 1:
                s.location = Vector(s["_pos"]) * (0.8 + 0.5 * u)
                kk = math.sin(math.pi * u)
                s.scale = (0.3 + kk,) * 3
                setp(s, fade=1.0)

    meta = dict(story=dict(
        replaces=["apps/client/src/ui/maskedShade.ts addLittleShade (used by scenes/DojoScene.ts:900-903)"],
        use=f"Variant {v} of three (a, b, c: one per shade in the Home Dojo scene). Anchor = the ground point (the code's 0,0). "
            "Idle loops (start each shade on a different frame); poof (removeAfter) when they slip out of the door.",
        draftNote="DRAFT, waiting for Jay's OK"))
    anims = [
        dict(name="idle", frames=12, fps=10, loop=True, pose=idle),
        dict(name="poof", frames=11, fps=16, loop=False, pose=poof, info=dict(removeAfter=True, keyFrames={"burst": 3})),
    ]
    idle(0, 12)
    save_blend(a.root, f"little_shade_{v}")
    if not a.no_render:
        W = H = 160
        render_sprite(f"little-shade-{v}", os.path.join(a.root, "sprites", f"little-shade-{v}"), W, H, PPT, ground_target(W, H, PPT, 0.84), (0, 0, 0),
                      anims, meta, a.samples, "the ground point under the shade (the code's 0,0), from the frame's top-left")


# ============================================================== the light shard
def build_shard(a):
    reset_scene()
    m = Mats(zlo=-1, zhi=1)
    b = Builder(m)
    b.layer("halo", 0, soft=True)
    b.layer("shard", 1)
    b.layer("glint", 2)
    root = b.empty("SHARD")
    tilt = b.empty("TILT", parent=root); tilt.rotation_euler = (math.radians(10), math.radians(-14), 0)
    spin = b.empty("SPIN", parent=tilt)
    gold = m.toon("#ffd970", 0.80, 1.16)
    b.add("crystal", bipyramid((0, 0, 0.01), 0.08, 0.25, 0.17, sides=6, jitter=[1, 0.82, 1.06, 0.9, 1.1, 0.94]), gold, "shard", parent=spin, smooth=False)
    b.add("chip", bipyramid((0.075, 0.01, -0.06), 0.036, 0.085, 0.05, sides=5, rot=(0, 34, 20)), m.toon("#ffe48a", 0.80, 1.16), "shard", parent=spin, smooth=False)
    # a bright inner streak that shows on the facet facing the camera as it turns
    b.add("streak", bipyramid((0, -0.07, 0.03), 0.018, 0.12, 0.07, sides=4), m.flat("#fff8dc"), "shard", outline=False, parent=spin, smooth=False)
    glint = b.add("glint", star4((-0.045, -0.2, 0.12), 0.09, thin=0.14, rot=(FACE_CAM, 0, 0)), m.flat("#ffffff"), "glint", outline=False, parent=root,
                  origin=(-0.045, -0.2, 0.12))
    glint2 = b.add("glint2", star4((0.06, -0.2, -0.06), 0.04, thin=0.16, rot=(FACE_CAM, 0, 0)), m.flat("#fff6c8"), "glint", outline=False, parent=root,
                   origin=(0.06, -0.2, -0.06))
    halo = b.add("halo", ellipsoid((0, 0, 0.02), (0.27, 0.27, 0.29), segs=28, rings=16), m.soft("#fff1b8", power=2.3, strength=0.75), "halo", outline=False, parent=root)

    def spin_pose(i, n):
        t = i / n
        spin.rotation_euler = (0, 0, 2 * math.pi * t)
        g = {5: 0.45, 6: 1.0, 7: 0.75, 8: 0.3}.get(i % 20, 0.0)
        glint.scale = (max(g, 0.01),) * 3; setp(glint, fade=1.0 if g else 0.0)
        g2 = {14: 0.5, 15: 1.0, 16: 0.4}.get(i % 20, 0.0)
        glint2.scale = (max(g2, 0.01),) * 3; setp(glint2, fade=1.0 if g2 else 0.0)
        glint.rotation_euler = (math.radians(FACE_CAM), 0, 0)
        setp(halo, fade=0.85 + 0.15 * math.cos(2 * math.pi * t))

    meta = dict(story=dict(
        replaces=["apps/client/src/ui/chapterOneEnd.ts lightShard (also used by ui/introCutscene.ts:329-337)"],
        use="Anchor = the shard's centre (the code's container 0,0). Keep the code's bob and the halo pulse tween on the halo layer "
            "(it is soft, drawn first; ADD blend looks good). Spin loops.",
        draftNote="DRAFT, waiting for Jay's OK"))
    anims = [dict(name="spin", frames=20, fps=10, loop=True, pose=spin_pose, info=dict(keyFrames={"glint": 6, "glint2": 15}))]
    spin_pose(0, 20)
    save_blend(a.root, "light_shard")
    if not a.no_render:
        W = H = 128
        render_sprite("light-shard", os.path.join(a.root, "sprites", "light-shard"), W, H, PPT, (0, 0, 0.02), (0, 0, 0.02), anims, meta, a.samples,
                      "the shard's centre, from the frame's top-left")


# ============================================================== the Tower's light (cracked orb)
def build_orb(a):
    reset_scene()
    m = Mats(zlo=-2, zhi=2)
    b = Builder(m)
    b.layer("halo", 0, soft=True)
    b.layer("orb", 1)
    b.layer("cage", 2)
    b.layer("glow", 3)
    root = b.empty("ORB")
    s = 1.13                               # tower_model.py's light (0.55 x 0.62) scaled to the intro's radius (0.62 tiles)
    GOLD, GOLD_LT = "#d9a441", "#f2c96a"
    jit = b.empty("JITTER", parent=root)
    orb = b.add("orb", ellipsoid((0, 0, 0), (0.55 * s, 0.55 * s, 0.62 * s), segs=36, rings=22), m.orb("#fff3c4", "#ffe39a", "#7d8299"), "orb",
                parent=jit, outline=True)
    sheen_w = b.add("sheen_w", ellipsoid((-0.21, -0.45, 0.33), (0.13, 0.05, 0.085), rot=(-35, 0, 30), segs=14, rings=8), m.flat("#ffffff"), "orb", outline=False, parent=jit)
    sheen_c = b.add("sheen_c", ellipsoid((-0.21, -0.45, 0.33), (0.13, 0.05, 0.085), rot=(-35, 0, 30), segs=14, rings=8), m.flat("#b9bfd6"), "orb", outline=False, parent=jit)
    # the cage (tower_model.py: six gold ribs from a point below, out to 0.78 at the light, up to a cap)
    z0, oz = -0.9 * s, 0.0
    for k in range(6):
        ang = k * math.pi / 3 + math.pi / 6
        mid = (math.cos(ang) * 0.78 * s, math.sin(ang) * 0.78 * s, oz)
        b.add(f"cage{k}", curve_tube([(0, 0, z0), (mid[0] * 0.72, mid[1] * 0.72, z0 * 0.42), mid, (mid[0] * 0.72, mid[1] * 0.72, oz + 0.62 * s), (0, 0, oz + 1.0 * s)],
                                     [0.03 * s] * 5, segs=8), m.toon(GOLD), "cage", parent=root)
    b.add("cagecap", ellipsoid((0, 0, oz + 1.03 * s), (0.11 * s, 0.11 * s, 0.15 * s), segs=14, rings=8), m.toon(GOLD_LT), "cage", parent=root)
    b.add("cagefoot", ellipsoid((0, 0, z0 - 0.04), (0.12 * s, 0.12 * s, 0.1 * s), segs=14, rings=8), m.toon(GOLD), "cage", parent=root)

    # the crack, on the side facing the camera (same path as the code's drawing, in orb radii; x right, y down)
    D = Vector((0, -math.cos(math.radians(35)), math.sin(math.radians(35))))
    U = Vector((0, math.sin(math.radians(35)), math.cos(math.radians(35))))
    X = Vector((1, 0, 0))
    RX, RZ = 0.55 * s, 0.62 * s

    def surf(u, v, lift):
        w = math.sqrt(max(0.0, 1 - u * u - v * v))
        p = X * u + U * v + D * w
        # onto the ellipsoid, then out a little
        k = 1 / math.sqrt((p.x / RX) ** 2 + (p.y / RX) ** 2 + (p.z / RZ) ** 2)
        return p * k * (1 + lift)
    paths = [[(-0.08, -0.92), (0.12, -0.3)], [(0.12, -0.3), (-0.15, 0.2)], [(-0.15, 0.2), (0.18, 0.88)],
             [(0.12, -0.3), (0.66, -0.12)], [(-0.15, 0.2), (-0.58, 0.42)]]
    grooves, lines = [], []
    for k, ((x0, y0), (x1, y1)) in enumerate(paths):
        steps = 8
        uv = [(x0 + (x1 - x0) * t / steps, -(y0 + (y1 - y0) * t / steps)) for t in range(steps + 1)]
        main = k < 3
        g = b.add(f"groove{k}", curve_tube([surf(u, v, 0.0) for u, v in uv], [0.024 if main else 0.018] * (steps + 1), segs=6),
                  m.flat("#3e4258"), "orb", outline=False, parent=jit)
        ln = b.add(f"crackglow{k}", curve_tube([surf(u, v, 0.045) for u, v in uv], [0.011 if main else 0.008] * (steps + 1), segs=6),
                   m.flat("#ffe48a"), "glow", outline=False, parent=jit)
        grooves.append(g); lines.append(ln)
    r = rnd(19)
    sparks = []
    for k in range(16):
        sp = b.add(f"spark{k}", star4((0, 0, 0), 0.075 if k % 3 else 0.11, rot=(FACE_CAM, 0, 0)), m.flat("#ffe48a" if k % 2 else "#fff6d0"), "glow", outline=False, parent=root)
        ang = 2 * math.pi * k / 16 + r() * 0.3
        sp["_dir"] = tuple(X * math.cos(ang) * (0.9 + 0.5 * r()) + U * math.sin(ang) * (0.8 + 0.5 * r()) + D * 0.7)
        sparks.append(sp)
    halo = b.add("halo", ellipsoid((0, 0, 0), (1.0, 1.0, 1.0), segs=32, rings=20), m.soft("#ffe9a0", power=2.6, strength=0.85, hex_dim="#aab0cc"),
                 "halo", outline=False, parent=root)

    def base(lit):
        jit.location = (0, 0, 0)
        halo.scale = (1, 1, 1)
        for o in b.objs.values():
            if o.type == "MESH":
                setp(o, fade=1.0, lit=lit)
        for sp in sparks:
            setp(sp, fade=0.0)
        setp(sheen_w, fade=0.0); setp(sheen_c, fade=0.0)

    def cracks(n_on, glow):
        for k, (g, ln) in enumerate(zip(grooves, lines)):
            on = k < n_on
            setp(g, fade=1.0 if on else 0.0); setp(ln, fade=glow if on else 0.0)

    def lit_loop(i, n):
        base(1.0)
        cracks(0, 0)
        t = i / n
        k = math.sin(2 * math.pi * t)
        halo.scale = (1 + 0.06 * k,) * 3
        setp(halo, fade=0.85 + 0.15 * k, lit=1.0)

    LIT = [1, 0.45, 1, 0.3, 1, 1, 1, 1, 1, 1, 0.75, 0.5, 0.32, 0.18, 0.08, 0.0]

    def crack(i, n):
        lit = LIT[i]
        base(lit)
        n_on = 0 if i < 4 else min(5, i - 3)
        glow = 1.0 if i < 10 else 1.0 - (i - 9) / 6 * 0.45
        cracks(n_on, glow)
        if 4 <= i <= 8:
            jit.location = ((-1) ** i * 0.025, 0, 0)
        if i == 9:
            halo.scale = (1.15,) * 3; setp(halo, fade=1.0, lit=1.0)
        elif i > 9:
            setp(halo, fade=1.0 - (i - 9) / 6 * 0.72, lit=lit)
        else:
            setp(halo, fade=lit, lit=1.0)
        for sp in sparks:
            u = (i - 8.5) / 7.0
            if 0 < u <= 1:
                sp.location = Vector(sp["_dir"]) * (0.4 + 0.75 * ease(u))
                sc = 1.0 - 0.6 * u
                sp.scale = (sc,) * 3
                setp(sp, fade=clamp01(1.2 - u))

    def cracked(i, n):
        base(0.0)
        t = i / n
        k = math.sin(2 * math.pi * t)
        cracks(5, 0.55 + 0.2 * k)
        setp(halo, fade=0.28 + 0.06 * k, lit=0.0)

    meta = dict(story=dict(
        replaces=["apps/client/src/ui/introCutscene.ts:148-156 (the dim cracked orb drawn over the town picture's light)",
                  "and the plain light/core circles at ui/introCutscene.ts:84-85 while the light is whole"],
        use="Anchor = the light's centre: put it on LIGHT (the town picture's light). Play 'lit' until the light breaks, 'crack' at "
            "the 7300 ms beat (holdLastFrame), then 'cracked'. The cage layer is optional: skip it if the town picture's own cage shows. "
            "Halo and glow are separate so the code can keep pulsing them (ADD blend).",
        draftNote="DRAFT, waiting for Jay's OK"))
    anims = [
        dict(name="lit", frames=16, fps=10, loop=True, pose=lit_loop),
        dict(name="crack", frames=16, fps=16, loop=False, pose=crack, info=dict(holdLastFrame=True, then="cracked", keyFrames={"flicker": 1, "firstCrack": 4, "burst": 9})),
        dict(name="cracked", frames=16, fps=8, loop=True, pose=cracked),
    ]
    lit_loop(0, 16)
    save_blend(a.root, "tower_light")
    if not a.no_render:
        W, H = 384, 416
        render_sprite("tower-light", os.path.join(a.root, "sprites", "tower-light"), W, H, PPT, (0, 0, 0.2), (0, 0, 0), anims, meta, a.samples,
                      "the centre of the light, from the frame's top-left")


def main():
    a = args()
    what = a.what.split(",")
    if "shade" in what:
        build_shade(a)
    if "little" in what:
        for v in "abc":
            build_little(a, v)
    for v in "abc":
        if f"little-{v}" in what:
            build_little(a, v)
    if "shard" in what:
        build_shard(a)
    if "orb" in what:
        build_orb(a)


main()
