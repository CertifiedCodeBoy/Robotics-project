"""Presenter B: training comparisons and receding-horizon planning, in one review."""
import itertools
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H
import ringset

scene = H.new_scene("Training and planning", 528)
H.render_settings(scene, 1920, 1080, "training-planning")
stage = H.collection("Teaching diagrams")
def ink(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.new("ShaderNodeEmission")
    shader.inputs[0].default_value = (*rgb,1)
    tree.links.new(shader.outputs[0],tree.nodes.get("Material Output").inputs[0])
    return mat

navy = ink("Ink",(.014,.022,.045))
blue = ink("Prediction cobalt",(.015,.08,.62))
red = ink("Selected path",(.8,.044,.026))
gray = ink("Construction lines",(.41,.46,.54))
pale = ink("Page",(.93,.94,.95))

def text(label,x,y,size,material=navy):
    curve = bpy.data.curves.new(label,"FONT")
    curve.body = label
    curve.size = size
    obj = bpy.data.objects.new(label,curve)
    stage.objects.link(obj)
    obj.location = (x,y,.022)
    curve.materials.append(material)
    return obj

def stroke(label, coords, material, weight=.001, appear=1, duration=1, vanish=None):
    curve = bpy.data.curves.new(label,"CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = weight
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(coords)-1)
    for pt,(x,y) in zip(spline.points,coords):
        pt.co = (x,y,.006,1)
    obj = bpy.data.objects.new(label,curve)
    stage.objects.link(obj)
    curve.materials.append(material)
    keys = [(appear,0),(appear+duration,1)]
    if vanish:
        keys += [(vanish,1),(vanish+8,0)]
    for frame,v in keys:
        curve.bevel_factor_end = v
        curve.keyframe_insert("bevel_factor_end",frame=frame)
    return obj

def dot(label,p,mat,r=.005):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=(*p,.009))
    obj=bpy.context.object
    obj.name=label
    obj.data.materials.append(mat)
    return obj

def norm(a,b):
    return math.dist(a,b)

text("Comparing the prediction",-.43,.17,.045)
text("SIMULATION",-.43,.098,.023)
text("Known point identities",-.43,.067,.019)
text("CAMERA DATA",.035,.098,.023)
text("Unpaired point clouds",.035,.067,.019)
text("Predicted",-.43,-.195,.019,blue)
text("Observed",-.31,-.195,.019)
a=[(-.13,.006),(-.076,.021),(-.024,-.013),(.029,.012),(.098,-.011)]
b=[(-.077,-.032),(-.037,-.043),(.023,-.070),(.087,-.046),(.138,-.067)]
for i,cx in enumerate((-.248,.218)):
    p=[(x+cx,y) for x,y in a]
    q=[(x+cx,y) for x,y in b]
    for source in p: dot("Predicted sample",source,blue)
    for target in q: dot("Observed sample",target,navy)
    if i==0:
        for source,target in zip(p,q):
            stroke("Known correspondence",[source,target],gray,appear=12,duration=22)
        text("Mean squared error",-.43,-.125,.022)
    else:
        near={(j,min(range(len(q)),key=lambda k:norm(pos,q[k]))) for j,pos in enumerate(p)}
        near.update((min(range(len(p)),key=lambda j:norm(pos,p[j])),k) for k,pos in enumerate(q))
        for j,k in near:
            stroke("Nearest neighbour",[p[j],q[k]],gray,appear=47,duration=20,vanish=103)
        optimal=min(itertools.permutations(q),key=lambda perm:sum(map(norm,p,perm)))
        for source,target in zip(p,optimal):
            stroke("Minimum-cost pairing",[source,target],blue,appear=112,duration=22)
        for label,first,last in [("Chamfer distance",1,109),("Earth Mover’s Distance",110,528)]:
            obj=text(label,.035,-.125,.022)
            for f,visible in [(1,first==1),(first,True),(last+1,False)]:
                obj.scale=(int(visible),)*3
                obj.keyframe_insert("scale",frame=f)
            for fc in obj.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for key in fc.keyframe_points: key.interpolation="CONSTANT"

# Second panel is a planar push viewed from above. Show a few representative rollouts.
cx=1.04
text("Planning a push",cx-.43,.17,.045)
text("500 candidates   /   4 steps   /   10 refinement rounds",cx-.43,.112,.022)
start=Vector((cx-.32,-.036))
goal=Vector((cx+.29,-.028))
half=.035
outline=[(goal.x+dx,goal.y+dy) for dx,dy in [(-half,-half),(half,-half),(half,half),(-half,half),(-half,-half)]]
stroke("Goal outline",outline,red,.0017)
text("Target",goal.x-.03,goal.y-.068,.018,red)
box=ringset.rounded_box(stage,"Observed box",(.064,.064,.026),(*start,.023),0,
                         H.principled("Graphite box",(.04,.055,.08,1)),bevel=.004)
def plan(origin,reach,reveal,select,execute,clear):
    candidates=[]
    for j in range(7):
        bend=(j-3)*.037
        route=[origin.copy()]
        for k in range(1,5):
            u=k/4
            route.append(origin+(goal-origin)*(reach*u)+Vector((0,bend*(.55*u+.45*math.sin(math.pi*u/2))+.018*math.sin(math.pi*u))))
        stroke("Candidate rollout",route,gray,.00075,reveal,24,clear)
        candidates.append(route)
    # For congruent translated box clouds EMD is the translation distance.
    # The straight-centred candidate also minimises the endpoint discrepancy.
    winner=min(candidates,key=lambda path:norm(path[-1],goal))
    stroke("Selected rollout",winner,red,.0016,select,16,clear)
    for k,p in enumerate(winner[1:]):
        marker=dot("Planned step "+str(k+1),p,red,.0038)
        for f,scale in [(select,0),(select+16,1),(clear,1),(clear+8,0)]:
            marker.scale=(scale,)*3
            marker.keyframe_insert("scale",frame=f)
    for i,p in enumerate(winner[:3]):
        box.location=(*p,.023)
        box.keyframe_insert("location",frame=execute+14*i)
    return winner[2]
updated=plan(start,.83,208,247,280,319)
plan(updated,1,337,377,402,484)
text("Execute two steps, observe, then replan.",cx-.43,-.197,.022)

bg=ringset.rounded_box(stage,"Paper field",(3,.85,.01),(.52,0,-.018),0,pale)
cam=H.camera(scene,(0,0,1),(0,0,0))
cam.data.type="ORTHO"
cam.data.ortho_scale=.94
for f,x in [(1,0),(164,0),(204,cx)]:
    cam.location.x=x
    cam.keyframe_insert("location",frame=f)
lights=H.collection("Box lighting")
H.area_light(lights,"Softbox",(cx,-.15,.4),(20,0,0),11,.36)
for f,label in [(12,"Known identities"),(47,"Nearest neighbours"),(112,"Minimum-cost pairing"),
                (208,"Candidate rollouts"),(247,"Select"),(280,"Execute two"),(337,"Replan")]:
    scene.timeline_markers.new(label,frame=f)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.region_3d.view_perspective="CAMERA"
        space.shading.type="MATERIAL"
        space.shading.use_scene_lights=True
        space.overlay.show_overlays=False
scene.frame_set(1)
H.save("Training and Planning.blend")
