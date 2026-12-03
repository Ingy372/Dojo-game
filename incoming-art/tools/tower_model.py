"""Dojo Ascent - the Tower the students climb, as one shared model (Claude Code, Dec 3 2026; Jay: "the image for the
spire itself needs to be redone ... looks too flat and lifeless").

Same identity as the town's Tower (lavender stone tiers, gold bands, warm windows, a big door and the light at the
top) but built like real architecture: an octagonal stone body with corner pillars and block courses, a flared
pagoda roof with upturned gold tips and little bells on every tier, arched lit windows, red banners by the door, a
stepped plinth with stairs and stone lanterns, and the light held in a gold cage on a spire.

Used by every picture of the Tower so they all match (the title screen now; the town and the intro next):

    from tower_model import build_tower
    parts = build_tower(add, center=(x, y, z), s=1.0)

`add(name, bm, hex, outline=True, glow=False)` is the caller's mesh helper (it owns materials, outlines and layers).
Names given to glowing parts start with "glow_" (windows, door light, lantern panes, the light itself), so a caller
can render them on their own for a pulsing light layer. Ground under the Tower is the caller's job.
The front of the Tower faces -Y (towards the camera in both the town and the title).
"""
import math
from toon_kit import tube, box, ellipsoid

STONE = ("#a7afd6", "#b6bde0")      # the town Tower's lavender, alternating tiers
STONE_DK = "#8389b8"                # corner pillars and block courses
STONE_LT = "#cdd1ea"                # sills and caps
PLINTH = ("#b9b4c8", "#cfc8ba", "#a9a4bc")
ROOF = "#4f5d8f"
ROOF_DK = "#3d4775"
GOLD = "#d9a441"
GOLD_LT = "#f2c96a"
WOOD = "#4a3020"
RED = "#c23b30"
WARM = "#ffe39a"
LIGHT = "#fff3c4"


def _oct_pts(r, a0=math.pi / 8):
    """The 8 corners of an octagon of 'radius' r (corner distance), flat side facing -Y."""
    return [(r * math.cos(a0 + k * math.pi / 4), r * math.sin(a0 + k * math.pi / 4)) for k in range(8)]


def build_tower(add, center=(0.0, 0.0, 0.0), s=1.0, tiers=5):
    cx, cy, cz = center
    P = lambda x, y, z: (cx + x * s, cy + y * s, cz + z * s)
    out = {}

    # --- plinth: three octagonal steps, stairs up the front, a stone lantern each side
    z = 0.0
    for k, (r, h) in enumerate(((5.0, 0.32), (4.55, 0.32), (4.1, 0.36))):
        add(f"plinth{k}", tube(P(0, 0, z), P(0, 0, z + h), r * s, r * s, segs=8), PLINTH[k])
        add(f"plinthcap{k}", tube(P(0, 0, z + h - 0.05), P(0, 0, z + h + 0.02), (r + 0.06) * s, (r + 0.06) * s, segs=8), STONE_LT, False)
        z += h
    base_z = z
    for k in range(6):   # stairs out of the front face
        add(f"stair{k}", box(P(0, -4.0 - (5 - k) * 0.32, (k + 0.5) * base_z / 6), (2.2 * s, 0.36 * s, base_z / 6 * s)), PLINTH[k % 2])
    for side in (-1, 1):
        lx = side * 2.6
        add(f"lanbase{side}", box(P(lx, -4.65, 0.18), (0.6 * s, 0.6 * s, 0.36 * s)), PLINTH[2])
        add(f"lanpost{side}", tube(P(lx, -4.65, 0.36), P(lx, -4.65, 1.05), 0.14 * s, 0.12 * s, segs=8), PLINTH[0])
        add(f"lanbox{side}", box(P(lx, -4.65, 1.3), (0.5 * s, 0.5 * s, 0.46 * s)), PLINTH[1])
        add(f"glow_lan{side}", box(P(lx, -4.92, 1.3), (0.3 * s, 0.04 * s, 0.28 * s)), WARM, False, True)
        add(f"lanroof{side}", tube(P(lx, -4.65, 1.53), P(lx, -4.65, 1.85), 0.48 * s, 0.05 * s, segs=4), ROOF)

    # --- the tiers
    r = 3.45
    for t in range(tiers):
        h = 2.75 - t * 0.22
        r_top = r * 0.93
        col = STONE[t % 2]
        add(f"tier{t}", tube(P(0, 0, z), P(0, 0, z + h), r * s, r_top * s, segs=8), col)
        # block courses: thin darker rings that read as stone layers
        for j in range(1, 4):
            zz = z + h * j / 4.2
            rr = r + (r_top - r) * (j / 4.2)
            add(f"course{t}{j}", tube(P(0, 0, zz - 0.035), P(0, 0, zz + 0.035), (rr + 0.025) * s, (rr + 0.025) * s, segs=8), STONE_DK, False)
        # corner pillars
        for k, (px, py) in enumerate(_oct_pts(1.0)):
            add(f"pillar{t}{k}", tube(P(px * (r + 0.02), py * (r + 0.02), z), P(px * (r_top + 0.02), py * (r_top + 0.02), z + h), 0.17 * s, 0.15 * s, segs=6), STONE_DK, False)
        # windows on the three faces that look towards the camera (arched, lit, with a sill)
        faces = (-math.pi / 2, -math.pi / 2 - math.pi / 4, -math.pi / 2 + math.pi / 4)
        for k, a in enumerate(faces if t > 0 else faces[1:]):
            apothem = (r + r_top) / 2 * math.cos(math.pi / 8)
            wx, wy = math.cos(a) * apothem, math.sin(a) * apothem
            wz = z + h * 0.5
            rot = (0, 0, math.degrees(a) + 90)
            ww, wh = 0.62 - t * 0.04, 1.05 - t * 0.08
            out_n = lambda d: (wx + math.cos(a) * d, wy + math.sin(a) * d)
            fx_, fy_ = out_n(0.0)
            add(f"winframe{t}{k}", box(P(fx_, fy_, wz), (ww * 1.35 * s, 0.14 * s, wh * 1.22 * s), rot), STONE_DK)
            gx, gy = out_n(0.085)
            add(f"glow_win{t}{k}", box(P(gx, gy, wz - 0.05), (ww * s, 0.03 * s, wh * s), rot), WARM, False, True)
            add(f"glow_winarch{t}{k}", ellipsoid(P(gx, gy, wz + wh / 2 - 0.05), (ww / 2 * s, 0.015 * s, ww / 2 * s), rot, segs=12, rings=6), WARM, False, True)
            mx, my = out_n(0.1)
            add(f"winbar{t}{k}", box(P(mx, my, wz), (0.05 * s, 0.02 * s, wh * s), rot), STONE_DK, False)
            sx_, sy_ = out_n(0.12)
            add(f"winsill{t}{k}", box(P(sx_, sy_, wz - wh / 2 - 0.12), (ww * 1.55 * s, 0.24 * s, 0.1 * s), rot), STONE_LT)
        if t == 0:   # the big arched door with a gold rim and light spilling out
            apothem = (r + r_top) / 2 * math.cos(math.pi / 8)
            dz = z + 1.05
            add("doorrim", box(P(0, -apothem - 0.02, dz), (1.75 * s, 0.1 * s, 2.15 * s)), GOLD)
            add("doorrimarch", ellipsoid(P(0, -apothem - 0.02, dz + 1.05), (0.88 * s, 0.09 * s, 0.6 * s), segs=16, rings=6), GOLD)
            add("door", box(P(0, -apothem - 0.08, dz - 0.05), (1.4 * s, 0.08 * s, 2.0 * s)), WOOD)
            add("doorarch", ellipsoid(P(0, -apothem - 0.08, dz + 0.95), (0.7 * s, 0.07 * s, 0.48 * s), segs=16, rings=6), WOOD, False)
            add("doorseam", box(P(0, -apothem - 0.13, dz + 0.1), (0.05 * s, 0.03 * s, 2.0 * s)), "#2e1d12", False)
            for side in (-1, 1):
                add(f"doorring{side}", ellipsoid(P(side * 0.2, -apothem - 0.14, dz + 0.2), (0.09 * s, 0.03 * s, 0.09 * s), segs=10, rings=5), GOLD_LT, False)
            add("glow_doorgap", box(P(0, -apothem - 0.14, z + 0.06), (1.3 * s, 0.03 * s, 0.08 * s)), WARM, False, True)
            # red banners with a gold crest, hanging by the door
            for side in (-1, 1):
                bx = side * 1.55
                add(f"banner{side}", box(P(bx, -apothem - 0.16, z + 1.6), (0.62 * s, 0.05 * s, 2.3 * s)), RED)
                add(f"bannerpole{side}", tube(P(bx - 0.42, -apothem - 0.2, z + 2.78), P(bx + 0.42, -apothem - 0.2, z + 2.78), 0.05 * s, 0.05 * s, segs=6), GOLD)
                add(f"bannercrest{side}", ellipsoid(P(bx, -apothem - 0.2, z + 2.0), (0.2 * s, 0.03 * s, 0.2 * s), segs=12, rings=4), GOLD_LT, False)
                add(f"bannertail{side}", tube(P(bx, -apothem - 0.16, z + 0.46), P(bx, -apothem - 0.16, z + 0.2), 0.3 * s, 0.02 * s, segs=3, sy=0.15), RED, False)
        z += h
        # the flared pagoda roof over this tier
        r_next = r * 0.875
        eave = r_top + 1.35 - t * 0.1
        # the underside of the eaves (seen from below): dark wood rafters, then a gold rim and the slate roof
        add(f"soffit{t}", tube(P(0, 0, z - 0.32), P(0, 0, z + 0.02), r_top * 1.01 * s, eave * s, segs=8), "#6a3f2c", False)
        for k, (px, py) in enumerate(_oct_pts(1.0)):
            if py < 0.3:
                add(f"bracket{t}{k}", box(P(px * (r_top + 0.3), py * (r_top + 0.3), z - 0.18), (0.22 * s, 0.22 * s, 0.26 * s), (0, 0, math.degrees(math.atan2(py, px)))), "#8a3a2c", False)
        add(f"eave{t}", tube(P(0, 0, z - 0.02), P(0, 0, z + 0.16), (eave + 0.06) * s, (eave + 0.06) * s, segs=8), GOLD)
        add(f"roof{t}", tube(P(0, 0, z + 0.14), P(0, 0, z + 0.62), eave * s, (r_next * 1.18) * s, segs=8), ROOF)
        add(f"roof2{t}", tube(P(0, 0, z + 0.6), P(0, 0, z + 0.95), (r_next * 1.18) * s, (r_next * 0.9) * s, segs=8), ROOF)
        add(f"roofridge{t}", tube(P(0, 0, z + 0.88), P(0, 0, z + 1.0), (r_next * 0.95) * s, (r_next * 0.9) * s, segs=8), ROOF_DK, False)
        for k, (px, py) in enumerate(_oct_pts(1.0)):
            ex, ey = px * (eave + 0.02), py * (eave + 0.02)
            add(f"tip{t}{k}", tube(P(ex, ey, z + 0.08), P(px * (eave + 0.32), py * (eave + 0.32), z + 0.42), 0.11 * s, 0.025 * s, segs=5), GOLD_LT)
            if py < 0.2:   # little bells under the corners that face the camera
                add(f"bell{t}{k}", ellipsoid(P(px * (eave - 0.05), py * (eave - 0.05), z - 0.28), (0.1 * s, 0.1 * s, 0.14 * s), segs=10, rings=6), GOLD)
                add(f"bellcord{t}{k}", tube(P(px * (eave - 0.05), py * (eave - 0.05), z - 0.14), P(px * (eave - 0.05), py * (eave - 0.05), z + 0.02), 0.015 * s, 0.015 * s, segs=4), GOLD, False)
        z += 1.0
        r = r_next

    # --- the spire and the light in its gold cage
    add("spirebase", tube(P(0, 0, z), P(0, 0, z + 0.5), (r * 0.7) * s, (r * 0.55) * s, segs=8), STONE[1])
    z += 0.5
    add("spire", tube(P(0, 0, z), P(0, 0, z + 1.6), (r * 0.62) * s, 0.12 * s, segs=8), ROOF)
    add("spirering", tube(P(0, 0, z + 0.05), P(0, 0, z + 0.2), (r * 0.66) * s, (r * 0.64) * s, segs=8), GOLD)
    z += 1.6
    oz = z + 0.9
    for k in range(6):   # the cage: six gold ribs around the light
        a = k * math.pi / 3
        add(f"cage{k}", tube(P(0.0, 0.0, z), P(math.cos(a) * 0.78, math.sin(a) * 0.78, oz), 0.05 * s, 0.05 * s, segs=5), GOLD)
        add(f"cagetop{k}", tube(P(math.cos(a) * 0.78, math.sin(a) * 0.78, oz), P(0.0, 0.0, oz + 1.0), 0.05 * s, 0.04 * s, segs=5), GOLD)
    add("cagecap", ellipsoid(P(0, 0, oz + 1.05), (0.16 * s, 0.16 * s, 0.22 * s), segs=10, rings=6), GOLD_LT)
    add("glow_light", ellipsoid(P(0, 0, oz), (0.55 * s, 0.55 * s, 0.62 * s), segs=20, rings=12), LIGHT, False, True)
    out["light"] = P(0, 0, oz)
    out["door"] = P(0, -3.0, 0)
    out["top"] = P(0, 0, oz + 1.3)
    return out
