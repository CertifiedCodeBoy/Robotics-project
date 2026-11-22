"""Original diagrams -> match on the box -> ring entrance -> two planning cycles."""
import math
import os
import sys
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

def shifted_actions(actions, offset):
    for action in actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:
                            k.co.x += offset
                            k.handle_left.x += offset
                            k.handle_right.x += offset
                        fc.update()

def load_scene(file):
    with bpy.data.libraries.load(os.path.join(H.HERE,file)) as (src,dst):
        dst.scenes = [src.scenes[0]]
    return dst.scenes[0]

bpy.ops.wm.open_mainfile(filepath=os.path.join(H.HERE,"Planning the Push.blend"))
scene=bpy.context.scene
scene.name="Training to the ring"
plan_offset=644
shifted_actions(list(bpy.data.actions),plan_offset)
for m in scene.timeline_markers:
    m.frame += plan_offset
scene.frame_end=plan_offset+238
plan_cam=scene.camera
rigs={o.name:o for o in scene.objects if o.name.startswith(("XHand","Ability")) and o.animation_data}

def entrance(file,prefix,source_start,source_end,timeline_start):
    source=load_scene(file)
    for obj in source.objects:
        name=obj.name.rsplit(".",1)[0] if obj.name[-4:-3]=="." and obj.name[-3:].isdigit() else obj.name
        if not name.startswith(prefix) or name not in rigs:
            continue
        dst=rigs[name]
        rotation="rotation_quaternion" if dst.rotation_mode=="QUATERNION" else "rotation_euler"
        for frame in range(source_start,source_end+1):
            # Evaluate the original channels at matching source frames.
            ad=obj.animation_data
            if not ad or not ad.action: continue
            for layer in ad.action.layers:
                for st in layer.strips:
                    bag=st.channelbag(ad.action_slot)
                    for fc in bag.fcurves:
                        if fc.data_path in ("location",rotation,"scale"):
                            getattr(dst,fc.data_path)[fc.array_index]=fc.evaluate(frame)
            for path in ("location",rotation,"scale"):
                dst.keyframe_insert(path,frame=timeline_start+frame-source_start)
    bpy.data.scenes.remove(source)

entrance("Ring.blend","XHand",67,197,496)
entrance("Round 1.blend","Ability",1,80,565)

training=load_scene("Training and Planning.blend")
diagrams=H.collection("Training and planning diagrams",scene)
parent=bpy.data.objects.new("Diagram stage",None)
diagrams.objects.link(parent)
parent.location.x=4
intro=training.camera
block=training.objects.get("Observed box.001") or next(o for o in training.objects if o.name.startswith("Observed box"))
def smooth_rollout(curve):
    old=curve.splines[0]
    coords=[]
    for pt in old.points:
        p=pt.co.to_3d()
        if not coords or (p-coords[-1]).length > .00001:
            coords.append(p)
    curve.splines.remove(old)
    spline=curve.splines.new("BEZIER")
    spline.bezier_points.add(len(coords)-1)
    for pt,p in zip(spline.bezier_points,coords):
        pt.co=p
        pt.handle_left_type=pt.handle_right_type="AUTO"
    curve.resolution_u=16
    curve.use_fill_caps=True

for obj in list(training.objects):
    if obj.type=="CURVE" and obj.name.startswith(("Candidate rollout","Selected rollout")):
        smooth_rollout(obj.data)
    diagrams.objects.link(obj)
    if obj.parent is None:
        obj.parent=parent
    if obj.type=="FONT":
        # Keep the original lecture diagrams readable; clear the type on the push-in.
        for f,hide in [(402,False),(403,True)]:
            obj.hide_viewport=obj.hide_render=hide
            obj.keyframe_insert("hide_viewport",frame=f)
            obj.keyframe_insert("hide_render",frame=f)
for m in training.timeline_markers:
    scene.timeline_markers.new(m.name,frame=m.frame)
scene.frame_set(430)
p=block.location.copy()
# Ring geometry: the box starts at the origin; the target sits at its final pose.
original=scene.objects["Target outline"]
destination=original.location.copy()
destination.z=.002
angle=original.rotation_euler.z
k=.06/.064   # ring units per diagram unit
diagram_goal=next(o for o in training.objects if o.name.startswith("Goal outline"))
pts=[pt.co.to_3d() for pt in diagram_goal.data.splines[0].points[:4]]
G=sum(pts,Vector())/4
# The diagram box stops BESIDE the square in the same relative pose the ring box
# has to its target, so the hand finishes the push after the cut.
rel=Vector((-destination.x,-destination.y,0))
rel.rotate(Matrix.Rotation(-angle,3,"Z"))
goal=Vector((G.x+rel.x/k,G.y+rel.y/k,p.z))
block.rotation_mode="XYZ"
for f,pos,yaw in [(430,p,0),(452,p.lerp(goal,.83),-angle*.83),(469,goal,-angle)]:
    block.location=pos
    block.rotation_euler.z=yaw
    block.keyframe_insert("location",frame=f)
    block.keyframe_insert("rotation_euler",frame=f)
mid=(goal+G)/2
SPAN=.32
for f,x,y,scale in [(402,1.04,0,.94),(435,p.x,p.y,.35),(469,mid.x,mid.y,SPAN)]:
    intro.location=(x,y,1)
    intro.data.ortho_scale=scale
    intro.keyframe_insert("location",frame=f)
    intro.data.keyframe_insert("ortho_scale",frame=f)
# Same stroked square and ink across the match; it stays fixed on the target.
square=diagram_goal.copy()
square.data=diagram_goal.data.copy()
square.animation_data_clear()
square.data.animation_data_clear()
square.parent=None
square.name="Ring goal - matched square"
scene.collection.objects.link(square)
for pt in square.data.splines[0].points:
    pt.co.x-=G.x
    pt.co.y-=G.y
    pt.co.z=0
square.data.bevel_factor_end=1
square.scale=(k,)*3
square.location=destination
square.rotation_euler.z=angle
original.hide_viewport=original.hide_render=True
bpy.data.scenes.remove(training)

reveal=H.camera(scene,(0,0,.8),(0,0,0))
reveal.data.type="ORTHO"
reveal.data.clip_start=.005
def camera_pose(f,loc,target,span):
    reveal.location=loc
    reveal.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler() if target else (0,0,0)
    reveal.data.ortho_scale=span
    for path in ("location","rotation_euler"):
        reveal.keyframe_insert(path,frame=f)
    reveal.data.keyframe_insert("ortho_scale",frame=f)
camera_pose(470,(destination.x/2,destination.y/2,.8),None,SPAN*k)
reveal.rotation_euler=(0,0,angle)  # rolled so the square reads square-on, like the diagram
reveal.keyframe_insert("rotation_euler",frame=470)
camera_pose(500,(-.03,-.46,.58),(0,.10,.05),.70)
camera_pose(576,(-.03,-.46,.58),(0,.10,.05),.70)
camera_pose(645,plan_cam.location.copy(),None,plan_cam.data.ortho_scale)
reveal.rotation_euler=plan_cam.rotation_euler.copy()
reveal.keyframe_insert("rotation_euler",frame=645)
for f,label,cam in [(1,"Training diagrams",intro),(403,"Follow the box",None),(470,"Reveal the ring",reveal),
                    (496,"White fingertip walk",None),(580,"Black hand winds up",None),(645,"Plan the push",plan_cam)]:
    marker=scene.timeline_markers.new(label,frame=f)
    if cam: marker.camera=cam
scene.camera=intro
scene.frame_set(1)
H.save("Training to the Ring.blend")

