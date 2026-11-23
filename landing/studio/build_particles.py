"""Scene 3.1. Show the pushing task's shared surface-particle representation."""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H
import ringset

scene = H.new_scene("Share the physics", 192)
H.render_settings(scene, 1920, 1080, "particles")
subjects = H.collection("Pushing task")
random = np.random.default_rng(311)
blue = H.flat_material("Hand particles - cobalt", (0.012, 0.09, 0.74, 1))
graphite = H.flat_material("Box particles - silver", (0.68, 0.76, 0.88, 1))


def sample_surface(objects, count):
    """Area-sample evaluated triangles, then spread samples by farthest-point selection."""
    deps = bpy.context.evaluated_depsgraph_get()
    triangles = []
    for obj in objects:
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.data
        mesh.calc_loop_triangles()
        vertices = np.array([tuple(evaluated.matrix_world @ v.co) for v in mesh.vertices])
        triangles.append(vertices[np.array([tuple(t.vertices) for t in mesh.loop_triangles])])
    tri = np.concatenate(triangles)
    area = np.linalg.norm(np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]), axis=1)
    a, b, c = tri[random.choice(len(tri), 10000, p=area/area.sum())].transpose(1, 0, 2)
    u = np.sqrt(random.random((len(a), 1)))
    v = random.random((len(a), 1))
    candidates = (1-u)*a + u*((1-v)*b + v*c)
    distances = np.full(len(a), np.inf)
    index = 0
    for _ in range(count):
        point = candidates[index]
        yield point
        distances = np.minimum(distances, ((candidates-point)**2).sum(axis=1))
        index = distances.argmax()


def reveal(label, objects, count, material, radius, start):
    collection = H.collection(f"{label} - {count} particles")
    bpy.context.view_layer.update()
    points = list(sample_surface(objects, count))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius)
    template = bpy.context.object
    mesh = template.data
    mesh.materials.append(material)
    bpy.data.objects.remove(template, do_unlink=True)
    for i, point in enumerate(points):
        dot = bpy.data.objects.new(f"{label} point {i+1:03}", mesh)
        collection.objects.link(dot)
        dot.location = point
        for frame, size in [(start, 0), (start+20, 1)]:
            dot.scale = (size,)*3
            dot.keyframe_insert("scale", frame=frame)
    for mat in {slot.material for obj in objects for slot in obj.material_slots if slot.material}:
        alpha = mat.node_tree.nodes.get("Principled BSDF").inputs["Alpha"]
        for frame, value in [(start+12, 1), (start+44, 0)]:
            alpha.default_value = value
            alpha.keyframe_insert("default_value", frame=frame)
    for obj in objects:
        for frame, hidden in [(start+43, False), (start+44, True)]:
            obj.hide_render = obj.hide_viewport = hidden
            obj.keyframe_insert("hide_render", frame=frame)
            obj.keyframe_insert("hide_viewport", frame=frame)


for key, label, x, yaw, pose in [
    ("xhand", "XHand", -.15, 14, H.xhand_fingers(.12, .08, .14, .22)),
    ("ability", "Ability", .15, -14, H.ability_fingers(.05, .07, .10, .14)),
]:
    hand = H.Hand(key, label, subjects)
    hand.pose(pose)
    orientation = H.rot(yaw, "Y")
    hand.place((0, 0, 0), orientation)
    low, high = hand.bounds()
    hand.place(Vector((x, 0, 0)) - (low+high)/2, orientation)
    reveal(label, [obj for obj, _, _ in hand.parts], 50, blue, .0038, 36)

box = ringset.make_box(subjects)
box.location.z = 0
box.rotation_euler = (.16, .10, .44)
reveal("Box", [box], 100, graphite, .0019, 70)
cam = H.camera(scene, (0, -.8, 0), (90, 0, 0))
cam.data.type = "ORTHO"
cam.data.ortho_scale = .54
H.studio_lights(scene)
H.lab_world(scene)
# A near-white field keeps the point silhouettes legible during viewport playback.
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, .28, 0), rotation=(1.5707963, 0, 0))
background = bpy.context.object
background.hide_render = True
background.name = "Poster field"
field = H.flat_material("Neutral field", (.91, .91, .91, 1))
background.data.materials.append(field)
for frame, label in [(1,"Two embodiments"), (36,"50 per hand"), (70,"100 on the box"), (114,"Shared state")]:
    scene.timeline_markers.new(label, frame=frame)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.type = "MATERIAL"
        area.spaces.active.overlay.show_overlays = False
scene.frame_set(1)
bpy.ops.file.pack_all()
H.save("Share the Physics.blend")
