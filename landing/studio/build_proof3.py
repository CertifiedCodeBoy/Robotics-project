"""Scene 4.1, Proof 3: together. Table I (page 7 of the paper) on the canvas. Both hands hold
the sheet's right edge, then each slides in and points at its own co-trained score
(Ability 18/20, XHand 17/20, Aggregated column); both cells highlight; the camera zooms in.
Page coordinates are PDF points from the top left (PyMuPDF words on page 7).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

END = 250
scene = H.new_scene("Proof 3 - together", END)
H.render_settings(scene, 1920, 1080, "proof-3")
width, height = 612, 792
unit = 0.210 / width
CELLS = {"ability": (500.5, 86.83, 524.63, 94.8),     # 18 / 20, Ability Hand co-train
         "xhand": (500.5, 152.4, 524.63, 160.37)}     # 17 / 20, XHand co-train


def point(x, y, z=0):
    return Vector(((x - width / 2) * unit, (height / 2 - y) * unit, z))


bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.0001))
sheet = bpy.context.object
sheet.name = "A4 sheet"
sheet.scale = (0.210, 0.297, 1)
stock = bpy.data.materials.new("White paper margins")
stock.use_nodes = True
sn = stock.node_tree.nodes
white = sn.new("ShaderNodeEmission")
stock.node_tree.links.new(white.outputs[0], sn.get("Material Output").inputs["Surface"])
sheet.data.materials.append(stock)

bpy.ops.mesh.primitive_plane_add(size=1)
page = bpy.context.object
page.name = "DexWM - page 7, Table I"
page.scale = (width * unit, height * unit, 1)
mat = bpy.data.materials.new("Printed page and highlighter")
mat.use_nodes = True
page.data.materials.append(mat)
nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
image = nodes.new("ShaderNodeTexImage")
image.image = bpy.data.images.load(os.path.join(H.ASSETS, "proof_page_7.png"))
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


px = shader_math("MULTIPLY", axes.outputs["X"], width)
py = shader_math("MULTIPLY", axes.outputs["Y"], height)


def capsule(cell, label):
    """Rounded highlight around one table cell; returns its strength (0..1) Value node."""
    x0, y0, x1, y1 = cell
    cy = height - (y0 + y1) / 2
    radius = 7.0
    nearest = shader_math("MINIMUM", shader_math("MAXIMUM", px, x0 + 2), x1 - 2)
    dx = shader_math("SUBTRACT", px, nearest)
    dy = shader_math("SUBTRACT", py, cy)
    dist = shader_math("SQRT", shader_math("ADD", shader_math("MULTIPLY", dx, dx),
                                          shader_math("MULTIPLY", dy, dy)), 0)
    soft = shader_math("SUBTRACT", radius, dist)
    soft.node.use_clamp = True
    strength = nodes.new("ShaderNodeValue")
    strength.label = label
    return shader_math("MULTIPLY", soft, strength.outputs[0]), strength.outputs[0]


mask_a, press_a = capsule(CELLS["ability"], "Ability cell highlight")
mask_x, press_x = capsule(CELLS["xhand"], "XHand cell highlight")
mask = shader_math("MAXIMUM", mask_a, mask_x)
ink = nodes.new("ShaderNodeMixRGB")
ink.blend_type = "MULTIPLY"
link(mask, ink.inputs[0])
link(image.outputs["Color"], ink.inputs[1])
ink.inputs[2].default_value = (0.31, 1.0, 0.44, 1)
emission = nodes.new("ShaderNodeEmission")
link(ink.outputs[0], emission.inputs[0])
link(emission.outputs[0], nodes.get("Material Output").inputs["Surface"])

# ---------------------------------------------------------------- hands (both right hands)
col = H.collection("Pointers")
base = H.CI @ H.rot(180, "Z") @ H.rot(105, "X") @ H.C       # pointing up the page (Proof 1)
hands = {
    "xhand": dict(hand=H.Hand("xhand", "XHand", col), tip="index_rota_tip", angle=75,
                  pose=H.xhand_fingers((0.05, 0.04), (1.35, 1.0), (1.4, 1.1), (1.45, 1.15), thumb=(0.8, 0.45, 0.25))),
    "ability": dict(hand=H.Hand("ability", "Ability", col), tip="index_L2", angle=105,
                    pose=H.ability_fingers(0.02, 1.45, 1.5, 1.55, thumb1=-1.0, thumb2=0.9)),
}
for spec in hands.values():
    h = spec["hand"]
    h.pose(spec["pose"])
    h.place((0, 0, 0), base)
    lo, hi = h.bounds()
    h.size = 0.195 / (hi.y - lo.y)


def orient_for(angle):
    return H.CI @ H.rot(angle, "Z") @ H.C @ base


def direction(angle):
    a = math.radians(angle)
    return Vector((-math.sin(a), math.cos(a), 0))


def smooth(t):
    return t * t * t * (10 + t * (-15 + 6 * t))


def animate(key, beats):
    """beats: (frame, x, y, lift, extra angle). Fingertip anchored, so turns don't shift it."""
    spec = hands[key]
    h = spec["hand"]
    for a, b in zip(beats, beats[1:]):
        for frame in range(a[0], b[0] + 1):
            t = (frame - a[0]) / (b[0] - a[0])
            u = smooth(t)
            x, y, lift, turn = [v + (w - v) * u for v, w in zip(a[1:], b[1:])]
            if b[3] == 0 and a[3] > .006:               # a slide ends with a lifted arc
                lift += .012 * math.sin(math.pi * u)
            ang = spec["angle"] + turn
            o = orient_for(ang)
            h.place((0, 0, 0), o)
            tip = h.extreme(spec["tip"], direction(ang))
            h.place(point(x, y, lift) - Vector((tip.x, tip.y, h.lowest())), o)
            for path in ("location", "rotation_quaternion"):
                h.rig.keyframe_insert(path, frame=frame)
    h.key_frame(1)


def cell_tip(key):
    x0, y0, x1, y1 = CELLS[key]
    return x1 + 5, (y0 + y1) / 2


# Holding the sheet's right edge, then in to the score, two taps, a beat, back out a little.
ax, ay = cell_tip("ability")
xx, xy = cell_tip("xhand")
animate("ability", [(1, 600, 40, 0, 0), (34, 600, 40, 0, 0), (36, 600, 40, .007, 0), (62, ax, ay, 0, -3),
                    (68, ax, ay, .004, -3), (72, ax, ay, 0, -3), (76, ax, ay, .004, -3), (80, ax, ay, 0, -3),
                    (150, ax, ay, 0, -3), (170, ax + 18, ay - 6, .006, 0), (END, ax + 18, ay - 6, .006, 0)])
animate("xhand", [(1, 600, 250, 0, 0), (38, 600, 250, 0, 0), (40, 600, 250, .007, 0), (66, xx, xy, 0, 3),
                  (72, xx, xy, .004, 3), (76, xx, xy, 0, 3), (80, xx, xy, .004, 3), (84, xx, xy, 0, 3),
                  (150, xx, xy, 0, 3), (170, xx + 18, xy + 6, .006, 0), (END, xx + 18, xy + 6, .006, 0)])
for press, first in [(press_a, 72), (press_x, 76)]:
    for frame, amount in [(1, 0), (first, 0), (first + 6, .9), (END, .9)]:
        press.default_value = amount
        press.keyframe_insert("default_value", frame=frame)

# ---------------------------------------------------------------- camera
camera = H.camera(scene, (0, 0, 1), (0, 0, 0))
camera.data.type = "ORTHO"
for frame, x, y, span in [(1, 372, 300, .62), (90, 372, 300, .62), (128, 330, 128, .2), (END, 334, 126, .19)]:
    camera.location = point(x, y, 1)
    camera.data.ortho_scale = span
    camera.keyframe_insert("location", frame=frame)
    camera.data.keyframe_insert("ortho_scale", frame=frame)
H.studio_lights(scene)
H.lab_world(scene)
for frame, label in [(1, "Both hands hold Table I"), (36, "Each finds its own score"), (68, "Tap, highlight"),
                     (90, "Zoom to Table I"), (128, "Reading hold")]:
    scene.timeline_markers.new(label, frame=frame)
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.type = "MATERIAL"
            area.spaces.active.overlay.show_overlays = False
scene.frame_set(1)
bpy.ops.file.pack_all()
H.save("Proof 3.blend")
