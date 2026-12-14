"""
Dojo Ascent - B13 Sensei portrait badge (Claude Code, Dec 12, 2026).

Renders a head-and-shoulders close-up of the Sensei the game already uses (Jay's staff model,
incoming-art/claude-staff/source/staff_jay.blend, pack 'staff-jay'), plus the medallion back and the gold rim, as
three separate transparent passes. make_badge.py stacks them (back, portrait cut to a circle, rim) into the badge.
Frames 1-12 of the model's own npc_idle action (slow breathing) give the idle loop. The model itself is not changed
(nothing is saved).

    blender -b incoming-art/claude-staff/source/staff_jay.blend -P render_badge.py -- --out <abs>/incoming-art/claude-townlife-b13/source/parts
"""
import bpy, bmesh, math, sys, os, argparse
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from toon_kit import toon_material, outline_material, add_hull

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--size", type=int, default=256)
ap.add_argument("--samples", type=int, default=32); A = ap.parse_args(argv)
os.makedirs(A.out, exist_ok=True)
sc = bpy.context.scene
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = A.samples; sc.cycles.use_denoising = False
r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
r.resolution_x = r.resolution_y = A.size; r.resolution_percentage = 100

rig = bpy.data.objects["MartialArtistRig"]
rig.animation_data.action = bpy.data.actions["npc_idle"]

# camera: straight on, looking a little down at the face, framing head and shoulders
ORTHO, CZ, TILT = 1.0, 1.335, 6.0
cd = bpy.data.cameras.new("BadgeCam"); cd.type = "ORTHO"; cd.ortho_scale = ORTHO; cd.clip_end = 50
cam = bpy.data.objects.new("BadgeCam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_euler = (math.radians(90 - TILT), 0, 0)
d = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
cam.location = Vector((0, 0, CZ)) - d * 6

# medallion parts, parented to the camera so they always face it
coll_b = bpy.data.collections.new("BADGE_BACK"); sc.collection.children.link(coll_b)
coll_r = bpy.data.collections.new("BADGE_RIM"); sc.collection.children.link(coll_r)
OUT = outline_material()
R = ORTHO / 2 * 0.9
def cam_obj(name, bm, mat, coll, z, outline=0.0):
    bmesh.ops.translate(bm, vec=(0, 0, -z), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.parent = cam
    if outline:
        h = add_hull(ob, coll, OUT, outline); h.parent = cam; h.matrix_world = ob.matrix_world.copy()
    return ob
def disc(rad, depth, segs=96):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rad, radius2=rad, depth=depth); return bm
def ring(rad, tr, segs=96, ts=16):
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; c = Vector((math.cos(a) * rad, math.sin(a) * rad, 0)); n = Vector((math.cos(a), math.sin(a), 0))
        rings.append([bm.verts.new(c + (n * math.cos(2 * math.pi * k / ts) + Vector((0, 0, 1)) * math.sin(2 * math.pi * k / ts)) * tr) for k in range(ts)])
    for i in range(segs):
        for k in range(ts):
            bm.faces.new([rings[i][k], rings[(i + 1) % segs][k], rings[(i + 1) % segs][(k + 1) % ts], rings[i][(k + 1) % ts]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
cam_obj("back", disc(R, 0.02), toon_material("BackBlue", "#3f6fb0"), coll_b, 9.0)
cam_obj("back2", disc(R * 0.86, 0.02), toon_material("BackBlue2", "#5b8fd1", 1.0, 1.0), coll_b, 8.98)
cam_obj("rim", ring(R - 0.022, 0.03), toon_material("RimGold", "#f4c247"), coll_r, 2.0, outline=0.006)
cam_obj("rim2", ring(R - 0.058, 0.009, ts=10), toon_material("RimGoldD", "#c98f2a", 1.0, 1.0), coll_r, 2.0)

vl = sc.view_layers[0]
def show(names):
    for lc in vl.layer_collection.children:
        lc.exclude = False
        lc.collection.hide_render = lc.name not in names
def render(path):
    r.filepath = path; bpy.ops.render.render(write_still=True)

sc.frame_set(1)
show({"BADGE_BACK", "RIG"}); render(os.path.join(A.out, "back.png"))
show({"BADGE_RIM", "RIG"}); render(os.path.join(A.out, "rim.png"))
show({"L_staff", "RIG"})
for f in range(1, 13):
    sc.frame_set(f); render(os.path.join(A.out, f"portrait_{f:02d}.png"))
print("BADGE_PARTS_DONE", A.out, "R_px", R / ORTHO * A.size)
