"""Load a MuJoCo Menagerie hand (MJCF + OBJ meshes) as a posable Blender rig.

Same idea as handlib.Hand: rig empty -> mesh parts placed by forward kinematics.
MJCF is z-up like Blender, so no axis conversion is needed. `up` puts the palm
centre at the origin with fingers +Z, thumb side +X (palm then faces -Y, the camera).
"""
import math
import os
import xml.etree.ElementTree as ET
import bpy
from mathutils import Matrix, Quaternion, Vector

import handlib as H

ROOT = os.path.abspath(os.path.join(H.HERE, "..", "..", "external"))
MENAGERIE = os.path.join(ROOT, "menagerie")      # copies of Menagerie shadow_hand + wonik_allegro
MODELS = {
    "allegro": os.path.join(MENAGERIE, "wonik_allegro", "right_hand.xml"),
    "shadow": os.path.join(MENAGERIE, "shadow_hand", "right_hand.xml"),
    "leap": os.path.join(ROOT, "menagerie_leap", "right_hand.xml"),
}


def _vec(s, n, default):
    return [float(x) for x in s.split()] if s else list(default)


class MjHand:
    def __init__(self, key, label, collection, skip=(), materials=None, rough=0.45):
        path = MODELS[key]
        self.label = label
        root = ET.parse(path).getroot()
        comp = root.find("compiler")
        meshdir = os.path.join(os.path.dirname(path), comp.get("meshdir", "") if comp is not None else "")
        # Default classes: each class inherits from its parent class.
        self.defaults = {}
        def walk(el, cls, parent):
            d = {k: dict(v) for k, v in self.defaults.get(parent, {}).items()}
            for child in el:
                if child.tag != "default":
                    d.setdefault(child.tag, {}).update(child.attrib)
            self.defaults[cls] = d
            for child in el:
                if child.tag == "default":
                    walk(child, child.get("class"), cls)
        top = root.find("default")
        if top is not None:
            walk(top, "main", None)
        def attrs(el, cls):
            out = dict(self.defaults.get(cls or "main", {}).get(el.tag, {}))
            out.update(el.attrib)
            return out
        # Meshes and materials.
        self.meshfile, self.meshscale = {}, {}
        for m in root.find("asset"):
            if m.tag == "mesh":
                a = attrs(m, m.get("class"))
                name = a.get("name") or os.path.splitext(os.path.basename(a["file"]))[0]
                self.meshfile[name] = os.path.join(meshdir, a["file"])
                self.meshscale[name] = _vec(a.get("scale"), 3, (1, 1, 1))
        rgba = {m.get("name"): tuple(_vec(m.get("rgba"), 4, (.5, .5, .5, 1)))
                for m in root.find("asset") if m.tag == "material"}
        self.mats = {}
        def material(name):
            if name not in self.mats:
                colour = (materials or {}).get(name) or rgba.get(name, (.2, .2, .2, 1))
                self.mats[name] = H.principled(f"{label} {name}", colour, rough=rough)
            return self.mats[name]
        # Bodies, in parent-before-child order.
        self.bodies = []
        def body(el, parent, cls):
            cls = el.get("childclass", cls)
            b = dict(name=el.get("name", f"body{len(self.bodies)}"), parent=parent,
                     pos=_vec(el.get("pos"), 3, (0, 0, 0)), quat=_vec(el.get("quat"), 4, (1, 0, 0, 0)),
                     geoms=[], joints=[])
            index = len(self.bodies)
            self.bodies.append(b)
            for child in el:
                if child.tag == "geom":
                    a = attrs(child, child.get("class", cls))
                    gcls = child.get("class", cls) or ""
                    if a.get("type", "sphere") != "mesh" and "mesh" not in a:
                        continue
                    if "collision" in gcls or "collision" in a.get("mesh", "") or a.get("mesh") in skip:
                        continue
                    if a.get("group") == "3":
                        continue
                    b["geoms"].append(dict(mesh=a["mesh"], pos=_vec(a.get("pos"), 3, (0, 0, 0)),
                                           quat=_vec(a.get("quat"), 4, (1, 0, 0, 0)),
                                           mat=a.get("material", "")))
                elif child.tag == "joint":
                    a = attrs(child, child.get("class", cls))
                    b["joints"].append(dict(name=a.get("name"), axis=_vec(a.get("axis"), 3, (0, 0, 1)),
                                            pos=_vec(a.get("pos"), 3, (0, 0, 0)),
                                            range=_vec(a.get("range"), 2, (-math.pi, math.pi))))
                elif child.tag == "body":
                    body(child, index, cls)
        for el in root.find("worldbody"):
            if el.tag == "body":
                body(el, -1, None)
        # Import each mesh once; extra uses share the data.
        self.rig = bpy.data.objects.new(f"{label} rig", None)
        self.rig.empty_display_size = .05
        collection.objects.link(self.rig)
        cache, self.parts = {}, []
        for bi, b in enumerate(self.bodies):
            for g in b["geoms"]:
                name = g["mesh"]
                if name not in cache:
                    before = set(bpy.data.objects)
                    fp = self.meshfile[name]
                    if fp.lower().endswith(".stl"):
                        bpy.ops.wm.stl_import(filepath=fp, forward_axis="Y", up_axis="Z")
                    else:
                        bpy.ops.wm.obj_import(filepath=fp, forward_axis="Y", up_axis="Z")
                    new = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
                    if len(new) > 1:
                        with bpy.context.temp_override(selected_editable_objects=new, active_object=new[0]):
                            bpy.ops.object.join()
                        new = new[:1]
                    src = new[0]
                    src.data.transform(Matrix.Diagonal((*self.meshscale[name], 1)))
                    src.data.materials.clear()
                    src.data.materials.append(material(g["mat"]))
                    cache[name] = src.data
                    bpy.data.objects.remove(src, do_unlink=True)
                obj = bpy.data.objects.new(f"{label} {b['name']} {name}", cache[name])
                collection.objects.link(obj)
                obj.parent = self.rig
                obj.material_slots[0].link = "OBJECT"
                obj.material_slots[0].material = material(g["mat"])
                for poly in obj.data.polygons:
                    poly.use_smooth = True
                G = Matrix.Translation(Vector(g["pos"])) @ Quaternion(g["quat"]).normalized().to_matrix().to_4x4()
                self.parts.append((obj, bi, G))
        self.up = Matrix.Identity(4)

    def fk(self, pose):
        world = []
        for b in self.bodies:
            local = Matrix.Translation(Vector(b["pos"])) @ Quaternion(b["quat"]).normalized().to_matrix().to_4x4()
            for j in b["joints"]:
                ang = pose(j) if callable(pose) else pose.get(j["name"], 0.0)
                ang = min(max(ang, j["range"][0]), j["range"][1])
                local = local @ H.about(j["pos"], Matrix.Rotation(ang, 4, Vector(j["axis"]).normalized()))
            world.append((world[b["parent"]] if b["parent"] >= 0 else Matrix.Identity(4)) @ local)
        return world

    def body(self, name_part, W):
        return next(W[i] for i, b in enumerate(self.bodies) if name_part in b["name"])

    def stand_up(self, W, palm, middle_tip, thumb_tip):
        """Set `up` from three body names: palm centre to origin, fingers +Z, thumb +X."""
        p = self.body(palm, W).translation
        z = (self.body(middle_tip, W).translation - p).normalized()
        t = self.body(thumb_tip, W).translation - p
        x = (t - z * t.dot(z)).normalized()
        y = z.cross(x)
        R = Matrix((x, y, z)).to_4x4()      # rows: model -> stood-up frame
        self.up = R @ Matrix.Translation(-p)

    def pose(self, pose):
        W = self.fk(pose)
        for obj, bi, G in self.parts:
            obj.matrix_basis = self.up @ W[bi] @ G

    def key_frame(self, f):
        for path in ("location", "rotation_euler", "scale"):
            self.rig.keyframe_insert(path, frame=f)
        for obj, _, _ in self.parts:
            for path in ("location", "rotation_euler", "scale"):
                obj.keyframe_insert(path, frame=f)

    def bounds(self):
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o, _, _ in self.parts for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi
