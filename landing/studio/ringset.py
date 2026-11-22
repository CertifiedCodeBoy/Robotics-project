"""The hand-sized boxing ring every Act 2 scene stands in, with its camera and lights.

A white ring on a white page: white canvas on a shallow platform, white posts and ropes; only the corner cushions
and the rope ties carry colour (blue corner back left, red corner back right). Filmed low and ultra-wide, like a
0.5x phone lens at the near ropes. Metres, Blender axes, canvas top at z = 0.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import handlib as H

# ---------------------------------------------------------------- the ring (metres, Blender axes, canvas at z = 0)
R = 0.35                                   # half the distance between corner posts
ROPES = (0.045, 0.09, 0.135, 0.18)         # rope heights above the canvas
POST_H = 0.205
APRON = 0.07                               # canvas beyond the posts
CORNERS = {"blue": (-R, R), "red": (R, R), "near left": (-R, -R), "near right": (R, -R)}
PAD_COLOUR = {
    "blue": (0.0060, 0.0300, 0.3200, 1),     # #12319A
    "red": (0.2705, 0.0060, 0.0070, 1),      # #8E0F12
    "near left": (0.80, 0.80, 0.80, 1),
    "near right": (0.80, 0.80, 0.80, 1),
}
SIDES = (("blue", "red"), ("near left", "blue"), ("red", "near right"), ("near right", "near left"))

BOX = 0.06                                 # the box the task is about, sitting on the centre of the canvas

# ---------------------------------------------------------------- camera: low, ultra-wide, at the near ropes
CAM = (0.0, -R - 0.01, 0.062)
CAM_ROT = (90, 0, 0)                       # level, so the posts stay vertical
LENS = 14                                  # about a 0.5x phone lens


def relink(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def rounded_box(col, name, dims, loc, rot_z, material, bevel=0.004, segments=4, smooth=True):
    """A box built at its true size, so the bevel is in metres."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2]))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (0, 0, rot_z)
    me.materials.append(material)
    if bevel:
        b = obj.modifiers.new("Rounded edges", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, segments, "NONE"
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return obj


def cylinder(col, name, radius, a, b, material, vertices=24):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=(b - a).length, vertices=vertices, location=(a + b) / 2)
    obj = relink(bpy.context.active_object, col)
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    obj.data.materials.append(material)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def sphere(col, name, radius, loc, material):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=24, ring_count=12)
    obj = relink(bpy.context.active_object, col)
    obj.name = name
    obj.data.materials.append(material)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def rope(col, name, a, b, sag, material, radius=0.0035):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    a, b = Vector(a), Vector(b)
    for bp, co in zip(sp.bezier_points, (a, (a + b) / 2 - Vector((0, 0, sag)), b)):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(material)
    col.objects.link(obj)
    return obj


def build_ring(col, with_box=True):
    m = {
        "canvas": H.principled("Canvas", (0.86, 0.86, 0.85, 1), rough=0.92),
        "apron": H.principled("Apron", (0.80, 0.80, 0.80, 1), rough=0.8),
        "post": H.principled("Corner post", (0.82, 0.82, 0.83, 1), rough=0.3, metal=0.0, coat=0.3),
        "rope": H.principled("Rope", (0.90, 0.90, 0.88, 1), rough=0.45, sheen=0.3),
        "steel": H.principled("Turnbuckle", (0.6, 0.6, 0.62, 1), rough=0.25, metal=1.0),
        "piping": H.principled("Piping", (0.93, 0.93, 0.93, 1), rough=0.4),
    }
    pads = {k: H.principled(f"{k} cushion vinyl", c, rough=0.32, coat=0.4) for k, c in PAD_COLOUR.items()}

    # canvas on a shallow platform
    half = R + APRON
    rounded_box(col, "Canvas", (2 * half, 2 * half, 0.004), (0, 0, -0.002), 0, m["canvas"], bevel=0.001, segments=2)
    rounded_box(col, "Apron", (2 * half + 0.006, 2 * half + 0.006, 0.05), (0, 0, -0.029), 0, m["apron"],
                bevel=0.002, segments=2)

    # corners: post, cap, cushion with piping, turnbuckles
    pad_lo, pad_hi = ROPES[0] - 0.016, ROPES[-1] + 0.018
    for name, (x, y) in CORNERS.items():
        base = Vector((x, y, 0))
        inward = Vector((-x, -y, 0)).normalized()
        cylinder(col, f"{name} corner post", 0.0065, base, base + Vector((0, 0, POST_H)), m["post"])
        sphere(col, f"{name} post cap", 0.0085, base + Vector((0, 0, POST_H)), m["post"])
        face = math.atan2(inward.y, inward.x) + math.pi / 2
        c = base + inward * 0.011
        rounded_box(col, f"{name} corner cushion", (0.034, 0.02, pad_hi - pad_lo), c + Vector((0, 0, (pad_lo + pad_hi) / 2)),
                    face, pads[name], bevel=0.007, segments=5)
        for k, z in enumerate((pad_lo + 0.007, pad_hi - 0.007)):
            rounded_box(col, f"{name} piping {k + 1}", (0.0352, 0.0212, 0.0018), c + Vector((0, 0, z)), face,
                        m["piping"], bevel=0.0006, segments=2)

    # ropes along each side, with turnbuckles at both ends and two coloured rope ties
    ties = {k: H.principled(f"{k} rope tie", c, rough=0.5) for k, c in PAD_COLOUR.items()}
    for a_name, b_name in SIDES:
        a, b = Vector((*CORNERS[a_name], 0)), Vector((*CORNERS[b_name], 0))
        d = (b - a).normalized()
        heading = math.atan2(d.y, d.x)
        for i, h in enumerate(ROPES):
            up = Vector((0, 0, h))
            pa, pb = a + up + d * 0.022, b + up - d * 0.022
            cylinder(col, f"{a_name}-{b_name} turnbuckle A{i + 1}", 0.0013, a + up + d * 0.006, pa, m["steel"], 10)
            cylinder(col, f"{a_name}-{b_name} turnbuckle B{i + 1}", 0.0013, pb, b + up - d * 0.006, m["steel"], 10)
            rope(col, f"{a_name}-{b_name} rope {i + 1}", pa, pb, 0.004 + 0.0008 * i, m["rope"])
        for t, owner in ((0.28, a_name), (0.72, b_name)):
            p = a + (b - a) * t
            rounded_box(col, f"{a_name}-{b_name} rope tie {owner}", (0.008, 0.0035, ROPES[-1] - ROPES[0] + 0.01),
                        p + Vector((0, 0, (ROPES[0] + ROPES[-1]) / 2 - 0.004)), heading, ties[owner],
                        bevel=0.0012, segments=2)

    if with_box:
        make_box(col)


def ring_lights(scene):
    col = H.collection("Lights", scene)
    over = H.area_light(col, "Overhead softbox", (0, 0, 1.1), (0, 0, 0), 110, 1.3, (1.0, 0.98, 0.95))
    over.data.shape = "SQUARE"
    H.area_light(col, "Key", (-0.55, -0.7, 0.55), (55, 0, -38), 28, 0.6, (1.0, 0.97, 0.92))
    H.area_light(col, "Rim", (0.3, 0.9, 0.35), (-70, 0, 165), 22, 0.6)
    return col


def make_box(col, name="Box"):
    """The dark box the push task is about, sitting on the centre of the canvas (origin at its centre)."""
    return rounded_box(col, name, (BOX, BOX, BOX), (0, 0, BOX / 2), 0,
                       H.principled(f"{name} graphite", (0.018, 0.018, 0.02, 1), rough=0.55, coat=0.2),
                       bevel=0.004, segments=4)


def ring_scene(name, last, prefix, with_box=True):
    """A new file with one scene: the ring, camera, lights and a page-white review backdrop (not rendered)."""
    scene = H.new_scene(name, last)
    H.render_settings(scene, 1920, 1080, prefix)
    cam = H.camera(scene, CAM, CAM_ROT, lens=LENS, focus=0.46, fstop=4.0)
    cam.data.clip_start = 0.005
    ring_lights(scene)
    H.lab_world(scene, strength=0.7)
    build_ring(H.collection("Ring", scene), with_box)
    review = H.collection("Review backdrop (not rendered)", scene)
    H.review_plane(review, "Page white", H.PAGE["neutral"], (30, 12), (0, 6.0, 0))
    return scene


def target_outline(col, size=BOX + 0.010, line=0.0045, colour=(0.2705, 0.0060, 0.0070, 1)):
    """The push task's target: a deep-red square outline on the canvas, a little larger than the box."""
    me = bpy.data.meshes.new("Target outline")
    bm = bmesh.new()
    h, i = size / 2, size / 2 - line
    outer = [bm.verts.new((x, y, 0)) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
    inner = [bm.verts.new((x, y, 0)) for x, y in ((-i, -i), (i, -i), (i, i), (-i, i))]
    for k in range(4):
        bm.faces.new((outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4], inner[k]))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Target outline", me)
    col.objects.link(obj)
    me.materials.append(H.principled("Target red", colour, rough=0.6))
    return obj
