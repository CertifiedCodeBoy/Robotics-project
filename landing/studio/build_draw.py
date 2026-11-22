"""Scene 4.3, dap, push, draw. The two right hands fist-bump (the dap), then open, press palm to
palm and push without letting go: the contact point wobbles left and right and locks dead centre.
The red/blue meter and DRAW are live HTML on top (the page reads the "Push balance" property).
4.4 reuses the opening shot (Hero Hands.blend), so it has no file of its own.
"""
import math
import os
import sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

END = 210
scene = H.new_scene("Dap, push, draw", END)
H.render_settings(scene, 1920, 1080, "draw")
scene.render.film_transparent = False
H.lab_world(scene, strength=.3)
hands_col = H.collection("Hands", scene)
set_col = H.collection("Set", scene)
H.studio_lights(scene, scale=1.3, power=.6)

Z = .2                                     # palm centre height
ab = H.Hand("ability", "Ability", hands_col)          # left side, palm facing +X
xh = H.Hand("xhand", "XHand", hands_col)              # right side, palm facing -X
specs = [(ab, -1, H.rot(90, "Y"), lambda c, t: H.ability_fingers(c, c, c, c, thumb1=-.35 - .9 * t, thumb2=.3 + .5 * t)),
         (xh, 1, H.rot(-90, "Y"), lambda c, t: H.xhand_fingers(c, c, c, c, thumb=(.3 + .7 * t, .2, .2 + .4 * t)))]
# glTF rot about Y = Blender rot about Z (fingers stay up). side -1 faces +X, side +1 faces -X.


def reach(h, side, orient, posefn, curl, fist):
    """How far the hand sticks out toward the other hand from its palm centre."""
    h.pose(posefn(curl, fist))
    h.place((0, 0, Z), orient)
    import numpy as np
    pts = np.concatenate([h.points(o.name) for o, _, _ in h.parts if "thumb" not in o.name])
    return float((pts[:, 0] * -side).max())          # palm and fingers only: thumbs fold aside


def ease(t):
    return H.ease_in_out(min(max(t, 0), 1))


def push(f):
    """Contact x over time: a struggle that swings both ways, then locks at 0 (a draw)."""
    if f < 64:
        return 0.0
    t = (f - 64) / 24
    env = math.exp(-max(f - 96, 0) / 22) * ease((f - 64) / 10)
    return .028 * env * (math.sin(2 * math.pi * t * .55) + .35 * math.sin(2 * math.pi * t * 1.3 + 1))


# Beats: (frame, gap to the contact plane, fist 0..1). Gap 0 = touching.
beats = [(1, .3, 1), (18, .07, 1), (26, 0, 1), (34, .05, 1), (42, .06, 0), (56, .03, 0), (64, 0, 0), (END, 0, 0)]


def beat(f):
    for (a, ga, fa), (b, gb, fb) in zip(beats, beats[1:]):
        if a <= f <= b:
            u = ease((f - a) / (b - a))
            return ga + (gb - ga) * u, fa + (fb - fa) * u
    return beats[-1][1], beats[-1][2]


balance = []
for f in range(1, END + 1):
    gap, fist = beat(f)
    curl = .12 + 1.45 * fist
    c = push(f)
    tremble = .0012 * math.sin(f * 1.9) if f > 64 else 0
    for h, side, orient, posefn in specs:
        r = reach(h, side, orient, posefn, curl, fist)
        x = c + side * (gap + r + .0015)                 # the hand's front sits on the contact plane
        lean = H.rot(-side * 6 * (c / .028), "Z")       # the winning hand leans into it
        h.pose(posefn(curl, fist))
        h.place((x + tremble, 0, Z), lean @ orient)
        h.key_frame(f)
    balance.append(c)

# The page's meter reads this: -1 = Ability winning (left), +1 = XHand winning, 0 = draw.
scene["Push balance"] = 0.0
for f, c in enumerate(balance, 1):
    scene["Push balance"] = max(-1.0, min(1.0, -c / .03))
    scene.keyframe_insert('["Push balance"]', frame=f)

floor_mat = H.principled("Floor", H.PAGE["neutral"], rough=.7)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.object; floor.name = "Floor"; floor.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, .5, 1), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.name = "Wall"; wall.data.materials.append(floor_mat)
for o in (floor, wall):
    for col in list(o.users_collection): col.objects.unlink(o)
    set_col.objects.link(o)

cam = H.camera(scene, (0, -.7, .26), (0, 0, 0), lens=50)
look = Vector((0, 0, Z + .06))
def cam_key(f, dist, up):
    cam.location = look + Vector((0, -dist, up))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
cam_key(1, .95, .1)
cam_key(60, .82, .08)
cam_key(150, .7, .06)          # tighter on the lock
cam_key(END, .68, .06)
for f, name in [(1, "Hands come in"), (26, "Dap"), (64, "Push, no letting go"), (150, "Locked: DRAW")]:
    scene.timeline_markers.new(name, frame=f)
scene.frame_set(1)
H.save("Dap Push Draw.blend")
print("BALANCE range", round(min(balance), 4), round(max(balance), 4), "end", round(balance[-1], 5))
