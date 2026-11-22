"""Scene 2.2, Round 1: the Ability Hand pushes the box into the target.

Same ring and camera as 2.1, starting where 2.1 ends (state/ring_2_1_end.json): the XHand stands beside the box
(the page dims it with a gradient), the Ability Hand stands on its fingertips in the red corner.

The Ability Hand hops on its fingertips: it sinks low, springs, and lands fingertips first. One jump takes it from
its corner to behind the box, turning in the air to face the camera. Then it gets low and crawls on its four
fingers (thumb tucked): closing the fingers on the canvas pulls it forward, opening them shoves the box. The push is off-centre, so the box slides and
turns, and ends in a red target outline on the canvas (the paper's task: push a box until it reaches a target pose).
Its six motor angles are written out per frame (state/round1_ability_joints.json) for the ROUND 1 number row.

The Ability Hand has one motor per finger, so it walks with the whole-body solve in walker.py: its palm bobs and
rocks a little to keep planted fingertips in place, and it crouches and lands on bent fingers.

Run headless from the landing/studio folder (the last number: jumps from the corner to the box, 1 or 2):
    blender -b --factory-startup --python build_round1.py -- "Round 1.blend" 1
    blender -b --factory-startup --python build_round1.py -- "Round 1 two hops.blend" 2

Timeline at 24 fps (about 8-9 s; the exact length is printed)
    1-16     both where 2.1 left them
    16-      the Ability Hand winds up, jumps from its corner (once, or twice) and lands behind the box;
             the target pops in at 40
             it stands a moment, gets down onto its palm and crawls: close the fingers (pull forward), open them
             (the tips shove the box), put them down again; repeat until the box is in the target, then stand up
    last 40  hold, breathing
Render target: transparent PNG sequence -> WebM with alpha. Nothing is rendered by this script.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H  # noqa: E402
import walker as WK  # noqa: E402
from ringset import BOX, make_box, ring_scene, target_outline  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "Round 1.blend"
JUMPS = int(ARGS[1]) if len(ARGS) > 1 else 1          # jumps from the corner to the box: 1 or 2
TAG = "" if JUMPS == 1 else f" ({JUMPS} hops)"
LAST = 400                                            # trimmed to the motion's length below
STATE = json.load(open(os.path.join(H.HERE, "state", "ring_2_1_end.json")))

JUMP_START = 16                        # the jump(s) from the corner to behind the box start here
JUMP = {1: dict(height=0.05), 2: dict(height=0.034, crouch=9, settle=8)}[JUMPS]
PUSH_PAUSE = 10                        # frames standing behind the box before it gets down to push
CRAWLERS = ("index", "middle", "ring", "pinky")   # the push is a crawl on the four fingers; the thumb tucks in
TUCK = (-0.1, 0.35)                    # thumb (q1, q2), tucked
LOWER, CRAWL, OPEN, REPLANT, RISE = 12, 11, 6, 5, 14     # frames for each phase
LUNGE = 0.018                          # the palm slides forward as the fingers open, so each shove goes further
LOW_PITCH = math.radians(7)            # low down, the front of the hand tips forward a little: tips stay low
OPEN_Q = 0.30                          # how far the fingers open: enough to shove, not so far they rise over the box
MAX_CRAWLS = 7
TARGET_POP = 40

BOX_START = (0.0, 0.0, 0.0)            # x, y, yaw (deg)
BOX_END = (0.008, -0.07, -30.0)        # slid toward the camera and turned clockwise (seen from above)
CONTACT_X = 0.026                      # the hand pushes off-centre on the far face (box-local x): that turns the box
FRONT_MARGIN = 0.004                   # the hand's planned track runs this far behind the box's planned path
GAP = 0.0008                           # the box only moves when the hand's front pushes it: kept this close

scene = ring_scene("2.2 Round 1" + TAG, LAST, "round1-2-2" + ("" if JUMPS == 1 else f"-{JUMPS}hops"), with_box=False)
props = H.collection("Box and target")
box = make_box(props)
box.rotation_mode = "XYZ"


# ---------------------------------------------------------------- the target outline, at the box's end pose
target = target_outline(props)
for f, sc in ((1, 0.0001), (TARGET_POP, 0.0001), (TARGET_POP + 6, 1.08), (TARGET_POP + 10, 1.0)):
    target.scale = (sc, sc, 1)
    target.keyframe_insert("scale", frame=f)


def push_u(t):
    return H.ease_in_out(min(1.0, max(0.0, (t - PUSH[0]) / (PUSH[1] - PUSH[0]))))


def box_pose(u):
    return tuple(a + (b - a) * u for a, b in zip(BOX_START, BOX_END))


def box_matrix(pose):
    x, y, yaw = pose
    return Matrix.Translation((x, y, BOX / 2)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")



# ---------------------------------------------------------------- the XHand: standing where 2.1 left it
hands = H.collection("Fighters")
xhand = H.Hand("xhand", "XHand", hands)
xs = STATE["xhand"]
xhand.pose(xs["joints"])
xhand.place(xs["pos"], Matrix(xs["orient"]))
xhand.key_frame(1)

# ---------------------------------------------------------------- the Ability Hand
ability = H.Hand("ability", "Ability", hands, mirror=False, size=1.22)   # a right hand from Act 2 on (the dap needs two)
AB = WK.ability_walker(ability)
AB_STAND, NEUTRAL = AB.stand()
AB_Z = AB.unpack(AB_STAND)[0]

# how far the hand reaches forward, low down where the box is (ground frame: fingers along +x)
stand_pts = AB.all_points(AB_STAND, 0, 0, 0)
FRONT = float(stand_pts[stand_pts[:, 2] < BOX + 0.004][:, 0].max())


def push_ground(pose):
    """Palm ground track that keeps the hand's front just behind the box's far face, square to it, off-centre."""
    n = Matrix.Rotation(math.radians(pose[2]), 3, "Z") @ Vector((0, 1, 0))      # far face, outward
    c = box_matrix(pose) @ Vector((CONTACT_X, BOX / 2, -BOX / 2))
    origin = c + n * (FRONT + FRONT_MARGIN)
    return origin.x, origin.y, math.atan2(-n.y, -n.x)


SX, SY, SYAW = STATE["ability"]["ground"]
G0 = push_ground(box_pose(0.0))


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


yaw_d = wrap(G0[2] - SYAW)
LAND = (G0[0] + 0.022, G0[1] + 0.012, G0[2])           # lands a little right of the push spot, clear of the XHand
APPROACH = [(SX + (LAND[0] - SX) * k / JUMPS, SY + (LAND[1] - SY) * k / JUMPS, SYAW + yaw_d * k / JUMPS)
            for k in range(JUMPS + 1)]
# (frames standing before it, from, to, hop settings)
SEGMENTS = [(JUMP_START - 1 if k == 0 else 2, APPROACH[k], APPROACH[k + 1], JUMP) for k in range(JUMPS)]

HALF = BOX / 2


def gap_to_box(pts, u):
    """Signed distance from the hand to the box at path position u (negative = inside)."""
    m = box_matrix(box_pose(u))
    rot = np.array(m.to_3x3())
    lp = (pts - np.array(m.translation)) @ rot          # box axes
    out = np.maximum(np.abs(lp) - HALF, 0)
    dist = np.sqrt((out ** 2).sum(axis=1))
    inside = (np.abs(lp) < HALF).all(axis=1)
    if inside.any():
        return -float((HALF - np.abs(lp[inside])).min(axis=1).max())
    return float(dist.min())


# the whole motion, frame by frame; the box moves only as far as the hand shoves it (and never back)
motion, box_u, u = {}, {}, 0.0
vec, cur, f = np.array(STATE["ability"]["vec"]), (SX, SY, SYAW), 1


def record(fr, x, y, yaw, v):
    global u
    motion[fr] = (x, y, yaw, v.copy())
    pts = AB.all_points(v, x, y, yaw)
    if gap_to_box(pts, u) < GAP:
        lo, hi = u, u + 0.25
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if gap_to_box(pts, mid) < GAP else (lo, mid)
        u = hi
    box_u[fr] = u


def planted(spots):
    return {k: (p, *WK.PLANTED) for k, p in spots.items()}


def stand_until(last):
    global vec, f
    while f <= last:
        feet = planted({k: WK.ground(*cur) @ NEUTRAL[k] for k in AB.legs})
        vec = AB.solve(*cur, feet, vec, AB_Z + 0.0025 * math.sin(2 * math.pi * (f - 1) / 48))
        record(f, *cur, vec)
        f += 1


for wait, a, b, kw in SEGMENTS:                        # the jump(s) to the box
    t0 = f - 1 + wait
    stand_until(t0)
    frames, vec, fe = WK.hop(AB, a, b, t0, vec, NEUTRAL, AB_Z, **kw)
    for fr in sorted(frames):
        record(fr, *frames[fr])
    f, cur = fe + 1, b
stand_until(f - 1 + PUSH_PAUSE)
jumps_end = f - 1

# ---- the push: a crawl on four fingers, thumb tucked. It gets down onto its palm; then, until the box is there:
#      closing the fingers on the canvas pulls it forward, opening them shoves the box, and they go back down.
AB.rest["thumb"] = TUCK
Z_LOW, LOW_W = AB_Z - 0.03, 0.15          # asks for low; the palm stops on the canvas (nothing but feet may sink)
LOW = dict(z_weight=LOW_W, pitch_nom=LOW_PITCH, pitch_weight=1.0)
feet = {k: WK.ground(*cur) @ NEUTRAL[k] for k in CRAWLERS}
thumb0 = vec[3:5].copy()
for i in range(1, LOWER + 1):                          # get down onto the palm, thumb tucking in
    e = H.ease_in_out(i / LOWER)
    vec = AB.solve(*cur, planted(feet), vec, AB_Z + (Z_LOW - AB_Z) * e, z_weight=LOW_W, pitch_nom=LOW_PITCH * e,
                   pitch_weight=1.0)
    vec[3:5] = thumb0 + (np.array(TUCK) - thumb0) * e
    record(f, *cur, vec)
    f += 1

# how far the low hand reaches forward, near the canvas (in its own ground frame)
pts = AB.all_points(vec, *cur)
cs, sn = math.cos(cur[2]), math.sin(cur[2])
rel_x = (pts[:, 0] - cur[0]) * cs + (pts[:, 1] - cur[1]) * sn
FRONT_LOW = float(rel_x[pts[:, 2] < BOX + 0.004].max())


def low_ground(pose):
    """Where the low palm sits so its front is just behind the box's far face, square to it, off-centre."""
    n = Matrix.Rotation(math.radians(pose[2]), 3, "Z") @ Vector((0, 1, 0))
    p = box_matrix(pose) @ Vector((CONTACT_X, BOX / 2, -BOX / 2)) + n * (FRONT_LOW + 0.004)
    return p.x, p.y, math.atan2(-n.y, -n.x)


crawls = 0
while u < 1.0 and crawls < MAX_CRAWLS:
    crawls += 1
    a, b = cur, low_ground(box_pose(u))
    dyaw = wrap(b[2] - a[2])
    for i in range(1, CRAWL + 1):                      # close the fingers on the canvas: it pulls itself forward
        e = H.ease_in_out(i / CRAWL)
        pos = (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] + dyaw * e)
        vec = AB.solve(*pos, planted(feet), vec, Z_LOW, **LOW)
        vec[3:5] = TUCK
        record(f, *pos, vec)
        f += 1
    cur = b
    v0, v_open = vec.copy(), vec.copy()
    v_open[5:9] = np.minimum(v_open[5:9], OPEN_Q)      # the four fingers' joints, opened
    fwd = Vector((math.cos(cur[2]), math.sin(cur[2]), 0))
    for i in range(1, OPEN + 1):                       # open them: the tips swing forward into the box
        e = H.ease_out(i / OPEN)
        pos = (cur[0] + fwd.x * LUNGE * e, cur[1] + fwd.y * LUNGE * e, cur[2])
        record(f, *pos, v0 + (v_open - v0) * e)
        f += 1
    cur = (cur[0] + fwd.x * LUNGE, cur[1] + fwd.y * LUNGE, cur[2])
    zz, pp, rr, prm = AB.unpack(v_open)                # put them back down a little behind where they reached
    W = AB.fk(prm)
    M = WK.body_matrix(cur[0], cur[1], zz, cur[2], pp, rr)
    back = Vector((math.cos(cur[2]), math.sin(cur[2]), 0)) * 0.03
    new_feet = {}
    for k in CRAWLERS:
        q = AB.contact_point(W, k, M) - back
        new_feet[k] = Vector((q.x, q.y, 0.0))
    v_down = AB.solve(*cur, planted(new_feet), v_open, zz, iters=30, z_weight=2.0, pitch_nom=LOW_PITCH, pitch_weight=1.0)
    v_down[3:5] = TUCK
    for i in range(1, REPLANT + 1):
        record(f, *cur, v_open + (v_down - v_open) * H.ease_in_out(i / REPLANT))
        f += 1
    vec, feet = v_down, new_feet
push_end = f - 1

for i in range(1, RISE + 1):                           # and back up onto the four fingers
    e = H.ease_in_out(i / RISE)
    vec = AB.solve(*cur, planted(feet), vec, Z_LOW + (AB_Z - Z_LOW) * e, z_weight=LOW_W + (0.08 - LOW_W) * e,
                   pitch_nom=LOW_PITCH * (1 - e), pitch_weight=1.0 - 0.65 * e)
    vec[3:5] = TUCK
    record(f, *cur, vec)
    f += 1
LAST = f + 40
scene.frame_end = LAST
while f <= LAST:                                       # hold, breathing
    vec = AB.solve(*cur, planted(feet), vec, AB_Z + 0.0025 * math.sin(2 * math.pi * (f - 1) / 48))
    vec[3:5] = TUCK
    record(f, *cur, vec)
    f += 1
print(f"motion: {JUMPS} jump(s), landed by frame {jumps_end}; {crawls} crawls, push done at {push_end}; ends {LAST}")

rows = []
for fr in range(1, LAST + 1):
    x, y, yaw, v = motion[fr]
    AB.place(v, x, y, yaw)
    ability.key_frame(fr)
    rows.append(WK.ability_degrees(AB, v))
box_u = [box_u[fr] for fr in range(1, LAST + 1)]

for f, uu in enumerate(box_u, start=1):
    bx, by, byaw = box_pose(uu)
    box.location = (bx, by, BOX / 2)
    box.rotation_euler = (0, 0, math.radians(byaw))
    box.keyframe_insert("location", frame=f)
    box.keyframe_insert("rotation_euler", frame=f)
end = box_pose(box_u[-1])
target.location = (end[0], end[1], 0.0006)                # the target is where the push takes the box
target.rotation_euler = (0, 0, math.radians(end[2]))
print(f"box: ends {box_u[-1]:.2f} of the planned path, at ({end[0]:.3f}, {end[1]:.3f}), turned {end[2]:.1f} deg")
json.dump({"fps": H.FPS, "joints": list(WK.ABILITY_ACTUATED), "degrees": rows},
          open(os.path.join(H.HERE, "state", f"round1{'' if JUMPS == 1 else f'_{JUMPS}hops'}_ability_joints.json"), "w"))

if JUMPS == 1:                                         # where everything ends, so 2.3 starts exactly here
    json.dump({"ability": {"ground": list(cur), "vec": [float(v) for v in vec]}, "box": list(end),
               "xhand": STATE["xhand"]}, open(os.path.join(H.HERE, "state", "round1_end.json"), "w"), indent=1)

scene.frame_set(1)
H.save(OUT)
print(f"saved {OUT}")
