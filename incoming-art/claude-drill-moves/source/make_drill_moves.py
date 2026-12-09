"""Action Zone practice drills (Claude, Dec 3 2026): the hero's self-defense and kick moves, and the training
partner's attacks and reactions. NOT in the game yet: every animation waits on Jay's approval.

Adds actions to a COPY of the Hero v3 kata model (the same model, rig, layers and camera the kata moves use), so
the drills match every other hero animation:

    blender -b incoming-art/claude-hero-v2/source/player_hero2_kata_a.blend \
        -P incoming-art/claude-drill-moves/source/make_drill_moves.py -- --save incoming-art/claude-drill-moves/build/hero_drill_a.blend

    --only a,b   build only these actions (the others are left out of the saved file)

The pose helpers (hand, foot, body, hands, elbows, mirror, the action builder) come from
incoming-art/claude-kata-moves/source/make_kata_moves.py, loaded without rebuilding its actions.

Conventions (the same as the kata moves):
  * every move is drawn LEFT foot forward; the other side is the same picture mirrored (the game flips the sprite
    and uses the mirrored direction row). Self-defense #2 is #1 mirrored.
  * moves are one-shots that end on the finished pose (holdLastFrame), so the game holds each step until the next tap.
  * every hero move starts from the drill guard (a left-foot-forward fighting stance, both hands up).
  * spins turn the `root` bone a full turn and end facing the way they started (pivoting on the front foot), so the
    picture never has to be swapped to another direction row.
  * moves that change where the hero stands carry `travel` in the JSON (tiles, in the facing's frame: forward and
    right); the picture is drawn from the hero's spot at the start, and ends that far away.
  * partner moves face the hero like any other character; the game turns the partner to face the hero.
"""
import bpy, math, sys, os, json

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = argv[argv.index("--save") + 1]
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None

HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "..", "..", "claude-kata-moves", "source", "make_kata_moves.py")
code = open(src).read()
code = code[:code.index('rig.animation_data.action = bpy.data.actions["idle"]')]
saved_argv = sys.argv
sys.argv = ["x", "--", "--save", "/dev/null", "--only", "__none__"]
ns = {"__name__": "kata_helpers"}
exec(compile(code, src, "exec"), ns)
sys.argv = saved_argv
ns["ONLY"] = None

P, body, hand, hands, foot, mirror = ns["P"], ns["body"], ns["hand"], ns["hands"], ns["foot"], ns["mirror"]
elbows, knees, D, ease, lerp = ns["elbows"], ns["knees"], ns["D"], ns["ease"], ns["lerp"]
FIST, OPEN, REST_FOOT, REST_HAND = ns["FIST"], ns["OPEN"], ns["REST_FOOT"], ns["REST_HAND"]
rig = ns["rig"]
ns["CHANNELS"].extend([("root", "location"), ("root", "rotation_euler")])
NEUTRAL = P(ns["NEUTRAL"], {("root", "location"): (0.0, 0.0, 0.0), ("root", "rotation_euler"): (0.0, 0.0, 0.0)})
ns["NEUTRAL"] = NEUTRAL


# ------------------------------------------------------------------ the padded training stick (partner #13, #14)
STICK_TILT = float(os.environ.get("STICK_TILT", "180"))


def add_stick():
    """A padded training stick held in the right fist: a bone `stick` under hand.R (scale 0 = hidden), a foam tube
    with a dark grip and a soft end cap, outlined like the broom, in its own layer L_prop-stick (untinted)."""
    if "stick" in rig.data.bones:
        return
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    h = eb["hand.R"]
    b = eb.new("stick")
    b.head = h.head.copy()
    b.tail = h.head + (h.tail - h.head).normalized() * 0.08
    b.roll = h.roll
    b.parent = h
    b.use_connect = False
    b.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    coll = bpy.data.collections.new("L_prop-stick")
    coll["sprite_order"] = 38
    coll["sprite_tint"] = False
    coll["sprite_overlay"] = False
    bpy.context.scene.collection.children.link(coll)
    wood = bpy.data.materials["WOOD"]
    outline = bpy.data.materials["OUTLINE"]

    def recolour(base, name, rgb):
        """A copy of the broom's toon material with another base colour (linear RGB; the base is the Mix node's A)."""
        m = base.copy()
        m.name = name
        mix = m.node_tree.nodes["Mix"]
        for inp in mix.inputs:
            if inp.type == "RGBA" and inp.name == "A":
                inp.default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
        return m

    foam = recolour(wood, "FOAM", (0.04, 0.16, 0.72))
    grip = recolour(wood, "GRIP", (0.02, 0.02, 0.03))
    import bmesh
    from mathutils import Matrix, Vector
    pb_mat = rig.matrix_world @ rig.data.bones["stick"].matrix_local

    def tube(name, mat, r, z0, z1, cap=False):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=z1 - z0,
                              matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)))
        if cap:
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=r * 1.05, matrix=Matrix.Translation((0, 0, z1)))
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        # the stick points forward out of the fist (the fist's own forward is the forearm's down = bone -Y... we
        # build it along +Z then aim it along the bone's local -Z so it sticks out of the front of the fist)
        ob.parent = rig
        ob.parent_type = "BONE"
        ob.parent_bone = "stick"
        ob.matrix_world = pb_mat @ Matrix.Rotation(math.radians(STICK_TILT), 4, "X")
        return ob

    def outline_of(ob, thick=0.012):
        o2 = ob.copy()
        o2.data = ob.data.copy()
        o2.name = ob.name + "_outline"
        coll.objects.link(o2)
        bm = bmesh.new()
        bm.from_mesh(o2.data)
        for v in bm.verts:
            v.co += v.normal * thick
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o2.data)
        bm.free()
        o2.data.materials.clear()
        o2.data.materials.append(outline)
        o2.parent = rig
        o2.parent_type = "BONE"
        o2.parent_bone = "stick"
        o2.matrix_world = ob.matrix_world.copy()
        return o2

    g = tube("stick_grip", grip, 0.024, -0.09, 0.07)
    f = tube("stick_foam", foam, 0.036, 0.07, 0.52, cap=True)
    outline_of(g)
    outline_of(f)
    rig.pose.bones["stick"].scale = (0.0, 0.0, 0.0)
    print("stick added")


if "--stick" in argv:
    add_stick()
if "stick" in rig.data.bones:
    ns["CHANNELS"].append(("stick", "scale"))
    NEUTRAL[("stick", "scale")] = (0.0, 0.0, 0.0)

# ------------------------------------------------------------------ builders
ORDER = [80]


LEG_REACH = 0.47          # hip joint to ankle with the knee nearly straight (thigh 0.24 + shin 0.24)


def clamp_feet(pose):
    """The foot meshes follow the IK targets, so a target out of the leg's reach would pull the foot off the leg.
    Pulls every lifted foot target back along its line to within reach of its hip joint."""
    hl = pose.get(("hips", "location"))
    hr = pose.get(("hips", "rotation_euler"))
    if hl is None or hr is None:
        return pose
    out = dict(pose)
    t = hr[1]
    for side, s in (("L", 1.0), ("R", -1.0)):
        loc = pose.get(("foot_ik." + side, "location"))
        if loc is None or loc[1] < 0.02:
            continue
        hx = s * 0.085 * math.cos(t)
        hz = hl[2] - s * 0.085 * math.sin(t)
        hy = 0.55 + hl[1]
        ax, ay, az = loc[0] + REST_FOOT[side], 0.07 + loc[1], loc[2]
        dx, dy, dz = ax - hx, ay - hy, az - hz
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if d > LEG_REACH:
            k = LEG_REACH / d
            ax, ay, az = hx + dx * k, hy + dy * k, hz + dz * k
            out[("foot_ik." + side, "location")] = (ax - REST_FOOT[side], max(0.0, ay - 0.07), az)
    return out


def build(name, keys, note, impact, fps=20, extra=None, hold=True):
    """keys: [(frame, full pose, ease into this key)]."""
    if ONLY and name not in ONLY:
        return
    keys = [(f, clamp_feet(p), e) for f, p, e in keys]
    ORDER[0] += 1
    info = dict(keyFrames={"impact": impact}, note=note, side="left foot forward; mirror for the right side")
    if hold:
        info["holdLastFrame"] = True
    info.update(extra or {})
    ns["make"](name, keys, fps, ORDER[0], tags=f"impact:{impact - 1}", info=info)


def track(keys):
    """Returns f -> pose, interpolating keyframed poses [(frame, pose, ease)] (every pose must be complete)."""
    def at(f):
        if f <= keys[0][0]:
            return dict(keys[0][1])
        for i in range(len(keys) - 1):
            f0, p0, _ = keys[i]
            f1, p1, e = keys[i + 1]
            if f0 <= f <= f1:
                t = ease((f - f0) / (f1 - f0), e)
                return {k: lerp(p0[k], p1[k], t) for k in p0}
        return dict(keys[-1][1])
    return at


def per_frame(n, fn):
    return [(f, fn(f), "lin") for f in range(1, n + 1)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def phase(f, a, b):
    return smooth((f - a) / (b - a))


def mix(a, b, t):
    return a + (b - a) * t


def fwd_vec(th):
    r = math.radians(th)
    return (math.sin(r), math.cos(r))


def left_vec(th):
    r = math.radians(th)
    return (math.cos(r), -math.sin(r))


def pivot_root(w, pl, th):
    """Root (x = left, z = forward) that keeps the local point pl at the floor point w while turned th degrees."""
    f, l = fwd_vec(th), left_vec(th)
    return (w[0] - (pl[0] * l[0] + pl[1] * f[0]), w[1] - (pl[0] * l[1] + pl[1] * f[1]))


def root(x=0.0, z=0.0, th=0.0, up=0.0, pitch=0.0, roll=0.0):
    return {("root", "location"): (x, up, z), ("root", "rotation_euler"): (D(pitch), D(th), D(roll))}


def full(*parts):
    return P(NEUTRAL, *parts)


def foot_at(side, x, z, up=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    """A foot by its local floor position (x = the hero's left, z = forward), yaw in degrees (+ = toes to the left)."""
    return {("foot_ik." + side, "location"): (x - REST_FOOT[side], up, z),
            ("foot_ik." + side, "rotation_euler"): (pitch, D(yaw), D(roll))}


# ------------------------------------------------------------------ the drill guard
# A left-foot-forward fighting stance: shorter than a front stance, knees soft, left shoulder forward, the lead
# fist up in front at chin height and the rear fist by the chin.
GUARD_FEET = P(foot("L", 0.10, 0.20, turn_out=10), foot("R", 0.10, -0.22, turn_out=40))
LF, RF = (0.10, 0.20), (-0.10, -0.22)            # the guard's feet on the floor (x = left, z = forward)
PIV = (0.03, 0.06)   # spins turn about this floor point (a third of the way to the front foot), so the hero stays in the picture
G_L = hand("L", 0.07, 0.90, 0.27)
G_R = hand("R", 0.02, 0.89, 0.13)
G_EL = elbows((0.0, -0.15, 0.0), (0.0, -0.15, 0.0))
G = full(body(0.07, 0.0, -25.0), GUARD_FEET, G_L, G_R, G_EL)


def g(*parts):
    """A pose built on the guard."""
    return P(G, *parts)


def moved(forward, right=0.0):
    """Where the hero ends up, in the kata's `travel` format (the game already reads it): the picture starts on the
    hero's spot and ends `tiles` ahead. A sideways step adds `sideways.right` (tiles to the right; negative = left)."""
    out = {"travel": {"tiles": forward, "startOffset": 0.0, "endOffset": forward}}
    if right:
        out["sideways"] = {"right": right, "startOffset": 0.0, "endOffset": right,
                           "note": "tiles to the right of the facing (negative = left); mirrored with the picture"}
    return out


def strike(name, keys, note, impact, **kw):
    build(name, [(1, G, "smooth")] + keys, note, impact, **kw)


# ================================================================== A1: back fist
# Self-defense #3, #5, #10. #10 says "grab the arm with the left hand, right back fist", so the drill back fist is the
# RIGHT (rear) hand, left foot forward: the fist loads up by the left shoulder with the elbow up, then whips out,
# knuckles leading, the hips turning the right shoulder forward, and stops extended at face height in front.
BF_LOAD = g(body(0.08, 0.0, -38.0), hand("R", -0.13, 0.91, 0.10), elbows(r=(0.15, 0.35, -0.2)), hand("L", 0.05, 0.88, 0.22))
BF_HIT = g(body(0.08, 0.03, 10.0), hand("R", 0.10, 0.98, 0.47), elbows(r=(0.25, 0.35, -0.1)), hands(r_roll=-90),
           hand("L", 0.02, 0.87, 0.15))
BF_DONE = P(BF_HIT, hand("R", 0.10, 0.97, 0.44))
strike("drill_back_fist", [(4, BF_LOAD, "smooth"), (6, BF_HIT, "snap"), (8, BF_DONE, "smooth"), (10, BF_DONE, "smooth")],
       "Back Fist (right hand): the right fist loads up by the left shoulder, elbow up, then whips out knuckles first as the hips turn, and stops extended at face height", 6)

# ================================================================== A2: kicks
# Kick combos 1-3 (Jay, curriculum.md). Every kick is the RIGHT (rear) leg from the left-foot-forward guard and lands
# back in the same guard, so the kicks chain in any order (the kata front kick is the one that steps forward).
# Kicking hands: the guard stays up, the rear hand drops a little to balance.
KICK_HANDS = P(hand("L", 0.10, 0.88, 0.22), hand("R", 0.10, 0.80, 0.05))


def kick_frames(n, kfoot, bodyf, handsf=None, pivot_turn=None, rootf=None, lf=None):
    """Builds a kick frame by frame. kfoot(f) -> right foot (x, z, up, yaw, pitch); bodyf(f) -> body() dict;
    pivot_turn(f) -> degrees the standing (left) foot has turned out; rootf(f) -> (th, up) for spins;
    lf(f) -> left foot up (jumps)."""
    def pose(f):
        p = dict(G)
        p.update(bodyf(f))
        if handsf:
            p.update(handsf(f))
        x, z, up, yaw, pitch = kfoot(f)
        th, rup = rootf(f) if rootf else (0.0, 0.0)
        lup = lf(f) if lf else 0.0
        p.update(foot_at("L", LF[0], LF[1], up=lup, yaw=10 + (pivot_turn(f) if pivot_turn else 0.0)))
        p.update(foot_at("R", x, z, up=up, yaw=yaw, pitch=pitch))
        if rootf:
            rx, rz = pivot_root(PIV, PIV, th)
            p.update(root(rx, rz, th, up=rup))
        return p
    return per_frame(n, pose)


def path(keys):
    """keys: [(frame, (x, z, up, yaw, pitch), ease)] -> f -> interpolated tuple."""
    def at(f):
        if f <= keys[0][0]:
            return keys[0][1]
        for i in range(len(keys) - 1):
            f0, a, _ = keys[i]
            f1, b, e = keys[i + 1]
            if f0 <= f <= f1:
                return lerp(a, b, ease((f - f0) / (f1 - f0), e))
        return keys[-1][1]
    return at


RF_G = (RF[0], RF[1], 0.0, -40.0, 0.0)         # the right foot in the guard (yaw: toes turned out to the right)
G_BODY = body(0.07, 0.0, -25.0)


def body_track(keys):
    t = track([(f, P(NEUTRAL, b), e) for f, b, e in keys])
    return lambda f: {k: v for k, v in t(f).items() if k[0] in ("hips", "chest", "head")}


def hands_track(keys):
    t = track([(f, P(NEUTRAL, G_L, G_R, G_EL, h), e) for f, h, e in keys])
    return lambda f: {k: v for k, v in t(f).items() if k[0].startswith(("hand", "elbow"))}


KH = hands_track([(1, {}, "smooth"), (4, KICK_HANDS, "smooth"), (12, KICK_HANDS, "smooth"), (15, {}, "smooth")])

# Inside kick (inside crescent): the straight right leg swings up from outside to inside in an arc in front of the
# body, the sole sweeping across at head height, and comes back down to the guard.
build("drill_inside_kick", kick_frames(15,
      path([(1, RF_G, "smooth"), (4, (-0.36, 0.18, 0.30, -30, -0.3), "smooth"), (7, (-0.12, 0.42, 0.82, 0, -0.9), "smooth"),
            (9, (0.24, 0.36, 0.60, 30, -0.6), "lin"), (12, (0.02, 0.0, 0.10, -20, 0.0), "smooth"), (15, RF_G, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (5, body(0.03, -0.02, -10.0, lean=-8), "smooth"), (8, body(0.03, -0.02, 10.0, lean=-10), "smooth"),
                  (12, body(0.06, 0.0, -20.0), "smooth"), (15, G_BODY, "smooth")]), KH,
      pivot_turn=lambda f: path([(1, (0,), "smooth"), (6, (30,), "smooth"), (13, (0,), "smooth")])(f)[0]),
      "Inside Kick (inside crescent, right leg): the straight leg swings up from the outside across the front at head height, sole leading, and comes back down to the guard", 8)

# Outside kick (outside crescent; kick combo 1, Jay Dec 9): the straight right leg rises across the body to the
# inside, then sweeps out across the front at head height to the outside; then, instead of returning to the guard,
# the knee folds and the leg retracts BEHIND the hero to his rear-left diagonal (crossing behind the standing leg) and
# plants on the ball of the foot, the hips turned with it: the set-up for the spin kick, which starts from here.
OK_PLANT = (0.20, -0.10, 0.0, -90.0, 0.3)       # the right foot planted behind on the rear-left diagonal (x, z, up, yaw, pitch)
OK_BODY = body(0.10, -0.02, -70.0)
OK_PIVOT = -30.0                                # the standing (left) foot turned with the hips
build("drill_outside_kick", kick_frames(15,
      path([(1, RF_G, "smooth"), (4, (0.22, 0.20, 0.32, 20, -0.3), "smooth"), (7, (0.04, 0.44, 0.82, 0, -0.9), "smooth"),
            (9, (-0.34, 0.34, 0.60, -30, -0.6), "lin"), (12, (0.04, -0.08, 0.18, -70, 0.2), "smooth"), (15, OK_PLANT, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (5, body(0.03, -0.02, 15.0, lean=-8), "smooth"), (8, body(0.03, -0.02, -15.0, lean=-10), "smooth"),
                  (12, body(0.08, -0.02, -50.0), "smooth"), (15, OK_BODY, "smooth")]), KH,
      pivot_turn=lambda f: path([(1, (0,), "smooth"), (6, (25,), "smooth"), (10, (0,), "smooth"), (15, (OK_PIVOT,), "smooth")])(f)[0]),
      "Outside Kick (outside crescent, right leg): the straight leg rises across the body, sweeps out across the front at head height, then retracts behind the hero to the rear-left diagonal and plants there, ready for the spin kick", 8)

# Round kick (kick combo 3, Jay Dec 9): the right knee lifts and turns over as the standing foot pivots, the shin
# snaps across at head height (instep); then, instead of coming back, the foot comes down in FRONT, across the hero's
# centre line on his left side, the hips staying turned: the start of the butterfly kick, which begins from here.
RK_LAND = (0.18, 0.38, 0.0, 50.0, 0.0)          # the right foot planted across the centre line, front-left (x, z, up, yaw, pitch)
RK_BODY = body(0.12, 0.14, 80.0)
RK_PIVOT = 80.0
build("drill_round_kick", kick_frames(15,
      path([(1, RF_G, "smooth"), (5, (-0.30, 0.10, 0.50, -60, -0.6), "smooth"), (8, (0.04, 0.50, 0.80, -10, -1.0), "snap"),
            (10, (0.10, 0.44, 0.42, -20, -0.6), "smooth"), (13, (0.17, 0.40, 0.08, 30, -0.1), "smooth"), (15, RK_LAND, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (5, body(0.04, -0.02, 30.0, lean=-6, side_tilt=8), "smooth"), (8, body(0.03, -0.02, 70.0, lean=-8, side_tilt=18, look=-40), "snap"),
                  (10, body(0.05, 0.04, 70.0, lean=-4, side_tilt=8, look=-30), "smooth"), (15, RK_BODY, "smooth")]), KH,
      pivot_turn=lambda f: path([(1, (0,), "smooth"), (6, (70,), "smooth"), (15, (RK_PIVOT,), "smooth")])(f)[0]),
      "Round Kick (right leg): the knee lifts and turns over as the standing foot pivots, the shin snaps across at head height (instep), then the foot comes down in front, across the centre line on the hero's left side, ready for the butterfly kick", 8)

# Side kick (#13, after the spin): the right knee pulls up to the chest, the hips turn side-on as the standing foot
# pivots, the heel drives straight out at the solar plexus with the body leaning away, then the knee comes back and
# the foot lands in the guard.
build("drill_side_kick", kick_frames(15,
      path([(1, RF_G, "smooth"), (5, (-0.02, 0.10, 0.46, -60, -0.9), "smooth"), (8, (0.02, 0.62, 0.62, -80, -1.3), "snap"),
            (10, (-0.02, 0.12, 0.46, -60, -0.9), "smooth"), (15, RF_G, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (5, body(0.05, -0.04, 50.0, lean=-6), "smooth"), (8, body(0.05, -0.06, 80.0, lean=-8, side_tilt=12, look=-70), "snap"),
                  (10, body(0.05, -0.04, 50.0, lean=-6), "smooth"), (15, G_BODY, "smooth")]), KH,
      pivot_turn=lambda f: path([(1, (0,), "smooth"), (6, (85,), "smooth"), (10, (85,), "smooth"), (15, (0,), "smooth")])(f)[0]),
      "Side Kick (right leg): the knee pulls up to the chest, the hips turn side-on, the heel drives straight out at the solar plexus with the body leaning away, then the leg comes back to the guard", 8)


def spin_th(f, a, b):
    return -360.0 * phase(f, a, b)               # a full turn to the right (clockwise seen from above)


# Spin kick (Jay: "spinning outside kick"): pivoting on the front foot the hero turns the back, eyes over the right
# shoulder, and the straight right leg sweeps round at head height (an outside crescent carried by the turn), landing
# back in the guard facing the front.
SPK = 18
build("drill_spin_kick", kick_frames(SPK,
      path([(1, RF_G, "smooth"), (5, (-0.12, -0.20, 0.10, -40, 0.0), "smooth"), (9, (-0.30, 0.30, 0.66, -40, -0.8), "smooth"),
            (13, (-0.30, 0.34, 0.70, -40, -0.8), "lin"), (16, (-0.12, -0.10, 0.10, -40, 0.0), "smooth"), (SPK, RF_G, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (4, body(0.08, 0.0, -40.0, look=-30), "smooth"), (9, body(0.05, -0.04, 10.0, lean=-12, side_tilt=12, look=-20), "smooth"),
                  (13, body(0.05, -0.04, 10.0, lean=-12, side_tilt=12), "smooth"), (SPK, G_BODY, "smooth")]),
      hands_track([(1, {}, "smooth"), (5, KICK_HANDS, "smooth"), (15, KICK_HANDS, "smooth"), (SPK, {}, "smooth")]),
      rootf=lambda f: (spin_th(f, 3, 15), 0.0)),
      "Spin Kick (spinning outside kick, right leg): pivoting on the front foot the hero turns the back, looks over the shoulder, and the straight leg sweeps round at head height, landing back in the guard facing the front", 12)

# Jumping spin kick (combo 2, x3): the same spin kick in the air: the hero springs up off the front foot at the
# start of the turn and lands back in the guard.
build("drill_jump_spin_kick", kick_frames(SPK,
      path([(1, RF_G, "smooth"), (5, (-0.12, -0.20, 0.10, -40, 0.0), "smooth"), (9, (-0.30, 0.30, 0.62, -40, -0.8), "smooth"),
            (13, (-0.30, 0.34, 0.66, -40, -0.8), "lin"), (16, (-0.12, -0.10, 0.06, -40, 0.0), "smooth"), (SPK, RF_G, "smooth")]),
      body_track([(1, G_BODY, "smooth"), (4, body(0.12, 0.0, -40.0, look=-30), "smooth"), (9, body(0.03, -0.04, 10.0, lean=-12, side_tilt=12, look=-20), "smooth"),
                  (13, body(0.04, -0.04, 10.0, lean=-12, side_tilt=12), "smooth"), (16, body(0.12, 0.0, -25.0), "smooth"), (SPK, G_BODY, "smooth")]),
      hands_track([(1, {}, "smooth"), (5, KICK_HANDS, "smooth"), (15, KICK_HANDS, "smooth"), (SPK, {}, "smooth")]),
      rootf=lambda f: (spin_th(f, 3, 15), 0.22 * math.sin(math.pi * min(1, max(0, (f - 5) / 10.0))))),
      "Jumping Spin Kick (right leg): the spin kick in the air: the hero springs off the front foot as the body turns, the straight leg sweeps round at head height, and lands back in the guard", 12)

# Spin kick from the plant (kick combos 1-3, Jay Dec 9): starts where the outside kick planted the right foot behind
# on the rear-left diagonal, the hips already turned; pivoting on the front foot the hero keeps turning to the right,
# the back coming round, eyes over the right shoulder, and the straight right leg sweeps round at head height,
# landing back in the guard facing the front.
build("drill_spin_kick_planted", kick_frames(SPK,
      path([(1, OK_PLANT, "smooth"), (4, (0.04, -0.20, 0.10, -60, 0.0), "smooth"), (9, (-0.30, 0.30, 0.66, -40, -0.8), "smooth"),
            (13, (-0.30, 0.34, 0.70, -40, -0.8), "lin"), (16, (-0.12, -0.10, 0.10, -40, 0.0), "smooth"), (SPK, RF_G, "smooth")]),
      body_track([(1, OK_BODY, "smooth"), (4, body(0.08, 0.0, -50.0, look=-30), "smooth"), (9, body(0.05, -0.04, 10.0, lean=-12, side_tilt=12, look=-20), "smooth"),
                  (13, body(0.05, -0.04, 10.0, lean=-12, side_tilt=12), "smooth"), (SPK, G_BODY, "smooth")]),
      hands_track([(1, {}, "smooth"), (5, KICK_HANDS, "smooth"), (15, KICK_HANDS, "smooth"), (SPK, {}, "smooth")]),
      pivot_turn=lambda f: path([(1, (OK_PIVOT,), "smooth"), (6, (0,), "smooth")])(f)[0],
      rootf=lambda f: (spin_th(f, 2, 14), 0.0)),
      "Spin Kick from the plant (right leg): from the outside kick's plant behind on the rear-left diagonal the hero keeps turning to the right on the front foot, looks over the shoulder, and the straight leg sweeps round at head height, landing back in the guard facing the front", 12,
      extra={"startsFrom": "the end of drill_outside_kick"})

# Butterfly kick (Jay: "tornado kick (we call it butterfly kick)"; Jay Dec 9): starts where the round kick planted the
# right foot across the centre line on the left. Pivoting on that foot the hero turns to the LEFT (the opposite way
# from the spin kicks), a full turn; as he comes round the left knee chambers up pointing at the partner (the way the
# kicks have been thrown), he jumps off the right foot and, in the air, the right leg throws an inside (crescent)
# kick across at head height; he lands on the left foot, then the right, back in the guard facing the front.
BFK = 20
# the turn is about a point between the hips and the planted foot (the weight is on that foot); pivoting exactly on
# the foot would swing the hero out of the picture
BK_PIV = (RK_LAND[0] * 0.5, RK_LAND[1] * 0.55)
BK_BODY = body_track([(1, RK_BODY, "smooth"), (5, body(0.10, 0.04, 50.0, look=30), "smooth"), (10, body(0.08, 0.0, 10.0, look=10), "smooth"),
                      (12, body(0.04, -0.02, -8.0, lean=-6), "smooth"), (14, body(0.03, -0.02, 10.0, lean=-10), "snap"),
                      (17, body(0.12, 0.0, -20.0), "smooth"), (BFK, G_BODY, "smooth")])
BK_HANDS = hands_track([(1, {}, "smooth"), (5, P(hand("L", 0.00, 0.86, 0.14), hand("R", -0.02, 0.88, 0.14)), "smooth"),
                        (11, P(hand("L", 0.10, 1.00, 0.18), hand("R", 0.08, 1.00, 0.16)), "smooth"), (14, KICK_HANDS, "smooth"),
                        (17, KICK_HANDS, "smooth"), (BFK, {}, "smooth")])
BK_LEFT = path([(1, (LF[0], LF[1], 0.0, 10 + RK_PIVOT, 0.0), "smooth"), (4, (LF[0], LF[1], 0.04, 40.0, 0.4), "smooth"),
                (9, (0.08, 0.24, 0.38, 10.0, -0.6), "smooth"), (13, (0.08, 0.24, 0.38, 10.0, -0.6), "smooth"),
                (16, (LF[0], LF[1], 0.05, 10.0, 0.1), "smooth"), (17, (LF[0], LF[1], 0.0, 10.0, 0.0), "smooth")])
BK_RIGHT = path([(1, RK_LAND, "smooth"), (10, RK_LAND, "smooth"), (12, (-0.32, 0.20, 0.40, -30, -0.4), "smooth"),
                 (14, (-0.08, 0.44, 0.84, 0, -0.9), "smooth"), (16, (0.26, 0.34, 0.56, 30, -0.6), "lin"),
                 (18, (0.00, -0.06, 0.10, -30, 0.0), "smooth"), (BFK, RF_G, "smooth")])


def butterfly_pose(f):
    p = dict(G)
    p.update(BK_BODY(f))
    p.update(BK_HANDS(f))
    th = 360.0 * phase(f, 1, 13)                 # a full turn to the LEFT, pivoting on the planted right foot
    rx, rz = pivot_root(BK_PIV, BK_PIV, th)
    jump = 0.26 * math.sin(math.pi * min(1.0, max(0.0, (f - 10) / 7.0)))
    p.update(root(rx, rz, th, up=jump))
    x, z, up, yaw, pitch = BK_LEFT(f)
    p.update(foot_at("L", x, z, up=up, yaw=yaw, pitch=pitch))
    x, z, up, yaw, pitch = BK_RIGHT(f)
    p.update(foot_at("R", x, z, up=up, yaw=yaw, pitch=pitch))
    return p


build("drill_butterfly_kick", per_frame(BFK, butterfly_pose),
      "Butterfly Kick (right leg): from the round kick's landing across the centre line the hero turns to the left (the opposite way from the spin kicks), chambers the left knee at the partner, jumps off the right foot and throws an inside kick with the right leg across at head height in the air; lands back in the guard facing the front", 14,
      extra={"startsFrom": "the end of drill_round_kick"})

# ================================================================== A3-A5: self-defense steps
# ---- Self-defense #3 (Jay, Dec 9): "the inside block is with the RIGHT hand and goes across the body; then the spin
# completes, and the back fist is thrown with the LEFT hand". The partner's right hook comes in at the hero's left.
# Inside block, right hand (Action Zone's inside block goes outside to inside): stepping the right foot across the
# centre line, the right fist starts up by the right ear and the forearm swings across the body to stop upright past
# the left cheek, meeting the hook; the hips turn with it, which starts the turn to the LEFT (the opposite way from
# the other spins). The lead fist drops to the chest.
IBR_FOOT = (0.03, 0.02, 15.0)                  # where the right foot steps across the centre line (x, z, yaw)
IBR_LOAD = g(body(0.07, 0.0, -38.0), hand("R", 0.22, 1.03, 0.06), elbows(r=(0.25, 0.1, -0.1)),
             foot_at("R", (RF[0] + IBR_FOOT[0]) / 2, (RF[1] + IBR_FOOT[1]) / 2, up=0.06, yaw=-10))
IBR_DONE = g(body(0.09, 0.03, 40.0), hand("R", -0.16, 1.00, 0.30), elbows(r=(0.0, -0.45, 0.2)), hand("L", 0.06, 0.84, 0.14),
             foot_at("R", IBR_FOOT[0], IBR_FOOT[1], yaw=IBR_FOOT[2]), foot_at("L", LF[0], LF[1], yaw=35))
strike("drill_inside_block_right", [(3, IBR_LOAD, "smooth"), (6, IBR_DONE, "snap"), (9, IBR_DONE, "smooth")],
       "Inside Block, right hand: stepping the right foot across the centre line, the right forearm swings from beside the right ear across the body to stop upright past the left cheek; the hips turn with it, starting the turn to the left", 6)

# Spin to the left (#3): from the block the hero keeps turning the same way, a full turn to the LEFT on the balls of
# the feet, eyes coming round over the left shoulder, the right foot stepping back to its guard spot as the turn
# finishes; it ends facing the front with the left shoulder forward and the left fist cocked by the right shoulder,
# elbow up, ready for the back fist.
BFL_ROLL = float(os.environ.get("BFL_ROLL", "90"))
BFL_LOAD = g(body(0.09, 0.0, -55.0), hand("L", -0.13, 0.93, 0.12), elbows((0.15, 0.35, -0.2)), hand("R", 0.03, 0.87, 0.14))
SPL_TUCK = g(body(0.09, 0.0, 10.0, look=25), hand("L", 0.00, 0.86, 0.12), hand("R", -0.02, 0.88, 0.14))
SPL_N = 14


def spin_left_pose(f):
    p = track([(1, IBR_DONE, "smooth"), (4, SPL_TUCK, "smooth"), (9, SPL_TUCK, "smooth"), (12, BFL_LOAD, "smooth"), (SPL_N, BFL_LOAD, "smooth")])(f)
    th = 360.0 * phase(f, 2, 12)
    rx, rz = pivot_root(PIV, PIV, th)
    p.update(root(rx, rz, th))
    lift = math.sin(math.pi * phase(f, 2, 12)) if 2 < f < 12 else 0.0
    back = phase(f, 6, 12)
    p.update(foot_at("L", LF[0], LF[1], yaw=mix(35.0, 10.0, phase(f, 8, 12)), pitch=0.35 * lift))
    p.update(foot_at("R", mix(IBR_FOOT[0], RF[0], back), mix(IBR_FOOT[1], RF[1], back), up=0.06 * math.sin(math.pi * back),
                     yaw=mix(IBR_FOOT[2], -40.0, back)))
    return p


build("drill_spin_left", per_frame(SPL_N, spin_left_pose),
      "Spin to the Left: from the right inside block the hero keeps turning the same way, a full turn to the left on the balls of the feet, eyes over the left shoulder, the right foot stepping back to the guard; ends facing the front with the left fist cocked by the right shoulder", 12,
      extra={"startsFrom": "the end of drill_inside_block_right"})

# Back fist, left hand (#3): the cocked left fist whips out, knuckles first, to face height as the left shoulder
# drives forward; it stops extended in front, the rear fist by the chin.
BFL_HIT = g(body(0.08, 0.03, -38.0), hand("L", 0.12, 0.99, 0.48), elbows((0.25, 0.35, -0.1)), hands(l_roll=BFL_ROLL), hand("R", 0.02, 0.87, 0.15))
BFL_DONE = P(BFL_HIT, hand("L", 0.12, 0.98, 0.45))
build("drill_back_fist_left", [(1, BFL_LOAD, "smooth"), (4, BFL_HIT, "snap"), (6, BFL_DONE, "smooth"), (8, BFL_DONE, "smooth")],
      "Back Fist, left hand: the cocked left fist whips out knuckles first to face height as the left shoulder drives forward, and stops extended in front", 4,
      extra={"startsFrom": "the end of drill_spin_left"})

PARRY_ROLL = float(os.environ.get("PARRY_ROLL", "60"))     # the parrying palm turned to face across the body
HIP_GUARD_R = hand("R", 0.02, 0.89, 0.13)
CHIN_L = hand("L", 0.03, 0.88, 0.16)


def turn_move(name, n, upper_keys, th_ab, note, impact, rfoot=None, extra=None):
    """A move with a full turn to the right pivoting on the front foot; upper_keys are full poses."""
    up = track(upper_keys)

    def pose(f):
        p = up(f)
        th = spin_th(f, *th_ab)
        rx, rz = pivot_root(PIV, PIV, th)
        p.update(root(rx, rz, th))
        lift = math.sin(math.pi * phase(f, th_ab[0], th_ab[1])) if th_ab[0] < f < th_ab[1] else 0.0
        p.update(foot_at("L", LF[0], LF[1], up=0.0, yaw=10, pitch=0.35 * lift))
        p.update(foot_at("R", RF[0], RF[1], up=0.05 * lift, yaw=-40))
        return p
    build(name, per_frame(n, pose), note, impact, extra=extra)


# Spin (#3, #13, #14): pivoting on the front foot the hero turns a full turn to the right, hands tucked in to the
# chest, eyes coming round over the right shoulder, and ends back in the guard facing the front.
SP_TUCK = g(body(0.09, 0.0, -10.0, look=-25), hand("L", -0.02, 0.86, 0.14), hand("R", 0.00, 0.84, 0.10))
turn_move("drill_spin", 12, [(1, G, "smooth"), (3, SP_TUCK, "smooth"), (10, SP_TUCK, "smooth"), (12, G, "smooth")], (2, 10),
          "Spin: on the balls of the feet the hero turns a full turn to the right, hands tucked in, eyes coming round over the shoulder, and ends back in the guard facing the front", 10)

# Spin elbow (#5): the same full turn, and as the body comes round the right elbow swings across at head height
# (the fist by the chest, elbow leading); it ends with the elbow out in front.
SE_LOAD = g(body(0.09, 0.0, -35.0, look=-25), hand("R", -0.10, 0.90, 0.06), elbows(r=(0.10, 0.25, -0.2)), CHIN_L)
SE_HIT = g(body(0.09, 0.05, 45.0), hand("R", -0.14, 0.84, 0.16), elbows(r=(0.05, 0.55, 1.4)), hand("L", 0.06, 0.86, 0.12))
turn_move("drill_spin_elbow", 13, [(1, G, "smooth"), (3, SE_LOAD, "smooth"), (8, SE_LOAD, "smooth"), (10, SE_HIT, "snap"), (13, SE_HIT, "smooth")], (2, 10),
          "Spin Elbow: on the balls of the feet the hero turns a full turn to the right and, as the body comes round, the right elbow swings across at head height, fist by the chest; it ends with the elbow out in front", 10)

# Parry (#1, #2, #15; Jay, Dec 9: "across the body, pushing the attacker's arm to the attacker's outside"). The
# partner jabs with its LEFT fist, whose outside is the hero's right, so the hero's LEFT (lead) open hand meets the jab
# in front of the face and sweeps it right across the body to the hero's right side, palm pushing; the rear fist
# stays up by the chin.
PA_MEET = g(body(0.07, 0.0, -20.0), hand("L", 0.08, 0.96, 0.36), hands(l_shape=OPEN, l_roll=PARRY_ROLL), elbows((0.05, -0.2, 0.1)))
PA_DONE = g(body(0.08, 0.0, -42.0), hand("L", -0.18, 0.94, 0.32), hands(l_shape=OPEN, l_roll=PARRY_ROLL), elbows((0.0, -0.3, 0.15)))
strike("drill_parry", [(3, PA_MEET, "smooth"), (6, PA_DONE, "snap"), (9, PA_DONE, "smooth")],
       "Parry: the lead (left) open hand meets the jab in front of the face and sweeps it across the body to the hero's right side, pushing the attacker's arm to the attacker's outside; the rear fist stays up by the chin", 6)

# Outside block (#1, #2, #4, #6-#9, #11, #12, #15): Action Zone's inside block goes outside to inside (Jay, Nov 21),
# so the outside block is the other way: the left forearm starts across the body by the right shoulder and swings
# out to stop upright at the left side, fist at head height; the rear fist stays up by the chin.
OB_LOAD = g(body(0.07, 0.0, -10.0), hand("L", -0.10, 0.84, 0.12), elbows((0.05, -0.1, 0.1)))
OB_DONE = g(body(0.07, 0.0, -35.0), hand("L", 0.26, 0.98, 0.26), elbows((0.25, -0.35, 0.25)))
strike("drill_outside_block", [(3, OB_LOAD, "smooth"), (6, OB_DONE, "snap"), (9, OB_DONE, "smooth")],
       "Outside Block (inside to outside): the left forearm starts across the body by the right shoulder and swings out to stop upright at the left side, fist at head height; the rear fist stays up by the chin", 6)

# Step to the side (#1, #2, #10, #15): the front foot steps out to the left at an angle and the back foot follows,
# so the hero is off the line, still in the guard and still facing forward.
SS = 0.32
SS_MID = g(body(0.05, 0.0, -25.0, side_tilt=-4), foot_at("L", LF[0] + SS * 0.9, LF[1] + 0.06, up=0.05, yaw=10), foot_at("R", RF[0] + 0.05, RF[1], yaw=-40), root(SS * 0.4, 0.02))
SS_DONE = P(G, root(SS, 0.04))
strike("drill_side_step", [(4, SS_MID, "smooth"), (8, SS_DONE, "smooth"), (10, SS_DONE, "smooth")],
       "Step to the Side: the front foot steps out to the left at an angle and the back foot follows, so the hero is off the line, still in the guard and facing forward", 8,
       extra=moved(0.04, -SS))


def two_punches(z, note_h):
    J1 = g(body(0.08, 0.02, -35.0), hand("L", 0.03, z, 0.47), hands(l_roll=0), hand("R", 0.02, 0.89, 0.13))
    J1b = g(body(0.08, 0.02, -20.0), hand("L", 0.05, 0.89, 0.24))
    C2 = g(body(0.09, 0.05, 20.0), hand("R", 0.01, z, 0.50), hand("L", 0.03, 0.88, 0.16))
    return [(3, J1, "snap"), (5, J1b, "smooth"), (7, C2, "snap"), (11, C2, "smooth")]


# Double punch (#1, #2, #15: "double punch to the head"): a quick lead (left) punch, then the rear (right) punch,
# both to head height; it ends with the right fist out.
strike("drill_double_punch", two_punches(0.97, "head"),
       "Double Punch: a quick left punch then a right punch, both to head height; ends with the right fist out", 7)
# Double punch low (#4: "double punch to the solar plexus"): the same two punches to the middle.
strike("drill_double_punch_low", two_punches(0.70, "solar plexus"),
       "Double Punch Low: a quick left punch then a right punch, both to the solar plexus; ends with the right fist out", 7)

# Double punch to the side (#1, #2; Jay, Dec 9: "to the side, kidneys and ribs, not the front"). After the parry has
# pushed the jab across and the hero has stepped off the line, the partner's side is in front of the hero, to the
# right: the hips drop a little and both punches go in low and angled to the right, the left fist to the ribs, then
# the right fist to the kidneys; it ends with the right fist out.
DPS_J1 = g(body(0.12, 0.03, -48.0), hand("L", -0.12, 0.74, 0.44), elbows((0.0, -0.3, 0.1)), hand("R", 0.02, 0.89, 0.13))
DPS_J1b = g(body(0.11, 0.02, -30.0), hand("L", 0.03, 0.88, 0.20))
DPS_C2 = g(body(0.13, 0.06, 5.0), hand("R", 0.10, 0.72, 0.46), elbows(r=(0.0, -0.3, 0.1)), hand("L", 0.03, 0.88, 0.16))
strike("drill_double_punch_side", [(3, DPS_J1, "snap"), (5, DPS_J1b, "smooth"), (7, DPS_C2, "snap"), (11, DPS_C2, "smooth")],
       "Double Punch to the Side: the hips drop a little and both punches go in low and angled to the right, at the attacker's side: the left fist to the ribs, then the right fist to the kidneys; ends with the right fist out", 7)

# Punch high (#4: "step and punch high to the face"): the front foot slides forward a short step and the rear (right)
# fist drives to face height as the hips turn square.
PH = 0.18
PH_DONE = g(body(0.09, 0.07, 22.0), hand("R", 0.01, 0.99, 0.52), CHIN_L, root(0.0, PH))
PH_MID = g(body(0.08, 0.02, -30.0), foot_at("L", LF[0], LF[1] + PH, up=0.04, yaw=10), root(0.0, PH * 0.3))
strike("drill_punch_high", [(4, PH_MID, "smooth"), (7, PH_DONE, "snap"), (10, PH_DONE, "smooth")],
       "Punch High: a short step forward and the right fist drives to face height as the hips turn square", 7,
       extra=moved(PH))

# ---- yellow belt (#6-#10). Paired with the partner's right hook, which comes in at the hero's left side.
# The block end pose (the left arm out at the side) is where the wrap starts.
WRAPPED_L = P(hand("L", 0.10, 0.80, 0.16), elbows((0.25, -0.2, -0.05)))     # the left arm clamped round the partner's arm

# Arm wrap (#6, #7): from the outside block the left arm circles over the top of the attacker's arm and down and
# under, clamping it against the hero's left side.
AW_OVER = P(OB_DONE, hand("L", 0.30, 1.00, 0.40), elbows((0.3, 0.1, 0.3)))
AW_UNDER = P(OB_DONE, hand("L", 0.28, 0.68, 0.34), elbows((0.3, -0.3, 0.1)))
AW_DONE = P(OB_DONE, body(0.08, 0.0, -30.0), WRAPPED_L)
build("drill_arm_wrap", [(1, OB_DONE, "smooth"), (4, AW_OVER, "smooth"), (7, AW_UNDER, "smooth"), (10, AW_DONE, "smooth"), (12, AW_DONE, "smooth")],
      "Arm Wrap: from the outside block the left arm circles over the top of the attacker's arm, down and under, and clamps it against the hero's left side", 10,
      extra={"startsFrom": "the end of drill_outside_block"})

# Chin strike (#6: "strike up under the chin to the bridge of the nose"): the left arm stays wrapped; the right palm
# heel drives up and forward from the chest to face height.
CS_LOAD = P(AW_DONE, hand("R", 0.02, 0.76, 0.16), hands(r_shape=OPEN, r_roll=-90))
CS_DONE = P(AW_DONE, body(0.09, 0.05, 10.0), hand("R", 0.01, 1.01, 0.42), hands(r_shape=OPEN, r_roll=-90), elbows(r=(0.0, -0.4, 0.2)))
build("drill_chin_strike", [(1, AW_DONE, "smooth"), (3, CS_LOAD, "smooth"), (6, CS_DONE, "snap"), (9, CS_DONE, "smooth")],
      "Chin Strike: the left arm stays wrapped; the right palm heel drives up from the chest, under the chin to the bridge of the nose", 6,
      extra={"startsFrom": "the end of drill_arm_wrap"})

# Hook punch (#6: "hook punch to the cheek"): the left arm stays wrapped; the right fist swings round in a flat arc,
# elbow up and bent, and lands in front at cheek height.
HK_LOAD = P(AW_DONE, body(0.08, 0.0, -38.0), hand("R", -0.30, 0.92, 0.12), elbows(r=(0.3, 0.3, -0.1)))
HK_DONE = P(AW_DONE, body(0.09, 0.03, 25.0), hand("R", -0.04, 0.97, 0.40), elbows(r=(0.45, 0.80, 0.30)))
build("drill_hook_punch", [(1, AW_DONE, "smooth"), (4, HK_LOAD, "smooth"), (6, HK_DONE, "snap"), (9, HK_DONE, "smooth")],
      "Hook Punch: the left arm stays wrapped; the right fist swings round in a flat arc, elbow up and bent, to the cheek", 6,
      extra={"startsFrom": "the end of drill_arm_wrap"})

# Elbow (#6: "bring the elbow back to strike the other side"): from the hook the right elbow swings back the other
# way at head height, the fist coming in by the chest, striking the other side of the face.
EL_DONE = P(AW_DONE, body(0.09, 0.05, 45.0), hand("R", -0.14, 0.84, 0.16), elbows(r=(0.05, 0.55, 1.4)))
build("drill_elbow", [(1, HK_DONE, "smooth"), (3, P(HK_DONE, hand("R", 0.05, 0.96, 0.30)), "smooth"), (6, EL_DONE, "snap"), (9, EL_DONE, "smooth")],
      "Elbow: from the hook the right elbow swings back the other way at head height, the fist coming in by the chest, striking the other side", 6,
      extra={"startsFrom": "the end of drill_hook_punch"})

# Palm heel (#7: "palm heel to the nose"): the left arm stays wrapped; the right open hand drives straight out at face
# height, wrist bent back, heel of the palm leading.
PHL_DONE = P(AW_DONE, body(0.09, 0.05, 20.0), hand("R", 0.01, 0.99, 0.48), hands(r_shape=OPEN, r_roll=-90), elbows(r=(0.0, -0.3, 0.0)))
build("drill_palm_heel", [(1, AW_DONE, "smooth"), (3, P(AW_DONE, hand("R", 0.02, 0.86, 0.10), hands(r_shape=OPEN, r_roll=-90)), "smooth"), (6, PHL_DONE, "snap"), (9, PHL_DONE, "smooth")],
      "Palm Heel: the left arm stays wrapped; the right open hand drives straight out to the nose, heel of the palm leading", 6,
      extra={"startsFrom": "the end of drill_arm_wrap"})


# Block and strike (#8 low, #9 high): a small step out to the left, the left outside block and the right strike land
# at the same moment.
def block_strike(z):
    load = g(body(0.07, 0.0, -10.0), hand("L", -0.10, 0.84, 0.12), elbows((0.05, -0.1, 0.1)), hand("R", 0.03, 0.80, 0.05), root(0.06, 0.0))
    done = g(body(0.09, 0.04, 5.0), hand("L", 0.26, 0.98, 0.26), elbows((0.25, -0.35, 0.25)), hand("R", 0.00, z, 0.50), root(0.12, 0.04),
             foot_at("L", LF[0] + 0.02, LF[1], yaw=10))
    return [(3, load, "smooth"), (6, done, "snap"), (9, done, "smooth")]


strike("drill_block_strike_low", block_strike(0.70),
       "Block and Strike Low: a small step out, and the left outside block and a right punch to the solar plexus land at the same moment", 6,
       extra=moved(0.04, -0.12))
strike("drill_block_strike_high", block_strike(0.99),
       "Block and Strike High: a small step out, and the left outside block and a right punch to the nose land at the same moment", 6,
       extra=moved(0.04, -0.12))

# Double knifehand block (#10): both hands open; the left knife hand blocks upright out at the left side at head
# height while the right knife hand comes across in front of the chest, palm up, backing it up.
KB_LOAD = g(body(0.07, 0.0, -5.0), hand("L", -0.08, 0.95, 0.06), hand("R", 0.20, 0.80, -0.02), hands(OPEN, OPEN, 0, 0))
KB_DONE = g(body(0.09, 0.0, -35.0), hand("L", 0.26, 1.00, 0.28), hand("R", -0.02, 0.76, 0.24), hands(OPEN, OPEN, 60, -90), elbows((0.25, -0.35, 0.25), (0.1, -0.2, 0.1)))
strike("drill_knifehand_block", [(3, KB_LOAD, "smooth"), (6, KB_DONE, "snap"), (9, KB_DONE, "smooth")],
       "Double Knifehand Block: both hands open; the left knife hand blocks upright at the left side at head height while the right knife hand comes across in front of the chest, palm up", 6)

# Grab the arm (#10: "grab the arm with the left hand"): from the knifehand block the left hand turns over, closes on
# the attacker's arm and pulls it down and in to the hero's left side; the right fist loads for the back fist.
GR_DONE = g(body(0.09, -0.02, -40.0), hand("L", 0.16, 0.74, 0.20), hands(l_roll=90), elbows((0.2, -0.3, -0.1)), hand("R", -0.06, 0.90, 0.12))
build("drill_grab", [(1, KB_DONE, "smooth"), (3, P(KB_DONE, hand("L", 0.28, 0.98, 0.34), hands(FIST, OPEN, 90, -90)), "smooth"), (7, GR_DONE, "smooth"), (10, GR_DONE, "smooth")],
      "Grab the Arm: from the knifehand block the left hand turns over, closes on the attacker's arm and pulls it down to the hero's left side; the right fist comes up ready for the back fist", 7,
      extra={"startsFrom": "the end of drill_knifehand_block"})

# ---- orange belt (#11-#15)
# Where the partner must be (tiles ahead of the hero's spot, in the hero's facing). Standing partners face the hero
# PARTNER_DISTANCE ahead. For the floor moves the game slides the hero (or the partner) so the partner's ribs, once
# partner_fall has finished, are FLOOR_RIBS ahead of the hero's spot.
PARTNER_DISTANCE = 0.9
FLOOR_RIBS = 0.52
PAIR_OSOTO = {"distance": PARTNER_DISTANCE, "note": "partner standing, facing the hero, after partner_hook_punch (its right foot stepped in); the hero's right leg reaps the partner's right leg"}
PAIR_FLOOR = {"ribsAhead": FLOOR_RIBS, "note": "partner lying on the back (the end of partner_fall); place it so its ribs are this many tiles ahead of the hero's spot"}
# Osotogari (#11, #12): from the block the hero steps in with the left foot beside the partner's right foot, the left
# hand holding the partner's right sleeve and the right hand on the partner's chest; the right leg swings forward past
# the partner's right leg and reaps back as the body tips forward, the hands driving the partner back and down. It
# ends with the reaping leg high behind and the body leaning forward.
OS_STEP = full(body(0.10, 0.16, -10.0, lean=6), foot_at("L", 0.24, 0.46, yaw=0), foot_at("R", RF[0], RF[1] + 0.04, yaw=-40),
               hand("L", 0.14, 0.95, 0.56), hand("R", 0.02, 1.00, 0.60), elbows((0.2, -0.3, 0.1), (0.1, -0.3, 0.1)))
OS_SWING = P(OS_STEP, body(0.08, 0.20, 15.0, lean=-4), foot_at("R", 0.04, 0.76, up=0.18, yaw=-10, pitch=-0.5))
OS_REAP = P(OS_STEP, body(0.10, 0.20, 25.0, lean=20), foot_at("R", 0.0, -0.06, up=0.40, yaw=-10, pitch=0.6),
            hand("L", 0.14, 0.72, 0.64), hand("R", 0.02, 0.70, 0.68))
OS_DONE = P(OS_REAP, body(0.11, 0.20, 22.0, lean=18), foot_at("R", 0.0, -0.02, up=0.30, yaw=-10, pitch=0.5),
            hand("L", 0.14, 0.62, 0.60), hand("R", 0.02, 0.60, 0.63))
build("drill_osotogari", [(1, OB_DONE, "smooth"), (4, OS_STEP, "smooth"), (8, OS_SWING, "smooth"), (11, OS_REAP, "snap"), (14, OS_DONE, "smooth"), (16, OS_DONE, "smooth")],
      "Osotogari: the hero steps in beside the partner, holding the sleeve and pushing the chest; the right leg swings past the partner's right leg and reaps back as the body tips forward; it ends with the leg high behind", 11,
      extra={"startsFrom": "the end of drill_outside_block",
             "partner": PAIR_OSOTO})

# Punch to the ribs (#11, #12): the partner is on the floor; the hero drops onto the right knee beside them, the
# left hand still holding the sleeve, and the right fist punches down to the ribs (stopping just short).
RP_DONE = full(body(0.33, 0.08, 15.0, lean=22), foot_at("L", 0.20, 0.30, yaw=0), foot_at("R", RF[0], RF[1] - 0.04, up=0.0, yaw=-40, pitch=0.9),
               hand("L", 0.16, 0.36, 0.48), hand("R", 0.00, 0.18, 0.52), elbows((0.2, -0.3, 0.1), (0.1, 0.1, 0.1)))
RP_LOAD = P(RP_DONE, hand("R", -0.08, 0.60, 0.30))
build("drill_rib_punch", [(1, OS_DONE, "smooth"), (5, RP_LOAD, "smooth"), (8, RP_DONE, "snap"), (11, RP_DONE, "smooth")],
      "Punch to the Ribs: the hero drops onto the right knee beside the partner on the floor, still holding the sleeve, and the right fist punches down to the ribs, stopping just short", 8,
      extra={"startsFrom": "the end of drill_osotogari", "partner": PAIR_FLOOR})

# Stomp (#12: "stomp to the ribs"): the hero stands, the right knee lifts high and the heel stamps down to the
# partner's ribs, stopping just short; it ends with the foot down there and the hands in the guard.
ST_UP = full(body(0.06, 0.04, -20.0, lean=4), foot_at("L", 0.20, 0.24, yaw=0), foot_at("R", -0.06, 0.24, up=0.40, yaw=-20, pitch=-0.2),
             hand("L", 0.07, 0.90, 0.30), hand("R", 0.02, 0.89, 0.16))
ST_DONE = P(ST_UP, body(0.12, 0.08, -15.0, lean=10), foot_at("R", -0.02, 0.52, up=0.14, yaw=-20, pitch=0.1))
build("drill_stomp", [(1, RP_DONE, "smooth"), (6, ST_UP, "smooth"), (9, ST_DONE, "snap"), (12, ST_DONE, "smooth")],
      "Stomp: the hero stands, the right knee lifts high and the heel stamps down to the partner's ribs, stopping just short", 9,
      extra={"startsFrom": "the end of drill_rib_punch", "partner": PAIR_FLOOR})

# Jump to a fighting stance (#13, #14): from a relaxed natural stance (feet apart, hands down) the hero springs back
# off the line and lands in the guard, hands up.
NATURAL = full(body(0.01, 0.0, 0.0), foot("L", 0.13, 0.0, turn_out=12), foot("R", 0.13, 0.0, turn_out=12),
               hand("L", 0.20, 0.53, 0.02), hand("R", 0.20, 0.53, 0.02))
FS_BACK = 0.22
FS_CROUCH = P(NATURAL, body(0.10, 0.0, -5.0), hand("L", 0.10, 0.75, 0.15), hand("R", 0.08, 0.74, 0.10))
FS_AIR = P(G, body(0.02, 0.0, -20.0), root(0.0, -FS_BACK * 0.6, up=0.14), foot_at("L", LF[0], LF[1] - 0.05, up=0.05, yaw=10, pitch=0.3), foot_at("R", RF[0], RF[1] + 0.05, up=0.06, yaw=-40, pitch=0.3))
FS_LAND = P(G, body(0.12, 0.0, -25.0), root(0.0, -FS_BACK))
FS_DONE = P(G, root(0.0, -FS_BACK))
build("drill_fighting_stance", [(1, NATURAL, "smooth"), (4, FS_CROUCH, "smooth"), (7, FS_AIR, "smooth"), (10, FS_LAND, "smooth"), (13, FS_DONE, "smooth")],
      "Jump to a Fighting Stance: from a relaxed natural stance the hero springs back off the line and lands in the guard, hands up", 10,
      extra=moved(-FS_BACK))

# ================================================================== A6: the training partner
# The same model with a partner look (the game picks another gi colour, hair and face). The partner faces the hero
# PARTNER_DISTANCE tiles away and starts each move from the same guard. Attacks are slow (a long, clear wind-up, then
# a slow reach), stop short of the hero, and hold the reached pose (the game pauses there for the student's taps).
# Reactions are small and friendly: nobody is hurt. Partner moves are real renders, never mirrored.
def partner(name, keys, note, impact, extra=None, hold=True):
    x = {"side": "the partner's own left foot forward (a real render)", "partner": {"distance": PARTNER_DISTANCE}}
    x.update(extra or {})
    build(name, keys, note, impact, extra=x, hold=hold)


PG = G
# Jab (#1, #2, #15): a slow left jab at face height that stops short.
PJ_WIND = g(body(0.08, -0.02, -32.0), hand("L", 0.09, 0.88, 0.20), hand("R", 0.02, 0.90, 0.10))
PJ_DONE = g(body(0.08, 0.06, -42.0), hand("L", 0.03, 0.95, 0.50), hand("R", 0.02, 0.90, 0.12))
partner("partner_jab", [(1, PG, "smooth"), (8, PJ_WIND, "smooth"), (16, PJ_DONE, "smooth"), (20, PJ_DONE, "smooth")],
        "Partner Jab: a slow left jab at face height that stops short; holds there", 16)

# Hook punch (#3, #5-#12): the right foot steps in, the right fist winds back wide by the shoulder, then swings round
# slowly in a wide flat arc at head height (towards the hero's left side) and stops short; holds there.
PH_STEP = P(foot_at("R", -0.12, 0.14, yaw=-15), foot_at("L", 0.12, 0.02, yaw=25))
PH_WIND = g(PH_STEP, body(0.09, 0.04, -40.0), hand("R", -0.36, 0.94, -0.06), elbows(r=(0.35, 0.6, -0.2)), hand("L", 0.06, 0.88, 0.20))
PH_DONE = g(PH_STEP, body(0.09, 0.10, 32.0), hand("R", -0.12, 0.96, 0.47), elbows(r=(0.45, 0.75, 0.2)), hand("L", 0.06, 0.86, 0.16))
partner("partner_hook_punch", [(1, PG, "smooth"), (10, PH_WIND, "smooth"), (19, PH_DONE, "smooth"), (24, PH_DONE, "smooth")],
        "Partner Hook Punch: the right foot steps in, the right fist winds back wide, then swings round slowly in a wide arc at head height and stops short; holds there", 19)

# Reach for the throat (#4): the right foot steps in and the right open hand reaches straight out at throat height,
# slowly, and stops short; holds there.
PR_WIND = g(PH_STEP, body(0.08, 0.02, -30.0), hand("R", 0.04, 0.84, 0.05), hands(r_shape=OPEN, r_roll=0))
PR_DONE = g(PH_STEP, body(0.08, 0.10, 32.0), hand("R", 0.02, 0.86, 0.52), hands(r_shape=OPEN, r_roll=-90), hand("L", 0.06, 0.82, 0.12))
partner("partner_reach", [(1, PG, "smooth"), (8, PR_WIND, "smooth"), (17, PR_DONE, "smooth"), (21, PR_DONE, "smooth")],
        "Partner Reach: the right foot steps in and the right open hand reaches slowly straight out at throat height and stops short; holds there", 17)

# Stick swing (#13, #14): a padded training stick in the right hand. The stick comes up by the right shoulder, then
# swings slowly down and across in front (right high to left low), and stops low on the far side, well short of the
# hero; holds there. The stick is its own layer, prop-stick (untinted), drawn only in this animation.
STK = {("stick", "scale"): (1.0, 1.0, 1.0)}
PS_HOLD = g(STK, hand("R", 0.10, 0.80, 0.18), hands(r_roll=0))
PS_WIND = g(STK, PH_STEP, body(0.08, 0.0, -45.0), hand("R", 0.10, 1.12, -0.02), elbows(r=(0.3, 0.6, -0.2)), hands(r_roll=0))
PS_MID = g(STK, PH_STEP, body(0.09, 0.04, 0.0), hand("R", 0.02, 0.88, 0.20), elbows(r=(0.2, 0.3, 0.3)), hands(r_roll=-55))
PS_DONE = g(STK, PH_STEP, body(0.10, 0.04, 30.0), hand("R", -0.16, 0.64, 0.16), elbows(r=(0.1, 0.0, 0.3)), hands(r_roll=-75), hand("L", 0.06, 0.86, 0.14))
partner("partner_stick_swing", [(1, PS_HOLD, "smooth"), (4, PS_HOLD, "smooth"), (12, PS_WIND, "smooth"), (18, PS_MID, "smooth"), (23, PS_DONE, "smooth"), (27, PS_DONE, "smooth")],
        "Partner Stick Swing: a padded training stick comes up by the right shoulder, then swings slowly down and across in front and stops low on the far side, short of the hero; holds there", 18,
        extra={"props": ["prop-stick"]})

# Low kick (kata Make it real): the right knee lifts and the foot pushes slowly out low towards the hero's shin and
# stops short; holds there.
PL_KNEE = g(body(0.06, 0.0, -15.0), foot_at("R", -0.08, 0.05, up=0.20, yaw=-10, pitch=-0.3), hand("L", 0.10, 0.88, 0.20), hand("R", 0.12, 0.80, 0.02))
PL_DONE = g(body(0.06, -0.03, -10.0, lean=-4), foot_at("R", -0.06, 0.40, up=0.10, yaw=-10, pitch=-0.5), hand("L", 0.10, 0.88, 0.20), hand("R", 0.12, 0.80, 0.02))
partner("partner_low_kick", [(1, PG, "smooth"), (8, PL_KNEE, "smooth"), (15, PL_DONE, "smooth"), (19, PL_DONE, "smooth")],
        "Partner Low Kick: the right knee lifts and the foot pushes slowly out low towards the shin and stops short; holds there", 15)

# Overhead strike (kata Make it real, answered by a high block): the right fist rises high above the head, then comes
# slowly down in front and stops above head height, short of the hero; holds there.
PO_WIND = g(PH_STEP, body(0.06, 0.0, -20.0, lean=-4), hand("R", 0.06, 1.24, 0.04), elbows(r=(0.2, 0.9, 0.0)), hand("L", 0.06, 0.86, 0.16))
PO_DONE = g(PH_STEP, body(0.09, 0.07, 15.0, lean=8), hand("R", 0.00, 1.06, 0.46), elbows(r=(0.2, 0.6, 0.3)), hand("L", 0.06, 0.84, 0.14))
partner("partner_overhead", [(1, PG, "smooth"), (10, PO_WIND, "smooth"), (18, PO_DONE, "smooth"), (22, PO_DONE, "smooth")],
        "Partner Overhead Strike: the right fist rises high above the head, then comes slowly down in front and stops short; holds there", 18)

# Flinch: a small jolt back, shoulders up and hands in by the face, then back to the guard.
PF = g(body(0.09, -0.05, -20.0, lean=-10, look=0), hand("L", 0.04, 0.95, 0.12), hand("R", 0.03, 0.95, 0.08))
partner("partner_flinch", [(1, PG, "smooth"), (3, PF, "snap"), (6, PF, "smooth"), (12, PG, "smooth")],
        "Partner Flinch: a small jolt back, hands in by the face, then back to the guard", 3)

# Stagger: a bigger push back: the body rocks back, the front foot hops back and the arms swing out for balance, then
# the partner steps back in to the guard on the same spot.
PST_BACK = g(body(0.05, -0.10, -15.0, lean=-14), root(0.0, -0.10), foot_at("L", LF[0], LF[1] - 0.06, up=0.06, yaw=10),
             hand("L", 0.28, 0.85, 0.10), hand("R", 0.28, 0.82, 0.02), elbows((0.2, 0.3, 0.0), (0.2, 0.3, 0.0)))
PST_LAND = g(body(0.10, -0.04, -20.0, lean=-4), root(0.0, -0.12), hand("L", 0.15, 0.85, 0.18), hand("R", 0.12, 0.84, 0.08))
partner("partner_stagger", [(1, PG, "smooth"), (4, PST_BACK, "snap"), (9, PST_LAND, "smooth"), (13, PST_LAND, "smooth"), (18, PG, "smooth")],
        "Partner Stagger: a bigger rock back, the front foot hops back and the arms swing out for balance, then the partner steps back in to the guard", 4)


# Fall (a throw: #11, #12): a soft backward breakfall. The partner tips back, sits down low over the heels, rolls back
# onto the back with the chin tucked, and both arms slap the mat out at the sides; holds lying there, feet towards the
# hero. Getting up (partner_get_up) then returns to the guard on the same spot.
FALL_N = 22
LIE_ROOT_Z = 0.55                   # lying: the feet end this far ahead of the partner's spot (towards the hero)
LIE = full(body(0.05, 0.0, 0.0, lean=-6), foot_at("L", 0.12, 0.06, yaw=10, pitch=-0.4), foot_at("R", -0.12, 0.06, yaw=-10, pitch=-0.4),
           hand("L", 0.42, 0.70, -0.10), hand("R", 0.42, 0.70, -0.10), hands(OPEN, OPEN, 0, 0), elbows((0.3, 0.0, -0.3), (0.3, 0.0, -0.3)))
SIT = full(body(0.36, -0.04, -5.0, lean=25), foot_at("L", 0.12, 0.16, yaw=10), foot_at("R", -0.12, 0.16, yaw=-10),
           hand("L", 0.12, 0.70, 0.30), hand("R", 0.12, 0.70, 0.30), elbows((0.2, 0.0, 0.2), (0.2, 0.0, 0.2)))
TIP = g(body(0.06, -0.06, -10.0, lean=-12), hand("L", 0.20, 0.95, 0.20), hand("R", 0.20, 0.95, 0.16), elbows((0.2, 0.3, 0.0), (0.2, 0.3, 0.0)))
FALL_UP = track([(1, G, "smooth"), (4, TIP, "smooth"), (9, SIT, "smooth"), (15, P(SIT, body(0.20, 0.0, 0.0, lean=-10), hand("L", 0.30, 0.80, 0.10), hand("R", 0.30, 0.80, 0.10)), "smooth"),
                 (18, LIE, "smooth"), (FALL_N, LIE, "smooth")])


def fall_root(f):
    t = phase(f, 9, 18)                     # the roll back: the root pivots from the feet to lying flat
    pitch = -88.0 * t
    # sitting: the hips are over the heels; as the body rolls back the feet swing forward and the back meets the mat
    z = (LIE_ROOT_Z) * t
    up = 0.11 * t
    return root(0.0, z, 0.0, up=up, pitch=pitch)


def fall_pose(f):
    p = FALL_UP(f)
    p.update(fall_root(f))
    return p


partner("partner_fall", per_frame(FALL_N, fall_pose),
        "Partner Fall: a soft backward breakfall: tip back, sit down low, roll onto the back with the chin tucked and slap the mat with both arms; holds lying, feet towards the hero", 18,
        extra={"lying": {"feetAhead": LIE_ROOT_Z, "note": "tiles ahead of the partner's spot (towards the hero) where its feet end; its ribs lie about 0.2 tiles behind the spot"}})

GETUP_N = 24
KNEEL = full(body(0.34, 0.02, -10.0, lean=20), foot_at("L", 0.12, 0.18, yaw=10), foot_at("R", -0.14, -0.10, yaw=-30, pitch=0.6),
             hand("L", 0.15, 0.62, 0.30), hand("R", 0.20, 0.45, 0.10), elbows((0.2, 0.0, 0.2), (0.2, 0.0, 0.2)))
GU = track([(1, LIE, "smooth"), (6, P(SIT, hand("L", 0.30, 0.45, -0.10), hand("R", 0.30, 0.45, -0.10), hands(OPEN, OPEN, 0, 0)), "smooth"),
            (12, KNEEL, "smooth"), (18, P(G, body(0.16, 0.0, -20.0, lean=8)), "smooth"), (GETUP_N, G, "smooth")])


def getup_pose(f):
    p = GU(f)
    t = 1.0 - phase(f, 1, 7)
    p.update(root(0.0, LIE_ROOT_Z * t, 0.0, up=0.11 * t, pitch=-88.0 * t))
    return p


partner("partner_get_up", per_frame(GETUP_N, getup_pose),
        "Partner Get Up: from lying on the back the partner sits up, pushes off the mat onto one knee, stands and comes back to the guard on the same spot", 24,
        extra={"startsFrom": "the end of partner_fall"})

# ================================================================== save
for name in ("idle",):
    if name in bpy.data.actions:
        rig.animation_data.action = bpy.data.actions[name]
rb = rig.pose.bones["root"]
rb.location = (0.0, 0.0, 0.0)
rb.rotation_euler = (0.0, 0.0, 0.0)
if "stick" in rig.pose.bones:
    rig.pose.bones["stick"].scale = (0.0, 0.0, 0.0)
os.makedirs(os.path.dirname(os.path.abspath(SAVE)), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=SAVE, copy=True)
print("SAVED", SAVE)
