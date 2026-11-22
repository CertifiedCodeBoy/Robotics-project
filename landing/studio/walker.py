"""Whole-body fingertip walking, for a hand whose fingers can't pin a tip on their own.

The Ability Hand has one motor per finger (the outer joint is linked to the inner one), so a planted fingertip can't
stay put by bending that finger alone. Here the whole hand is solved at once: each frame the palm's ground track
(x, y, heading) comes from a path, and a least-squares solve picks the palm's height, pitch and roll together with
every leg's joints, so planted tips stay where they were put down and stepping tips follow their arcs, as closely as
the joints allow. The palm bobs and rocks a little doing it, which is how this hand walks.

Coordinates: Blender axes, canvas at z = 0. A ground frame is (x, y, heading); heading 0 = fingers along +x.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

import handlib as H


def ground(x, y, yaw):
    """Canvas-level frame at (x, y), fingers pointing along heading yaw (radians)."""
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z")


def body_matrix(x, y, z, yaw, pitch, roll):
    """Palm frame: heading, then roll about the fingers' direction, then pitch about the palm's width."""
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(roll, 4, "X")
            @ Matrix.Rotation(pitch, 4, "Y"))


class Walker:
    def __init__(self, hand, joints_fn, limits, contact_parts, rest):
        """hand: handlib.Hand. joints_fn(params) -> joint dict, params = {leg: tuple}. limits = {leg: ((lo, hi), ...)}.
        contact_parts = {leg: [part-name pieces]}: what each leg stands on. rest: seed pose, and what the solve leans to."""
        self.hand, self.joints_fn, self.limits, self.rest = hand, joints_fn, limits, dict(rest)
        self.legs = list(limits)
        fwd, down = Vector((1, 0, 0)), Vector((0, -1, 0))
        fg = Vector((fwd.x, 0, -fwd.y))                 # Blender direction -> glTF
        self.base_orient = H.basis(fg.cross(down), fg, down)   # palm down, fingers along +x
        hand.pose(joints_fn(self.rest))
        hand.place((0, 0, 0), self.base_orient)
        self.rig0 = hand.rig.matrix_basis.copy()
        self.chain0 = self.rig0 @ hand.inner.matrix_basis
        hand.points()                                   # vertex cache
        self.local = hand._local
        self.leg_parts = {k: [p for p in hand.parts if any(n in p[0].name for n in names)]
                          for k, names in contact_parts.items()}
        used = {p[0].name for v in self.leg_parts.values() for p in v}
        self.body_parts = [p for p in hand.parts if p[0].name not in used]
        W = self.fk(self.rest)
        self.contact = {}
        for k in self.legs:                             # the vertex each leg lands on: its lowest, at rest
            best = None
            for o, bi, G in self.leg_parts[k]:
                pts = self._part(W, (o, bi, G))
                i = int(np.argmin(pts[:, 2]))
                if best is None or pts[i, 2] < best[0]:
                    best = (pts[i, 2], (o, bi, G), i)
            self.contact[k] = (best[1], self.local[best[1][0].name][best[2]])
        self.sizes = [len(limits[k]) for k in self.legs]
        # guard points: the low side of everything that isn't a foot (wrist, palm, finger bases) must stay up
        M0 = body_matrix(0, 0, 0, 0, 0, 0)
        lows = {p[0].name: self._part(W, p, M0)[:, 2] for p in self.body_parts}
        floor = min(z.min() for z in lows.values())
        self.guard = []
        for p in self.body_parts:
            rows = self.local[p[0].name][lows[p[0].name] < floor + 0.04]
            if len(rows):
                self.guard.append((p, rows[:: max(1, len(rows) // 150)]))

    # ------------------------------------------------------------------ kinematics
    def fk(self, params):
        return H.fk(self.hand.bodies, self.joints_fn(params))

    def _chain(self, W, part, M=None):
        o, bi, G = part
        P = self.chain0 @ H.C @ self.hand.up @ W[bi] @ G @ H.CI
        return P if M is None else M @ P

    def _part(self, W, part, M=None):
        return (self.local[part[0].name] @ np.array(self._chain(W, part, M)).T)[:, :3]

    def points(self, W, parts, M):
        return np.vstack([self._part(W, p, M) for p in parts])

    def contact_point(self, W, k, M):
        part, v = self.contact[k]
        return Vector((np.array(self._chain(W, part, M)) @ v)[:3])

    # ------------------------------------------------------------------ parameters
    def pack(self, z, pitch, roll, params):
        return np.array([z, pitch, roll] + [x for k in self.legs for x in params[k]], float)

    def unpack(self, vec):
        params, i = {}, 3
        for k, n in zip(self.legs, self.sizes):
            params[k] = tuple(float(x) for x in vec[i:i + n])
            i += n
        return float(vec[0]), float(vec[1]), float(vec[2]), params

    def clip(self, vec):
        out, i = vec.copy(), 3
        out[1] = np.clip(out[1], -0.6, 0.6)
        out[2] = np.clip(out[2], -0.6, 0.6)
        for k, n in zip(self.legs, self.sizes):
            for j in range(n):
                lo, hi = self.limits[k][j]
                out[i + j] = np.clip(out[i + j], lo, hi)
            i += n
        return out

    # ------------------------------------------------------------------ the solve
    def residual(self, vec, x, y, yaw, targets, z_nom, z_weight=0.08, pitch_nom=0.0, pitch_weight=0.35,
                 roll_nom=0.0, roll_weight=0.35):
        z, pitch, roll, params = self.unpack(vec)
        M = body_matrix(x, y, z, yaw, pitch, roll)
        W = self.fk(params)
        r = []
        for k, (t, wxy, wz) in targets.items():
            p = self.contact_point(W, k, M)
            r += [wxy * (p.x - t.x) * 1000, wxy * (p.y - t.y) * 1000, wz * (p.z - t.z) * 1000]
        gmin = min((rows @ np.array(self._chain(W, p, M)).T)[:, 2].min() for p, rows in self.guard)
        r.append(14 * min(0.0, gmin - 0.0015) * 1000)         # nothing but feet on the canvas
        r += [pitch_weight * math.degrees(pitch - pitch_nom), roll_weight * math.degrees(roll - roll_nom), z_weight * (z - z_nom) * 1000]
        for k in self.legs:
            for q, q0 in zip(params[k], self.rest[k]):
                r.append(0.03 * math.degrees(q - q0))
        return np.array(r)

    def solve(self, x, y, yaw, targets, seed, z_nom, iters=14, z_weight=0.08, pitch_nom=0.0, pitch_weight=0.35,
              roll_nom=0.0, roll_weight=0.35):
        extra = (z_weight, pitch_nom, pitch_weight, roll_nom, roll_weight)
        """targets = {leg: (world Vector, xy weight, z weight)}. Returns the solved parameter vector."""
        targets = {k: (Vector(t), wxy, wz) for k, (t, wxy, wz) in targets.items()}
        vec = self.clip(np.array(seed, float))
        for _ in range(3):                              # outer passes lift any leg that would dip into the canvas
            lam = 1e-2
            for _ in range(iters):
                r = self.residual(vec, x, y, yaw, targets, z_nom, *extra)
                J = np.empty((len(r), len(vec)))
                for i in range(len(vec)):
                    d = vec.copy()
                    d[i] += 1e-4
                    J[:, i] = (self.residual(d, x, y, yaw, targets, z_nom, *extra) - r) / 1e-4
                A = J.T @ J
                step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), J.T @ r)
                step *= min(1.0, 0.12 / max(1e-9, np.abs(step[1:]).max()))
                trial = self.clip(vec - step)
                if (self.residual(trial, x, y, yaw, targets, z_nom, *extra) ** 2).sum() < (r ** 2).sum():
                    vec, lam = trial, max(lam / 3, 1e-5)
                else:
                    lam *= 4
            z, pitch, roll, params = self.unpack(vec)
            M = body_matrix(x, y, z, yaw, pitch, roll)
            W = self.fk(params)
            moved = False
            for k, (t, wxy, wz) in targets.items():
                low = self.points(W, self.leg_parts[k], M)[:, 2].min()
                if low < -3e-4:
                    targets[k] = (t + Vector((0, 0, -low)), wxy, wz)
                    moved = True
            if not moved:
                break
        return vec

    # ------------------------------------------------------------------ standing and placing
    def stand(self, z_guess=None, legs=None):
        """Standing still on every leg, palm level: returns (vector, neutral foot spots in the ground frame)."""
        legs = legs or self.legs
        W = self.fk(self.rest)
        M0 = body_matrix(0, 0, 0, 0, 0, 0)
        tips = {k: self.contact_point(W, k, M0) for k in legs}
        z = z_guess if z_guess is not None else -float(np.mean([t.z for t in tips.values()]))
        targets = {k: (Vector((tips[k].x, tips[k].y, 0)), 0.15, 4.0) for k in legs}
        vec = self.solve(0, 0, 0, targets, self.pack(z, 0, 0, self.rest), z, iters=40)
        zz, pitch, roll, params = self.unpack(vec)
        W = self.fk(params)
        M = body_matrix(0, 0, zz, 0, pitch, roll)
        neutral = {k: self.contact_point(W, k, M) for k in legs}
        for k in neutral:
            neutral[k].z = 0.0
        return vec, neutral

    def place(self, vec, x, y, yaw):
        """Pose and place the Blender hand."""
        z, pitch, roll, params = self.unpack(vec)
        self.hand.pose(self.joints_fn(params))
        M = body_matrix(x, y, z, yaw, pitch, roll) @ self.rig0
        loc, q, s = M.decompose()
        q.make_compatible(self.hand.rig.rotation_quaternion)
        self.hand.rig.location, self.hand.rig.rotation_quaternion, self.hand.rig.scale = loc, q, s

    def all_points(self, vec, x, y, yaw):
        z, pitch, roll, params = self.unpack(vec)
        return self.points(self.fk(params), self.hand.parts, body_matrix(x, y, z, yaw, pitch, roll))


# ---------------------------------------------------------------------- gait
def plan_steps(order, t0, n_cycles, period, swing, ground_at, neutral):
    """One step per leg per cycle, in order. Each step lands where the leg will be neutral halfway through its next
    stance. ground_at(t) -> canvas-level frame of the palm at time t."""
    t1 = t0 + n_cycles * period
    steps = {}
    for i, k in enumerate(order):
        hold, lst = ground_at(t0) @ neutral[k], []
        for c in range(n_cycles):
            ts = t0 + (c + i * swing) * period
            te = ts + swing * period
            nxt = ground_at(min(te + (1 - swing) * period / 2, t1)) @ neutral[k]
            lst.append((ts, te, hold, nxt))
            hold = nxt
        steps[k] = lst
    return steps


def foot_target(steps, t, lift):
    """(world point, planted?) for one leg at time t."""
    foot = steps[0][2]
    for t0, t1, a, b in steps:
        if t >= t1:
            foot = b
        elif t >= t0:
            u = (t - t0) / (t1 - t0)
            e = H.ease_in_out(u)
            return a.lerp(b, e) + Vector((0, 0, lift * math.sin(math.pi * u))), False
        else:
            break
    return foot, True


PLANTED = (1.0, 4.0)        # weights (xy, z) for a planted tip
STEPPING = (0.6, 1.5)


def gait_targets(all_steps, t, lift):
    out = {}
    for k, steps in all_steps.items():
        p, planted = foot_target(steps, t, lift)
        out[k] = (p, *(PLANTED if planted else STEPPING))
    return out


# ---------------------------------------------------------------------- hopping
def hop(walker, a, b, t0, vec, neutral, z_stand, crouch=11, hold=3, push=3, height=0.05, land=5, settle=12,
        depth=0.020, gravity=3.0, lean=7.0, windup=0.008, launch=0.012, legs=None):
    """One hop on the fingertips, from ground track a = (x, y, heading) to b, with weight to it:
        wind-up   it sinks low on bent fingers, weight shifting back, front tilting up (slow in, slow out)
        hold      a beat, loaded
        push      explosive: fingers straighten, the palm drives up and forward, accelerating
        flight    a constant-gravity parabola (time set by the height and `gravity`, m/s^2, slower than real so it
                  reads at this scale); the hand pitches with its flight, fingers trail, then reach for the canvas
        impact    fingertips land, the palm keeps going down, deeper than the crouch, tipping forward
        settle    a damped bounce back up to standing
    `legs` (default: all) are the ones it stands and lands on; the others are left to the solve.
    Returns ({frame: (x, y, heading, vector)}, last vector, last frame)."""
    out = {}
    use = tuple(legs or walker.legs)
    feet_a = {k: (ground(*a) @ neutral[k], *PLANTED) for k in use}
    feet_b = {k: (ground(*b) @ neutral[k], *PLANTED) for k in use}
    hard = 2.0
    fa = Vector((math.cos(a[2]), math.sin(a[2]), 0))          # facing at the start
    travel = Vector((b[0] - a[0], b[1] - a[1], 0))
    dirn = travel.normalized() if travel.length > 1e-6 else fa
    f = t0

    def at(base, shift, d):
        return (base[0] + d.x * shift, base[1] + d.y * shift, base[2])

    for i in range(1, crouch + 1):                            # wind-up
        e = H.ease_in_out(i / crouch)
        vec = walker.solve(*at(a, -windup * e, dirn), feet_a, vec, z_stand - depth * e, z_weight=hard,
                           pitch_nom=math.radians(-lean * e), pitch_weight=1.0)
        out[f + i] = (*at(a, -windup * e, dirn), vec)
    f += crouch
    for i in range(1, hold + 1):                              # loaded
        vec = walker.solve(*at(a, -windup, dirn), feet_a, vec, z_stand - depth - 0.0015 * i / hold, z_weight=hard,
                           pitch_nom=math.radians(-lean), pitch_weight=1.0)
        out[f + i] = (*at(a, -windup, dirn), vec)
    f += hold
    z_low = z_stand - depth - 0.0015
    ext = 0.010                                               # fingers straight, tips just on the canvas
    for i in range(1, push + 1):                              # explosive push
        e = (i / push) ** 2
        shift = -windup + (windup + launch) * e
        vec = walker.solve(*at(a, shift, dirn), feet_a, vec, z_low + (z_stand + ext - z_low) * e, z_weight=hard,
                           pitch_nom=math.radians(-lean + (lean + 4) * e), pitch_weight=1.0)
        out[f + i] = (*at(a, shift, dirn), vec)
    f += push
    take, p0 = vec.copy(), at(a, launch, dirn)
    land_at = at(b, -0.006, dirn)                             # fingertips meet the canvas a touch short, then slide in
    touch = walker.solve(*land_at, feet_b, take, z_stand + ext * 0.8, iters=30, z_weight=hard,
                         pitch_nom=math.radians(-4), pitch_weight=1.0)
    trail = take.copy()
    i0 = 3
    for k, n in zip(walker.legs, walker.sizes):               # fingers trail straight behind after take-off
        for j in range(n if k in use else 0):
            lo, hi = walker.limits[k][j]
            trail[i0 + j] = take[i0 + j] + 0.6 * ((lo if k != "thumb" or j else take[i0 + j]) - take[i0 + j])
        i0 += n
    air = max(4, round(24 * math.sqrt(8 * height / gravity)))
    yaw_d = (b[2] - a[2] + math.pi) % (2 * math.pi) - math.pi
    za, zb = take[0], touch[0]
    for i in range(1, air + 1):                               # flight: a true parabola
        u = i / air
        x = p0[0] + (land_at[0] - p0[0]) * u
        y = p0[1] + (land_at[1] - p0[1]) * u
        yaw = a[2] + yaw_d * min(1.0, H.ease_in_out(u / 0.8))
        z = za + (zb - za) * u + 4 * height * u * (1 - u)
        vz = (zb - za) + 4 * height * (1 - 2 * u)             # per unit u
        vh = max(1e-4, (Vector(land_at[:2]) - Vector(p0[:2])).length)
        fly = max(-0.17, min(0.17, -0.45 * math.atan2(vz, vh)))   # front up going up, down coming down
        blend_in = H.ease_in_out(min(1.0, u / 0.25))
        blend_out = H.ease_in_out(min(1.0, max(0.0, (u - 0.6) / 0.4)))
        pitch = take[1] + (fly - take[1]) * blend_in
        pitch = pitch + (touch[1] - pitch) * blend_out        # arrives in the landing pose, tips first
        v = trail + (touch - trail) * H.ease_in_out(min(1.0, max(0.0, (u - 0.35) / 0.55)))
        if u < 0.35:
            v = take + (trail - take) * H.ease_out(u / 0.35)
        v[0], v[1] = z, pitch
        out[f + i] = (x, y, yaw, v)
    f += air
    vec = touch
    z_hit = z_stand - depth * 1.15                            # lands harder than it crouched
    for i in range(1, land + 1):                              # impact
        e = H.ease_out(i / land)
        pos = at(b, -0.006 * (1 - e), dirn)
        vec = walker.solve(*pos, feet_b, vec, zb + (z_hit - zb) * e, z_weight=hard,
                           pitch_nom=math.radians(-4 + 9 * e), pitch_weight=1.0)
        out[f + i] = (*pos, vec)
    f += land
    for i in range(1, settle + 1):                            # damped bounce to standing
        t = i / settle
        z = z_stand - (z_stand - z_hit) * math.exp(-3.2 * t) * math.cos(2.6 * math.pi * t)
        pitch = math.radians(5 * math.exp(-3.5 * t) * math.cos(2.2 * math.pi * t))
        vec = walker.solve(*b, feet_b, vec, z, z_weight=hard, pitch_nom=pitch, pitch_weight=1.0)
        out[f + i] = (*b, vec)
    f += settle
    return out, vec, f


# ---------------------------------------------------------------------- the Ability Hand
ABILITY_LEGS = ("thumb", "index", "middle", "ring", "pinky")


def ability_walker(hand):
    def joints(p):
        return H.ability_fingers(p["index"][0], p["middle"][0], p["ring"][0], p["pinky"][0],
                                 thumb1=p["thumb"][0], thumb2=p["thumb"][1])
    limits = {"thumb": ((-2.0, 0.0), (0.0, 2.0)), "index": ((0.0, 2.0),), "middle": ((0.0, 2.0),),
              "ring": ((0.0, 2.0),), "pinky": ((0.0, 2.0),)}
    parts = {"thumb": ["thumb_L2"], "index": ["index_L2"], "middle": ["middle_L2"], "ring": ["ring_L2"],
             "pinky": ["pinky_L2"]}
    # the outer joint is always about 40 deg more bent than the inner one, so a nearly straight knuckle leaves the
    # last segment pointing at the canvas: the walking posture
    rest = {"thumb": (-0.7, 0.7), "index": (0.45,), "middle": (0.45,), "ring": (0.45,), "pinky": (0.45,)}
    return Walker(hand, joints, limits, parts, rest)


ABILITY_ACTUATED = ("index_q1", "middle_q1", "ring_q1", "pinky_q1", "thumb_q1", "thumb_q2")


def ability_degrees(walker, vec):
    """The six motor angles, in degrees, for the page's number row."""
    j = walker.joints_fn(walker.unpack(vec)[3])
    return [round(math.degrees(j[n]), 1) for n in ABILITY_ACTUATED]


# ---------------------------------------------------------------------- the XHand
XHAND_LEGS = ("thumb", "index", "middle", "ring", "pinky")
XHAND_THUMB_R2 = 0.0            # the thumb's outer joint, held straight while it walks (as in 2.1)


def xhand_walker(hand):
    """The XHand on the same whole-body solve: fingers walk on (proximal, distal); the thumb on (bend, rota1)."""
    def joints(p):
        return H.xhand_fingers(p["index"], p["middle"], p["ring"], p["pinky"],
                               thumb=(p["thumb"][0], p["thumb"][1], XHAND_THUMB_R2))
    limits = {"thumb": ((0.0, 1.83), (-1.05, 1.57)), "index": ((0.0, 1.92), (0.0, 1.92)),
              "middle": ((0.0, 1.92), (0.0, 1.94)), "ring": ((0.0, 1.92), (0.0, 1.92)),
              "pinky": ((0.0, 1.92), (0.0, 1.92))}
    parts = {"thumb": ["thumb_rota_tip", "thumb_rota_link2"], "index": ["index_rota_tip", "index_rota_link2"],
             "middle": ["mid_tip", "mid_link2"], "ring": ["ring_tip", "ring_link2"],
             "pinky": ["pinky_tip", "pinky_link2"]}     # tip and the segment behind it: neither may sink
    rest = {"thumb": (0.76, 0.34), "index": (1.40, 0.80), "middle": (1.03, 1.04), "ring": (0.80, 1.18),
            "pinky": (0.61, 1.27)}      # how it stood in 2.1
    return Walker(hand, joints, limits, parts, rest)
