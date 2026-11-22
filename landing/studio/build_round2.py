"""Scene 2.3, Round 2: the XHand tries the Ability Hand's data, and it doesn't fit.

Starts where Round 1 ends (state/round1_end.json): the box sits in its target, the Ability Hand stands behind it,
the XHand stands by the blue side.

    the sheet    the Ability Hand's recorded command (a printed sheet of its real Round 1 joint angles, six
                 columns) slides across the canvas to the XHand; it leans in and taps it with its index, reading.
                 (The page lays the six numbers over the XHand's twelve slots here, and MISMATCH flashes.)
    the crumple  it leans in, reaches its fingers onto the far half of the sheet and drags them back: the paper
                 comes with them and balls up just past its fingertips
    the flick    (it turned to face the Ability Hand when the sheet came, and the scrunch dragged the ball into
                 reach) it cocks its index against its thumb and flicks
    the bonk     the ball arcs over and bonks the Ability Hand, bounces off and rolls to a stop in front of it;
                 the XHand drums its fingers on the canvas, shaking with laughter
    payback      the Ability Hand shakes it off and hops round to face the XHand, the ball now at its index. It
                 rears back and wags its index (no, no, no); the XHand laughs again. It curls the index, leans
                 over the ball and flicks it straight back: it bonks the laughing XHand, which sags flat. Two
                 satisfied taps of the index.

The reading and the scrunch cut to a top-down insert camera (timeline markers switch cameras), so the sheet reads;
the rest is the low ring camera. (The earlier ending, with a rude gesture, is kept in aside/.)

Both hands use the whole-body solve in walker.py, so planted fingertips stay put through every move.

Run headless from the landing/studio folder:
    blender -b --factory-startup --python build_round2.py -- "Round 2.blend"
Render target: transparent PNG sequence -> WebM with alpha. Nothing is rendered by this script.
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H  # noqa: E402
import walker as WK  # noqa: E402
from ringset import BOX, make_box, ring_scene, target_outline  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Round 2.blend"
R1 = json.load(open(os.path.join(H.HERE, "state", "round1_end.json")))

# ---------------------------------------------------------------- timeline (frames)
T_TURN = (4, 40)            # the XHand turns on the spot to face the Ability Hand (two steps)
T_SLIDE = (26, 50)          # the sheet slides over, from the Ability Hand
T_LEAN = (50, 60)           # the XHand leans in to read
T_TAPS = ((64, 71), (73, 80))
T_REACH = (100, 114)        # leans and reaches four fingers onto the far half of the sheet
T_PULL = (118, 134)         # drags them back: the sheet balls up (T_CRUMPLE)
T_CRUMPLE = T_PULL
T_RELEASE = (136, 148)
T_SET = (150, 168)          # a beat, looking at the ball
T_WIND = (170, 186)         # cocks the index against the thumb
SNAP = 3                    # frames for the index to snap through
FLIGHT, BOUNCE, ROLL = 14, 10, 8
JOLT = 10                   # the Ability Hand's flinch at the bonk
REST_AT = (0.118, 0.0)                       # where the ball comes to rest after the bonk (clear of the box in view)
HOP_H = 0.055                                # the Ability Hand's leap over it
WAG_N, WAG_P, WAG_AMP = 3, 8, 0.009           # three wags, frames each, sideways rock (m)
Q_STRAIGHT, Q_COCK, Q_THROUGH = -0.05, 0.6, -0.15   # its index joint: pointing, curled (tip at the canvas), flicked
KICK_SHIFT, KICK_PITCH = 0.008, 4.0          # leaning over the ball for the flick
U_MEET = 0.3                                 # how far into the snap the fingertip meets the ball (low, early)
FLIGHT2, ARC2 = 14, 0.07                     # the ball's way back
BOUNCE2, BACK2 = 12, 0.15                    # and off the XHand, past its fingertips
X_SAG_DEPTH = 0.015                          # how far the bonked XHand sags
T_INSERT = (44, 150)        # top-down insert camera: the reading and the scrunch
INSERT_AHEAD, INSERT_H, INSERT_LENS = 0.125, 0.40, (58, 66)
INSERT_EXPOSURE = -1.3      # the white canvas, seen from above, needs it darker

# ---------------------------------------------------------------- sizes
SHEET_W, SHEET_H = 0.075, 0.053
BALL_R = 0.016
SHEET_AHEAD = 0.12          # where the sheet stops (its centre), ahead of the XHand's palm
BACK_UP = 0.05
LIFT = 0.012
ORDER = ("thumb", "index", "middle", "ring", "pinky")
CRAWLERS = ("index", "middle", "ring", "pinky")
TUCK = (-0.1, 0.35)

scene = ring_scene("2.3 Round 2", 400, "round2-2-3", with_box=False)
props = H.collection("Props")
box = make_box(props)
bx, by, byaw = R1["box"]
box.location = (bx, by, BOX / 2)
box.rotation_euler = (0, 0, math.radians(byaw))
target = target_outline(props)
target.location = (bx, by, 0.0006)
target.rotation_euler = (0, 0, math.radians(byaw))


# ---------------------------------------------------------------- the sheet, and the ball it crumples into
def make_sheet(col):
    me = bpy.data.meshes.new("Recorded command")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=30, y_segments=22, size=1.0)
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    uv = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts:
        u, w = (v.co.x - x0) / (x1 - x0), (v.co.y - y0) / (y1 - y0)
        v.co = Vector(((u - 0.5) * SHEET_W, (w - 0.5) * SHEET_H, 0))
    for face in bm.faces:
        for loop in face.loops:
            loop[uv].uv = ((loop.vert.co.x / SHEET_W) + 0.5, (loop.vert.co.y / SHEET_H) + 0.5)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Recorded command", me)
    col.objects.link(obj)
    mat = bpy.data.materials.new("Printed sheet")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(H.ASSETS, "recorded_command.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat.diffuse_color = (0.95, 0.95, 0.93, 1)
    me.materials.append(mat)
    # the crumpled ball, as a shape key: the sheet wraps onto a lumpy sphere sitting on the canvas
    obj.shape_key_add(name="Flat")
    ball = obj.shape_key_add(name="Ball", from_mix=False)
    for i, v in enumerate(me.vertices):
        u, w = v.co.x / (SHEET_W / 2), v.co.y / (SHEET_H / 2)
        r = max(abs(u), abs(w))
        theta = math.pi * 0.96 * r
        phi = math.atan2(w, u) if r > 1e-6 else 0.0
        lump = 1 + 0.17 * math.sin(13 * u + 7 * w) * math.cos(11 * w - 5 * u) + 0.08 * math.sin(29 * u * w + 3)
        rr = BALL_R * lump
        ball.data[i].co = Vector((rr * math.sin(theta) * math.cos(phi), rr * math.sin(theta) * math.sin(phi),
                                  rr * math.cos(theta)))      # centred on the origin, so it tumbles in place
    obj.rotation_mode = "XYZ"
    return obj, ball


sheet, ball_key = make_sheet(props)

# ---------------------------------------------------------------- the hands
hands = H.collection("Fighters")
xhand = H.Hand("xhand", "XHand", hands)
ability = H.Hand("ability", "Ability", hands, mirror=False, size=1.22)   # a right hand from Act 2 on (the dap needs two)
XW = WK.xhand_walker(xhand)
AB = WK.ability_walker(ability)
AB.rest["thumb"] = TUCK

xs = R1["xhand"]
g = Matrix(xs["orient"]).to_3x3() @ Vector((0, 1, 0))       # the XHand's fingers, glTF axes
X0 = (xs["pos"][0], xs["pos"][1], math.atan2(-g.z, g.x))
X_STAND, XN = XW.stand()
XZ = XW.unpack(X_STAND)[0]
A0 = tuple(R1["ability"]["ground"])
A_STAND, AN = AB.stand(legs=CRAWLERS)
AZ = AB.unpack(A_STAND)[0]


def fwd(gr, d, side=0.0):
    """A canvas point d ahead of (and `side` to the left of) a ground track."""
    c, s = math.cos(gr[2]), math.sin(gr[2])
    return Vector((gr[0] + c * d - s * side, gr[1] + s * d + c * side, 0.0))


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def lerp_track(a, b, e):
    return (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] + wrap(b[2] - a[2]) * e)


def planted(spots, legs=None):
    return {k: (spots[k], *WK.PLANTED) for k in (legs or spots)}


def spots_at(gr, neutral, legs):
    return {k: WK.ground(*gr) @ neutral[k] for k in legs}


def arc(a, b, u, lift):
    return a.lerp(b, H.ease_in_out(u)) + Vector((0, 0, lift * math.sin(math.pi * u)))


clamp01 = lambda x: min(1.0, max(0.0, x))  # noqa: E731

# ---------------------------------------------------------------- the XHand's motion
xm, xvec, xf = {}, X_STAND.copy(), 1


def xrec(gr, targets, z, **kw):
    global xvec, xf
    xvec = XW.solve(*gr, targets, xvec, z, **kw)
    xm[xf] = (*gr, xvec.copy())
    xf += 1


feet = spots_at(X0, XN, ORDER)
SIDE = XN["index"].y                                         # the sheet (and the ball) lands in front of the index
h = math.atan2(A0[1] - X0[1], A0[0] - X0[0])
BALL_AHEAD = XN["index"].x + BALL_R + 0.030                   # the scrunch drags the paper back to here: flick range
for _ in range(5):                                            # turn until the ball's line points at the Ability Hand
    b = fwd((X0[0], X0[1], h), BALL_AHEAD, SIDE)
    h = math.atan2(A0[1] - b.y, A0[0] - b.x)
XA = (X0[0], X0[1], h)


def turn_track(t):
    return lerp_track(X0, XA, H.ease_in_out(clamp01((t - T_TURN[0]) / (T_TURN[1] - T_TURN[0]))))


steps = WK.plan_steps(ORDER, T_TURN[0], 2, (T_TURN[1] - T_TURN[0]) / 2, 0.2, lambda t: WK.ground(*turn_track(t)), XN)
while xf < T_TURN[0]:
    xrec(X0, planted(feet), XZ)
while xf <= T_TURN[1]:                                        # turns on the spot, stepping round
    xrec(turn_track(xf), WK.gait_targets(steps, xf, LIFT), XZ)
X0 = XA
feet = spots_at(X0, XN, ORDER)
SHEET_END = fwd(X0, SHEET_AHEAD, SIDE)
TAP_AT = fwd(X0, SHEET_AHEAD - SHEET_H / 2 + 0.010, SIDE)
TAP_AT.z = 0.0005
while xf < T_LEAN[0]:                                         # stands, watching the sheet come
    xrec(X0, planted(feet), XZ + 0.002 * math.sin(2 * math.pi * xf / 48))
LEAN = dict(pitch_weight=1.0)
while xf < T_REACH[0]:                                        # leans in, taps the sheet twice, reads
    e = H.ease_in_out(clamp01((xf - T_LEAN[0]) / (T_LEAN[1] - T_LEAN[0])))
    tg = planted(feet)
    for a, b in T_TAPS:
        if a <= xf <= b:
            u = (xf - a) / (b - a)
            if u < 0.5:
                tg["index"] = (arc(feet["index"] if a == T_TAPS[0][0] else TAP_AT, TAP_AT, u * 2, 0.014), 1.0, 4.0)
            else:
                tg["index"] = (arc(TAP_AT, TAP_AT, (u - 0.5) * 2, 0.012), 1.0, 4.0)
        elif T_TAPS[0][1] < xf < T_TAPS[1][0] or (T_TAPS[1][1] < xf < T_TAPS[1][1] + 6):
            tg["index"] = (TAP_AT, 1.0, 4.0)
    if T_TAPS[1][1] + 6 <= xf:
        u = clamp01((xf - T_TAPS[1][1] - 6) / 8)
        tg["index"] = (arc(TAP_AT, feet["index"], u, 0.012), 1.0, 4.0)
    gr = (*fwd(X0, 0.012 * e)[:2], X0[2])
    xrec(gr, tg, XZ - 0.004 * e, pitch_nom=math.radians(8 * e), **LEAN)

# the scrunch: reach the four fingers onto the far half of the sheet, then drag them back; it balls up
BALL_AT = fwd(X0, BALL_AHEAD, SIDE)
MID = sum(XN[k].y for k in CRAWLERS) / 4
far = {k: fwd(X0, SHEET_AHEAD + 0.014, SIDE + (XN[k].y - MID) * 0.5) + Vector((0, 0, 0.0005)) for k in CRAWLERS}
around = {k: BALL_AT + (feet[k] - BALL_AT).normalized() * (BALL_R * 1.3 + 0.004) + Vector((0, 0, 0.008))
          for k in CRAWLERS}                                 # just outside the ball's lumps
REACH_SHIFT = 0.036
while xf <= T_PULL[1]:
    tg = planted(feet, ("thumb",))
    if xf <= T_REACH[1]:
        u = clamp01((xf - T_REACH[0]) / (T_REACH[1] - T_REACH[0]))
        e = H.ease_in_out(u)
        for k in CRAWLERS:
            tg[k] = (arc(feet[k], far[k], u, 0.016), 1.0, 4.0)
        gr = (*fwd(X0, 0.012 + (REACH_SHIFT - 0.012) * e)[:2], X0[2])
        pitch, z = 8 + 4 * e, XZ - 0.004 - 0.008 * e
    elif xf < T_PULL[0]:
        tg.update({k: (far[k], 1.0, 4.0) for k in CRAWLERS})
        gr, pitch, z = (*fwd(X0, REACH_SHIFT)[:2], X0[2]), 12, XZ - 0.012
    else:
        e = H.ease_in_out(clamp01((xf - T_PULL[0]) / (T_PULL[1] - T_PULL[0])))
        tg.update({k: (far[k].lerp(around[k], e), 1.0, 4.0) for k in CRAWLERS})
        gr = (*fwd(X0, REACH_SHIFT * (1 - e))[:2], X0[2])
        pitch, z = 12 * (1 - e) + 4 * e, XZ - 0.012
    xrec(gr, tg, z, z_weight=0.6, pitch_nom=math.radians(pitch), **LEAN)
while xf <= T_RELEASE[1]:                                     # lets go: fingers back down behind the ball
    u = clamp01((xf - T_RELEASE[0]) / (T_RELEASE[1] - T_RELEASE[0]))
    tg = planted(feet, ("thumb",))
    tg.update({k: (arc(around[k], feet[k], u, 0.010), 1.0, 4.0) for k in CRAWLERS})
    xrec(X0, tg, XZ - 0.012 * (1 - H.ease_in_out(u)), z_weight=0.6,
         pitch_nom=math.radians(4 * (1 - H.ease_in_out(u))), **LEAN)

# where it flicks from: facing the Ability Hand, the ball just ahead of its index
A_HIT_XY = Vector((A0[0], A0[1], 0))
aim = (A_HIT_XY - BALL_AT).normalized()
left = Vector((-aim.y, aim.x, 0))
F = X0                                                        # it flicks from where it stands

while xf <= T_SET[1]:                                         # watches it, a beat
    xrec(X0, planted(feet), XZ + 0.002 * math.sin(2 * math.pi * xf / 48))
feet = spots_at(F, XN, ORDER)

STRIKE = BALL_AT - aim * (BALL_R + 0.001) + Vector((0, 0, BALL_R))
COCK = STRIKE - aim * 0.028 + Vector((0, 0, 0.018))
PIN = COCK + left * 0.012 + Vector((0, 0, 0.004))
legs3 = ("middle", "ring", "pinky")
while xf <= T_WIND[1]:                                        # cocks the index; the thumb pins it
    e = H.ease_in_out(clamp01((xf - T_WIND[0]) / (T_WIND[1] - T_WIND[0])))
    tg = planted(feet, legs3)
    tg["index"] = (arc(feet["index"], COCK, e, 0.0), 1.0, 4.0)
    tg["thumb"] = (feet["thumb"].lerp(PIN, e), 0.6, 1.5)
    xrec(F, tg, XZ - 0.012 * e, z_weight=0.6, pitch_nom=math.radians(6 * e), pitch_weight=1.0)
T_LAUNCH = xf
THROUGH = STRIKE + aim * 0.010
for i in range(1, SNAP + 1):                                  # snap
    tg = planted(feet, legs3)
    tg["index"] = (COCK.lerp(THROUGH, (i / SNAP) ** 0.6), 1.0, 4.0)
    tg["thumb"] = (PIN, 0.6, 1.5)
    xrec(F, tg, XZ - 0.012, z_weight=0.6, pitch_nom=math.radians(6), pitch_weight=1.0)
T_HIT = T_LAUNCH + FLIGHT
I_INDEX = 3 + AB.sizes[0]                                     # the index's joint in the Ability's solve vector
assert list(AB.legs[:2]) == ["thumb", "index"], AB.legs

# ---------------------------------------------------------------- the ball's first flight: flick, bonk
AB.place(A_STAND, *A0)
a_pts = AB.all_points(A_STAND, *A0)
near = np.linalg.norm(a_pts[:, :2] - np.array(A0[:2]), axis=1) < 0.03
top = float(a_pts[near, 2].max())
AIM_AT = Vector((A0[0], A0[1], top + BALL_R * 0.6))           # aimed at the back of the hand ...
START = Vector((BALL_AT.x, BALL_AT.y, BALL_R))


def flight(u):
    return START.lerp(AIM_AT, u) + Vector((0, 0, 0.09 * 4 * u * (1 - u)))


U_HIT = 1.0                                                   # ... and stopped where it first touches the hand
for i in range(1, 401):
    u = i / 400
    if np.linalg.norm(a_pts - np.array(flight(u)), axis=1).min() < BALL_R * 1.15:
        U_HIT = u
        break
HIT = flight(U_HIT)

# ---------------------------------------------------------------- the comeback: the flick, worked out in the hand's frame
LEGS3 = ("middle", "ring", "pinky")
A1 = (0.0, 0.0, 0.0)                                          # (placed once the flick's geometry is known)
feet1 = spots_at(A1, AN, CRAWLERS)


def a_body(shift, lat, pitch, z, seed):
    gr = (*fwd(A1, shift, lat)[:2], A1[2])
    v = AB.solve(*gr, planted(feet1, LEGS3), seed, z, z_weight=2.0, pitch_nom=math.radians(pitch), pitch_weight=1.0,
                 roll_weight=0.1)
    return gr, v


def index_pts(gr, v, q, legs=("index",)):
    v = v.copy()
    v[I_INDEX] = q
    v[3:5] = TUCK
    z, pitch, roll, params = AB.unpack(v)
    W, M = AB.fk(params), WK.body_matrix(gr[0], gr[1], z, gr[2], pitch, roll)
    return np.vstack([AB.points(W, AB.leg_parts[k], M) for k in legs])


def snap_q(u):
    return Q_COCK + (Q_THROUGH - Q_COCK) * u ** 2               # accelerating, like a real flick


# the kick pose: leaning over the ball, high enough that the sweeping index never touches the canvas
KZ = AZ + 0.002
seed = np.array(R1["ability"]["vec"])
US = np.linspace(0, 1, 61)
for _ in range(5):
    k_gr, k_vec = a_body(KICK_SHIFT, 0.0, KICK_PITCH, KZ, seed)
    sweep = [index_pts(k_gr, k_vec, snap_q(u)) for u in US]
    lo = min(p[:, 2].min() for p in sweep)
    if lo > 0.0008:
        break
    KZ += 0.0011 - lo
bottom = min(sweep, key=lambda p: p[:, 2].min())
lat = float(bottom[bottom[:, 2] < bottom[:, 2].min() + 0.005, 1].mean())    # (hand frame: y is to its left)
best = None
for d in np.arange(0.03, 0.17, 0.0005):                       # the ball goes where the snap meets it, low and early
    c = np.array((d, lat, BALL_R))
    hit = next((u for u, p in zip(US, sweep) if np.linalg.norm(p - c, axis=1).min() < BALL_R * 1.05), None)
    if hit is not None and (best is None or abs(hit - U_MEET) < abs(best[1] - U_MEET)):
        best = (d, hit)
D_BALL, U_CONTACT = best

# where it all happens: the ball rolls off east, in view of the ring camera (clear of the box), and the Ability
# Hand leaps over it, turning in the air, to land behind it facing the XHand
X_XY = Vector((X0[0], X0[1], 0))
A0v = Vector((A0[0], A0[1], 0))
REST = Vector((*REST_AT, BALL_R))
h1 = math.atan2(X_XY.y - REST.y, X_XY.x - REST.x)
A1 = (REST.x - math.cos(h1) * D_BALL + math.sin(h1) * lat, REST.y - math.sin(h1) * D_BALL - math.cos(h1) * lat, h1)
feet1 = spots_at(A1, AN, CRAWLERS)
k_gr, k_vec = a_body(KICK_SHIFT, 0.0, KICK_PITCH, KZ, k_vec)
assert (fwd(A1, D_BALL, lat) - Vector((REST.x, REST.y, 0))).length < 1e-6

# ---------------------------------------------------------------- the Ability Hand: bonked, shakes it off, hops round
am = {}
avec = np.array(R1["ability"]["vec"])
afeet = spots_at(A0, AN, CRAWLERS)


def arec(f, gr, v):
    v = v.copy()
    v[3:5] = TUCK
    am[f] = (*gr, v)


T_SHAKE = (T_HIT + JOLT, T_HIT + JOLT + 12)
HOP_T0 = T_SHAKE[1] + 3
for f in range(1, HOP_T0 + 1):
    z, pn, gr = AZ + 0.002 * math.sin(2 * math.pi * f / 48), 0.0, A0
    if T_HIT <= f < T_SHAKE[0]:                               # bonk: a jolt, palm ducks
        u = (f - T_HIT) / JOLT
        z -= 0.012 * math.sin(math.pi * u)
        pn = math.radians(-8) * math.sin(math.pi * u)
        away = (A0v - Vector((REST.x, REST.y, 0))).normalized() * 0.015 * math.sin(math.pi * u)
        gr = (A0[0] + away.x, A0[1] + away.y, A0[2])      # and flinches away from the ball as it comes off
    elif T_SHAKE[0] <= f < T_SHAKE[1]:                        # shakes it off: a quick side-to-side rock
        t = f - T_SHAKE[0]
        sway = 0.005 * (1 - t / 12) * math.sin(2 * math.pi * t / 6)
        gr = (*fwd(A0, 0.0, sway)[:2], A0[2])
    avec = AB.solve(*gr, planted(afeet), avec, z, z_weight=0.6, pitch_nom=pn, pitch_weight=1.0, roll_weight=0.1)
    arec(f, gr, avec)
hop_frames, avec, HOP_END = WK.hop(AB, A0, A1, HOP_T0, avec, AN, AZ, height=HOP_H, legs=CRAWLERS, windup=0.0)
for f, (x, y, yaw, v) in hop_frames.items():
    arec(f, (x, y, yaw), v)

# then, standing over the ball: wags its index (no, no, no), cocks it, and flicks the ball back
WAG0 = HOP_END + 6
KEYS = [  # (frame after WAG0, shift back/forward, pitch deg, z above standing, index joint)
    (0, 0.0, 0.0, 0.0, 0.45),
    (6, -0.004, -9.0, 0.004, Q_STRAIGHT),
    (6 + WAG_N * WAG_P, -0.004, -9.0, 0.004, Q_STRAIGHT),
    (6 + WAG_N * WAG_P + 7, 0.0, -3.0, 0.006, Q_COCK),          # curls the index first, clear of the ball
    (6 + WAG_N * WAG_P + 11, -0.003, -2.0, 0.004, Q_COCK),     # a little rock back: the wind-up
    (6 + WAG_N * WAG_P + 14, KICK_SHIFT, KICK_PITCH, KZ - AZ, Q_COCK),   # then leans over it
    (6 + WAG_N * WAG_P + 19, KICK_SHIFT, KICK_PITCH, KZ - AZ, Q_COCK),   # loaded
]
T_SNAP0 = WAG0 + KEYS[-1][0]
SNAP_A = 4
AFTER = [(SNAP_A + 5, KICK_SHIFT, KICK_PITCH, KZ - AZ, Q_THROUGH),     # follow-through, held
         (SNAP_A + 16, 0.0, 0.0, 0.0, 0.45)]                          # back down onto its fingertip


def keyed(keys, t):
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            e = H.ease_in_out((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return [x + (y - x) * e for x, y in zip(a, b)]
    return list(keys[-1][1:])


f = HOP_END + 1
while f <= WAG0:                                              # lands, a beat
    avec = AB.solve(*A1, planted(feet1), avec, AZ, z_weight=0.6)
    arec(f, A1, avec)
    f += 1
wag_t0 = WAG0 + 6
while f <= T_SNAP0:
    shift, pitch, dz, q = keyed(KEYS, f - WAG0)
    t = f - wag_t0
    lat_ = WAG_AMP * math.sin(2 * math.pi * t / WAG_P) if 0 <= t <= WAG_N * WAG_P else 0.0
    if T_SNAP0 - 5 <= f < T_SNAP0:
        lat_ += 0.0007 * math.sin(f * 2.7)                    # trembling, loaded
    gr, avec = a_body(shift, lat_, pitch, AZ + dz, avec)
    for _ in range(10):                                       # the curled index would touch: curl it a bit less
        if index_pts(gr, avec, q)[:, 2].min() >= 0.0005:
            break
        q -= 0.02
    avec[I_INDEX] = q
    arec(f, gr, avec)
    f += 1
T_KICK = None
for i in range(1, SNAP_A + 1):                                # the snap
    u = i / SNAP_A
    avec[I_INDEX] = snap_q(u)
    arec(f, k_gr, avec)
    if T_KICK is None and u >= U_CONTACT:
        T_KICK = f
    f += 1
aft = [(0, KICK_SHIFT, KICK_PITCH, KZ - AZ, Q_THROUGH)] + AFTER
end_after = T_SNAP0 + AFTER[-1][0]
while f <= end_after:
    shift, pitch, dz, q = keyed(aft, f - T_SNAP0 - SNAP_A)
    gr, avec = a_body(shift, 0.0, pitch, AZ + dz, avec)
    for _ in range(10):
        if index_pts(gr, avec, q)[:, 2].min() >= 0.0005:
            break
        q -= 0.02
    avec[I_INDEX] = q
    arec(f, gr, avec)
    f += 1
T_XHIT = T_KICK + FLIGHT2
T_TAPS_A = ((T_XHIT + 10, T_XHIT + 17), (T_XHIT + 19, T_XHIT + 26))   # two satisfied taps of the index
LAST = T_XHIT + 52
scene.frame_end = LAST
while f <= LAST:
    tg = planted(feet1)
    for a, b in T_TAPS_A:
        if a <= f <= b:
            tg["index"] = (arc(feet1["index"], feet1["index"], (f - a) / (b - a), 0.010), *WK.STEPPING)
    avec = AB.solve(*A1, tg, avec, AZ + 0.002 * math.sin(2 * math.pi * f / 48), z_weight=0.6)
    arec(f, A1, avec)
    f += 1

# ---------------------------------------------------------------- the XHand: laughs, watches, laughs, gets it back
T_LAUGH1 = (T_HIT + 12, HOP_END + 4)                          # laughing while the Ability Hand recovers and hops
T_LAUGH2 = (T_SNAP0 - 14, T_XHIT)                             # waves the warning off: laughs again, cut short
follow_end = xf + 14


def laugh(tg, t, ramp):
    for j, k in enumerate(CRAWLERS):
        lift = 0.011 * ramp * max(0.0, math.sin(2 * math.pi * t / 7 - j * 0.9))
        tg[k] = (feet[k] + Vector((0, 0, lift)), *WK.STEPPING)
    z = XZ - 0.008 * ramp + 0.003 * ramp * math.sin(2 * math.pi * t / 5)
    return z, math.radians(5 * ramp * math.sin(2 * math.pi * t / 9))


def xhand_until(last):
    while xf <= last:
        tg = planted(feet)
        if xf < follow_end:                                   # follow-through, then the index comes back down
            u = clamp01((xf - (follow_end - 10)) / 10)
            tg["index"] = (arc(THROUGH, feet["index"], u, 0.010), 1.0, 4.0) if u > 0 else (THROUGH, 1.0, 4.0)
            tg["thumb"] = (PIN.lerp(feet["thumb"], u), 0.6, 1.5)
            e = 1 - u
            xrec(F, tg, XZ - 0.012 * e, z_weight=0.6, pitch_nom=math.radians(6 * e), pitch_weight=1.0)
            continue
        for (a, b), ramp_out in ((T_LAUGH1, True), (T_LAUGH2, False)):
            if a <= xf <= b:
                ramp = min(1.0, (xf - a) / 8, (b - xf) / 8 if ramp_out else 1.0)
                z, pn = laugh(tg, xf - a, ramp)
                xrec(F, tg, z, z_weight=0.6, pitch_nom=pn, pitch_weight=1.0)
                break
        else:
            xrec(F, tg, XZ + 0.002 * math.sin(2 * math.pi * xf / 48))


xhand_until(T_XHIT - 1)

# ---------------------------------------------------------------- the ball's way back, aimed at the laughing XHand
xhand_until(T_XHIT)                                           # (its pose as the ball arrives)
x_, y_, yaw_, v_ = xm[T_XHIT]
x_pts = XW.all_points(v_, x_, y_, yaw_)
near = np.linalg.norm(x_pts[:, :2] - np.array((x_, y_)), axis=1) < 0.03
AIM2 = Vector((x_, y_, float(x_pts[near, 2].max()) + BALL_R * 0.6))


def flight2(u):
    return REST.lerp(AIM2, u) + Vector((0, 0, ARC2 * 4 * u * (1 - u)))


U_HIT2 = 1.0
for i in range(1, 401):
    u = i / 400
    if np.linalg.norm(x_pts - np.array(flight2(u)), axis=1).min() < BALL_R * 1.15:
        U_HIT2 = u
        break
HIT2 = flight2(U_HIT2)
return_heading = HIT2 - REST
return_heading.z = 0
return_heading.normalize()

# the XHand, bonked: a jolt, then it sags flat and wobbles
X_SAG = (T_XHIT + 6, T_XHIT + 26)
while xf <= LAST:
    tg = planted(feet)
    t = xf - T_XHIT
    if t <= 6:
        u = t / 6
        z, pn, lat_ = XZ - 0.009 * math.sin(math.pi * u), math.radians(-10) * math.sin(math.pi * u), 0.0
    else:
        e = H.ease_out(clamp01((xf - X_SAG[0]) / (X_SAG[1] - X_SAG[0])))
        z, pn = XZ - X_SAG_DEPTH * e, math.radians(5 * e)
        lat_ = 0.004 * math.exp(-(t - 6) / 12) * math.sin(2 * math.pi * (t - 6) / 11)
    gr = (*fwd(F, 0.0, lat_)[:2], F[2])
    xrec(gr, tg, z, z_weight=0.6, pitch_nom=pn, pitch_weight=1.0, roll_weight=0.1)

# ---------------------------------------------------------------- the ball, frame by frame
def hand_pts(motion, walker, f):
    x, y, yaw, v = motion[f]
    return walker.all_points(v, x, y, yaw)[::3]


def clear_arc(start, end, t0, n, motion, walker, arcs, ease=1.0):
    """The lowest bounce arc (start -> end over n frames from t0) that stays clear of the hand."""
    pts = {f: hand_pts(motion, walker, f) for f in range(t0 + 1, t0 + n + 1)}
    gap = 0.0
    for h in arcs:
        gap = min(np.linalg.norm(pts[f] - np.array(start.lerp(end, 1 - (1 - (f - t0) / n) ** ease)
                  + Vector((0, 0, h * 4 * ((f - t0) / n) * (1 - (f - t0) / n)))), axis=1).min()
                  for f in pts)
        if gap > BALL_R * 1.3:
            return h, gap
    return arcs[-1], gap


ARC_B1, gap1 = clear_arc(HIT, REST, T_HIT, BOUNCE, am, AB, (0.045, 0.06, 0.075, 0.09, 0.11), ease=1.6)
LAND2 = Vector((HIT2.x, HIT2.y, BALL_R)) + return_heading * BACK2
ARC_B2, gap2 = clear_arc(HIT2, LAND2, T_XHIT, BOUNCE2, xm, XW, (0.03, 0.05, 0.07, 0.09, 0.11))
print(f"bounce arcs: off the Ability Hand {ARC_B1:.3f} (gap {gap1 * 1000:.0f} mm), "
      f"off the XHand {ARC_B2:.3f} (gap {gap2 * 1000:.0f} mm)")
ball_track = {}
for f in range(1, LAST + 1):
    if f < T_LAUNCH:
        c = START.copy()
    elif f <= T_HIT:
        c = flight(U_HIT * (f - T_LAUNCH) / FLIGHT)
    elif f <= T_HIT + BOUNCE:                                 # off the Ability Hand's back, out in front of it
        u = (f - T_HIT) / BOUNCE
        c = HIT.lerp(REST, 1 - (1 - u) ** 1.6) + Vector((0, 0, ARC_B1 * 4 * u * (1 - u)))   # off the hand fast
    elif f <= T_HIT + BOUNCE + ROLL:                          # a little second bounce, on the spot
        u = (f - T_HIT - BOUNCE) / ROLL
        c = REST + Vector((0, 0, 0.007 * 4 * u * (1 - u)))
    elif f < T_KICK:
        c = REST.copy()
    elif f <= T_XHIT:                                         # flicked back
        c = flight2(U_HIT2 * (f - T_KICK + 1) / (FLIGHT2 + 1))
    elif f <= T_XHIT + BOUNCE2:
        u = (f - T_XHIT) / BOUNCE2
        c = HIT2.lerp(LAND2, u) + Vector((0, 0, ARC_B2 * 4 * u * (1 - u)))
    else:
        u = clamp01((f - T_XHIT - BOUNCE2) / 14)
        c = LAND2 + return_heading * 0.015 * H.ease_out(u)
    ball_track[f] = c
ball_rot, rot = {}, Matrix.Rotation(X0[2] - math.pi / 2, 3, "Z")
for f in range(1, LAST + 1):                                  # it spins as it flies and rolls as it rolls
    if f > T_CRUMPLE[1] and f - 1 in ball_track:
        d = ball_track[f] - ball_track[f - 1]
        dh = Vector((d.x, d.y, 0))
        if dh.length > 1e-6:
            axis = Vector((0, 0, 1)).cross(dh).normalized()
            airborne = ball_track[f].z > BALL_R * 1.05
            ang = math.radians(30) if airborne else dh.length / BALL_R
            rot = Matrix.Rotation(ang, 3, axis) @ rot
    ball_rot[f] = rot.copy()

# ---------------------------------------------------------------- keyframes
eul = None
for f in range(1, LAST + 1):
    x, y, yaw, v = xm[f]
    XW.place(v, x, y, yaw)
    xhand.key_frame(f)
    x, y, yaw, v = am[f]
    AB.place(v, x, y, yaw)
    ability.key_frame(f)
    # the sheet: slides over, gets crumpled, then the ball flies
    if f <= T_CRUMPLE[0]:
        u = H.ease_out(clamp01((f - T_SLIDE[0]) / (T_SLIDE[1] - T_SLIDE[0])))
        start = Vector((A0[0], A0[1], 0)) + (SHEET_END - Vector((A0[0], A0[1], 0))) * 0.25
        p = start.lerp(SHEET_END, u)
        sheet.location = (p.x, p.y, 0.0004)
        sheet.rotation_euler = (0, 0, X0[2] - math.pi / 2 + math.radians(40) * (1 - u))
        ball_key.value = 0.0
    else:
        c = H.ease_in_out(clamp01((f - T_CRUMPLE[0]) / (T_CRUMPLE[1] - T_CRUMPLE[0])))
        ball_key.value = c
        if f <= T_CRUMPLE[1]:                                 # dragged back toward the hand as it balls up
            p = SHEET_END.lerp(BALL_AT, c)
            p.z = 0.0004 * (1 - c) + BALL_R * c
        else:
            p = ball_track[f]
        sheet.location = p
        eul = ball_rot[f].to_euler("XYZ", eul) if eul is not None else ball_rot[f].to_euler("XYZ")
        sheet.rotation_euler = eul
    sheet.keyframe_insert("location", frame=f)
    sheet.keyframe_insert("rotation_euler", frame=f)
    ball_key.keyframe_insert("value", frame=f)
    sheet.hide_viewport = sheet.hide_render = f <= T_SLIDE[0]
    sheet.keyframe_insert("hide_viewport", frame=f)
    sheet.keyframe_insert("hide_render", frame=f)

# ---------------------------------------------------------------- the insert: a top-down shot for the reading
ring_cam = scene.camera
cd = bpy.data.cameras.new("Insert cam")
cd.lens, cd.clip_start, cd.clip_end = INSERT_LENS[0], 0.01, 5.0
insert_cam = bpy.data.objects.new("Insert cam", cd)
scene.collection.objects.link(insert_cam)
centre = fwd(X0, INSERT_AHEAD, SIDE)
insert_cam.location = (centre.x, centre.y, INSERT_H)
insert_cam.rotation_euler = (0, 0, X0[2] - math.pi / 2)        # straight down; the XHand at the bottom, reading up
for f, lens in ((T_INSERT[0], INSERT_LENS[0]), (T_INSERT[1], INSERT_LENS[1])):
    cd.lens = lens
    cd.keyframe_insert("lens", frame=f)
for fc in (cd.animation_data.action.fcurves if hasattr(cd.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"                           # a slow, even push-in
for f, ev in ((T_INSERT[0] - 1, 0.0), (T_INSERT[0], INSERT_EXPOSURE), (T_INSERT[1] - 1, INSERT_EXPOSURE),
              (T_INSERT[1], 0.0)):                            # switches with the cut
    scene.view_settings.exposure = ev
    scene.keyframe_insert("view_settings.exposure", frame=f)
scene.view_settings.exposure = 0.0
for name, f, cam in (("ring", 1, ring_cam), ("insert", T_INSERT[0], insert_cam), ("ring", T_INSERT[1], ring_cam)):
    scene.timeline_markers.new(name, frame=f).camera = cam

print(f"ball: touches the Ability Hand {U_HIT:.2f} of the way along its arc, the XHand {U_HIT2:.2f} on the way back")
print(f"Ability hop {HOP_T0}-{HOP_END} to {tuple(round(c, 3) for c in A1[:2])} facing {math.degrees(A1[2]):.0f} deg; "
      f"ball rests {D_BALL:.3f} ahead, snap meets it at u={U_CONTACT:.2f}; kick z +{(KZ - AZ) * 1000:.1f} mm")
print(f"timeline: insert {T_INSERT}, flick {T_LAUNCH}, bonk {T_HIT}, wag from {WAG0 + 6}, flick back {T_KICK}, "
      f"XHand hit {T_XHIT}, ends {LAST}")

scene.frame_set(1)
H.save(OUT)
print(f"saved {OUT}")
