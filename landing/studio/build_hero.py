"""Scene 1.1, opening shot: two DexWM robot hands reaching toward each other, fingertips almost touching.

Left:  Ability Hand, 6 DoF, mirrored into a left hand, relaxed, index drooping.
Right: XHand, 12 DoF, pointing, index straight.

Run headless from the landing/studio folder:
    blender -b --factory-startup --python build_hero.py -- "Hero Hands.blend"

Timeline at 24 fps
    1-72    intro: both hands glide in from the frame edges, fingers settle into the pose
    72-168  idle loop: slow opposite bob and finger breathing; frame 168 equals frame 72, so 73-168 loops
Render target: transparent PNG sequence -> WebM with alpha. Nothing is rendered by this script.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector  # noqa: E402

import handlib as H  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Hero Hands.blend"
INTRO_END = 72
LOOP_END = 168
GAP = 0.014                     # metres between the two index fingertips
SLIDE = 0.30                    # how far off-frame each hand starts


def ability_pose(t):            # t: 0 = open, 1 = final
    q = lambda a, b: a + (b - a) * t
    return H.ability_fingers(q(0.05, 0.30), q(0.05, 0.50), q(0.05, 0.66), q(0.05, 0.80),
                             thumb1=q(-0.15, -0.55), thumb2=q(0.1, 0.4))


def xhand_pose(t):
    q = lambda a, b: a + (b - a) * t
    return H.xhand_fingers(index=(q(0.05, 0.02), q(0.05, 0.04)),
                           middle=(q(0.1, 0.55), q(0.1, 0.65)),
                           ring=(q(0.1, 0.85), q(0.1, 0.85)),
                           pinky=(q(0.1, 1.05), q(0.1, 0.95)),
                           thumb=(q(0.2, 0.55), q(0.1, 0.35), q(0.1, 0.45)))


# glTF-space orientation of each hand (applied after upright, and after the mirror for the Ability Hand)
# XHand: fingers point left (-x), palm faces down and turns 25 deg toward the camera, fingertips dip 4 deg
XHAND_ORIENT = H.rot(4, "Z") @ H.rot(-25, "X") @ H.basis((0, 0, 1), (-1, 0, 0), (0, -1, 0))
# Ability: fingers point right (+x), palm down, back of the hand turned 25 deg toward the camera (thumb tucks under),
# the whole hand pitched 10 deg down
ABILITY_ORIENT = H.rot(-10, "Z") @ H.rot(25, "X") @ H.basis((0, 0, -1), (1, 0, 0), (0, -1, 0))

scene = H.new_scene("Hero", LOOP_END)
hands = H.collection("Hands")
ability = H.Hand("ability", "Ability", hands, mirror=True, size=1.22)   # scaled so the two read as equals
xhand = H.Hand("xhand", "XHand", hands)

# final pose at the origin, then measure the fingertips and slide the hands so they meet with GAP
ability.pose(ability_pose(1.0))
xhand.pose(xhand_pose(1.0))
ability.place((0, 0, 0), ABILITY_ORIENT)
xhand.place((0, 0, 0), XHAND_ORIENT)
a_tip = ability.extreme("index_L2", (1, 0, 0))          # Ability's fingertip: rightmost point
g_tip = xhand.extreme("index_rota_tip", (-1, 0, 0))     # XHand's fingertip: leftmost point
A_FINAL = Vector((-GAP / 2 - a_tip.x, -a_tip.y, -a_tip.z))
G_FINAL = Vector((GAP / 2 - g_tip.x, -g_tip.y, -g_tip.z))

for f in range(1, LOOP_END + 1):
    if f <= INTRO_END:
        t = H.ease_out((f - 1) / (INTRO_END - 1))
        settle = H.ease_out(min(1.0, max(0.0, (f - 12) / (INTRO_END - 12))))   # fingers settle a little later
        a_pose, g_pose = ability_pose(settle), xhand_pose(settle)
        a_off = A_FINAL + Vector((-SLIDE * (1 - t), 0, -0.04 * (1 - t)))
        g_off = G_FINAL + Vector((SLIDE * (1 - t), 0, 0.04 * (1 - t)))
    else:
        ph = 2 * math.pi * (f - INTRO_END) / (LOOP_END - INTRO_END)
        bob = 0.0025 * math.sin(ph)
        a_pose, g_pose = ability_pose(1.0), xhand_pose(1.0)
        breathe = 0.035 * math.sin(ph + 0.6)
        for k in ("middle", "ring", "pinky"):
            a_pose[f"{k}_q1"] += breathe
            a_pose[f"{k}_q2"] = H.ability_coupled(a_pose[f"{k}_q1"])
        for k in ("mid", "ring", "pinky"):
            g_pose[f"right_hand_{k}_joint1"] -= breathe * 0.6
        a_off = A_FINAL + Vector((0, 0, bob))
        g_off = G_FINAL + Vector((0, 0, -bob))
    ability.pose(a_pose)
    xhand.pose(g_pose)
    ability.place(a_off, ABILITY_ORIENT)
    xhand.place(g_off, XHAND_ORIENT)
    ability.key_frame(f)
    xhand.key_frame(f)

H.camera(scene, (0.0, -0.54, -0.006), (90, 0, 0), lens=50, focus=0.54)
H.studio_lights(scene)
H.lab_world(scene)
review = H.collection("Review backdrop (not rendered)")
H.review_plane(review, "Cobalt field", H.PAGE["cobalt"], (3, 3), (0, 0.35, 0))
H.render_settings(scene, 1920, 960, "hero")
scene.frame_set(INTRO_END)
H.save(OUT)
print(f"saved {OUT}: Ability tip {a_tip}, XHand tip {g_tip}")
