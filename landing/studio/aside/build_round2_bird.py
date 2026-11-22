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
    the bonk     the ball arcs over and bonks the Ability Hand, bounces back and rolls
    the bird     the Ability Hand flinches, rears up onto its wrist, back of the hand to the XHand, middle finger
                 up, under a cartoon pixelation (baked in the compositor)
    the laugh    the XHand drums its fingers on the canvas, shaking with laughter

Both hands use the whole-body solve in walker.py, so planted fingertips stay put through every move.

Run headless from the landing/studio folder:
    blender -b --factory-startup --python build_round2.py -- "Round 2.blend"
Render target: transparent PNG sequence -> WebM with alpha (the pixelation is in the compositor, so it renders
in). Nothing is rendered by this script.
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
FLIGHT, BOUNCE, ROLL = 14, 10, 14
LAUGH_DELAY, LAUGH_LEN = 26, 76
REAR_DELAY, REAR_LEN = 10, 22
PUMPS = (16, 30)            # little jabs of the bird, frames after it is up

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
T_LAUGH = (T_HIT + LAUGH_DELAY, T_HIT + LAUGH_DELAY + LAUGH_LEN)
LAST = T_LAUGH[1] + 24
scene.frame_end = LAST
follow_end = xf + 14
while xf <= LAST:
    tg = planted(feet)
    if xf < follow_end:                                       # follow-through, then the index comes back down
        u = clamp01((xf - (follow_end - 10)) / 10)
        tg["index"] = (arc(THROUGH, feet["index"], u, 0.010), 1.0, 4.0) if u > 0 else (THROUGH, 1.0, 4.0)
        tg["thumb"] = (PIN.lerp(feet["thumb"], u), 0.6, 1.5)
        e = 1 - u
        xrec(F, tg, XZ - 0.012 * e, z_weight=0.6, pitch_nom=math.radians(6 * e), pitch_weight=1.0)
        continue
    if T_LAUGH[0] <= xf <= T_LAUGH[1]:                        # laughing: fingers drum the canvas, body shakes
        t = xf - T_LAUGH[0]
        ramp = min(1.0, t / 8, (T_LAUGH[1] - xf) / 8)
        for j, k in enumerate(CRAWLERS):
            lift = 0.011 * ramp * max(0.0, math.sin(2 * math.pi * t / 7 - j * 0.9))
            tg[k] = (feet[k] + Vector((0, 0, lift)), *WK.STEPPING)
        z = XZ - 0.008 * ramp + 0.003 * ramp * math.sin(2 * math.pi * t / 5)
        xrec(F, tg, z, z_weight=0.6, pitch_nom=math.radians(5 * ramp * math.sin(2 * math.pi * t / 9)),
             pitch_weight=1.0)
        continue
    xrec(F, tg, XZ + 0.002 * math.sin(2 * math.pi * xf / 48))

# ---------------------------------------------------------------- the ball: flick, flight, bonk, bounce, roll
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
ball_track = {}
for f in range(1, LAST + 1):
    if f < T_LAUNCH:                                          # (ball centres from here on)
        ball_track[f] = (START.copy(), 0.0)
    elif f <= T_HIT:
        c = flight(U_HIT * (f - T_LAUNCH) / FLIGHT)
        ball_track[f] = (c, math.radians(38) * (f - T_LAUNCH))
    elif f <= T_HIT + BOUNCE:
        u = (f - T_HIT) / BOUNCE
        land = Vector((HIT.x, HIT.y, BALL_R)) - aim * 0.075
        c = HIT.lerp(land, u) + Vector((0, 0, 0.03 * 4 * u * (1 - u)))
        ball_track[f] = (c, math.radians(38) * FLIGHT - math.radians(20) * (f - T_HIT))
    else:
        u = clamp01((f - T_HIT - BOUNCE) / ROLL)
        d = 0.04 * H.ease_out(u)
        land = Vector((HIT.x, HIT.y, BALL_R)) - aim * 0.075
        ball_track[f] = (land - aim * d, math.radians(38) * FLIGHT - math.radians(20) * BOUNCE - d / BALL_R)
spin_axis = Vector((-aim.y, aim.x, 0))

# ---------------------------------------------------------------- the Ability Hand: bonked, rears up, the bird
am = {}
avec = np.array(R1["ability"]["vec"])
afeet = spots_at(A0, AN, CRAWLERS)
for f in range(1, T_HIT + REAR_DELAY + 1):
    z, pn = AZ + 0.002 * math.sin(2 * math.pi * f / 48), 0.0
    if f >= T_HIT:                                            # bonk: a jolt, palm ducks
        u = (f - T_HIT) / REAR_DELAY
        z -= 0.006 * math.sin(math.pi * u)
        pn = math.radians(-8) * math.sin(math.pi * u)
    avec = AB.solve(*A0, planted(afeet), avec, z, z_weight=0.6, pitch_nom=pn, pitch_weight=1.0)
    avec[3:5] = TUCK
    am[f] = ("walk", (*A0, avec.copy()))

BIRD = H.ability_fingers(1.55, 0.02, 1.6, 1.65, thumb1=-0.05, thumb2=1.2)
AB.place(avec, *A0)
M0 = ability.rig.matrix_basis.copy()
J0 = AB.joints_fn(AB.unpack(avec)[3])
ability.pose(BIRD)
ability.place((0, 0, 0), Matrix.Identity(4))
foot_y = ability.lowest()
base_pts = ability.points("Ability base")
P_LOCAL = Vector(base_pts[base_pts[:, 2] < base_pts[:, 2].min() + 0.004].mean(axis=0)) / ability.size
to_x = Vector((X0[0] - A0[0], X0[1] - A0[1], 0)).normalized()
palm = -to_x                                                  # back of the hand to the XHand
yaw_f = math.degrees(math.atan2(palm.x, -palm.y))
pivot0 = M0 @ P_LOCAL
ability.place((pivot0.x, pivot0.y, 0), H.rot(yaw_f, "Y"))
ability.place((pivot0.x, pivot0.y, -ability.points()[:, 2].min()), H.rot(yaw_f, "Y"))
M1 = ability.rig.matrix_basis.copy()
q0, q1 = M0.to_quaternion(), M1.to_quaternion()
if q0.dot(q1) < 0:
    q1.negate()
s_ = ability.size
T_REAR = (T_HIT + REAR_DELAY, T_HIT + REAR_DELAY + REAR_LEN)
for f in range(T_REAR[0] + 1, LAST + 1):
    e = H.ease_in_out(clamp01((f - T_REAR[0]) / REAR_LEN))
    q = q0.slerp(q1, e)
    piv = (M0 @ P_LOCAL).lerp(M1 @ P_LOCAL, e)
    t = piv - q.to_matrix() @ (P_LOCAL * s_)
    joints = {k: J0[k] + (BIRD[k] - J0[k]) * e for k in BIRD}
    jab = 0.0
    for p in PUMPS:
        u = (f - T_REAR[1] - p) / 6
        if 0 <= u <= 1:
            jab = 0.005 * math.sin(math.pi * u)
    am[f] = ("rig", (t, q, joints, jab))

# ---------------------------------------------------------------- keyframes
for f in range(1, LAST + 1):
    x, y, yaw, v = xm[f]
    XW.place(v, x, y, yaw)
    xhand.key_frame(f)
    kind, data = am[f]
    if kind == "walk":
        AB.place(data[3], *data[:3])
    else:
        t, q, joints, jab = data
        ability.pose(joints)
        q.make_compatible(ability.rig.rotation_quaternion)
        ability.rig.location, ability.rig.rotation_quaternion, ability.rig.scale = t, q, (s_, s_, s_)
        low = ability.points()[:, 2].min()
        ability.rig.location = t + Vector((0, 0, -low + jab))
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
        p, spin = ball_track[f]
        if f <= T_CRUMPLE[1]:                                 # dragged back toward the hand as it balls up
            p = SHEET_END.lerp(BALL_AT, c)
            p.z = 0.0004 * (1 - c) + BALL_R * c
        sheet.location = p
        rot = Matrix.Rotation(spin, 3, spin_axis) @ Matrix.Rotation(X0[2] - math.pi / 2, 3, "Z")
        sheet.rotation_euler = rot.to_euler()
    sheet.keyframe_insert("location", frame=f)
    sheet.keyframe_insert("rotation_euler", frame=f)
    ball_key.keyframe_insert("value", frame=f)
    if f <= T_SLIDE[0]:
        sheet.hide_viewport = sheet.hide_render = True
    else:
        sheet.hide_viewport = sheet.hide_render = False
    sheet.keyframe_insert("hide_viewport", frame=f)
    sheet.keyframe_insert("hide_render", frame=f)


# ---------------------------------------------------------------- the pixelation over the bird (compositor)
def pixelate_bird(scene, start, end):
    """Cartoon censor: the middle finger's pixels get blocky. Baked into the render by the compositor."""
    try:
        vl = scene.view_layers[0]
        vl.use_pass_cryptomatte_object = True
        tree = bpy.data.node_groups.new("Censor", "CompositorNodeTree")
        scene.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        n = tree.nodes
        rl = n.new("CompositorNodeRLayers")
        rl.scene = scene
        crypto = n.new("CompositorNodeCryptomatteV2")
        crypto.scene = scene
        crypto.matte_id = ",".join(o.name for o in ability_parts_for_bird)
        pix = n.new("CompositorNodePixelate")
        if "Size" in pix.inputs:
            pix.inputs["Size"].default_value = 14
        elif hasattr(pix, "pixel_size"):
            pix.pixel_size = 14
        grow = n.new("CompositorNodeDilateErode")
        if "Size" in grow.inputs:
            grow.inputs["Size"].default_value = 18
        else:
            grow.distance = 18
        mix = n.new("CompositorNodeMixRGB") if hasattr(bpy.types, "CompositorNodeMixRGB") else n.new("ShaderNodeMix")
        out = n.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], crypto.inputs["Image"])
        tree.links.new(rl.outputs["Image"], pix.inputs[0])
        tree.links.new(crypto.outputs["Matte"], grow.inputs[0])
        if mix.bl_idname == "ShaderNodeMix":
            mix.data_type = "RGBA"
            a_in, b_in, fac_in, res = mix.inputs[6], mix.inputs[7], mix.inputs[0], mix.outputs[2]
        else:
            a_in, b_in, fac_in, res = mix.inputs[1], mix.inputs[2], mix.inputs[0], mix.outputs[0]
        gate = n.new("ShaderNodeMath")
        gate.operation = "MULTIPLY"
        tree.links.new(grow.outputs[0], gate.inputs[0])
        tree.links.new(gate.outputs[0], fac_in)
        tree.links.new(rl.outputs["Image"], a_in)
        tree.links.new(pix.outputs[0], b_in)
        tree.links.new(res, out.inputs[0])
        for f, on in ((1, 0.0), (start - 1, 0.0), (start, 1.0), (end, 1.0)):
            gate.inputs[1].default_value = on
            gate.inputs[1].keyframe_insert("default_value", frame=f)
        return "set up"
    except Exception as exc:                                  # the review file still works without it
        return f"not set up ({type(exc).__name__}: {exc})"


ability_parts_for_bird = [o for o, _, _ in ability.parts if "middle" in o.name]
state = pixelate_bird(scene, T_REAR[0] + REAR_LEN // 2, LAST)
print(f"ball: touches the Ability Hand {U_HIT:.2f} of the way along its arc")
print(f"timeline: flick at {T_LAUNCH}, bonk at {T_HIT}, bird up by {T_REAR[1]}, laugh {T_LAUGH}, ends {LAST}; "
      f"pixelation {state}")

scene.frame_set(1)
H.save(OUT)
print(f"saved {OUT}")
