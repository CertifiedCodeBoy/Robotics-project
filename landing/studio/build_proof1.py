"""Build the first evidence scan. Page coordinates below are PDF points, from the top left."""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

scene = H.new_scene("Proof 1 - the scan", 295)
H.render_settings(scene, 1920, 1080, "proof-1")
width, height = 612, 792
unit = 0.210 / width  # Fit the source page to A4 width without stretching the print.
# PyMuPDF search_for("joint-space actions are embodiment-specific"), page 1.
left, top, right, bottom = 333.97, 281.63, 519.14, 291.59


def point(x, y, z=0):
    return Vector(((x - width / 2) * unit, (height / 2 - y) * unit, z))


bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.0001))
sheet = bpy.context.object
sheet.name = "A4 sheet"
sheet.scale = (0.210, 0.297, 1)
stock = bpy.data.materials.new("White paper margins")
stock.use_nodes = True
stock_nodes = stock.node_tree.nodes
white = stock_nodes.new("ShaderNodeEmission")
stock.node_tree.links.new(white.outputs[0], stock_nodes.get("Material Output").inputs["Surface"])
sheet.data.materials.append(stock)

bpy.ops.mesh.primitive_plane_add(size=1)
page = bpy.context.object
page.name = "DexWM - page 1"
page.scale = (width * unit, height * unit, 1)
mat = bpy.data.materials.new("Printed page and highlighter")
mat.use_nodes = True
page.data.materials.append(mat)
nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
image = nodes.new("ShaderNodeTexImage")
image.image = bpy.data.images.load(os.path.join(H.ASSETS, "proof_page_1.png"))
uv = nodes.new("ShaderNodeTexCoord")
axes = nodes.new("ShaderNodeSeparateXYZ")
link(uv.outputs["UV"], axes.inputs[0])


def shader_math(operation, a, b):
    node = nodes.new("ShaderNodeMath")
    node.operation = operation
    for socket, value in zip(node.inputs, (a, b)):
        if isinstance(value, bpy.types.NodeSocket):
            link(value, socket)
        else:
            socket.default_value = value
    return node.outputs[0]


# A soft capsule in PDF coordinates gives the marker rounded ends as it grows.
px = shader_math("MULTIPLY", axes.outputs["X"], width)
py = shader_math("MULTIPLY", axes.outputs["Y"], height)
front = nodes.new("ShaderNodeValue")
front.label = "XHand index stroke position"
radius = 5.5
start, finish = left + 3, right - 3
nearest = shader_math("MINIMUM", shader_math("MAXIMUM", px, start), front.outputs[0])
dx = shader_math("SUBTRACT", px, nearest)
dy = shader_math("SUBTRACT", py, height - (top + bottom) / 2)
distance = shader_math("SQRT", shader_math("ADD", shader_math("MULTIPLY", dx, dx),
                                          shader_math("MULTIPLY", dy, dy)), 0)
opacity = shader_math("SUBTRACT", radius, distance)
opacity.node.use_clamp = True
pressure = nodes.new("ShaderNodeValue")
mask = shader_math("MULTIPLY", opacity, pressure.outputs[0])
ink = nodes.new("ShaderNodeMixRGB")
ink.blend_type = "MULTIPLY"
link(mask, ink.inputs[0])
link(image.outputs["Color"], ink.inputs[1])
ink.inputs[2].default_value = (0.31, 1.0, 0.44, 1)
emission = nodes.new("ShaderNodeEmission")
link(ink.outputs[0], emission.inputs[0])
link(emission.outputs[0], nodes.get("Material Output").inputs["Surface"])

hand = H.Hand("xhand", "XHand", H.collection("Pointer"), mirror=False)
hand.pose(H.xhand_fingers((0.05, 0.04), (1.35, 1.0), (1.4, 1.1), (1.45, 1.15), thumb=(0.8, 0.45, 0.25)))
orientation = H.CI @ H.rot(180, "Z") @ H.rot(105, "X") @ H.C
hand.place((0, 0, 0), orientation)
lo, hi = hand.bounds()
hand.size = 0.195 / (hi.y - lo.y)
hand.place((0, 0, 0), orientation)
# Each sweep has a single acceleration and deceleration. The return describes
# a lifted arc. Pivot around the fingertip so a wrist turn cannot shift the ink.
beats = [
    (1, 156, 120, .004, 0), (68, 157, 732, .001, -2),
    (106, 345, 202, .002, 3), (132, start, bottom + 2, .001, 0),
    (160, finish, bottom + 2, .001, -4), (177, finish + 5, bottom + 20, .003, -2),
]
for a, b in zip(beats, beats[1:]):
    for frame in range(a[0], b[0] + 1):
        t = (frame - a[0]) / (b[0] - a[0])
        u = t*t*t*(10 + t*(-15 + 6*t))
        x, y, lift, angle = [v + (w-v)*u for v, w in zip(a[1:], b[1:])]
        if a[0] == 68:
            arc = math.sin(math.pi*u)
            lift += .019 * arc
            x += 30 * arc
        orient = H.CI @ H.rot(angle, "Z") @ H.C @ orientation
        hand.place((0, 0, 0), orient)
        tip = hand.extreme("index_rota_tip", Vector((0, 1, 0)))
        hand.place(point(x, y, lift) - Vector((tip.x, tip.y, hand.lowest())), orient)
        for path in ("location", "rotation_quaternion"):
            hand.rig.keyframe_insert(path, frame=frame)
        if a[0] == 132:
            front.outputs[0].default_value = x
            front.outputs[0].keyframe_insert("default_value", frame=frame)
for frame, amount in [(1, 0), (132, 0), (138, .88), (160, .88), (175, .78)]:
    pressure.outputs[0].default_value = amount
    pressure.outputs[0].keyframe_insert("default_value", frame=frame)
camera = H.camera(scene, (0, 0, 1), (0, 0, 0))
camera.data.type = "ORTHO"
for frame, x, y, span in [(1, 306, 396, .555), (160, 306, 396, .555),
                          (199, 427, 284, .106)]:
    camera.location = point(x, y, 1)
    camera.data.ortho_scale = span
    camera.keyframe_insert("location", frame=frame)
    camera.data.keyframe_insert("ortho_scale", frame=frame)
H.studio_lights(scene)
H.lab_world(scene)
for frame, label in [(1, "Page 1"), (68, "Return to right column"), (132, "Draw highlight"), (160, "Zoom"), (199, "Reading hold")]:
    scene.timeline_markers.new(label, frame=frame)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.type = "MATERIAL"
        area.spaces.active.overlay.show_overlays = False
scene.frame_set(1)
bpy.ops.file.pack_all()
H.save("Proof 1.blend")





