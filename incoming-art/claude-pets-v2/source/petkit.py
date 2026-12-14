"""
Dojo Ascent - pets v2 (Claude Code, Dec 13, 2026): shared kit for the rebuilt shop pets.

Each pet is a real Blender model in the hero's glossy toon look (same shading and outline as hero v3), with a proper
little skeleton (body, chest, head, ears, eyelids, four legs, tail chains, extras) and five animations:
idle, walk, sit, happy (a jump when the hero wins a room) and trick (the pet's own special move).

Every bone lies along world +Y with no roll, so a bone's own axes are the world's axes:
    X = the pet's left, -Y = forward (the nose), Z = up.
    rotate X: + nods the nose down / swings a hanging leg back      rotate Z: + turns the nose to the pet's left
Rendered with the house sprite renderer at 180 px per tile (the hero v3 sharpness: 120 x 1.5).
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "claude-hero-v2", "source"))
from toon_kit import outline_material, add_hull, ellipsoid, tube  # noqa: E402
from hero_shading import glossy  # noqa: E402

TAU = math.tau
OW = 0.011                       # outline width, tiles (2 px at 180 px per tile)

def smooth(k):
    k = min(1.0, max(0.0, k)); return k * k * (3 - 2 * k)

def bump(u, a, b):
    """0 outside [a, b], a smooth hill inside"""
    return math.sin(math.pi * (u - a) / (b - a)) ** 2 if a < u < b else 0.0


class Pet:
    def __init__(self, bones):
        """bones: {name: (pivot xyz, parent or None)}"""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.outline = outline_material()
        self.coll = bpy.data.collections.new("L_pet")
        self.scene.collection.children.link(self.coll)
        self.coll["sprite_order"] = 0
        self.coll["sprite_tint"] = False
        self.root = bpy.data.objects.new("CHAR_ROOT", None)
        self.scene.collection.objects.link(self.root)
        arm = bpy.data.armatures.new("PetRig")
        self.rig = bpy.data.objects.new("PetRig", arm)
        self.scene.collection.objects.link(self.rig)
        self.rig.parent = self.root
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (p, par) in bones.items():
            b = arm.edit_bones.new(name)
            b.head = p; b.tail = (p[0], p[1] + 0.04, p[2]); b.roll = 0
            if par: b.parent = arm.edit_bones[par]
        bpy.ops.object.mode_set(mode="OBJECT")
        arm.pose_position = "REST"
        bpy.context.view_layer.update()
        self.pb = self.rig.pose.bones
        for b in self.pb: b.rotation_mode = "XYZ"
        self.n = 0

    # ---- pieces
    def piece(self, bm, color, bone, outline=True, rim=0.25, glow=0.0, flat=False, ow=OW):
        self.n += 1
        me = bpy.data.meshes.new(f"{bone}_{self.n}")
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(glossy(f"pet_{color}_{glow}_{flat}_{rim}", color, rim=rim, glow=glow, flat=flat))
        ob = bpy.data.objects.new(me.name, me)
        self.coll.objects.link(ob)
        pb = self.pb[bone]
        inv = (self.rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))).inverted()
        ob.parent, ob.parent_type, ob.parent_bone = self.rig, "BONE", bone
        ob.matrix_parent_inverse = inv
        if outline:
            h = add_hull(ob, self.coll, self.outline, ow)
            h.parent, h.parent_type, h.parent_bone = self.rig, "BONE", bone
            h.matrix_parent_inverse = inv.copy()
            h.matrix_basis = ob.matrix_basis.copy()
        return ob

    def E(self, c, s, color, bone, rot=(0, 0, 0), segs=24, rings=16, **kw):
        return self.piece(ellipsoid(Vector(c), s, rot=rot, segs=segs, rings=rings), color, bone, **kw)

    def T(self, p0, p1, r0, r1, color, bone, segs=16, **kw):
        return self.piece(tube(Vector(p0), Vector(p1), r0, r1, segs=segs), color, bone, **kw)

    def drop(self, base, tip, r, color, bone, **kw):
        """a teardrop: round at `base`, pointed at `tip` (fur tufts, flames, ears)"""
        base, tip = Vector(base), Vector(tip)
        bm = tube(base, tip, r, 0.0, segs=16)
        b2 = ellipsoid(base, (r, r, r), segs=16, rings=10)
        me = bpy.data.meshes.new("tmp"); b2.to_mesh(me); b2.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        return self.piece(bm, color, bone, **kw)

    def along(self, p0, p1, r, color, bone, fat=1.0, **kw):
        """an ellipsoid stretched from p0 to p1 (limbs, tail segments)"""
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((r, r, d.length / 2 * fat, 1)), verts=bm.verts)
        return self.piece(bm, color, bone, **kw)

    def halo(self, c, r, color, bone, strength=0.55):
        """a soft see-through ball of light (foxfire, embers, gems): bright in the middle, fading to nothing at its edge"""
        key = f"HALO_{color}_{strength}"
        m = bpy.data.materials.get(key)
        if not m:
            m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
            mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = 1.0; mp.inputs["From Max"].default_value = 0.0
            mp.inputs["To Min"].default_value = 0.0; mp.inputs["To Max"].default_value = 1.0
            pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
            ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = strength
            from hero_shading import lin
            em.inputs["Color"].default_value = lin(color)
            nt.links.new(lw.outputs["Facing"], mp.inputs["Value"]); nt.links.new(mp.outputs["Result"], pw.inputs[0])
            nt.links.new(pw.outputs[0], ml.inputs[0]); nt.links.new(ml.outputs[0], mix.inputs["Fac"])
            nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
            m.blend_method = "BLEND" if hasattr(m, "blend_method") else m.blend_method
        ob = self.piece(ellipsoid(Vector(c), (r, r, r), segs=24, rings=16), color, bone, outline=False)
        ob.data.materials.clear(); ob.data.materials.append(m)
        return ob

    def eyes(self, x, y, z, size=0.036, iris="#8a5cf0", dark="#2a1c3c", yaw=18):
        """big shiny eyes on the head (flat discs turned to sit on the curve of the face)"""
        for sx in (1, -1):
            r = (0, 0, sx * yaw)
            off = lambda dx, dy, dz: (sx * (x + dx), y + dy - abs(dx) * 0.0, z + dz)
            self.E(off(0, 0, 0), (size, 0.010, size * 1.22), dark, "head", rot=r, outline=False, flat=True)
            self.E(off(0, -0.004, -size * 0.12), (size * 0.78, 0.010, size * 0.95), iris, "head", rot=r, outline=False, flat=True)
            self.E(off(0, -0.007, -size * 0.05), (size * 0.42, 0.010, size * 0.6), dark, "head", rot=r, outline=False, flat=True)
            self.E(off(-0.011 * sx, -0.011, size * 0.5), (size * 0.34, 0.008, size * 0.36), "#ffffff", "head", rot=r, outline=False, flat=True)
            self.E(off(0.012 * sx, -0.011, -size * 0.55), (size * 0.16, 0.008, size * 0.17), "#ffffff", "head", rot=r, outline=False, flat=True)

    def lids(self, x, y, z, color, size=0.036, yaw=18, lash="#2a1c3c"):
        """eyelids on the 'lids' bone (its pivot is the top of the eyes): closed at scale 1, hidden when open"""
        for sx in (1, -1):
            r = (0, 0, sx * yaw)
            self.E((sx * x, y - 0.006, z + size * 0.1), (size * 1.12, 0.016, size * 1.3), color, "lids", rot=r, outline=False)
            self.E((sx * x, y - 0.019, z - size * 0.55), (size * 0.95, 0.006, size * 0.16), lash, "lids", rot=r, outline=False, flat=True)

    # ---- animation
    def reset(self):
        for b in self.pb:
            b.location = (0, 0, 0); b.rotation_euler = (0, 0, 0); b.scale = (1, 1, 1)

    def eyes_open(self, k=1.0):
        """k = 1 open, 0 closed"""
        b = self.pb["lids"]
        b.scale = (1, 1, max(0.02, 1 - k)); b.location = (0, 0.06 * smooth(k * 3 - 1.6), 0)

    def action(self, name, n, fps, fn, loop=True, order=0, stride=None):
        act = bpy.data.actions.new(name)
        act["sprite_fps"] = fps; act["sprite_loop"] = loop; act["sprite_order"] = order
        act.use_fake_user = True
        self.rig.animation_data_create()
        self.rig.animation_data.action = act
        for f in range(1, n + 1):
            u = (f - 1) / n if loop else (f - 1) / (n - 1)
            self.reset(); self.eyes_open(1)
            fn(u)
            for b in self.pb:
                b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f); b.keyframe_insert("scale", frame=f)
        act.frame_range = (1, n); act.use_frame_range = True
        if stride:
            act["sprite_stride_tiles"] = stride; act["sprite_design_speed"] = 3.0
        return act

    def save(self, path):
        self.rig.data.pose_position = "POSE"
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
