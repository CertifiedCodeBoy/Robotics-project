"""Scene 3.7, the 67. A left and a right hand (mirrored) turn palms up in the pans of a real
balance scale and do the six-seven see-saw, which IS the scale rocking. Then the balance:
simulation data (neat cobalt particles) on the left palm, human data (scattered red particles)
on the right. Sim only tips one way, human only the other, 1:1 settles level.
The balance is a metaphor for the paper's finding (Sec. IV-C: 1:1 mix best); no values shown.
Scale: assets/balance_scale_rig.blend from build_scale_asset.py (rig: rotate "Beam pivot" Y).
"""
import math
import os
import random
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

END = 312
scene = H.new_scene("The 67", END)
H.render_settings(scene, 1920, 1080, "the-67")
scene.render.film_transparent = False
H.lab_world(scene, strength=.3)
hands_col = H.collection("Hands", scene)
set_col = H.collection("Set", scene)
data_col = H.collection("Data particles", scene)
H.studio_lights(scene, scale=2.2, power=.6)

# ---------------------------------------------------------------- the scale
with bpy.data.libraries.load(os.path.join(H.ASSETS, "balance_scale_rig.blend")) as (src, dst):
    dst.collections = ["Balance scale"]
scale_col = dst.collections[0]
scene.collection.children.link(scale_col)
pivot = bpy.data.objects["Beam pivot"]
hangers = {"L": bpy.data.objects["Hanger L"], "R": bpy.data.objects["Hanger R"]}
def pan_top(side):
    m = bpy.data.objects[f"Hanger {side} mesh"]
    zs = [v.co.z for v in m.data.vertices]
    low = min(zs)
    pan = [v.co for v in m.data.vertices if v.co.z < low + .02]
    centre = Vector((sum(v.x for v in pan) / len(pan), sum(v.y for v in pan) / len(pan), max(v.z for v in pan)))
    return centre - hangers[side].location            # in hanger space (hanger has no rotation)
pans = {s: pan_top(s) for s in "LR"}

def ease(t):
    return H.ease_in_out(min(max(t, 0), 1))

# ---------------------------------------------------------------- balance dynamics
# Weight schedule: (frame, left, right). A damped spring follows the imbalance.
weights = [(1, 0, 0), (148, 0, 1), (188, 0, 0), (204, 1, 0), (244, 1, 1)]   # sim on the right pan, human on the left
def target(f):
    l, r = 0, 0
    for g, a, b in weights:
        if f >= g:
            l, r = a, b
    return l - r                      # +1: left (simulation) pan down
tilt, vel, tilts = 0.0, 0.0, {}
for f in range(1, END + 1):
    if f > 132:
        vel += .055 * (target(f) - tilt) - .2 * vel
        tilt += vel
    tilts[f] = tilt

def seesaw(f):
    """The six-seven, done by the hands in mid-air before the scale exists: -1..1."""
    env = ease((f - 40) / 8) * (1 - ease((f - 92) / 10))
    return math.sin(2 * math.pi * (f - 40) / 14) * env if 40 <= f < 104 else 0.0

def beam_state(f):
    """(beam angle in radians about Y). Positive tilt = left pan down."""
    return math.radians(-9) * tilts[f]

# The scale rises from below and catches the hands in its pans.
root = bpy.data.objects["Scale rig"]
SINK = 1.0
def rise(f):
    t = min(max((f - 102) / 26, 0), 1)
    over = .012 * math.sin(math.pi * min(max((f - 120) / 10, 0), 1))
    return -SINK * (1 - H.ease_out(t)) + over
for f in range(1, END + 1):
    root.location.z = rise(f)
    root.keyframe_insert("location", frame=f)

for f in range(1, END + 1):
    pivot.rotation_euler.y = beam_state(f)
    pivot.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- hands (left Ability, right XHand)
SIZE = 1.5
ab = H.Hand("ability", "Ability", hands_col, mirror=True, size=SIZE)     # a LEFT hand
xh = H.Hand("xhand", "XHand", hands_col, size=SIZE)
# Facing the viewer: the right hand (XHand) is on the viewer's left, the left hand (Ability) on the right.
pairs = [(ab, "R", lambda c: H.ability_fingers(c, c, c, c, thumb1=-1.2, thumb2=.6)),
         (xh, "L", lambda c: H.xhand_fingers(c, c, c, c, thumb=(1.0, .5, .5)))]
# Palms up, fingers toward the camera (glTF axes: thumb -x, fingers +z, palm +y). The mirror on
# the Ability rig flips its thumb, so the pair reads as a left and a right hand.
UP = H.basis((-1, 0, 0), (0, 0, 1), (0, 1, 0)).to_quaternion()
def turned(t):
    return Matrix.Identity(3).to_quaternion().slerp(UP, t).to_matrix().to_4x4()
rest = {}
palm_top = {}
for h, side, posefn in pairs:
    h.rig.parent = hangers[side]
    h.rig.matrix_parent_inverse = Matrix.Identity(4)
    h.pose(posefn(.13))
    h.place((0, 0, 0), turned(1))
    lo, hi = h.bounds()                    # hanger-space, palm centre at the origin
    pts = h.points()
    near = pts[(np.abs(pts[:, 0]) < .02) & (np.abs(pts[:, 1]) < .02)]
    palm_top[side] = float(near[:, 2].max()) if len(near) else .02
    rest[side] = Vector((pans[side].x, pans[side].y - (lo.y + hi.y) / 2, pans[side].z - lo.z + .002))
for f in range(1, END + 1):
    turn = ease((f - 14) / 26)              # palms toward camera -> palms up
    hover = .07 * (1 - ease((f - 124) / 10))   # in the air until the pans arrive
    curl = .1 + .03 * turn            # open palms, like the gesture
    s = seesaw(f)
    for h, side, posefn in pairs:
        sign = -1 if side == "L" else 1
        h.pose(posefn(curl))
        orient = H.rot(8 * s * sign, "Z") @ turned(turn)
        # hanger-space, so cancel the scale's rise to keep the hands still in the world
        h.place(rest[side] + Vector((0, 0, hover - rise(f) + .045 * s * sign)), orient)
        h.key_frame(f)

# ---------------------------------------------------------------- set
cobalt = H.principled("Simulation data", H.PAGE["cobalt"], rough=.35)
red = H.principled("Human data", H.PAGE["signal"], rough=.45)
floor_mat = H.principled("Floor", H.PAGE["neutral"], rough=.7)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
floor = bpy.context.object; floor.name = "Floor"; floor.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, .6, 1.5), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.name = "Wall"; wall.data.materials.append(floor_mat)
for o in (floor, wall):
    for c in list(o.users_collection): c.objects.unlink(o)
    set_col.objects.link(o)

# ---------------------------------------------------------------- data particles
random.seed(67)
def pile(name, mat, neat, side, drops):
    """drops: list of (land frame, leave frame or None). Particles ride on the palm."""
    carrier = bpy.data.objects.new(f"{name} carrier", None)
    data_col.objects.link(carrier)
    carrier.parent = hangers[side]
    carrier.location = rest[side] + Vector((0, 0, palm_top[side]))
    r = .0065
    if neat:
        local = [Vector(((i - 1) * 2.2 * r, (j - 1) * 2.2 * r, r + k * 2 * r))
                 for k in range(2) for j in range(3) for i in range(3)]
    else:
        local = [Vector((random.gauss(0, .014), random.gauss(0, .014), r + abs(random.gauss(0, .008))))
                 for _ in range(18)]
    for n, p in enumerate(local):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=16, ring_count=8)
        s = bpy.context.object
        s.name = f"{name} {n:02d}"
        s.data.materials.append(mat)
        for c in list(s.users_collection): c.objects.unlink(s)
        data_col.objects.link(s)
        s.parent = carrier
        delay = n % 6
        s.scale = (0, 0, 0); s.location = p + Vector((0, 0, .3)); s.keyframe_insert("scale", frame=1)
        for land, leave in drops:
            start = land - 12 - delay
            s.location = p + Vector((0, 0, .3)); s.scale = (0, 0, 0)
            s.keyframe_insert("location", frame=start - 1); s.keyframe_insert("scale", frame=start - 1)
            for i in range(13):                     # fall under gravity, then a tiny bounce
                t = i / 12
                s.location = p + Vector((0, 0, .3 * (1 - t * t)))
                s.scale = (1, 1, 1)
                s.keyframe_insert("location", frame=start + i); s.keyframe_insert("scale", frame=start + i)
            s.location = p + Vector((0, 0, .006)); s.keyframe_insert("location", frame=land + 3 - delay)
            s.location = p; s.keyframe_insert("location", frame=land + 6 - delay)
            if leave:
                s.keyframe_insert("scale", frame=leave)
                s.location = p + Vector((0, 0, .05)); s.scale = (0, 0, 0)
                s.keyframe_insert("location", frame=leave + 8); s.keyframe_insert("scale", frame=leave + 8)

pile("Simulation", cobalt, True, "R", [(148, 180), (244, None)])
pile("Human", red, False, "L", [(204, None)])

# ---------------------------------------------------------------- camera
# Close on the hands for the six-seven, then pull out to reveal the whole scale (and its top).
hand_z = rest["L"].z + hangers["L"].location.z
post_top = max((o.matrix_world @ Vector(c)).z for o in scale_col.objects if o.type == "MESH" for c in o.bound_box)
cam = H.camera(scene, (0, -1, .4), (0, 0, 0), lens=50)
cam.data.clip_start = .01
def cam_key(f, look, dist, up):
    look = Vector(look)
    cam.location = look + Vector((0, -dist, up))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
width_close = abs(rest["R"].x + hangers["R"].location.x) * 2 + .38
d_close = width_close / (2 * math.tan(math.radians(19.8)))
lo_z = hand_z - .2
mid_z = (lo_z + post_top + .03) / 2
d_wide = (post_top + .03 - lo_z) / (2 * math.tan(math.radians(19.8)) * 9 / 16)
cam_key(1, (0, 0, hand_z + .09), d_close * 1.05, .3)
cam_key(44, (0, 0, hand_z + .08), d_close, .36)
cam_key(100, (0, 0, hand_z + .08), d_close, .36)
cam_key(134, (0, 0, mid_z), d_wide, .12)
cam_key(END, (0, 0, mid_z), d_wide * .97, .12)
for f, name in [(1, "Two hands"), (14, "Palms up"), (40, "Six-seven in the air"), (104, "Scale rises, catches the hands"),
                (136, "Simulation only"), (188, "Human only"), (232, "One to one"), (252, "Level: best mix")]:
    scene.timeline_markers.new(name, frame=f)
scene.frame_set(1)
H.save("The 67.blend")
print("PANS", {k: tuple(round(c, 3) for c in v) for k, v in pans.items()}, "REST", {k: tuple(round(c, 3) for c in v) for k, v in rest.items()}, "POSTTOP", round(post_top, 3))
