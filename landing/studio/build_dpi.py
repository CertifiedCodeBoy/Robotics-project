"""Scene 3.3: trace local messages from a hand particle into the box."""
import os
import sys
import math
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

# Reuse the exact surface samples from the shared-state scene.
with bpy.data.libraries.load(os.path.join(H.HERE,"Share the Physics.blend")) as (src, dst):
    dst.collections = ["XHand - 50 particles", "Box - 100 particles"]
samples = [[o.location.copy() for o in sorted(c.objects,key=lambda obj:obj.name)] for c in dst.collections]
scene = H.new_scene("DPI-Net - local messages", 202)
H.render_settings(scene,1920,1080,"dpi-net")
hand, box = samples
rotate = Matrix.Rotation(math.radians(77),3,"Y")
hand = [rotate @ p for p in hand]
tip = max(hand,key=lambda p:p.x)
near = min(box,key=lambda p:p.x)
hand = [p-tip+near-Vector((.007,0,0)) for p in hand]
points = hand+box
count = len(hand)
seed = max(range(count),key=lambda i:points[i].x)
neighbors = [[j for j,q in enumerate(points) if j!=i and (q-p).length <= .04] for i,p in enumerate(points)]
ink = H.flat_material("Graphite",(.033,.041,.052,1))
blue = H.flat_material("Hand cobalt",(.014,.075,.5,1))
signal = H.flat_material("Message vermilion",(.8,.033,.009,1))
wire = H.flat_material("Neighbour edges",(.16,.21,.29,1))
def bead_mesh(name,material,radius):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=radius)
    obj=bpy.context.object
    mesh=obj.data
    mesh.name=name
    mesh.materials.append(material)
    bpy.data.objects.remove(obj,do_unlink=True)
    return mesh
hand_mesh=bead_mesh("Hand sample",blue,.0024)
box_mesh=bead_mesh("Box sample",ink,.00145)
pulse_mesh=bead_mesh("Message",signal,.0024)
nodes=H.collection("Surface particles")
for i,p in enumerate(points):
    obj=bpy.data.objects.new(f"Particle {i+1:03}",hand_mesh if i<count else box_mesh)
    nodes.objects.link(obj)
    obj.location=p
    obj.keyframe_insert("location",frame=135)
    obj.location += Vector((.013 if i<count else .012,0,0))
    obj.keyframe_insert("location",frame=172)

# Show a few actual edges of the radius graph to keep the projection legible.
# Follow one incoming influence; the full network updates particles in parallel.
edges=H.collection("Selected radius neighbours")
messages=H.collection("Message propagation")
seen={seed}
front=[seed]
for layer in range(3):
    targets=[]
    start=42+layer*23
    for i in front:
        choices=[j for j in neighbors[i] if j>=count and j not in seen and points[j].x>points[i].x]
        for _ in range(3 if layer==0 else 2):
            if not choices: break
            j=max(choices,key=lambda k: min(((points[k]-points[t]).length for t in targets),default=.02)
                  + .6*(points[k].x-points[i].x)-.2*points[k].y)
            seen.add(j)
            targets.append(j)
            choices.remove(j)
            path=bpy.data.curves.new("Local edge","CURVE")
            path.dimensions="3D"
            path.bevel_depth=.00036
            path.bevel_resolution=2
            line=path.splines.new("POLY")
            line.points.add(1)
            for vert,p in zip(line.points,(points[i],points[j])):
                vert.co=(*p,1)
            path.materials.append(wire)
            edge=bpy.data.objects.new(f"Edge {i} to {j}",path)
            edges.objects.link(edge)
            for f,v in [(9,0),(38,1),(119,1),(137,0)]:
                path.bevel_factor_end=v
                path.keyframe_insert("bevel_factor_end",frame=f)
            msg=bpy.data.objects.new(f"Round {layer+1} message {i} to {j}",pulse_mesh)
            messages.objects.link(msg)
            for f,p,size in [(start-1,points[i],0),(start+3,points[i],1),
                             (start+24,points[j],1),(start+29,points[j],0)]:
                msg.location=p
                msg.scale=(size,)*3
                msg.keyframe_insert("location",frame=f)
                msg.keyframe_insert("scale",frame=f)
    assert targets, "Empty graph frontier"
    print("Round",layer+1,"illustrated edges",len(targets))
    front=targets

cam=H.camera(scene,(0,-.7,0),(90,0,0))
cam.data.type="ORTHO"
for f,x,span in [(1,-.083,.34),(44,-.016,.17),(119,-.016,.17),(175,-.071,.34)]:
    cam.location.x=x
    cam.keyframe_insert("location",frame=f)
    cam.data.ortho_scale=span
    cam.data.keyframe_insert("ortho_scale",frame=f)
H.studio_lights(scene,power=.26)
H.lab_world(scene,strength=.22)
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,.24,0),rotation=(math.pi/2,0,0))
bpy.context.object.name="Poster field"
bpy.context.object.data.materials.append(H.flat_material("Paper white",(.91,.91,.91,1)))
for f,name in [(1,"Hand and object"),(9,"Neighbours within 4 cm"),(42,"Message 1"),
               (65,"Message 2"),(88,"Message 3"),(135,"Illustrative next state")]:
    scene.timeline_markers.new(name,frame=f)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.region_3d.view_perspective="CAMERA"
        space.shading.type="MATERIAL"
        space.shading.use_scene_world=True
        space.shading.use_scene_lights=True
        space.overlay.show_overlays=False
scene.sync_mode = "FRAME_DROP"
scene.frame_set(1)
bpy.ops.file.pack_all()
H.save("DPI-Net.blend")

