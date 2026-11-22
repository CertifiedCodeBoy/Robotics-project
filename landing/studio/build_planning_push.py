"""Scene 3.5. Show the receding horizon over the existing contact-driven ring push."""
import math
import os
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

bpy.ops.wm.open_mainfile(filepath=os.path.join(H.HERE, "Round 1.blend"))
scene = bpy.context.scene
scene.name = "Planning the ring push"
scene.render.filepath = "//frames/planning-"
box = scene.objects["Box"]
target = scene.objects["Target outline"]

# Cache just the original push. Use the same source frame for all hand links
# and the box, including the two pauses at which the planner is considering paths.
beats = [(1,80),(54,80),(94,120),(148,120),(198,170),(214,186),(238,186)]
animated = [o for o in scene.objects if o.animation_data and o.animation_data.action and o != target]
poses = {}
for src in range(80,187):
    scene.frame_set(src)
    poses[src] = [(o.location.copy(), o.rotation_quaternion.copy() if o.rotation_mode=="QUATERNION"
                   else o.rotation_euler.copy(), o.scale.copy()) for o in animated]
# Follow the box centre on the canvas at every source frame so the route ends
# exactly in the middle of the target square. Keep the box poses for footprints.
route,poses_by_src=[],{}
for src in range(80,187):
    scene.frame_set(src)
    m=box.matrix_world
    c=Vector((m.translation.x,m.translation.y,.0025))
    poses_by_src[src]=(c,m.to_euler().z)
    if not route or (c-route[-1]).length>.0004:
        route.append(c)
def step_poses(first_src,count):
    """Box poses at equal travel fractions from first_src to the final pose."""
    srcs=[s for s in range(first_src,187)]
    dist=[0]
    for s0,s1 in zip(srcs,srcs[1:]):
        dist.append(dist[-1]+(poses_by_src[s1][0]-poses_by_src[s0][0]).length)
    out=[]
    for i in range(1,count+1):
        want=dist[-1]*i/count
        out.append(poses_by_src[srcs[next(j for j,d in enumerate(dist) if d>=want-1e-6)]])
    return out
for o in animated:
    o.animation_data_clear()
target.animation_data_clear()
target.scale=(1,1,1)
for (first,a),(last,b) in zip(beats,beats[1:]):
    frames = [first,last] if a==b else range(first,last+1)
    for frame in frames:
        src = round(a+(b-a)*(frame-first)/(last-first))
        for obj,(pos,rot,scale) in zip(animated,poses[src]):
            obj.location, obj.scale = pos, scale
            path = "rotation_quaternion" if obj.rotation_mode=="QUATERNION" else "rotation_euler"
            setattr(obj,path,rot)
            for attr in ("location",path,"scale"):
                obj.keyframe_insert(attr,frame=frame)

paths = H.collection("Illustrative four-step box rollouts",scene)
ghost = H.flat_material("Candidate paths",(.045,.055,.075,1))
chosen = H.flat_material("Selected path",(.004,.035,.42,1))
def appear(obj,start,finish,clear):
    for frame,v in [(start,0),(finish,1),(clear,1),(clear+5,0)]:
        obj.scale=(v,)*3
        obj.keyframe_insert("scale",frame=frame)
def draw_path(name,points,mat,thickness,start,finish,clear):
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=thickness
    curve.bevel_resolution=3
    line=curve.splines.new("BEZIER")
    line.bezier_points.add(len(points)-1)
    for vert,p in zip(line.bezier_points,points):
        vert.co=p
        vert.handle_left_type=vert.handle_right_type="AUTO"
    curve.resolution_u=8
    curve.use_fill_caps=True
    curve.materials.append(mat)
    obj=bpy.data.objects.new(name,curve)
    paths.objects.link(obj)
    for frame,amount in [(start,0),(finish,1),(clear,1),(clear+5,0)]:
        curve.bevel_factor_end=amount
        curve.keyframe_insert("bevel_factor_end",frame=frame)
    return obj
def footprint(name,centre,yaw,start,clear):
    # Predicted box pose: an outline the size of the box, drawn on the canvas.
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=.0013
    line=curve.splines.new("POLY")
    h=.03
    line.points.add(3)
    for pt,(x,y) in zip(line.points,((-h,-h),(h,-h),(h,h),(-h,h))):
        pt.co=(x,y,0,1)
    line.use_cyclic_u=True
    curve.materials.append(chosen)
    obj=bpy.data.objects.new(name,curve)
    obj.location=(centre.x,centre.y,.003)
    obj.rotation_euler.z=yaw
    paths.objects.link(obj)
    appear(obj,start,start+5,clear)
def dot(name,p,mat,radius,start,clear):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius,location=p)
    d=bpy.context.object
    d.name=name
    d.data.materials.append(mat)
    for c in d.users_collection: c.objects.unlink(d)
    paths.objects.link(d)
    appear(d,start,start+4,clear)

def fan(route,steps,start,select,clear):
    # Four alternatives bend away from the start, at different lengths, so
    # their ends clearly miss the square. The chosen one ends in its centre.
    o=route[0]
    for k,(angle,stretch) in enumerate([(-.62,1.15),(-.30,.85),(.34,1.2),(.70,.9)]):
        rollout=[]
        for p in route:
            v=(p-o)*stretch
            u=(p-o).length/(route[-1]-o).length
            a=angle*u
            rollout.append(o+Vector((v.x*math.cos(a)-v.y*math.sin(a),v.x*math.sin(a)+v.y*math.cos(a),0)))
        draw_path("Sampled path",rollout,ghost,.0011,start+k*2,start+k*2+14,select+10)
        dot("Sampled end",rollout[-1],ghost,.0028,start+k*2+14,select+10)
    draw_path("Selected path",route,chosen,.0024,select,select+14,clear)
    for i,(c,yaw) in enumerate(steps,1):
        f=select+4+i*4
        footprint(f"Predicted box {i}",c,yaw,f,clear)
        dot(f"Step {i}",c+Vector((0,0,.001)),chosen,.0036,f,clear)

fan(route,step_poses(80,4),5,28,94)
# Replan from the observed pose: two pushes reach the square, then hold.
second=step_poses(120,2)
start2=poses_by_src[120][0]
fan([p for p in route if (p-route[0]).length>=(start2-route[0]).length-1e-4],second+[second[-1]]*2,100,122,200)
cam=scene.camera
focus=Vector((.012,-.03,.022))
cam.location=(-.35,-.18,.44)
cam.rotation_euler=(focus-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"
cam.data.ortho_scale=.34
cam.data.dof.use_dof=False
scene.frame_start,scene.frame_end=1,238
scene.sync_mode="FRAME_DROP"
scene.timeline_markers.clear()
for f,name in [(5,"Forecast four steps"),(28,"Select"),(54,"Execute two pushes"),
               (95,"Observe the new pose"),(100,"Replan"),(148,"Execute next two")]:
    scene.timeline_markers.new(name,frame=f)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.region_3d.view_perspective="CAMERA"
        space.shading.type="MATERIAL"
        space.shading.use_scene_world=True
        space.shading.use_scene_lights=True
        space.overlay.show_overlays=False
scene.frame_set(1)
H.save("Planning the Push.blend")

