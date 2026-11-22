"""Scene 1.2, the corners: tale of the tape, filmed as two separate shots split down the middle.

Scene "Blue corner": XHand (a right hand), upright, palm to the camera, saying hi with a finger wave.
Scene "Red corner":  Ability Hand (a left hand), upright, palm to the camera, waving hi from the wrist.
Each scene has its own camera, its own ring corner behind the hand (corner post, padded cushion, four ropes) and
renders a 960 x 1080 half. Scene "Corners split" places the two halves side by side in the video sequencer: the
page shows the same thing, with the VS and stat rows added in HTML over the middle.

Run headless from the landing/studio folder:
    blender -b --factory-startup --python build_corners.py -- "Corners.blend"

Timeline at 24 fps, 144 frames (6 s), loops end to start: both say hi the whole time
    Ability: a continuous wrist wave, one wave per second
    XHand:   a continuous finger wave, index -> pinky, one roll per second
Render target: one transparent PNG sequence per corner -> WebM with alpha. Nothing is rendered by this script.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Corners.blend"
LAST = 144
HALF = (960, 1080)
TOP_Z = 0.075                   # both hands' highest fingertip, so they line up across the split
CAM = (0.0, -0.86, 0.035)       # 85 mm, a little above hand height
CAM_ROT = (88, 0, 0)

# glTF upright pose: palm +z, toward the camera. Both hands turn 15 deg so their palms angle toward the split.
ABILITY_BASE = H.rot(-15, "Y")  # left hand in the right-hand shot
XHAND_BASE = H.rot(15, "Y")     # right hand in the left-hand shot
ABILITY_WRIST = (0.0, -0.075, 0.0)

# the ring corner, behind each hand (metres, Blender axes; camera looks along +y)
RING_FLOOR = -1.15
CORNER_Y = 2.0
ROPE_HEIGHTS = (0.5, 0.8, 1.1, 1.4)          # above the ring floor
POST_TOP = 1.5
CORNER_COLOURS = {                            # padded cushion, deep shade of each corner's field
    "blue": (0.0060, 0.0300, 0.3200, 1),     # #12319A
    "red": (0.2705, 0.0060, 0.0070, 1),      # #8E0F12
}
FIELD = {"blue": H.PAGE["cobalt"], "red": H.PAGE["signal"]}


WAVE = 24                       # frames per wrist wave; 6 per loop, so the loop is seamless


def ability_frame(f):
    """Joint angles and wrist-wave rotation for frame f: a continuous wave."""
    ph = 2 * math.pi * (f - 1) / WAVE
    angle = 24 * math.sin(ph)
    lag = 0.10 * math.sin(ph - 0.9)                         # fingers trail the wrist a little
    joints = H.ability_fingers(0.08 + lag, 0.10 + lag, 0.12 + lag, 0.15 + lag, thumb1=-0.05, thumb2=0.35)
    return joints, ABILITY_BASE @ H.about(ABILITY_WRIST, H.rot(angle, "Z"))


ROLL = 24                       # frames per finger-wave roll
STAGGER = 0.16                  # fraction of a roll between neighbouring fingers
FOLD = (1.15, 1.0)              # (proximal, distal) curl at the bottom of a fold
OPEN = (0.08, 0.06)


def xhand_frame(f):
    """A continuous finger wave, index -> pinky; ROLL divides the loop, so it is seamless."""
    curls = []
    for i in range(4):          # index, middle, ring, pinky
        ph = 2 * math.pi * ((f - 1) / ROLL - i * STAGGER)
        fold = 0.5 - 0.5 * math.cos(ph)
        curls.append((OPEN[0] + (FOLD[0] - OPEN[0]) * fold, OPEN[1] + (FOLD[1] - OPEN[1]) * fold))
    return H.xhand_fingers(*curls, thumb=(1.1, 0.35, 0.3))


def relink(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_obj(op, col, name, material, **kw):
    op(**kw)
    obj = relink(bpy.context.active_object, col)
    obj.name = name
    obj.data.materials.append(material)
    return obj


def rope_curve(col, name, start, end, sag, material, radius=0.022):
    """A rope as a bevelled curve that sags a little in the middle."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    s, e = Vector(start), Vector(end)
    for bp, co in zip(sp.bezier_points, (s, (s + e) / 2 - Vector((0, 0, sag)), e)):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(material)
    col.objects.link(obj)
    return obj


def ring_corner(col, side):
    """A ring corner seen from inside the ring: metal post with cap, rounded vinyl cushion with white piping,
    turnbuckles, four sagging ropes running forward to both sides in a V, rope-tie straps and the canvas."""
    c = CORNER_COLOURS[side]
    mats = {
        "post": H.principled(f"{side} post", (0.05, 0.05, 0.055, 1), rough=0.28, metal=0.9),
        "pad": H.principled(f"{side} cushion vinyl", c, rough=0.32, coat=0.4),
        "piping": H.principled(f"{side} piping", (0.9, 0.9, 0.9, 1), rough=0.4),
        "rope": H.principled(f"{side} rope", (0.88, 0.88, 0.86, 1), rough=0.45, sheen=0.3),
        "tie": H.principled(f"{side} rope tie", c, rough=0.5),
        "steel": H.principled(f"{side} turnbuckle", (0.6, 0.6, 0.62, 1), rough=0.25, metal=1.0),
        "floor": H.principled(f"{side} canvas", (0.82, 0.82, 0.80, 1), rough=0.95),
    }
    base = Vector((0, CORNER_Y, RING_FLOOR))
    post = add_obj(bpy.ops.mesh.primitive_cylinder_add, col, f"{side} corner post", mats["post"],
                   radius=0.05, depth=POST_TOP, vertices=48, location=base + Vector((0, 0, POST_TOP / 2)))
    post.modifiers.new("Rounded edges", "BEVEL").width = 0.01
    add_obj(bpy.ops.mesh.primitive_uv_sphere_add, col, f"{side} post cap", mats["post"],
            radius=0.06, location=base + Vector((0, 0, POST_TOP)))

    # the cushion wraps the corner from below the bottom rope to above the top rope
    pad_lo, pad_hi = ROPE_HEIGHTS[0] - 0.12, ROPE_HEIGHTS[-1] + 0.14
    pad_h = pad_hi - pad_lo
    pad = add_obj(bpy.ops.mesh.primitive_cube_add, col, f"{side} corner cushion", mats["pad"],
                  size=1, location=base + Vector((0, -0.09, pad_lo + pad_h / 2)))
    pad.scale = (0.26, 0.16, pad_h)
    pad.rotation_euler = (0, 0, math.radians(45))
    bev = pad.modifiers.new("Soft edges", "BEVEL")
    bev.width, bev.segments, bev.limit_method = 0.045, 6, "NONE"
    pad.modifiers.new("Smooth", "SUBSURF").levels = 1
    for poly in pad.data.polygons:
        poly.use_smooth = True
    for k, z in enumerate((pad_lo + 0.05, pad_hi - 0.05)):           # white piping bands near top and bottom
        band = add_obj(bpy.ops.mesh.primitive_cube_add, col, f"{side} piping {k + 1}", mats["piping"],
                       size=1, location=base + Vector((0, -0.09, z)))
        band.scale = (0.27, 0.17, 0.012)
        band.rotation_euler = (0, 0, math.radians(45))
        band.modifiers.new("Soft edges", "BEVEL").width = 0.004

    length, ang = 3.6, math.radians(45)
    for side_sign in (-1, 1):
        tag = "R" if side_sign > 0 else "L"
        d = Vector((side_sign * math.sin(ang), -math.cos(ang), 0))  # forward toward the camera, out to one side
        heading = math.atan2(d.x, -d.y)
        for i, h in enumerate(ROPE_HEIGHTS):
            anchor = base + Vector((0, 0, h))
            # turnbuckle: a short steel bar from the post to where the rope starts (mostly behind the cushion)
            tb_start, tb_end = anchor + d * 0.05, anchor + d * 0.24
            tb = add_obj(bpy.ops.mesh.primitive_cylinder_add, col, f"{side} turnbuckle {tag}{i + 1}",
                         mats["steel"], radius=0.008, depth=(tb_end - tb_start).length, vertices=16,
                         location=(tb_start + tb_end) / 2)
            tb.rotation_euler = (math.radians(90), 0, heading)
            rope_curve(col, f"{side} rope {tag}{i + 1}", tb_end, anchor + d * length,
                       0.035 + 0.005 * i, mats["rope"])
        # a rope-tie strap binding the four ropes together, about 1.3 m out
        t = base + d * 1.3
        tie = add_obj(bpy.ops.mesh.primitive_cube_add, col, f"{side} rope tie {tag}", mats["tie"],
                      size=1, location=t + Vector((0, 0, (ROPE_HEIGHTS[0] + ROPE_HEIGHTS[-1]) / 2 - 0.012)))
        tie.scale = (0.05, 0.012, ROPE_HEIGHTS[-1] - ROPE_HEIGHTS[0] + 0.06)
        tie.rotation_euler = (0, 0, heading)
        tie.modifiers.new("Soft edges", "BEVEL").width = 0.004

    floor = add_obj(bpy.ops.mesh.primitive_plane_add, col, f"{side} ring canvas", mats["floor"],
                    size=1, location=base + Vector((0, -2.0, 0)))
    floor.scale = (6, 6, 1)


def arena_lights(col, side):
    """Spotlights: one over the fighter, one on the corner; the general light is dimmed so they read."""
    hand_target = (0.0, 0.0, -0.02)
    H.spot_light(col, f"{side} fighter spot", (0.15, -0.55, 1.1), hand_target, 80, 28, blend=0.5,
                 color=(1.0, 0.96, 0.9), radius=0.08)
    H.spot_light(col, f"{side} corner spot", (0.4, CORNER_Y - 1.6, RING_FLOOR + 3.2),
                 (0, CORNER_Y, RING_FLOOR + 1.0), 900, 30, blend=0.6, color=(1.0, 0.97, 0.92), radius=0.15)


def corner_scene(name, side, sc=None):
    sc = sc or bpy.data.scenes.new(name)
    sc.render.fps = H.FPS
    sc.frame_start, sc.frame_end = 1, LAST
    H.render_settings(sc, *HALF, f"corner-{side}")
    H.camera(sc, CAM, CAM_ROT, lens=85, focus=-CAM[1], fstop=5.6)
    H.studio_lights(sc, scale=1.0, power=0.45)
    H.lab_world(sc, strength=0.25)
    ring = H.collection(f"{name} ring", sc)
    ring_corner(ring, side)
    arena_lights(ring, side)
    review = H.collection(f"{name} review backdrop (not rendered)", sc)
    H.review_plane(review, f"{name} field", FIELD[side], (12, 8), (0, 5.0, 0))
    return sc


def measure(hand, joints, orient):
    hand.pose(joints)
    hand.place((0, 0, 0), orient)
    return hand.bounds()


def level(hand, joints, orient):
    """Palm centre on the shot's centre line, highest fingertip at TOP_Z (wrist pieces differ in length, so they
    are left to run off the bottom of the frame)."""
    lo, hi = measure(hand, joints, orient)
    return (0.0, 0.0, TOP_Z - hi.z)


# the file opens on the first scene, so that one is the Blue corner (with something to look at)
blue = corner_scene("Blue corner", "blue", H.new_scene("Blue corner", LAST))
red = corner_scene("Red corner", "red")
main = bpy.data.scenes.new("Corners split")
main.render.fps = H.FPS
main.frame_start, main.frame_end = 1, LAST

xhand = H.Hand("xhand", "XHand", H.collection("XHand", blue), mirror=False)
ability = H.Hand("ability", "Ability", H.collection("Ability Hand", red), mirror=True, size=1.22)
# level the two: same palm centre line, same fingertip height
XHAND_POS = level(xhand, xhand_frame(1), XHAND_BASE)
ABILITY_POS = level(ability, ability_frame(1)[0], ABILITY_BASE)

for f in range(1, LAST + 1):
    j, o = ability_frame(f)
    ability.pose(j)
    ability.place(ABILITY_POS, o)
    xhand.pose(xhand_frame(f))
    xhand.place(XHAND_POS, XHAND_BASE)
    ability.key_frame(f)
    xhand.key_frame(f)

# the split preview: the two shots side by side, exactly as the page lays them out
main.render.resolution_x, main.render.resolution_y = 1920, 1080
main.render.sequencer_gl_preview = "MATERIAL"
se = main.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
for sc, x, ch in ((blue, -480, 1), (red, 480, 2)):
    s = strips.new_scene(sc.name, sc, ch, 1)
    s.frame_final_duration = LAST
    if hasattr(s, "fit_method"):
        s.fit_method = "ORIGINAL"
    s.transform.offset_x = x

for sc in (main, blue, red):
    sc.frame_set(30)
H.save(OUT)
print(f"saved {OUT}")
