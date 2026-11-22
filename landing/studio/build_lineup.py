"""Scene 3.6. Six simulated hands in a lineup; one is held out (UNSEEN) and the
others light up one by one as training hands while a qualitative error trend falls.
First target: the small Ability Hand (improves early). Second: Shadow (big, jumps late).
The curves are QUALITATIVE shapes only (paper Sec. IV-B shows these as plots); no values.
"""
import math
import os
import sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H
import mjcfhand as M

END = 420
scene = H.new_scene("Six hands, one unseen", END)
H.render_settings(scene, 1920, 1080, "lineup")
scene.render.film_transparent = False
hands_col = H.collection("Hands", scene)
set_col = H.collection("Set", scene)
chart_col = H.collection("Qualitative error trend", scene)
H.lab_world(scene, strength=.35)

# ---------------------------------------------------------------- hands
class Wrapped:
    """Common interface over handlib.Hand (Ability, XHand) and MjHand (Menagerie)."""
    def __init__(self, label, hand, posefn, kind):
        self.label, self.hand, self.posefn, self.kind = label, hand, posefn, kind
    def pose(self, t):
        self.hand.pose(self.posefn(t))
    def bounds(self):
        if self.kind == "mj":
            return self.hand.bounds()
        return self.hand.bounds()
    def move(self, offset):
        if self.kind == "mj":
            self.hand.rig.location = offset
        else:
            self.hand.place(offset, Matrix.Identity(4))
    def key(self, f):
        self.hand.key_frame(f)

def breathe(t, phase):
    return .07 * math.sin(2 * math.pi * t / 96 + phase)

def mj_relax(phase):
    def pose_at(t):
        b = breathe(t, phase)
        def q(j):
            lo, hi = j["range"]
            name = j["name"] or ""
            if "WR" in name or (abs(lo + hi) < .3 and hi - lo < 1.3):
                return 0.0          # wrist and side-to-side joints stay neutral
            return min(max(.28 + b, lo), hi)
        return q
    return pose_at

hands = []
ab = H.Hand("ability", "Ability", hands_col)
hands.append(Wrapped("Ability", ab, lambda t: H.ability_fingers(*(c + breathe(t, 0) for c in (.25, .3, .35, .4))), "h"))
xh = H.Hand("xhand", "XHand", hands_col)
hands.append(Wrapped("XHand", xh, lambda t: H.xhand_fingers(*(c + breathe(t, 1) for c in (.2, .25, .3, .35))), "h"))
for key, label, names, skip, phase in [
        ("allegro", "Allegro", ("palm", "mf_tip", "th_tip"), (), 2),
        ("leap", "LEAP", ("palm", "mf_ds", "th_ds"), (), 3),
        ("shadow", "Shadow without forearm", ("rh_palm", "rh_mfdistal", "rh_thdistal"), ("forearm_0", "forearm_1"), 4),
        ("shadow", "Shadow", ("rh_palm", "rh_mfdistal", "rh_thdistal"), (), 5)]:
    mh = M.MjHand(key, label, hands_col, skip=skip,
                  materials={"white": (.85, .85, .83, 1), "gray": (.62, .63, .64, 1), "metallic": (.7, .71, .72, 1)})
    mh.stand_up(mh.fk({}), *names)
    hands.append(Wrapped(label, mh, mj_relax(phase), "mj"))

# Stand each hand on the floor, left to right, smallest first.
gap, cursor = .035, 0.0
for h in hands:
    h.pose(0)
    h.move((0, 0, 0))
    lo, hi = h.bounds()
    h.move((cursor - lo.x, -(lo.y + hi.y) / 2, -lo.z + .001))
    lo, hi = h.bounds()
    h.centre = (lo + hi) / 2
    h.top = hi.z
    cursor = hi.x + gap
width = cursor - gap
shift = -width / 2
for h in hands:
    loc = (h.hand.rig.location.copy() if h.kind == "mj" else h.hand.rig.location.copy())
    loc.x += shift
    h.hand.rig.location = loc
    h.centre.x += shift
for f in range(1, END + 1, 6):
    for h in hands:
        h.pose(f)
        h.key(f)

# ---------------------------------------------------------------- set
neutral = H.PAGE["neutral"]
floor = H.principled("Floor", neutral, rough=.7)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "Floor"; fl.data.materials.append(floor)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, .30, 1), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.name = "Wall"; wall.data.materials.append(floor)
for o in (fl, wall):
    for c in list(o.users_collection): c.objects.unlink(o)
    set_col.objects.link(o)

# ---------------------------------------------------------------- lights
lights = H.studio_lights(scene, scale=1.6, power=.55)
base = [o for o in lights.objects]
def key_energy(light, frames):
    for f, e in frames:
        light.data.energy = e
        light.data.keyframe_insert("energy", frame=f)
full = {o.name: o.data.energy for o in base}
DIM = .1
bg = scene.world.node_tree.nodes["Background"]
for f, v in [(48, .35), (72, .05)]:
    bg.inputs["Strength"].default_value = v
    bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
for o in base:
    e = full[o.name]
    key_energy(o, [(48, e), (72, e * DIM)])
red = H.PAGE["signal"]
spots = {}
for h in hands:
    tgt = h.centre
    spot = H.spot_light(lights, f"Train light {h.label}", (tgt.x, -.55, .95), tgt, 0, 20, blend=.5)
    spots[h.label] = spot
    key_energy(spot, [(1, 0)])
unseen = H.spot_light(lights, "Unseen light", (hands[0].centre.x, -.45, 1.0), hands[0].centre, 0, 18,
                      blend=.45, color=(1, .32, .28))

def light_on(spot, f, e=55, dur=10):
    key_energy(spot, [(f, spot.data.energy if False else 0), (f + dur, e)])

# Beat 1: Ability is the unseen hand; the other five join one at a time.
first, second = hands[0], hands[5]
key_energy(unseen, [(48, 0), (72, 420)])
order1 = hands[1:]
t1 = [84, 108, 132, 156, 180]
for h, f in zip(order1, t1):
    key_energy(spots[h.label], [(f, 0), (f + 8, 260)])
# Reset and move the unseen light to Shadow.
for h, f in zip(order1, t1):
    key_energy(spots[h.label], [(240, 260), (252, 0)])
key_energy(unseen, [(240, 420), (252, 0), (264, 0), (278, 480)])
unseen.keyframe_insert("location", frame=252)
unseen.keyframe_insert("rotation_euler", frame=252)
unseen.location = (second.centre.x, -.45, 1.0)
unseen.rotation_euler = (second.centre - unseen.location).to_track_quat("-Z", "Y").to_euler()
unseen.keyframe_insert("location", frame=264)
unseen.keyframe_insert("rotation_euler", frame=264)
order2 = hands[:5]
t2 = [288, 312, 336, 360, 384]
for h, f in zip(order2, t2):
    key_energy(spots[h.label], [(f, 0), (f + 8, 260)])

# ---------------------------------------------------------------- chart
# Drawn on the wall above the four smaller hands. Shapes are illustrative.
tops = max(h.top for h in hands[:4])
x0, x1 = hands[0].centre.x - .05, hands[3].centre.x + .05
z0, z1 = tops + .06, tops + .26
yw = .292
ink = H.principled("Chart ink", (.03, .035, .045, 1), rough=.8)
red_ink = H.principled("Unseen trend", red, rough=.6)
grey_ink = H.principled("Earlier trend", (.35, .36, .38, 1), rough=.8)

def poly(name, pts, mat, depth, start=None, finish=None, mapping=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = depth
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*v, 1)
    if mapping:
        cu.bevel_factor_mapping_end = "SPLINE"
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    chart_col.objects.link(ob)
    return ob

def keyed(ob, frames, path="scale"):
    for f, v in frames:
        setattr(ob, path, (v,) * 3) if path == "scale" else None
        ob.keyframe_insert(path, frame=f)

def show(ob, frames):
    for f, vis in frames:
        ob.hide_viewport = ob.hide_render = not vis
        ob.keyframe_insert("hide_viewport", frame=f)
        ob.keyframe_insert("hide_render", frame=f)

axes = poly("Axes", [(x0, yw, z1), (x0, yw, z0), (x1, yw, z0)], ink, .0012, mapping=False)
show(axes, [(1, False), (60, True)])

def trend(name, err, spread, mat, times, fade=None):
    """err, spread: 0..1 of the chart height, one per number of training hands (1..5)."""
    xs = [x0 + (x1 - x0) * (i + .5) / 5 for i in range(5)]
    pts = [(x, yw, z0 + (z1 - z0) * e) for x, e in zip(xs, err)]
    line = poly(name, pts, mat, .0022)
    for f, v in [(1, 0)] + [(t, i / 4) for i, t in enumerate(times)] + [(times[-1] + 8, 1)]:
        line.data.bevel_factor_end = v
        line.data.keyframe_insert("bevel_factor_end", frame=f)
    objs = [line]
    for i, (p, s, t) in enumerate(zip(pts, spread, times)):
        h = (z1 - z0) * s
        bar = poly(f"{name} spread {i + 1}", [(p[0], yw, p[2] - h), (p[0], yw, p[2] + h)], mat, .0009, mapping=False)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0065, location=p)
        dot = bpy.context.object
        dot.name = f"{name} point {i + 1}"
        dot.data.materials.append(mat)
        for c in list(dot.users_collection): c.objects.unlink(dot)
        chart_col.objects.link(dot)
        for ob in (bar, dot):
            ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=1); ob.keyframe_insert("scale", frame=t)
            ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=t + 6)
        objs += [bar, dot]
    return objs

# Ability: helped from the first extra hand, and steadier as hands are added.
ab_trend = trend("Ability unseen", [.86, .64, .5, .41, .34], [.13, .1, .075, .05, .035], red_ink, t1)
ab_grey = trend("Ability earlier", [.86, .64, .5, .41, .34], [.13, .1, .075, .05, .035], grey_ink, [1] * 5)
for ob in ab_trend:
    show(ob, [(1, True), (246, True), (247, False)])
for ob in ab_grey:
    show(ob, [(1, False), (246, False), (247, True)])
# Shadow: little change until four or five training hands, then a sharp drop.
sh_trend = trend("Shadow unseen", [.9, .88, .84, .6, .37], [.15, .14, .13, .09, .05], red_ink, t2)
# Reference: a model trained on the target hand itself (dashed).
def dashed(name, level, start, end):
    z = z0 + (z1 - z0) * level
    n = 14
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        b = a + (x1 - x0) / n * .55
        d = poly(f"{name} {i}", [(a, yw, z), (b, yw, z)], ink, .0008, mapping=False)
        show(d, [(1, False), (start + i, True), (end, True), (end + 1, False)])
dashed("Trained on Ability itself", .37, 200, 246)
dashed("Trained on Shadow itself", .4, 396, END)

# ---------------------------------------------------------------- camera
cx = 0.0
cz = max(h.top for h in hands) * .5 + .03
dist = (width + .25) / (2 * math.tan(math.radians(19.8)))
cam = H.camera(scene, (cx, -dist, cz + .12), (0, 0, 0), lens=50)
look = Vector((cx, 0, cz))
def cam_key(f, scale):
    cam.location = look + (Vector((0, -dist, .12)) * scale)
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
cam_key(1, 1.08)
cam_key(72, 1.0)
cam.data.clip_start = .01

for f, name in [(1, "Six simulated hands"), (48, "Hold one out: Ability"), (84, "Train on 1..5 others"),
                (200, "Matches a target-trained model"), (240, "Hold out Shadow"), (288, "Big hand jumps late")]:
    scene.timeline_markers.new(name, frame=f)
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
scene.frame_set(1)
H.save("Six Hands.blend")
for h in hands:
    print("HAND", h.label, "centre", tuple(round(c, 3) for c in h.centre), "top", round(h.top, 3))
print("WIDTH", round(width, 3), "DIST", round(dist, 3))
