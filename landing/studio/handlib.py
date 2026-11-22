"""Shared building blocks for every Blender scene in the talk.

The two hands are assembled from their real joint data (assets/hands.json, from the DexWM site's film.json):
each mesh part sits on its kinematic body, so a pose is just a dict of joint angles.

Coordinates: hand poses and orientations are written in glTF axes (x right, y up, z toward the viewer).
`C` turns them into Blender axes (x right, z up, -y toward the viewer).

Each hand is   rig (animated placement, orientation, size)
                 -> inner (static mirror: a left hand is a mirrored right hand)
                      -> mesh parts (animated by forward kinematics)
"""
import json
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
DATA = json.load(open(os.path.join(ASSETS, "hands.json")))
FPS = 24

C = Matrix.Rotation(math.radians(90), 4, "X")     # glTF -> Blender
CI = C.inverted()

PAGE = {   # Tricolor Poster palette, linear RGB for Blender
    "cobalt": (0.0130, 0.0782, 0.6939, 1),        # #1E4FD8
    "signal": (0.5776, 0.0103, 0.0116, 1),        # #C8191B
    "neutral": (0.9047, 0.9131, 0.9301, 1),       # #F4F5F7
}

MATS = {
    "ability": {
        "shell": dict(color=(0.024, 0.027, 0.032), rough=0.4, metal=0.08, coat=0.55),
        "dark": dict(color=(0.011, 0.012, 0.014), rough=0.55, metal=0.2, coat=0.0),
        "rubber": dict(color=(0.006, 0.007, 0.008), rough=0.85, metal=0.0, coat=0.0)},
    "xhand": {
        "shell": dict(color=(0.83, 0.81, 0.77), rough=0.36, metal=0.0, coat=0.35),
        "dark": dict(color=(0.023, 0.025, 0.03), rough=0.5, metal=0.3, coat=0.0),
        "rubber": dict(color=(0.010, 0.011, 0.012), rough=0.8, metal=0.0, coat=0.0)},
}

# joint names, for writing poses by finger
ABILITY_FINGERS = ("index", "middle", "ring", "pinky")
XHAND_FINGERS = {"index": "index", "middle": "mid", "ring": "ring", "pinky": "pinky"}


def ability_coupled(q1):
    """The Ability Hand's distal joint is driven by the proximal one."""
    return 1.05851325 * q1 + 0.72349796


def ability_fingers(index, middle, ring, pinky, thumb1=-0.3, thumb2=0.3):
    """Ability Hand pose from one curl value per finger (0 = straight, about 1.6 = fist)."""
    p = {"thumb_q1": thumb1, "thumb_q2": thumb2}
    for name, q1 in zip(ABILITY_FINGERS, (index, middle, ring, pinky)):
        p[f"{name}_q1"] = q1
        p[f"{name}_q2"] = ability_coupled(q1)
    return p


def xhand_fingers(index, middle, ring, pinky, thumb=(0.3, 0.2, 0.2), spread=0.0):
    """XHand pose from (proximal, distal) curl per finger; a single number curls both joints alike."""
    p = {"right_hand_thumb_bend_joint": thumb[0], "right_hand_thumb_rota_joint1": thumb[1],
         "right_hand_thumb_rota_joint2": thumb[2], "right_hand_index_bend_joint": spread}
    for finger, val in zip(("index", "mid", "ring", "pinky"), (index, middle, ring, pinky)):
        a, b = val if isinstance(val, tuple) else (val, val)
        p[f"right_hand_{finger}_joint1"] = a
        p[f"right_hand_{finger}_joint2"] = b
    return p


def fk(bodies, pose):
    world = []
    for b in bodies:
        local = Matrix.Translation(Vector(b["pos"])) @ Quaternion(b["quat"]).to_matrix().to_4x4()
        j = b.get("joint")
        if j:
            ang = pose.get(j["name"], j["q0"])
            ang = min(max(ang, j["range"][0]), j["range"][1])
            local = local @ Matrix.Rotation(ang, 4, Vector(j["axis"]).normalized())
        world.append((world[b["parent"]] if b["parent"] >= 0 else Matrix.Identity(4)) @ local)
    return world


def upright(h):
    """Palm centre at the origin, fingers +y, thumb side +x, palm facing +z (glTF axes)."""
    F = Matrix(h["frame"])
    d, b = Vector((0, 1, 0)), Vector((1, 0, 0))
    n = d.cross(b).normalized()
    T = Matrix((n.cross(d), n, d)).transposed()
    R = (T @ F.transposed()).to_4x4()
    return Matrix.Translation(-(R @ Vector(h["palm"]))) @ R


def basis(x, y, z):
    """Rotation whose columns are where the local x, y, z axes end up (glTF axes)."""
    return Matrix((x, y, z)).transposed().to_4x4()


def rot(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def about(pivot, M):
    """Apply M around a pivot point (glTF hand space)."""
    return Matrix.Translation(Vector(pivot)) @ M @ Matrix.Translation(-Vector(pivot))


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def material(name, spec, orm):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*spec["color"], 1)
    m.diffuse_color = (*spec["color"], 1)                 # Solid-view colour
    bsdf.inputs["Metallic"].default_value = spec["metal"]
    bsdf.inputs["Coat Weight"].default_value = spec["coat"]
    bsdf.inputs["Coat Roughness"].default_value = 0.3
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = orm
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = spec["rough"]
    ao = nt.nodes.new("ShaderNodeMix")                 # baked AO darkens the base colour in the grooves
    ao.data_type = "RGBA"
    ao.blend_type = "MULTIPLY"
    ao.inputs["Factor"].default_value = 0.85
    # Use the COLOUR sockets: inputs["A"] would pick the float one (that bug made every hand grey).
    ao_a = next(s for s in ao.inputs if s.identifier == "A_Color")
    ao_b = next(s for s in ao.inputs if s.identifier == "B_Color")
    ao_out = next(s for s in ao.outputs if s.identifier == "Result_Color")
    ao_a.default_value = (*spec["color"], 1)
    nt.links.new(tex.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Red"], ao_b)
    nt.links.new(ao_out, bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def flat_material(name, color, rough=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color
    p.inputs["Roughness"].default_value = rough
    m.diffuse_color = color
    return m


class Hand:
    """One robot hand. `key` is "ability" or "xhand"; `mirror` makes it a left hand."""

    def __init__(self, key, label, collection, mirror=False, size=1.0):
        self.key, self.label, self.size = key, label, size
        h = DATA[key]
        self.bodies = h["bodies"]
        self.up = upright(h)
        self.rig = bpy.data.objects.new(f"{label} rig", None)
        self.rig.empty_display_type = "ARROWS"
        self.rig.empty_display_size = 0.05
        self.rig.rotation_mode = "QUATERNION"
        collection.objects.link(self.rig)
        self.inner = bpy.data.objects.new(f"{label} mirror", None)
        self.inner.empty_display_size = 0.02
        collection.objects.link(self.inner)
        self.inner.parent = self.rig
        if mirror:
            self.inner.scale = (-1, 1, 1)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, f"{key}.glb"))
        imported = {o.name: o for o in set(bpy.data.objects) - before if o.type == "MESH"}
        orm = bpy.data.images.load(os.path.join(ASSETS, f"{key}_orm.webp"), check_existing=True)
        orm.colorspace_settings.name = "Non-Color"
        mats = {k: material(f"{label} {k}", v, orm) for k, v in MATS[key].items()}
        self.parts = []
        for bi, body in enumerate(self.bodies):
            for g in body["geoms"]:
                src = imported.get(g["mesh"])
                if src is None:
                    continue
                for c in list(src.users_collection):
                    c.objects.unlink(src)
                collection.objects.link(src)
                src.parent = self.inner
                src.matrix_parent_inverse = Matrix.Identity(4)
                src.rotation_mode = "QUATERNION"
                src.data.materials.clear()
                src.data.materials.append(mats.get(g["mat"], next(iter(mats.values()))))
                src.name = f"{label} {body['name']}"
                G = Matrix.Translation(Vector(g["pos"])) @ Quaternion(g["quat"]).to_matrix().to_4x4()
                self.parts.append((src, bi, G))
        for o in imported.values():
            if o.parent is None:
                bpy.data.objects.remove(o, do_unlink=True)

    def pose(self, joints):
        W = fk(self.bodies, joints)
        for obj, bi, G in self.parts:
            loc, q, _ = (C @ self.up @ W[bi] @ G @ CI).decompose()
            q.make_compatible(obj.rotation_quaternion)
            obj.location = loc
            obj.rotation_quaternion = q

    def place(self, offset, orient):
        """offset: Blender-space position; orient: glTF-space rotation (may include a pivot move)."""
        M = Matrix.Translation(Vector(offset)) @ C @ orient @ Matrix.Scale(self.size, 4) @ CI
        loc, q, s = M.decompose()
        q.make_compatible(self.rig.rotation_quaternion)
        self.rig.location, self.rig.rotation_quaternion, self.rig.scale = loc, q, s

    def key_frame(self, f):
        for path in ("location", "rotation_quaternion", "scale"):
            self.rig.keyframe_insert(path, frame=f)
        for obj, _, _ in self.parts:
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)

    def world(self, obj):
        """A part's world matrix, computed from the rig chain directly (Blender only refreshes matrix_world for
        the active scene, and each hand may live in its own scene)."""
        return self.rig.matrix_basis @ self.inner.matrix_basis @ obj.matrix_basis

    def part(self, name_part):
        return next(o for o, _, _ in self.parts if name_part in o.name)

    def extreme(self, name_part, direction):
        """World position of a part's furthest vertex along a Blender-space direction."""
        obj = self.part(name_part)
        M, d = self.world(obj), Vector(direction)
        return max((M @ v.co for v in obj.data.vertices), key=lambda p: p.dot(d))

    def bounds(self):
        """World-space (min, max) corners over every part."""
        pts = [self.world(o) @ v.co for o, _, _ in self.parts for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi

    def lowest(self):
        """Lowest world z over every part (to stand a hand on a floor)."""
        return self.bounds()[0].z

    def points(self, name_part=None):
        """World-space vertices as an (N, 3) numpy array, of one part or of the whole hand (fast)."""
        import numpy as np
        if not hasattr(self, "_local"):
            self._local = {}
            for o, _, _ in self.parts:
                co = np.empty(len(o.data.vertices) * 3)
                o.data.vertices.foreach_get("co", co)
                self._local[o.name] = np.c_[co.reshape(-1, 3), np.ones(len(o.data.vertices))]
        objs = [self.part(name_part)] if name_part else [o for o, _, _ in self.parts]
        out = [(self._local[o.name] @ np.array(self.world(o)).T)[:, :3] for o in objs]
        return np.vstack(out)


def new_scene(name, last_frame):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = name
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, last_frame
    return scene


def collection(name, scene=None):
    col = bpy.data.collections.new(name)
    (scene or bpy.context.scene).collection.children.link(col)
    return col


def camera(scene, location, rotation_deg, lens=50, focus=None, fstop=5.6):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.sensor_width = 36
    cam.location = location
    cam.rotation_euler = [math.radians(a) for a in rotation_deg]
    if focus:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = focus
        cam.data.dof.aperture_fstop = fstop
    scene.camera = cam
    return cam


def area_light(col, name, loc, rot_deg, energy, size, color=(1, 1, 1)):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    l.data.energy = energy
    l.data.size = size
    l.data.color = color
    l.location = loc
    l.rotation_euler = [math.radians(a) for a in rot_deg]
    col.objects.link(l)
    return l


def studio_lights(scene, scale=1.0, power=1.0):
    """Soft key from the upper left, cool fill from the right, rim from behind."""
    col = collection("Lights", scene)
    e = power * scale ** 2
    area_light(col, "Key", (-0.35 * scale, -0.35 * scale, 0.45 * scale), (40, 0, -40), 60 * e, 0.5 * scale, (1.0, 0.97, 0.92))
    area_light(col, "Fill", (0.45 * scale, -0.4 * scale, 0.05 * scale), (85, 0, 50), 18 * e, 0.6 * scale, (0.85, 0.9, 1.0))
    area_light(col, "Rim", (0.0, 0.45 * scale, 0.3 * scale), (-60, 0, 180), 40 * e, 0.4 * scale)
    return col


def spot_light(col, name, loc, target, energy, angle_deg, blend=0.35, color=(1, 1, 1), radius=0.05):
    """A spotlight at loc aimed at target (Blender axes)."""
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT"))
    l.data.energy = energy
    l.data.spot_size = math.radians(angle_deg)
    l.data.spot_blend = blend
    l.data.color = color
    l.data.shadow_soft_size = radius
    l.location = loc
    direction = Vector(target) - Vector(loc)
    l.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    col.objects.link(l)
    return l


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, sheen=0.0):
    m = flat_material(name, color, rough)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Sheen Weight"].default_value = sheen
    return m


def lab_world(scene, strength=0.6):
    world = bpy.data.worlds.new("Lab")
    world.use_nodes = True
    wt = world.node_tree
    for n in list(wt.nodes):
        wt.nodes.remove(n)
    env = wt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(ASSETS, "lab_2k.hdr"), check_existing=True)
    bg = wt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    wo = wt.nodes.new("ShaderNodeOutputWorld")
    wt.links.new(env.outputs["Color"], bg.inputs["Color"])
    wt.links.new(bg.outputs["Background"], wo.inputs["Surface"])
    scene.world = world


def review_plane(col, name, color, size, location, rotation_deg=(90, 0, 0)):
    """A flat backdrop for judging the shot in the viewport; never rendered (the page supplies the colour)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=location, rotation=[math.radians(a) for a in rotation_deg])
    plane = bpy.context.active_object
    plane.name = name
    plane.scale = (size[0], size[1], 1)
    for c in list(plane.users_collection):
        c.objects.unlink(plane)
    col.objects.link(plane)
    plane.data.materials.append(flat_material(name, color))
    plane.hide_render = True
    return plane


def render_settings(scene, width, height, prefix):
    """Ready for the WebM pass: transparent PNG sequence. Nothing is rendered here."""
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = f"//frames/{prefix}-"
    scene.view_settings.view_transform = "AgX"


def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, path))
