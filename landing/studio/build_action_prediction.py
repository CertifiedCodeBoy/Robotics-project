"""Join the action definition and prediction into a single editable talk sequence."""
import math
from mathutils import Matrix, Vector
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

bpy.ops.wm.open_mainfile(filepath=os.path.join(H.HERE,"Share the Action.blend"))
main = bpy.context.scene
main.name = "From hand action to prediction"
# Keep the equation legible for a little over three seconds before the graph.
turn_start = 462
offset = 654
with bpy.data.libraries.load(os.path.join(H.HERE,"DPI-Net.blend")) as (_, dst):
    dst.scenes = ["DPI-Net - local messages"]
graph = dst.scenes[0]
root = H.collection("DPI-Net sequence",main)
stage = bpy.data.objects.new("Graph stage",None)
root.objects.link(stage)
main.frame_set(turn_start)
paper_cam = main.camera
start_pos = paper_cam.matrix_world.translation.copy()
yaw = math.radians(-82)
turn = Matrix.Rotation(yaw, 3, "Z")
stage.rotation_euler.z = yaw
# Place the graph opposite the paper, with its camera at the turn's endpoint.
end_pos = start_pos + Vector((.04,-.055,.009))
stage.location = end_pos - turn @ Vector((-.083,-.7,0))
actions = set()
for obj in list(graph.objects):
    root.objects.link(obj)
    if obj.parent is None:
        obj.parent = stage
    for owner in (obj,obj.data):
        animation = getattr(owner,"animation_data",None)
        if animation and animation.action:
            actions.add(animation.action)
for action in actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.co.x += offset
                        key.handle_left.x += offset
                        key.handle_right.x += offset
                    curve.update()
# The travelling camera matches both neighbouring orthographic cameras exactly.
travel = paper_cam.copy()
travel.data = paper_cam.data.copy()
travel.animation_data_clear()
travel.data.animation_data_clear()
travel.name = "Pull back and turn to the graph"
main.collection.objects.link(travel)
main.timeline_markers.new("Pull back from the proof",frame=turn_start).camera = travel
for f in range(turn_start, offset+1):
    u = (f-turn_start)/(offset-turn_start)
    def ease(t):
        t = max(0,min(1,t))
        return t*t*(3-2*t)
    # Ramp the angular speed only at the ends; the entire wall passes at cruise speed.
    ramp = .12
    if u < ramp:
        distance = u*u/(2*ramp)
    elif u > 1-ramp:
        distance = 1-ramp-(1-u)**2/(2*ramp)
    else:
        distance = u-ramp/2
    travel.rotation_euler = (math.pi/2,0,yaw*distance/(1-ramp))
    travel.keyframe_insert("rotation_euler",frame=f)
    travel.location = start_pos.lerp(end_pos,ease(u))

    travel.data.ortho_scale = paper_cam.data.ortho_scale + (.50-paper_cam.data.ortho_scale)*ease(u/.46) - .16*ease((u-.58)/.42)
    travel.keyframe_insert("location",frame=f)

    travel.data.keyframe_insert("ortho_scale",frame=f)
# A curved neutral wall carries the field around the corner between the two sets.
verts = []
for step in range(85):
    angle = math.radians(40-step*2.8)
    direction = Matrix.Rotation(angle,3,"Z") @ Vector((0,1,0))
    for z in (-.8,.8):
        verts.append(start_pos+1.5*direction+Vector((0,0,z)))
wall = bpy.data.meshes.new("Curved studio wall")
wall.from_pydata(verts,[],[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)])
wall_obj = bpy.data.objects.new("Neutral sweep behind the turn",wall)
main.collection.objects.link(wall_obj)
surface = bpy.data.materials.new("Neutral wall")
surface.use_nodes=True
em = surface.node_tree.nodes.new("ShaderNodeEmission")
em.inputs[0].default_value=(.84,.84,.84,1)
surface.node_tree.links.new(em.outputs[0],surface.node_tree.nodes.get("Material Output").inputs[0])
wall.materials.append(surface)
def wall_movie(name, filename, center_frame, start_frame, height, aspect, z, alpha=False, lateral=0):
    main.frame_set(center_frame)
    mid = travel.matrix_world.copy()
    direction = mid.to_quaternion() @ Vector((0,0,-1))
    pos = mid.translation + direction*.84 + mid.to_quaternion() @ Vector((lateral,z,0))
    bpy.ops.mesh.primitive_plane_add(size=1,location=pos)
    panel = bpy.context.object
    panel.name = name
    panel.rotation_euler = mid.to_euler()
    panel.scale = (height*aspect,height,1)
    movie = bpy.data.images.load(os.path.join(H.ASSETS,filename),check_existing=True)
    movie.filepath = "//assets/"+filename
    clip = bpy.data.materials.new(name)
    clip.use_nodes = True
    tree = clip.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = movie
    tex.image_user.frame_start = start_frame
    tex.image_user.frame_duration = movie.frame_duration
    tex.image_user.use_auto_refresh = True
    light = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(tex.outputs["Color"], light.inputs[0])
    output = light.outputs[0]
    if alpha:
        clear = tree.nodes.new("ShaderNodeBsdfTransparent")
        mix = tree.nodes.new("ShaderNodeMixShader")
        tree.links.new(tex.outputs["Alpha"],mix.inputs[0])
        tree.links.new(clear.outputs[0],mix.inputs[1])
        tree.links.new(output,mix.inputs[2])
        output = mix.outputs[0]
        panel.visible_shadow = False
    tree.links.new(output,tree.nodes.get("Material Output").inputs[0])
    panel.data.materials.append(clip)

wall_movie("Clapping cat","cat_clap_wall.mp4",541,502,.44,404/720,-.007)
# Irregular offsets on one tangent plane, like a patch of disconnected nodes.
scuba_patch = [
    (-.161,.031,.109,521), (-.115,-.064,.093,496), (-.079,.077,.102,515),
    (-.035,-.013,.121,539), (.008,-.084,.092,501), (.035,.056,.115,528),
    (.092,-.022,.108,510), (.138,.080,.086,544), (.168,-.071,.112,518),
]
for i,(x,z,height,start) in enumerate(scuba_patch,1):
    wall_movie(f"Scuba cat {i}", "scuba_keyed.mov",585,start,height,465/360,z,True,x)
for marker in graph.timeline_markers:
    new = main.timeline_markers.new(marker.name,frame=offset+marker.frame)
    if marker.frame == 1:
        new.camera = graph.camera
main.frame_end = offset + graph.frame_end
main.sync_mode = "FRAME_DROP"
bpy.data.scenes.remove(graph)
main.frame_set(1)
H.save("Action and Prediction.blend")








