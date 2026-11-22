"""Scene 2.1, into the ring: a white ring on a white page, filmed low and ultra-wide (a 0.5x phone lens at the ropes).

Blue corner (back left): the XHand sits flat on its palm, gets up onto its fingertips and walks to the box.
Red corner (back right): the Ability Hand stands on its fingertips too, facing the centre, and watches.
A dark box waits in the middle of the canvas. Only the corner pads and the rope ties carry colour.

The ring is hand-sized: a hand standing on its wrist is about as tall as a boxer to the top rope.

Run headless from the landing/studio folder:
    blender -b --factory-startup --python build_ring.py -- "Ring.blend"

Timeline at 24 fps, 216 frames (9 s)
    1-20     both wait in their corners; the XHand lies flat on its palm
    20-66    it gets up: plants the thumb out to the side, rolls up onto it, tucks the fingers under one at a time,
             then pushes up to standing and levels out
    68-158   it walks to the box one finger at a time (thumb, index, middle, ring, pinky); planted tips stay put
    158-216  it settles beside the box and taps its index twice, impatient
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

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Ring.blend"
LAST = 216

from ringset import *  # noqa: E402,F401,F403  (the ring, camera and lights)
from ringset import make_box, ring_scene  # noqa: E402
import walker as WK  # noqa: E402

# ---------------------------------------------------------------- the XHand's walk
# It walks one finger at a time (thumb, index, middle, ring, pinky), the other four planted. Each fingertip is placed by
# solving its two joints (IK), so planted tips sit exactly on the canvas and don't slide, and the palm stays level.
SIT = (0.12, 0.10)                 # (proximal, distal) curl, lying flat on the palm
STAND = (1.05, 0.55)               # seed pose on the fingertips; IK then puts each tip on the canvas
TUCKED_THUMB = (0.35, 0.95, 0.9)  # (bend, rota1, rota2) while it sits
FINGERS = ("index", "middle", "ring", "pinky")
ORDER = ("thumb",) + FINGERS        # the step order; the thumb walks too, out at the side
TIP = {"thumb": "thumb_rota_tip", "index": "index_rota_tip", "middle": "mid_tip", "ring": "ring_tip",
       "pinky": "pinky_tip"}
# the thumb walks on (bend, rota1): its two outer joints swing along nearly the same arc, so they can't set height
# and step position separately; the sideways bend can. The outer joint is held nearly straight.
LIMITS = {"thumb": ((0.0, 1.83), (-1.05, 1.57))}
THUMB = {"r2": TUCKED_THUMB[2]}
PERIOD = 18                        # frames per cycle; each finger swings once, for a fifth of it
SWING = 0.2
LIFT = 0.012                       # how high a stepping fingertip clears the canvas
N_CYCLES = 5
WALK_START = 68
WALK_END = WALK_START + N_CYCLES * PERIOD
XHAND_CORNER = Vector((-0.235, 0.215, 0))   # where it sits, in the blue corner
STOP = Vector((-0.145, -0.03, 0))          # palm centre when it stops: beside the box, toward the camera, its
#                                            thumb clear of the space behind the box (the Ability Hand pushes from there)
CLEAR = 0.007                              # gap kept between the hand and the box
SETTLE = 0.003                             # the palm dips a little when it stops


def lerp(a, b, t):
    return a + (b - a) * t


def walk_orient(w):
    """glTF rotation: fingers along Blender direction w, palm flat and facing straight down."""
    fwd = Vector((w.x, 0, -w.y)).normalized()      # Blender (x, y, 0) -> glTF (x, 0, -y)
    down = Vector((0, -1, 0))
    return H.basis(fwd.cross(down), fwd, down)


def finger_joints(curls, r2=None):
    r = THUMB["r2"] if r2 is None else r2
    return H.xhand_fingers(*(curls[k] for k in FINGERS), thumb=(*curls["thumb"], r))


# ---------------------------------------------------------------- build
scene = ring_scene("2.1 Into the ring", LAST, "ring-2-1")

hands = H.collection("Fighters")
xhand = H.Hand("xhand", "XHand", hands)
ability = H.Hand("ability", "Ability", hands, mirror=False, size=1.22)   # a right hand from Act 2 on (the dap needs two)

# -- XHand: everything below is in "body" coordinates (rig at the origin), then shifted into place per frame
w = (STOP - XHAND_CORNER).normalized()             # blue corner -> beside the box
ORIENT_X = walk_orient(w)
xhand.pose(finger_joints({**{k: STAND for k in FINGERS}, "thumb": TUCKED_THUMB[:2]}))
xhand.place((0, 0, 0), ORIENT_X)
RIG0 = xhand.rig.matrix_basis.copy() @ xhand.inner.matrix_basis
xhand.points()                                       # builds the vertex cache
LOCAL = xhand._local
TIP_PART = {k: next(p for p in xhand.parts if TIP[k] in p[0].name) for k in ORDER}
LINK2 = {"thumb": "thumb_rota_link2", "index": "index_rota_link2", "middle": "mid_link2", "ring": "ring_link2", "pinky": "pinky_link2"}
LINK2_PART = {k: next(p for p in xhand.parts if LINK2[k] in p[0].name) for k in ORDER}


def part_points(W, part):
    o, bi, G = part
    M = RIG0 @ H.C @ xhand.up @ W[bi] @ G @ H.CI
    return (LOCAL[o.name] @ np.array(M).T)[:, :3]


def all_points(curls):
    W = H.fk(xhand.bodies, finger_joints(curls))
    return np.vstack([part_points(W, p) for p in xhand.parts])


def tip_points(curls, k):
    """The points a finger stands on: its tip; for the thumb, its whole last segment (the tip is a small cap on it)."""
    W = H.fk(xhand.bodies, finger_joints(curls))
    if k == "thumb":
        return np.vstack([part_points(W, TIP_PART[k]), part_points(W, LINK2_PART[k])])
    return part_points(W, TIP_PART[k])


def lowest_tip(curls, k):
    p = tip_points(curls, k)
    return p[np.argmin(p[:, 2])]


SEED = {**{kk: STAND for kk in FINGERS}, "thumb": TUCKED_THUMB[:2]}
CONTACT = {k: int(np.argmin(tip_points(SEED, k)[:, 2])) for k in FINGERS}   # the pad vertex that meets the canvas


def solve(k, target, seed):
    """Two-joint IK: curl finger k so its fingertip pad lands on target, matching height and position along the
    walk exactly (the finger's sideways position is set by the hand). A last pass lifts it if any other point of
    the fingertip would dip below the target height."""
    target = Vector(target)
    q = np.array(seed, float)

    def pad(qq, lift):
        c = dict(SEED)
        c[k] = (float(qq[0]), float(qq[1]))
        p = Vector(tip_points(c, k)[CONTACT[k]])
        d = p - (target + Vector((0, 0, lift)))
        return np.array([d.dot(w), d.z])

    def newton(q, lift):
        for _ in range(60):
            r = pad(q, lift)
            if np.abs(r).max() < 1e-5:
                break
            J = np.zeros((2, 2))
            for i in range(2):
                dq = q.copy()
                dq[i] += 1e-4
                J[:, i] = (pad(dq, lift) - r) / 1e-4
            step = np.linalg.solve(J.T @ J + 1e-7 * np.eye(2), J.T @ r)
            step *= min(1.0, 0.08 / max(1e-9, np.abs(step).max()))     # small steps: no jumping to another branch
            (a0, a1), (b0, b1) = LIMITS.get(k, ((0.0, 1.9), (0.0, 1.9)))
            q = np.clip(q - step, (a0, b0), (a1, b1))
        return q, np.abs(pad(q, lift)).max()

    lift = 0.0
    for _ in range(4):
        tries = [newton(np.array(x, float), lift) for x in (q, seed, Q_STAND.get(k, SEED[k]) if "Q_STAND" in globals() else SEED[k])]
        good = [t for t in tries if t[1] < 1e-4]
        q = min(good or tries, key=lambda t: (t[1] if not good else np.abs(t[0] - np.array(seed)).sum()))[0]
        c = dict(SEED)
        c[k] = (float(q[0]), float(q[1]))
        W = H.fk(xhand.bodies, finger_joints(c))
        dip = target.z - min(part_points(W, TIP_PART[k])[:, 2].min(), part_points(W, LINK2_PART[k])[:, 2].min())
        if dip < 5e-5:
            break
        lift += dip
    return (float(q[0]), float(q[1]))


# standing: the palm stays level; the knuckle line is arched, so each finger finds the canvas with its own curl
def pad_at(k, j1, j2=None):
    j2 = SEED[k][1] if j2 is None else j2
    c = dict(SEED)
    c[k] = (j1, j2)
    return Vector(tip_points(c, k)[CONTACT[k]])


GRID = np.linspace(0.2, 1.85, 166)
PADS = {k: [pad_at(k, float(j)) for j in GRID] for k in FINGERS}
REACH_NEEDED = 0.04          # metres of fore-aft reach each fingertip needs at canvas height


def window(k, z):
    """Fore-aft span (along the walk) where finger k's pad can sit on a canvas at height z."""
    xs = [p.dot(w) for p in PADS[k] if p.z <= z]
    return (min(xs), max(xs)) if xs else (0.0, 0.0)


Z0 = float(np.mean([pad_at(k, STAND[0]).z for k in FINGERS]))
while min(window(k, Z0)[1] - window(k, Z0)[0] for k in FINGERS) < REACH_NEEDED:
    Z0 += 0.002              # palm a little lower, fingers more bent, more reach

# the thumb: pick the sideways bend and outer-joint curl that give it the most fore-aft reach at canvas height,
# preferring a thumb that stands out at the side of the palm rather than tucked underneath it
THUMB_GRID = np.linspace(-1.0, 1.55, 103)
SIDE = Vector((-w.y, w.x, 0))
best = None
for bend in np.linspace(0.2, 1.8, 17):
    for r2 in (0.0, 0.3, 0.6):
        THUMB["r2"] = r2
        SEED["thumb"] = (float(bend), 0.3)
        c0 = int(np.argmin(tip_points(SEED, "thumb")[:, 2]))
        pads = []
        for j in THUMB_GRID:
            c = dict(SEED)
            c["thumb"] = (float(bend), float(j))
            pads.append(Vector(tip_points(c, "thumb")[c0]))
        on = [q for q in pads if q.z <= Z0]
        if not on:
            continue
        span = max(q.dot(w) for q in on) - min(q.dot(w) for q in on)
        side = float(np.mean([abs(q.dot(SIDE)) for q in on]))
        score = min(span, 0.06) + 0.5 * side
        if best is None or score > best[0]:
            best = (score, float(bend), r2, c0, pads, span)
_, bend, THUMB["r2"], CONTACT["thumb"], PADS["thumb"], span = best
SEED["thumb"] = (bend, 0.3)
print(f"thumb: bend {bend:.2f}, outer joint {THUMB['r2']:.2f}, reach {1000 * span:.0f} mm")
NEUTRAL = {}
for k in ORDER:
    lo, hi = window(k, Z0)
    mid = max((lo + hi) / 2, hi - 0.024)   # as straight as the step allows (curled too far it walks on a knuckle)
    p = min(PADS[k], key=lambda q: abs(q.dot(w) - mid) + 10 * abs(q.z - Z0))
    NEUTRAL[k] = p + w * (mid - p.dot(w))
    NEUTRAL[k].z = Z0
print("reach windows (mm)", {k: round(1000 * (window(k, Z0)[1] - window(k, Z0)[0])) for k in ORDER})
Q_STAND = {k: solve(k, NEUTRAL[k], SEED[k]) for k in ORDER}
print("standing curls", {k: tuple(round(x, 2) for x in v) for k, v in Q_STAND.items()})

# nothing but the fingertips may touch the canvas (the thumb's base may come close)
stand_pts = all_points(Q_STAND)
tip_names = {TIP_PART[k][0].name for k in ORDER}
others = np.vstack([part_points(H.fk(xhand.bodies, finger_joints(Q_STAND)), p)
                    for p in xhand.parts if p[0].name not in tip_names])
print(f"standing: palm {-Z0:.3f} m up, lowest non-tip part {others[:, 2].min() - Z0:+.4f} m above the canvas")

# stop clear of the box: back off along the walk until no part of the hand is inside it (plus a gap)
lo_box, hi_box = -BOX / 2 - CLEAR, BOX / 2 + CLEAR
while True:
    p = stand_pts + np.array([STOP.x, STOP.y, -Z0])
    inside = (p[:, 0] > lo_box) & (p[:, 0] < hi_box) & (p[:, 1] > lo_box) & (p[:, 1] < hi_box) & (p[:, 2] < BOX + CLEAR)
    if not inside.any():
        break
    STOP = STOP - w * 0.003
DIST = (STOP - XHAND_CORNER).length
START = STOP - w * DIST
T_WALK = N_CYCLES * PERIOD
print(f"walk: {N_CYCLES} cycles, {DIST:.3f} m, frames {WALK_START}-{WALK_END}, stop {tuple(round(c, 3) for c in STOP)}")


def travel(t):
    """Palm travel along the walk: speeds up over one cycle, steady, slows over the last one."""
    a = PERIOD
    v = DIST / (T_WALK - a)
    if t <= 0:
        return 0.0
    if t < a:
        return 0.5 * v * t * t / a
    if t <= T_WALK - a:
        return 0.5 * v * a + v * (t - a)
    if t < T_WALK:
        return DIST - 0.5 * v * (T_WALK - t) ** 2 / a
    return DIST


# where each fingertip is planted (relative to START), one step per finger per cycle
STEPS = {}
for i, k in enumerate(ORDER):
    hold, steps = NEUTRAL[k].copy(), []
    for c in range(N_CYCLES):
        t0 = (c + i * SWING) * PERIOD
        t1 = t0 + SWING * PERIOD
        nxt = NEUTRAL[k] + w * travel(min(t1 + (1 - SWING) * PERIOD / 2, T_WALK))
        steps.append((t0, t1, hold, nxt))
        hold = nxt
    STEPS[k] = steps
FINAL = {k: STEPS[k][-1][3] - w * DIST for k in ORDER}     # final footholds, body coordinates


def walk_targets(t):
    out = {}
    for k in ORDER:
        foot = STEPS[k][0][2]
        for t0, t1, a, b in STEPS[k]:
            if t >= t1:
                foot = b
            elif t >= t0:
                u = (t - t0) / (t1 - t0)
                foot = a.lerp(b, H.ease_in_out(u)) + Vector((0, 0, LIFT * math.sin(math.pi * u)))
                break
            else:
                break
        out[k] = foot - w * travel(t)
    return out


# -- getting up: it lies flat, swings the thumb out and plants it, rolls up onto it (thumb side rising), tucks the
#    fingers under one at a time, then pushes up to standing and levels out. Planted tips stay put the whole time.
FINGER_KEY = {"thumb": "thumb", "index": "index", "middle": "mid", "ring": "ring", "pinky": "pinky"}
PALM_PARTS = [p for p in xhand.parts if not any(n in p[0].name for n in FINGER_KEY.values())]
FINGER_PARTS = {k: [p for p in xhand.parts if n in p[0].name] for k, n in FINGER_KEY.items()}
FOOT_WEIGHT = np.array([1.0, 1.0, 6.0])     # height on the canvas matters most; a little sideways give is fine


def roll_matrix(deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, w))


def roll_orient(deg):
    return H.CI @ Matrix.Rotation(math.radians(deg), 4, w) @ H.C @ ORIENT_X


def foot_local(curls, k, r2):
    W = H.fk(xhand.bodies, finger_joints(curls, r2))
    pts = part_points(W, TIP_PART[k])
    if k == "thumb":
        pts = np.vstack([pts, part_points(W, LINK2_PART[k])])
    return pts, W


def solve_world(k, target, seed, pos, roll, r2):
    """IK for one finger with the body rolled and at any height; target is a world point."""
    R = roll_matrix(roll)
    pos = np.array(pos)
    lift = 0.0
    q = np.array(seed, float)
    for _ in range(6):
        t_loc = R.T @ (np.array(target) + np.array([0, 0, lift]) - pos)

        def res(qq):
            c = dict(SEED)
            c[k] = (float(qq[0]), float(qq[1]))
            return FOOT_WEIGHT * (R @ (foot_local(c, k, r2)[0][CONTACT[k]] - t_loc))

        for _ in range(50):
            r = res(q)
            if np.abs(r).max() < 2e-5:
                break
            J = np.zeros((3, 2))
            for i in range(2):
                dq = q.copy()
                dq[i] += 1e-4
                J[:, i] = (res(dq) - r) / 1e-4
            step = np.linalg.solve(J.T @ J + 1e-7 * np.eye(2), J.T @ r)
            step *= min(1.0, 0.08 / max(1e-9, np.abs(step).max()))
            (a0, a1), (b0, b1) = LIMITS.get(k, ((0.0, 1.9), (0.0, 1.9)))
            q = np.clip(q - step, (a0, b0), (a1, b1))
        c = dict(SEED)
        c[k] = (float(q[0]), float(q[1]))
        pts, W = foot_local(c, k, r2)
        pts = np.vstack([pts, part_points(W, LINK2_PART[k])])
        low = ((R @ pts.T).T + pos)[:, 2].min()
        if low > -5e-5:                                      # nothing of this finger below the canvas
            break
        lift += -low
    return (float(q[0]), float(q[1]))


SIT_END = 20
THUMB_PLANT = (20, 30)                 # the thumb swings out and plants
ROLL_WIN = (27, 40)                    # it rolls up onto the thumb
ROLL = 24.0
TUCK = {"index": 33, "middle": 37, "ring": 41, "pinky": 50}   # each finger tucks under and plants; the pinky as the push lifts its side
TUCK_LEN = 8
PUSH = (46, 66)                        # all five push: up to standing height, and the roll levels out
STEP_LIFT = 0.012

c_sit = {**{k: SIT for k in FINGERS}, "thumb": TUCKED_THUMB[:2]}
# lying down, relaxed: each finger curls just enough for its tip to rest on the canvas
def rest_curl(k):
    def tip_low(j1):
        c = dict(c_sit)
        c[k] = (j1, 0.6 * j1)
        W = H.fk(xhand.bodies, finger_joints(c, TUCKED_THUMB[2]))
        palm = min(part_points(W, p)[:, 2].min() for p in PALM_PARTS)
        return min(part_points(W, p)[:, 2].min() for p in FINGER_PARTS[k]) - palm
    lo, hi = 0.0, 1.6
    if tip_low(lo) <= 0:
        return (lo, 0.0)
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tip_low(mid) > 0 else (lo, mid)
    return (hi, 0.6 * hi)


REST = {k: rest_curl(k) for k in FINGERS}
c_sit.update(REST)
print("resting curls", {k: tuple(round(x, 2) for x in v) for k, v in REST.items()})
tb = next(p for p in xhand.parts if "thumb_bend_link" in p[0].name)
tb_pt = part_points(H.fk(xhand.bodies, finger_joints(c_sit, TUCKED_THUMB[2])), tb).mean(axis=0)
ROLL_SIGN = 1.0 if (roll_matrix(10) @ tb_pt)[2] > tb_pt[2] else -1.0


def world_points(curls, r2, roll, pos, parts):
    W = H.fk(xhand.bodies, finger_joints(curls, r2))
    pts = np.vstack([part_points(W, p) for p in parts])
    return (roll_matrix(roll) @ pts.T).T + np.array(pos)


def clamp01(x):
    return min(1.0, max(0.0, x))


FOOT = {k: Vector((START.x + NEUTRAL[k].x, START.y + NEUTRAL[k].y, 0.0)) for k in ORDER}
RISE_FRAMES = {}
curls = dict(c_sit)
swing_from = {}
z_push0 = None
for f in range(1, PUSH[1] + 1):
    br = 0.04 * (0.5 - 0.5 * math.cos(2 * math.pi * (f - 1) / 40)) if f <= SIT_END else 0.0   # fingers lift a touch, breathing
    r2 = lerp(TUCKED_THUMB[2], THUMB["r2"], H.ease_in_out(clamp01((f - THUMB_PLANT[0]) / (THUMB_PLANT[1] - THUMB_PLANT[0]))))
    if f < PUSH[0]:
        roll = ROLL_SIGN * ROLL * H.ease_in_out(clamp01((f - ROLL_WIN[0]) / (ROLL_WIN[1] - ROLL_WIN[0])))
    else:
        roll = ROLL_SIGN * ROLL * (1 - H.ease_in_out(clamp01((f - PUSH[0]) / (PUSH[1] - PUSH[0]))))
    starts = {"thumb": THUMB_PLANT[0], **TUCK}
    active = [k for k in ORDER if f >= starts[k]]                # swinging or planted: placed by IK
    for k in FINGERS:
        if k not in active:
            curls[k] = (max(0.0, REST[k][0] - br), max(0.0, REST[k][1] - 0.6 * br))
    # height: before the push it rests on the palm edge and whatever fingers are still lying down
    if f < PUSH[0]:
        resting = PALM_PARTS + [p for k in ORDER if k not in active for p in FINGER_PARTS[k]]
        z = -world_points(curls, r2, roll, (0, 0, 0), resting)[:, 2].min()
        z_push0 = z
    else:
        z = lerp(z_push0, -Z0, H.ease_in_out(clamp01((f - PUSH[0]) / (PUSH[1] - PUSH[0]))))
    pos = (START.x, START.y, z)
    for k in active:
        length = THUMB_PLANT[1] - THUMB_PLANT[0] if k == "thumb" else TUCK_LEN
        u = (f - starts[k]) / length
        if k not in swing_from:                                  # where its tip is when it starts to move
            c = dict(curls)
            pts, _ = foot_local(c, k, r2)
            swing_from[k] = Vector((roll_matrix(roll) @ pts[CONTACT[k]]) + np.array(pos))
        if u < 1:
            e = H.ease_in_out(u)
            tgt = swing_from[k].lerp(FOOT[k], e) + Vector((0, 0, STEP_LIFT * math.sin(math.pi * u)))
            tgt.z = max(tgt.z, 0.0)
        else:
            tgt = FOOT[k]
        curls[k] = solve_world(k, tuple(tgt), curls[k], pos, roll, r2)
    RISE_FRAMES[f] = (dict(curls), pos, roll, r2)
print(f"get-up: rolls {ROLL_SIGN * ROLL:+.0f} deg onto the thumb, push from {z_push0:.3f} to {-Z0:.3f} m")

q_prev = dict(Q_STAND)
for f in range(1, LAST + 1):
    roll = 0.0
    if f in RISE_FRAMES:                              # lying, then getting up on the thumb
        curls, pos, roll, r2 = RISE_FRAMES[f]
        z, xy = pos[2], START
    elif f < WALK_START:
        curls, z, xy, r2 = dict(Q_STAND), -Z0, START, None
    elif f <= WALK_END:
        t = f - WALK_START
        tg = walk_targets(t)
        curls = {k: solve(k, tg[k], q_prev[k]) for k in ORDER}
        z, xy, r2 = -Z0, START + w * travel(t), None
    else:                                             # at the box: settle, then two impatient index taps
        t = f - WALK_END
        dip = SETTLE * math.sin(math.pi * t / 14) if t < 14 else 0.0
        tg = {k: FINAL[k] + Vector((0, 0, dip)) for k in ORDER}
        for start in (30, 44):
            s = (t - start) / 8
            if 0 <= s <= 1:
                tg["index"] = tg["index"] + Vector((0, 0, 0.014 * math.sin(math.pi * s))) - w * 0.004 * math.sin(math.pi * s)
        curls = {k: solve(k, tg[k], q_prev[k]) for k in ORDER}
        z, xy, r2 = -Z0 - dip, STOP, None
    q_prev = curls
    xhand.pose(finger_joints(curls, r2))
    xhand.place((xy.x, xy.y, z), roll_orient(roll))
    xhand.key_frame(f)

# -- Ability Hand: standing on its fingertips in the red corner, like the XHand, facing the centre, breathing
AB = WK.ability_walker(ability)
AB_STAND, AB_NEUTRAL = AB.stand()
AB_Z = AB.unpack(AB_STAND)[0]
AB_YAW = math.atan2(-1.0, -1.0)                       # fingers toward the centre of the ring
ABILITY_SPOT = Vector((R - 0.12, R - 0.12, 0))        # far enough out that the wrist clears the corner cushion
AB_GROUND = WK.ground(ABILITY_SPOT.x, ABILITY_SPOT.y, AB_YAW)
AB_FEET = {k: (AB_GROUND @ AB_NEUTRAL[k], *WK.PLANTED) for k in AB.legs}

vec = AB_STAND
for f in range(1, LAST + 1):
    z_nom = AB_Z + 0.0025 * math.sin(2 * math.pi * (f - 1) / 48)     # the palm rises and settles, breathing
    vec = AB.solve(ABILITY_SPOT.x, ABILITY_SPOT.y, AB_YAW, AB_FEET, vec, z_nom)
    AB.place(vec, ABILITY_SPOT.x, ABILITY_SPOT.y, AB_YAW)
    ability.key_frame(f)

# where both hands end, so the next scene (2.2) starts exactly here
STATE = {
    "xhand": {"joints": finger_joints(curls, r2), "pos": [xy.x, xy.y, z], "orient": [list(r) for r in roll_orient(roll)]},
    "ability": {"ground": [ABILITY_SPOT.x, ABILITY_SPOT.y, AB_YAW], "vec": [float(v) for v in vec]},
}
os.makedirs(os.path.join(H.HERE, "state"), exist_ok=True)
json.dump(STATE, open(os.path.join(H.HERE, "state", "ring_2_1_end.json"), "w"), indent=1)

scene.frame_set(1)
H.save(OUT)
print(f"saved {OUT}")
