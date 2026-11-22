"""Turn assets/balance_scale.glb (project root) into a light, rigged balance for scene 3.7.

Output: landing/studio/assets/balance_scale_rig.blend with one collection, "Balance scale":
  Scale rig (root, floor at z=0)
    Scale post            static column and base
    Beam pivot            rotate its local Y to tilt the beam
      Scale beam          curly beam meshes
      End L / End R       hook points at the beam tips
    Hanger L / Hanger R   copy End L / End R location, so chains and pans stay vertical
      chains + pan of that side
    Pegasus               small bronze winged horse where the bird was (rearing, wings spread)
Meshes are decimated (roughly 370k -> under 90k vertices).
"""
import math
import time
T0 = time.time()
def step(msg):
    print(f"STEP {time.time()-T0:6.1f}s {msg}", flush=True)
import os
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "balance_scale.glb"))
OUT = os.path.join(HERE, "assets", "balance_scale_rig.blend")
S = .12                                   # model units -> metres

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
bpy.context.view_layer.update()
meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
# Bake every mesh into world space, scaled to metres, then drop the empties.
for o in meshes.values():
    M = Matrix.Scale(S, 4) @ o.matrix_world
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    o.data.transform(M)
for o in [o for o in bpy.data.objects if o.type == "EMPTY"]:
    bpy.data.objects.remove(o, do_unlink=True)
bronze = bpy.data.materials["Bronze"]
bronze.use_nodes = True
p = bronze.node_tree.nodes.get("Principled BSDF")
if p:
    p.inputs["Base Color"].default_value = (.42, .23, .09, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = .32

def decimate(o, ratio):
    if ratio >= 1:
        return
    if o.data.users > 1:
        o.data = o.data.copy()
    m = o.modifiers.new("Decimate", "DECIMATE")
    m.ratio = ratio
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier=m.name)

def split(o, name):
    """Copy o into left (x<0) and right (x>0) halves."""
    out = []
    for side, keep in (("L", lambda x: x < 0), ("R", lambda x: x > 0)):
        c = o.copy(); c.data = o.data.copy(); c.name = f"{name} {side}"
        bpy.context.scene.collection.objects.link(c)
        bm = bmesh.new(); bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co.x)], context="VERTS")
        bm.to_mesh(c.data); bm.free()
        out.append(c)
    bpy.data.objects.remove(o, do_unlink=True)
    return out

step("imported")
before = sum(len(o.data.vertices) for o in meshes.values())
bpy.data.objects.remove(meshes.pop("Cylinder.003_Bronze_0"), do_unlink=True)     # the bird
for name, o in meshes.items():
    n = len(o.data.vertices)
    decimate(o, .18 if n > 30000 else (.4 if n > 10000 else 1))
step("decimated")
post = meshes["Cylinder_Bronze_0"]; post.name = "Scale post"
beam_parts = [meshes["Plane_Bronze_0"], meshes["CurlyCurve_Bronze_0"]]
left, right = [], []
for name in ("Circle.001_Bronze_0", "Torus_Bronze_0", "Torus_Bronze_0.001", "Torus.001_Bronze_0",
             "Torus.001_Bronze_0.001", "Torus.002_Bronze_0", "Torus.003_Bronze_0"):
    l, r = split(meshes[name], "Pan" if name.startswith("Circle") else "Chain")
    left.append(l); right.append(r)

step("split")
def join(objs, name):
    for o in [o for o in objs if not len(o.data.polygons)]:
        objs.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name
    bm = bmesh.new(); bm.from_mesh(objs[0].data)     # drop loose points and wire edges
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bm.to_mesh(objs[0].data); bm.free()
    return objs[0]
beam = join(beam_parts, "Scale beam")
hang = {"L": join(left, "Hanger L mesh"), "R": join(right, "Hanger R mesh")}

def top_point(o):
    vs = [v.co for v in o.data.vertices]
    zmax = max(v.z for v in vs)
    top = [v for v in vs if v.z > zmax - .004]
    return Vector((sum(v.x for v in top) / len(top), sum(v.y for v in top) / len(top), zmax))

def empty(name, loc, parent=None, size=.03):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    bpy.context.scene.collection.objects.link(e)
    if parent:
        e.parent = parent
        e.location = parent.matrix_world.inverted() @ Vector(loc)
    else:
        e.location = loc
    return e

def reparent(o, parent):
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()

step("joined")
root = empty("Scale rig", (0, 0, 0), size=.1)
bz = [v.co.z for v in beam.data.vertices]
pivot_z = (min(bz) + max(bz)) / 2
pivot = empty("Beam pivot", (0, 0, pivot_z), root, .05)
bpy.context.view_layer.update()
for o in (post,):
    reparent(o, root)
reparent(beam, pivot)
for side, mesh in hang.items():
    hook = top_point(mesh)
    end = empty(f"End {side}", hook, pivot, .015)
    hanger = empty(f"Hanger {side}", hook, root, .02)
    bpy.context.view_layer.update()
    reparent(mesh, hanger)
    c = hanger.constraints.new("COPY_LOCATION")
    c.target = end

# ---------------------------------------------------------------- pegasus
def pegasus():
    """Rearing winged horse in profile (facing -X), wings raised: the classic logo pose.
    Body from a skin skeleton (x, y, z, radius), wings from fans of tapered feathers."""
    J = {
        "hoof_a": ((.0, -.045, .0), .034), "hock_a": ((.10, -.045, .12), .04), "thigh_a": ((.11, -.045, .26), .075),
        "hoof_b": ((.03, .045, .0), .034), "hock_b": ((.13, .045, .12), .04), "thigh_b": ((.13, .045, .26), .075),
        "rump": ((.10, 0, .32), .12), "belly": ((.01, 0, .45), .125), "chest": ((-.07, 0, .56), .12),
        "withers": ((-.03, 0, .64), .09), "neck": ((-.12, 0, .76), .07), "poll": ((-.15, 0, .89), .055),
        "brow": ((-.21, 0, .9), .05), "muzzle": ((-.33, 0, .82), .04), "ear": ((-.13, 0, .99), .016),
        "knee_a": ((-.21, -.04, .6), .042), "fhoof_a": ((-.22, -.04, .47), .032),
        "knee_b": ((-.24, .04, .67), .042), "fhoof_b": ((-.33, .04, .6), .032),
        "tail1": ((.2, 0, .33), .05), "tail2": ((.31, 0, .25), .04), "tail3": ((.34, 0, .1), .022),
    }
    E = [("rump", "thigh_a"), ("thigh_a", "hock_a"), ("hock_a", "hoof_a"),
         ("rump", "thigh_b"), ("thigh_b", "hock_b"), ("hock_b", "hoof_b"),
         ("rump", "belly"), ("belly", "chest"), ("chest", "withers"), ("withers", "neck"), ("neck", "poll"),
         ("poll", "brow"), ("brow", "muzzle"), ("poll", "ear"),
         ("chest", "knee_a"), ("knee_a", "fhoof_a"), ("chest", "knee_b"), ("knee_b", "fhoof_b"),
         ("rump", "tail1"), ("tail1", "tail2"), ("tail2", "tail3")]
    names = list(J)
    me = bpy.data.meshes.new("Pegasus")
    me.from_pydata([J[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in E], [])
    body = bpy.data.objects.new("Pegasus", me)
    bpy.context.scene.collection.objects.link(body)
    body.modifiers.new("Skin", "SKIN")
    for v, n in zip(me.skin_vertices[0].data, names):
        r = J[n][1]
        v.radius = (r, r * .85)
    me.skin_vertices[0].data[names.index("rump")].use_root = True
    body.modifiers.new("Smooth", "SUBSURF").levels = 2
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.modifier_apply(modifier="Skin")
        bpy.ops.object.modifier_apply(modifier="Smooth")
    parts = [body]
    for side in (-1, 1):
        for layer, (count, longest, width, start, spread) in enumerate([(8, .78, .15, 22, 72), (6, .45, .17, 28, 62)]):
            for i in range(count):
                length = longest * (1 - .45 * i / (count - 1))
                bpy.ops.mesh.primitive_cube_add(size=1)
                f = bpy.context.object
                f.scale = (width, .014, 1)
                bpy.ops.object.transform_apply(scale=True)
                for v in f.data.vertices:
                    t = v.co.z + .5                          # 0 at the root, 1 at the tip
                    v.co.x *= .7 + .3 * min(t / .25, 1) if t < .62 else 1 - .85 * (t - .62) / .38
                    v.co.z = t * length
                ang = math.radians(start + spread * i / (count - 1))
                f.matrix_world = (Matrix.Translation((-.03 + .01 * layer, side * .06, .63)) @
                                  Matrix.Rotation(math.radians(18), 4, "Y") @
                                  Matrix.Rotation(-side * ang, 4, "X"))
                parts.append(f)
        # Solid wing surface behind the feathers, so only scalloped tips stick out.
        verts, faces = [(0, -.008, 0), (0, .008, 0)], []
        n = 24
        for i in range(n + 1):
            u = i / n
            ang = math.radians(22 + 72 * u)
            r = .78 * (1 - .45 * u) * .74
            for y in (-.008, .008):
                verts.append((r * math.sin(ang), y, r * math.cos(ang)))
        for i in range(n):
            a0, b0 = 2 + 2 * i, 2 + 2 * (i + 1)
            faces += [(0, a0, b0), (1, b0 + 1, a0 + 1), (a0, a0 + 1, b0 + 1, b0)]
        wm = bpy.data.meshes.new("Wing web")
        wm.from_pydata(verts, [], faces)
        web = bpy.data.objects.new("Wing web", wm)
        bpy.context.scene.collection.objects.link(web)
        web.matrix_world = (Matrix.Translation((-.03, side * .06, .63)) @
                            Matrix.Rotation(math.radians(18), 4, "Y") @
                            Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Diagonal((side, 1, 1, 1)))
        parts.append(web)
    with bpy.context.temp_override(active_object=body, selected_editable_objects=parts):
        bpy.ops.object.join()
    body.name = "Pegasus"
    body.data.materials.clear()
    body.data.materials.append(bronze)
    for poly in body.data.polygons:
        poly.use_smooth = True
    return body

PEGASUS = os.path.join(HERE, "assets", "pegasus_logo_pose.blend")   # from bake_pegasus.py
def load_pegasus():
    """The user's current pegasus (pegasus_v2) baked in its logo pose; bronze, feet at the origin."""
    with bpy.data.libraries.load(PEGASUS) as (src, dst):
        dst.objects = ["Pegasus logo pose"]
    body = dst.objects[0]
    bpy.context.scene.collection.objects.link(body)
    body.name = "Pegasus"
    decimate(body, .4)
    body.data.materials.clear()
    body.data.materials.append(bronze)
    vs = [v.co for v in body.data.vertices]
    low = min(v.z for v in vs)
    feet = [v for v in vs if v.z < low + .04 * (max(w.z for w in vs) - low)]
    fx, fy = sum(v.x for v in feet) / len(feet), sum(v.y for v in feet) / len(feet)
    body.data.transform(Matrix.Translation((-fx, -fy, -low)))   # already faces -Y (the camera)
    return body

peg = load_pegasus()
# Fit it into the bird's slot on top of the post, about the bird's size.
post_top = max(v.co.z for v in post.data.vertices)
h = .86 * S
top = max(v.co.z for v in peg.data.vertices)
peg.data.transform(Matrix.Scale(h * 1.15 / top, 4))
peg.location = (0, 0, post_top - .003)
reparent(peg, root)

col = bpy.data.collections.new("Balance scale")
bpy.context.scene.collection.children.link(col)
for o in list(bpy.context.scene.collection.objects):
    bpy.context.scene.collection.objects.unlink(o)
    col.objects.link(o)
after = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
print("VERTS", before, "->", after, "pivot", round(pivot_z, 4), "post top", round(post_top, 4))
for s in "LR":
    print("HOOK", s, tuple(round(c, 4) for c in bpy.data.objects[f"Hanger {s}"].location))
    m = bpy.data.objects[f"Hanger {s} mesh"]
    low = min(w.co.z for w in m.data.vertices)
    pan = [v.co for v in m.data.vertices if v.co.z < low + .02]
    print("PAN", s, round(max(v.z for v in pan), 4), round(sum(v.x for v in pan) / len(pan), 4))
step("saving")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
