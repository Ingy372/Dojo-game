"""
Dojo Ascent - art audit B7 (story characters), shared kit (Claude Code, Dec 12 2026).

The house look from incoming-art/tools/toon_kit.py (emission cel shading, one fixed light, #14121c inverted-hull
outline) plus what story moments need and the standard renderer does not have:

  * every material reads three per-object custom properties, so one Python callback per frame can animate them:
      fade  0..1   object opacity (smoke puffs, sparkles, crack lines)
      dis   -1..1  dissolve threshold: parts of the object whose "dissolve value" (noise + height) is below it are
                   gone, with a thin glowing edge (the Masked Shade's vanish)
      lit   0..1   the Tower light orb: bright light (1) or dim, cracked glass (0)
  * a soft halo material (bright centre, see-through edge) for glow layers the game pulses in code,
  * a small renderer: the ONE house camera (orthographic, 35 degrees down, looking north), front view only
    (the story shows these facing the camera), one PNG sheet per layer per animation (frames left to right) and a
    JSON shaped like render_sprites.py's, so tools/art-import can load it as a one-direction character.

Layers work like render_sprites.py: while one layer renders, the others are holdouts (they leave transparent
holes), so stacking the sheets in "order" rebuilds the picture. Overlay layers (the faded belt) are switched off
while base layers render. Soft layers (halos) render on their own with everything else hidden and are drawn first.
"""
import bpy, bmesh, sys, os, json, math, shutil, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, TOOLS)
from toon_kit import srgb, LIGHT_DIR, ellipsoid, tube, box, strip, OUTLINE_W  # noqa: E402

EL = 35.0
OUTLINE = "#14121c"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 12
    return sc


# ------------------------------------------------------------------ materials
def _prop(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = name
    return a.outputs["Fac"]


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mask(nt, zlo, zhi, noise_scale=5.0):
    """Alpha = fade * (dissolve value > dis); also returns the 'near the edge' factor for the glowing rim."""
    fade = _prop(nt, "fade")
    dis = _prop(nt, "dis")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    h = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", sep.outputs["Z"], zlo), 1.0 / max(1e-4, zhi - zlo))
    h = _math(nt, "MINIMUM", _math(nt, "MAXIMUM", h, 0.0), 1.0)
    noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = noise_scale
    noi.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], noi.inputs["Vector"])
    d = _math(nt, "ADD", _math(nt, "MULTIPLY", noi.outputs["Fac"], 0.5), _math(nt, "MULTIPLY", h, 0.62))
    d = _math(nt, "SUBTRACT", d, 0.12)          # d runs about 0 (hem) .. 1 (top)
    keep = _math(nt, "GREATER_THAN", d, dis)
    edge = _math(nt, "LESS_THAN", d, _math(nt, "ADD", dis, 0.03))
    edge = _math(nt, "MULTIPLY", edge, keep)
    # no edge while not dissolving (dis < -0.5)
    edge = _math(nt, "MULTIPLY", edge, _math(nt, "GREATER_THAN", dis, -0.5))
    alpha = _math(nt, "MULTIPLY", fade, keep)
    return alpha, edge


def _finish(nt, color_socket, alpha, edge=None, edge_hex=None, backfacing_only=False):
    emit = nt.nodes.new("ShaderNodeEmission")
    if edge is not None and edge_hex:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(edge, mx.inputs["Factor"])
        if isinstance(color_socket, tuple):
            mx.inputs[6].default_value = color_socket
        else:
            nt.links.new(color_socket, mx.inputs[6])
        mx.inputs[7].default_value = srgb(edge_hex)
        nt.links.new(mx.outputs[2], emit.inputs["Color"])
    elif isinstance(color_socket, tuple):
        emit.inputs["Color"].default_value = color_socket
    else:
        nt.links.new(color_socket, emit.inputs["Color"])
    if backfacing_only:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        alpha = _math(nt, "MULTIPLY", alpha, _math(nt, "SUBTRACT", 1.0, geo.outputs["Backfacing"]))  # inverted hull: the far side shows
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mix.inputs["Fac"])
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


def _toon_color(nt, hex_color, shadow, highlight):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    light = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        light.inputs[i].default_value = LIGHT_DIR[i]
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(light.outputs[0], dot.inputs[1])
    remap = nt.nodes.new("ShaderNodeMapRange")
    remap.inputs["From Min"].default_value = -1.0; remap.inputs["From Max"].default_value = 1.0
    nt.links.new(dot.outputs["Value"], remap.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (shadow, shadow, shadow, 1)
    els[1].position = 0.47; els[1].color = (1, 1, 1, 1)
    e = els.new(0.93); e.color = (highlight, highlight, highlight, 1)
    nt.links.new(remap.outputs["Result"], ramp.inputs["Fac"])
    mult = nt.nodes.new("ShaderNodeMix"); mult.data_type = "RGBA"; mult.blend_type = "MULTIPLY"
    mult.inputs["Factor"].default_value = 1.0
    mult.inputs[6].default_value = srgb(hex_color)
    nt.links.new(ramp.outputs["Color"], mult.inputs[7])
    return mult.outputs[2]


class Mats:
    """Material factory for one sprite: every material shares the sprite's dissolve height range."""

    def __init__(self, zlo=0.0, zhi=1.0, edge_hex="#d9ccff", noise_scale=5.0):
        self.zlo, self.zhi, self.edge_hex, self.ns = zlo, zhi, edge_hex, noise_scale
        self.cache = {}

    def toon(self, hex_color, shadow=0.66, highlight=1.10):
        key = ("toon", hex_color, shadow, highlight)
        if key not in self.cache:
            m, nt = _new(f"toon_{hex_color}_{shadow}")
            col = _toon_color(nt, hex_color, shadow, highlight)
            alpha, edge = _mask(nt, self.zlo, self.zhi, self.ns)
            _finish(nt, col, alpha, edge, self.edge_hex)
            m.diffuse_color = srgb(hex_color)
            self.cache[key] = m
        return self.cache[key]

    def flat(self, hex_color):
        """Glowing things: flat colour, no shading (style guide: glow is flat at 100%)."""
        key = ("flat", hex_color)
        if key not in self.cache:
            m, nt = _new(f"flat_{hex_color}")
            alpha, edge = _mask(nt, self.zlo, self.zhi, self.ns)
            _finish(nt, srgb(hex_color), alpha, edge, self.edge_hex)
            self.cache[key] = m
        return self.cache[key]

    def hull(self, hex_color=OUTLINE):
        key = ("hull", hex_color)
        if key not in self.cache:
            m, nt = _new(f"hull_{hex_color}")
            alpha, edge = _mask(nt, self.zlo, self.zhi, self.ns)
            _finish(nt, srgb(hex_color), alpha, edge, self.edge_hex, backfacing_only=True)
            m.use_backface_culling = True
            self.cache[key] = m
        return self.cache[key]

    def soft(self, hex_color, power=2.2, strength=1.0, hex_dim=None):
        """A halo: bright in the middle, fading to see-through at the edge (a sphere seen by the ortho camera).
        hex_dim: colour when the object's 'lit' is 0 (the orb's halo cools when it cracks)."""
        key = ("soft", hex_color, power, strength, hex_dim)
        if key not in self.cache:
            m, nt = _new(f"soft_{hex_color}")
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
            a = _math(nt, "POWER", _math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power)
            a = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", a, strength), _prop(nt, "fade"))
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            a = _math(nt, "MULTIPLY", a, _math(nt, "SUBTRACT", 1.0, geo.outputs["Backfacing"]), clamp=True)
            if hex_dim:
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
                nt.links.new(_prop(nt, "lit"), mx.inputs["Factor"])
                mx.inputs[6].default_value = srgb(hex_dim); mx.inputs[7].default_value = srgb(hex_color)
                col = mx.outputs[2]
            else:
                col = srgb(hex_color)
            _finish(nt, col, a)
            self.cache[key] = m
        return self.cache[key]

    def orb(self, lit_hex, lit_edge_hex, dim_hex):
        """The Tower light: flat glowing light when lit = 1 (a little warmer at the rim), cel-shaded dim glass at 0."""
        key = ("orb", lit_hex, dim_hex)
        if key not in self.cache:
            m, nt = _new("orb")
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
            ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
            els = ramp.color_ramp.elements
            els[0].position = 0.0; els[0].color = srgb("#fffcef")        # bright heart
            els[1].position = 0.32; els[1].color = srgb(lit_hex)
            e3 = els.new(0.7); e3.color = srgb(lit_edge_hex)               # warm rim
            nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
            rim = ramp; rim.outputs  # noqa

            dim = _toon_color(nt, dim_hex, 0.72, 1.12)
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
            nt.links.new(_prop(nt, "lit"), mx.inputs["Factor"])
            nt.links.new(dim, mx.inputs[6]); nt.links.new(ramp.outputs["Color"], mx.inputs[7])
            alpha = _prop(nt, "fade")
            _finish(nt, mx.outputs[2], alpha)
            self.cache[key] = m
        return self.cache[key]


# ------------------------------------------------------------------ meshes
def lathe(profile, segs=32, center=(0, 0, 0), sy=1.0, disp=None, cap_bottom=True, cap_top=True):
    """Surface of revolution around Z. profile = [(r, z), ...] bottom to top. disp(theta, ring, x, y, z) -> (x, y, z)."""
    bm = bmesh.new()
    rings = []
    cx, cy, cz = center
    for ri, (r, z) in enumerate(profile):
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            x, y, zz = r * math.cos(th), r * math.sin(th) * sy, z
            if disp:
                x, y, zz = disp(th, ri, x, y, zz)
            ring.append(bm.verts.new((cx + x, cy + y, cz + zz)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if cap_bottom:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def torus(center, R, r, rot=(0, 0, 0), segs=28, ring_segs=10, sx=1.0, sz=1.0):
    bm = bmesh.new()
    rows = []
    for i in range(segs):
        u = 2 * math.pi * i / segs
        row = []
        for j in range(ring_segs):
            v = 2 * math.pi * j / ring_segs
            x = (R + r * math.cos(v)) * math.cos(u) * sx
            y = (R + r * math.cos(v)) * math.sin(u)
            z = r * math.sin(v) * sz
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(segs):
        for j in range(ring_segs):
            a, b = rows[i], rows[(i + 1) % segs]
            bm.faces.new((a[j], b[j], b[(j + 1) % ring_segs], a[(j + 1) % ring_segs]))
    m = Matrix.Translation(center) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def curve_tube(points, radii, segs=10):
    """A tube along a polyline with a radius per point (hood tips, curls, wisps)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    prev_n = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev_n is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            n = t.cross(ref).normalized()
        else:
            n = (prev_n - t * prev_n.dot(t)).normalized()
        prev_n = n
        b = t.cross(n).normalized()
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * radii[i]))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def bipyramid(center, r, top, bottom, sides=6, jitter=None, rot=(0, 0, 0)):
    """A crystal: a ring of `sides` points with a tip above and below (flat facets)."""
    bm = bmesh.new()
    ring = []
    for k in range(sides):
        a = 2 * math.pi * k / sides
        rr = r * (jitter[k] if jitter else 1.0)
        ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0)))
    t = bm.verts.new((0, 0, top)); b = bm.verts.new((0, 0, -bottom))
    for k in range(sides):
        bm.faces.new((ring[k], ring[(k + 1) % sides], t))
        bm.faces.new((ring[(k + 1) % sides], ring[k], b))
    m = Matrix.Translation(center) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def star4(center, size, thin=0.18, rot=(90, 0, 0)):
    """A flat 4-point sparkle facing the camera-ish (for glints)."""
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    pts = []
    for k in range(8):
        a = math.pi / 2 * (k / 2)
        rr = size if k % 2 == 0 else size * thin
        a = k * math.pi / 4
        pts.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0)))
    for k in range(8):
        bm.faces.new((c, pts[k], pts[(k + 1) % 8]))
    m = Matrix.Translation(center) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


# ------------------------------------------------------------------ scene objects
class Builder:
    def __init__(self, mats):
        self.mats = mats
        self.colls = {}
        self.objs = {}

    def layer(self, name, order, overlay=False, soft=False, tint=False):
        c = bpy.data.collections.new("L_" + name)
        bpy.context.scene.collection.children.link(c)
        c["sprite_order"] = order
        c["sprite_overlay"] = overlay
        c["sprite_soft"] = soft
        c["sprite_tint"] = tint
        self.colls[name] = c
        return c

    def add(self, name, bm, mat, layer, outline=True, parent=None, smooth=True, rim=None, rim_w=0.022,
            outline_w=OUTLINE_W, origin=None):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        self.colls[layer].objects.link(ob)
        if origin is not None:   # move the object's origin (pivot) to `origin`, keeping the mesh in place
            o = Vector(origin)
            me.transform(Matrix.Translation(-o)); ob.location = o
        for k, v in (("fade", 1.0), ("dis", -1.0), ("lit", 1.0)):
            ob[k] = v
        if parent is not None:
            bpy.context.view_layer.update()
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
        if outline:
            self._hull(ob, layer, self.mats.hull(OUTLINE), outline_w, "_ol")
        if rim:
            self._hull(ob, rim[0], self.mats.hull(rim[1]), rim_w, "_rim")
        self.objs[name] = ob
        return ob

    def _hull(self, src, layer, mat, width, suffix):
        bm = bmesh.new(); bm.from_mesh(src.data); bm.normal_update()
        # push along smoothed vertex normals so the hull stays closed on flat-shaded crystals too
        for v in bm.verts:
            v.co += v.normal * width
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(src.name + suffix)
        bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(src.name + suffix, me)
        self.colls[layer].objects.link(ob)
        ob.parent = src
        ob["_w"] = width
        for k, v in (("fade", 1.0), ("dis", -1.0), ("lit", 1.0)):
            ob[k] = v
        src["_hulls"] = list(src.get("_hulls", [])) + [ob.name]
        return ob

    def empty(self, name, loc=(0, 0, 0), parent=None):
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = loc
        if parent is not None:
            bpy.context.view_layer.update()
            e.parent = parent
            e.matrix_parent_inverse = parent.matrix_world.inverted()
        self.objs[name] = e
        return e


def remesh(ob, bm, smooth=True):
    """Replace an object's mesh (same topology, new shape: the cloak's rippling hem) and rebuild its hulls."""
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons:
        p.use_smooth = smooth
    for n in ob.get("_hulls", []):
        h = bpy.data.objects[n]
        b2 = bmesh.new(); b2.from_mesh(ob.data); b2.normal_update()
        for v in b2.verts:
            v.co += v.normal * h["_w"]
        bmesh.ops.reverse_faces(b2, faces=b2.faces[:])
        b2.to_mesh(h.data); b2.free()
    ob.data.update()


def setp(ob, **kw):
    """Set fade/dis/lit on an object and its outline hulls."""
    for o in [ob] + [bpy.data.objects[n] for n in ob.get("_hulls", [])]:
        for k, v in kw.items():
            o[k] = float(v)
        o.update_tag()


def setp_tree(ob, **kw):
    setp(ob, **kw)
    for c in ob.children_recursive:
        if c.type == "MESH" and not c.name.endswith(("_ol", "_rim")):
            setp(c, **kw)


# ------------------------------------------------------------------ renderer
def setup_render(scene, w, h, samples=24):
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    scene.cycles.filter_width = 1.2
    r.film_transparent = True
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.display_settings.display_device = "sRGB"
    scene.world = scene.world or bpy.data.worlds.new("World")
    scene.world.color = (0, 0, 0)


def setup_camera(scene, w, h, ppt, target):
    """The house camera (orthographic, 35 degrees down, looking north) centred on `target` (world point)."""
    cd = bpy.data.cameras.new("SPRITE_CAM"); cd.type = "ORTHO"
    cd.ortho_scale = w / ppt; cd.sensor_fit = "HORIZONTAL"; cd.clip_start, cd.clip_end = 0.1, 100
    cam = bpy.data.objects.new("SPRITE_CAM", cd); scene.collection.objects.link(cam)
    rx = math.radians(90 - EL)
    cam.rotation_euler = Euler((rx, 0, 0), "XYZ")
    fwd = Euler((rx, 0, 0)).to_matrix() @ Vector((0, 0, -1))
    cam.location = Vector(target) - fwd * 20
    scene.camera = cam
    bpy.context.view_layer.update()
    return cam


def ground_target(w, h, ppt, anchor_y):
    """Camera target that puts the ground point (0,0,0) at anchor_y of the frame height (render_sprites.py's rule)."""
    rx = math.radians(90 - EL)
    up = Euler((rx, 0, 0)).to_matrix() @ Vector((0, 1, 0))
    return (0, 0, (anchor_y - 0.5) * (w / ppt) * (h / w) / up.z)


def project(scene, cam, p, w, h):
    q = world_to_camera_view(scene, cam, Vector(p))
    return (round(q.x * w, 2), round((1 - q.y) * h, 2))


def _layers():
    out = []
    for lc in bpy.context.view_layer.layer_collection.children:
        c = lc.collection
        if c.name.startswith("L_"):
            out.append(dict(name=c.name[2:], lc=lc, order=int(c["sprite_order"]), overlay=bool(c["sprite_overlay"]),
                            soft=bool(c["sprite_soft"]), tint=bool(c.get("sprite_tint", False))))
    return sorted(out, key=lambda l: l["order"])


def _activate(layers, active):
    for l in layers:
        me = l is active
        if active["soft"]:
            l["lc"].holdout = False
            l["lc"].collection.hide_render = not me
            continue
        l["lc"].holdout = not me
        hide = False
        if l["soft"] and not me:
            hide = True
        if l["overlay"] and not active["overlay"] and not me:
            hide = True
        l["lc"].collection.hide_render = hide


def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1]


def _save(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).ravel())
    img.filepath_raw = path; img.file_format = "PNG"; img.save()
    bpy.data.images.remove(img)


def render_sprite(name, out, w, h, ppt, target, anchor_point, anims, meta_extra=None, samples=24, anchor_note=""):
    """anims: list of dict(name, frames, fps, loop, pose(i, n), info={...}, reverse_of=None).
    An entry with reverse_of = '<anim>' is written from that animation's frames, played backwards (no re-render)."""
    scene = bpy.context.scene
    setup_render(scene, w, h, samples)
    cam = setup_camera(scene, w, h, ppt, target)
    anchor = project(scene, cam, anchor_point, w, h)
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_frames"); os.makedirs(tmp, exist_ok=True)
    layers = _layers()
    meta = dict(character=name, frameWidth=w, frameHeight=h,
                anchor=dict(x=anchor[0], y=anchor[1], note=anchor_note or "the sprite's placement point, in pixels from the frame's top-left"),
                pixelsPerTile=ppt,
                camera=dict(projection="orthographic", elevationDeg=EL, orthoScaleTiles=round(w / ppt, 4),
                            note="the house camera; front view only (the story shows these facing the camera)"),
                directions=["S"], directionVectors={"S": [0, 1]},
                sheetLayout="one row (facing the camera), columns = frames, no padding",
                layers=[dict(name=l["name"], order=l["order"], tint=l["tint"], optional=l["overlay"],
                             **({"blend": "add-or-normal (soft halo, drawn first; pulse it in code)"} if l["soft"] else {}))
                        for l in layers],
                animations={})
    t0 = time.time(); n = 0
    rendered = {}
    for an in anims:
        if an.get("reverse_of"):
            continue
        for i in range(an["frames"]):
            an["pose"](i, an["frames"])
            bpy.context.view_layer.update()
            for l in layers:
                _activate(layers, l)
                scene.render.filepath = os.path.join(tmp, l["name"], an["name"], f"{i:02d}.png")
                bpy.ops.render.render(write_still=True)
                n += 1
        rendered[an["name"]] = an["frames"]
        print(f"[b7] {name} {an['name']} done ({n} renders, {time.time() - t0:.0f}s)", flush=True)
    for an in anims:
        src = an.get("reverse_of") or an["name"]
        nf = rendered[src]
        order = list(range(nf))[::-1] if an.get("reverse_of") else list(range(nf))
        sheets = {}
        for l in layers:
            sheet = np.zeros((h, w * nf, 4), dtype=np.float32)
            for col, fi in enumerate(order):
                px = _load(os.path.join(tmp, l["name"], src, f"{fi:02d}.png"))
                px[px[..., 3] < 0.5 / 255] = 0
                sheet[:, col * w:(col + 1) * w] = px
            fname = f"{name}_{l['name']}_{an['name']}.png"
            _save(sheet, os.path.join(out, fname))
            sheets[l["name"]] = fname
        info = dict(frames=nf, fps=an["fps"], durationSec=round(nf / an["fps"], 4), loop=an["loop"], tags={}, sheets=sheets)
        info.update(an.get("info", {}))
        meta["animations"][an["name"]] = info
    for l in layers:
        l["lc"].holdout = False; l["lc"].collection.hide_render = False
    if meta_extra:
        meta.update(meta_extra)
    with open(os.path.join(out, f"{name}.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
    shutil.rmtree(tmp)
    bpy.data.objects.remove(cam, do_unlink=True)
    print(f"[b7] {name}: {n} renders in {time.time() - t0:.0f}s -> {out}", flush=True)
    return meta


def ease(t):
    return t * t * (3 - 2 * t)


def clamp01(x):
    return max(0.0, min(1.0, x))
