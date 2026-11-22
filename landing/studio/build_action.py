"""Scene 3.2: corresponding hand samples in two FK poses, followed by the paper definition."""
import os
import sys
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

bpy.ops.wm.open_mainfile(filepath=os.path.join(H.HERE, "Share the Physics.blend"))
scene = bpy.context.scene
scene.frame_set(114)
scene.name = "Share the action"
scene.frame_end = 509
scene.timeline_markers.clear()
scene.render.filepath = "//frames/action-"
overview = scene.camera
for name in ("XHand", "Ability", "Box"):
    dots = bpy.data.collections[f"{name} - {100 if name == 'Box' else 50} particles"].objects
    for dot in dots:
        dot.animation_data_clear()
        dot.scale = (1, 1, 1)
for obj in list(scene.objects):
    if obj.hide_render and obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)

red = H.flat_material("Displacement arrows", (.78, .025, .018, 1))
# One unit arrow along local Z, with a shared mesh for every vector.
verts, faces = [], []
import math
for z, radius in [(0, .00065), (.72, .00065), (.72, .0019), (1, 0)]:
    for j in range(8):
        angle = j * math.tau / 8
        verts.append((radius*math.cos(angle), radius*math.sin(angle), z))
for layer in range(3):
    for j in range(8):
        a, b = layer*8+j, layer*8+(j+1)%8
        faces.append((a,b,b+8,a+8))
mesh = bpy.data.meshes.new("Unit displacement arrow")
mesh.from_pydata(verts, [], faces)
mesh.materials.append(red)
vectors = H.collection("Displacements between FK poses")
holders = {}
for key, label, x, yaw, initial, final in [
    ("ability","Ability",.15,-14,H.ability_fingers(.05,.07,.10,.14),H.ability_fingers(.75,.69,.63,.56)),
    ("xhand","XHand",-.15,14,H.xhand_fingers(.12,.08,.14,.22),H.xhand_fingers((.82,.56),(.74,.58),(.68,.63),(.6,.58))),
]:
    hand = H.Hand(key, label+" proof", H.collection(label+" paper shot"))
    rot = H.rot(yaw, "Y")
    hand.pose(initial)
    hand.place((0,0,0),rot)
    low, high = hand.bounds()
    hand.place(Vector((x,0,0))-(low+high)/2,rot)
    parts = [o for o,_,_ in hand.parts]
    first = [hand.world(o) for o in parts]
    tree = KDTree(sum(len(o.data.vertices) for o in parts))
    for i,o in enumerate(parts):
        for v in o.data.vertices:
            tree.insert(first[i] @ v.co,i)
    tree.balance()
    hand.pose(final)
    transforms = [hand.world(o) @ m.inverted() for o,m in zip(parts,first)]
    for dot in bpy.data.collections[label+" - 50 particles"].objects:
        origin = dot.location.copy()
        _, i, _ = tree.find(origin)
        end = transforms[i] @ origin
        delta = end-origin
        if delta.length < .0001:
            continue
        arrow = bpy.data.objects.new(dot.name+" displacement", mesh)
        vectors.objects.link(arrow)
        arrow.location = origin
        arrow.rotation_euler = delta.to_track_quat("Z","Y").to_euler()
        for frame, factor in [(20,0),(65,1)]:
            arrow.scale = (factor,factor,factor*delta.length)
            arrow.keyframe_insert("scale",frame=frame)
        for frame,pos in [(105,origin),(149,end)]:
            dot.location = pos
            dot.keyframe_insert("location",frame=frame)
    holders[key] = hand

# Stage the paper to the side so the first camera never sees it.
center = Vector((1.5,0,0))
width = .21
unit = width/612
def paper_point(x,y,front=0):
    return center + Vector(((x-306)*unit,-front,(396-y)*unit))
# Subdivide in page coordinates so the printed text follows the sheet's curvature.
cols, rows = 100, 122
pin_x, pin_y = 574, 310
vertices, faces = [], []
for row in range(rows+1):
    for col in range(cols+1):
        x, y = 612*col/cols, 792*row/rows
        dx, dy = (x-pin_x)*unit, (y-pin_y)*unit
        # Two shallow ridges fan inward; the free edge bows behind the thumb.
        envelope = math.exp(-(dx/.033)**2-(dy/.032)**2)
        fold = envelope * (.0026*math.exp(-((dy-.52*dx)/.0032)**2)
                          - .0021*math.exp(-((dy+.40*dx)/.004)**2))
        bow = .0032*(x/612)**3*math.sin((y-pin_y)/792*math.pi)
        vertices.append(tuple(paper_point(x,y,fold+bow)))
        if row and col:
            i = row*(cols+1)+col
            faces.append((i-cols-2,i-1,i,i-cols-1))
surface = bpy.data.meshes.new("Bent paper with printed UVs")
surface.from_pydata(vertices,[],faces)
uv = surface.uv_layers.new()
for poly in surface.polygons:
    poly.use_smooth=True
    for j in poly.loop_indices:
        row,col = divmod(surface.loops[j].vertex_index,cols+1)
        uv.data[j].uv = (col/cols,1-row/rows)
page = bpy.data.objects.new("DexWM page 3",surface)
scene.collection.objects.link(page)
mat = bpy.data.materials.new("Definition in section III-A")
mat.use_nodes = True
nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
mix = nodes.new("ShaderNodeMixRGB")
for i,suffix in enumerate(["","_marked"]):
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(H.ASSETS,"proof_page_3"+suffix+".png"))
    link(tex.outputs["Color"],mix.inputs[i+1])
for f,value in [(282,0),(302,1)]:
    mix.inputs[0].default_value=value
    mix.inputs[0].keyframe_insert("default_value",frame=f)
paper_shader = nodes.get("Principled BSDF")
link(mix.outputs[0],paper_shader.inputs["Base Color"])
paper_shader.inputs["Roughness"].default_value = .9
# Retain the original ink density under the hand key light.
paper_shader.inputs["Specular IOR Level"].default_value = .08
attenuate = nodes.new("ShaderNodeMixRGB")
attenuate.blend_type = "MULTIPLY"
attenuate.inputs[0].default_value = 1
attenuate.inputs[2].default_value = (.15,.15,.15,1)
link(mix.outputs[0],attenuate.inputs[1])
link(attenuate.outputs[0],paper_shader.inputs["Base Color"])
link(mix.outputs[0],paper_shader.inputs["Emission Color"])
paper_shader.inputs["Emission Strength"].default_value = .57
page.data.materials.append(mat)

# Find a thin, non-intersecting gap between the two opposing distal pads.
# Turn its separating plane onto the paper, with the thumb on the camera side.
grip = holders["ability"]
grip.place((0,0,0),Matrix.Identity(4))
best = None
for curl in (.45,.65,.85,1.05,1.25):
    for opposition in (-.9,-.6,-.3,0):
        for bend in (.45,.7,.95,1.2):
            grip.pose(H.ability_fingers(curl,.90,1.10,1.24,opposition,bend))
            thumb = grip.points("thumb_L2")[::3]
            index = grip.points("index_L2")[::3]
            # Support planes along the direction between the pads.
            normal = index.mean(axis=0)-thumb.mean(axis=0)
            normal /= np.linalg.norm(normal)
            a = thumb[np.argmax(thumb@normal)]
            b = index[np.argmin(index@normal)]
            gap = (b-a)@normal
            if gap < 0:
                continue
            score = abs(gap-.00045) + .22*np.linalg.norm((b-a)-gap*normal)
            if best is None or score < best[0]:
                best = score,curl,opposition,bend,Vector(normal),Vector((a+b)/2)
_,curl,opposition,bend,normal,contact = best
grip.pose(H.ability_fingers(curl,.90,1.10,1.24,opposition,bend))
wrist = Vector(grip.points("base").mean(axis=0))-contact
side = (wrist-normal*wrist.dot(normal)).normalized()
basis = Matrix((side,normal,side.cross(normal))).to_4x4()
orient = H.CI @ basis @ H.C
grip.place(paper_point(pin_x,pin_y,.0005)-basis @ contact,orient)
finger = holders["xhand"]
finger.pose(H.xhand_fingers((.04,.03),1.3,1.4,1.4))
# A tap rocks the free side away from the camera. Its small vertical sag
# and changing silhouette make the impact legible even from the front.
pivot = paper_point(pin_x,pin_y)
def recoil_delta(p):
    arm = max(0, pivot.x-p.x)
    return Vector((.029*arm, .16*arm, -.023*arm))

page.shape_key_add(name="Grip at rest")
recoil = page.shape_key_add(name="Tap - free edge gives")
recoil.slider_min = -.4
for vertex in recoil.data:
    vertex.co += recoil_delta(vertex.co)

# Four evenly spaced wrist strikes, with a firmer last downbeat.
timing = [(225,0,.031,-34,.22),(246,0,.021,-36,.17)]
for hit,strength in [(255,.60),(264,.70),(273,.76),(282,.94)]:
    timing.extend([
        (hit-3,0,.016,-37,.16), (hit-1,0,0,-45,.14),
        (hit,strength,0,-47,.22), (hit+2,.28*strength,.003,-43,.20),
        (hit+5,-.12*strength,.019,-35,.17),
    ])
timing.append((290,0,.025,-36,.18))
aim = paper_point(53,452)
for f,amount,clearance,pitch,curl in timing:
    recoil.value = amount
    recoil.keyframe_insert("value",frame=f)
    finger.pose(H.xhand_fingers((.09,curl),1.3,1.4,1.4,thumb=(.8,.5,.4)))
    orient = H.CI @ H.rot(50,"Y") @ H.rot(pitch,"X") @ H.rot(148,"Z") @ H.C
    finger.place((0,0,0),orient)
    tip = finger.extreme("index_rota_tip",(0,1,0))
    target = aim + recoil_delta(aim)*amount + Vector((-.22*clearance,-clearance,-.3*clearance))
    finger.place(target-tip,orient)
    finger.key_frame(f)
# Withdraw below the quote while the camera moves in.
finger.place(aim-tip+Vector((-.045,-.095,-.073)),orient)
finger.key_frame(306)
proof = H.camera(scene,center+Vector((0,-.8,0)),(90,0,0))
proof.data.type = "ORTHO"
for f,x,y,span in [(200,306,396,.53),(252,306,396,.53),(316,177,452,.112)]:
    proof.location = paper_point(x,y,.8)
    proof.data.ortho_scale = span
    proof.keyframe_insert("location",frame=f)
    proof.data.keyframe_insert("ortho_scale",frame=f)
# Consistent neutral field in both shots, with a broad side key for the folds.
field = scene.objects["Poster field"]
paper_field = field.copy()
scene.collection.objects.link(paper_field)
paper_field.location = center + Vector((0,.25,0))
for lamp in scene.objects:
    if lamp.type == "LIGHT":
        lamp.data.energy *= .32
world_bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
world_bg.inputs["Strength"].default_value = .24
lights = H.collection("Paper lighting")
for name, pos, energy, size in [
    ("Paper key", (1.21,-.32,.25), 8,.26),
    ("Paper fill", (1.80,-.4,.05), 3,.34),
]:
    lamp = H.area_light(lights,name,pos,(0,0,0),energy,size)
    lamp.rotation_euler = (center-lamp.location).to_track_quat("-Z","Y").to_euler()
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        shading = area.spaces.active.shading
        shading.use_scene_lights = True
        shading.use_scene_world = True
# Put matching white cards in front of both lenses. Their shared opacity is
# already 1 when the camera changes, including in Material Preview playback.
fade = bpy.data.materials.new("Fade through paper white")
fade.use_nodes = True
fade.surface_render_method = "BLENDED"
tree = fade.node_tree
clear = tree.nodes.new("ShaderNodeBsdfTransparent")
white = tree.nodes.new("ShaderNodeEmission")
blend = tree.nodes.new("ShaderNodeMixShader")
tree.links.new(clear.outputs[0], blend.inputs[1])
tree.links.new(white.outputs[0], blend.inputs[2])
tree.links.new(blend.outputs[0], tree.nodes.get("Material Output").inputs[0])
for frame, opacity in [(178,0),(198,1),(202,1),(223,0)]:
    blend.inputs[0].default_value = opacity
    blend.inputs[0].keyframe_insert("default_value",frame=frame)
for cam in (overview, proof):
    bpy.ops.mesh.primitive_plane_add(size=1)
    card = bpy.context.object
    card.name = cam.name + " transition"
    card.parent = cam
    card.location = (0,0,-.16)
    card.visible_shadow = False
    card.data.materials.append(fade)
for frame,label in [(1,"Shared state"),(20,"Arrows grow"),(65,"Read the arrows"),
                    (105,"Points follow arrows"),(149,"Next pose settles"),
                    (178,"Fade through white"),(200,"Proof 2"),(255,"Tap 1"),(264,"Tap 2"),(273,"Tap 3"),
                    (282,"Tap 4"),(316,"Read the definition")]:
    marker=scene.timeline_markers.new(label,frame=frame)
    if frame in (1,200):
        marker.camera = overview if frame==1 else proof
scene.camera=overview
scene.frame_set(1)
bpy.ops.file.pack_all()
H.save("Share the Action.blend")









