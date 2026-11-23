"""Scene 4.3: fist bump, left-right push and draw."""
import json
import math
import os
import sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handlib as H

END = 120  # The website holds the settled pose after playback ends.
scene = H.new_scene("Fist bump and draw", END)
H.render_settings(scene, 1920, 1080, "draw")
scene.render.film_transparent = False
H.lab_world(scene, strength=.3)
hands_col = H.collection("Hands", scene)
set_col = H.collection("Set", scene)
H.studio_lights(scene, scale=1.3, power=.6)

Z = .2                                     # palm centre height
ab = H.Hand("ability", "Ability", hands_col, size=1.08)
xh = H.Hand("xhand", "XHand", hands_col)
# Turn the wrists across the shot so each closed hand leads with its knuckles.
ab.pose(H.ability_fingers(1.48,1.50,1.53,1.54,thumb1=-.78,thumb2=.98))
xh.pose(H.xhand_fingers((1.48,1.16),(1.48,1.18),(1.45,1.18),(1.42,1.15),
                        thumb=(1.08,.52,.66)))
fists=[]
for hand,side in ((ab,-1),(xh,1)):
    orient=H.rot(side*90,"Z") @ H.rot(-side*90,"Y")
    if hand is ab:
        orient = H.rot(-6, "X") @ orient
    hand.place((0,0,0),orient)
    points=hand.points()
    front=Vector(points[(-side*points[:,0]).argmax()])
    fists.append((hand,side,orient,front))

# One shared contact point keeps the fists together throughout the contest.
# A short recoil at impact is vertical; the hands never separate or unclench.
beats=[(1,.076,0,.005),(13,.058,0,.009),(23,0,0,0),(27,0,0,-.003),
       (34,0,0,0),(55,0,-.025,-.003),(62,0,-.025,-.003),
       (90,0,.030,-.004),(97,0,.030,-.004),(120,0,0,0)]
balance=[]
for f in range(1,END+1):
    gap,x,z=beats[-1][1:]
    for a,b in zip(beats,beats[1:]):
        if f<=b[0]:
            t=H.ease_in_out((f-a[0])/(b[0]-a[0]))
            gap,x,z=(v+(w-v)*t for v,w in zip(a[1:],b[1:]))
            break
    if f<=120:
        for hand,side,orient,front in fists:
            hand.place(Vector((x+side*gap,0,Z+z))-front,orient)
            hand.rig.keyframe_insert("location",frame=f)
        scene["Push balance"]=x/.043
        scene.keyframe_insert('["Push balance"]',frame=f)
    balance.append(x/.043)

floor_mat = H.principled("Floor", H.PAGE["neutral"], rough=.7)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.object; floor.name = "Floor"; floor.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, .5, 1), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.name = "Wall"; wall.data.materials.append(floor_mat)
for o in (floor, wall):
    for col in list(o.users_collection): col.objects.unlink(o)
    set_col.objects.link(o)

cam = H.camera(scene, (0, -.7, .26), (0, 0, 0), lens=50)
look = Vector((0, 0, Z))
def cam_key(f, dist, up):
    cam.location = look + Vector((0, -dist, up))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
cam_key(1, .95, .1)
cam_key(60, .82, .08)
cam_key(120, .7, .06)          # tighter on the lock

for f,name in [(1,"Fists approach"),(23,"Knuckles touch"),(55,"Left"),(90,"Right"),(120,"Centre - DRAW")]:
    scene.timeline_markers.new(name, frame=f)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.overlay.show_overlays = False
        space.shading.type = "MATERIAL"
        space.shading.use_scene_lights = True
        space.shading.use_scene_world = True
scene.frame_set(1)
H.save("Dap Push Draw.blend")
with open(os.path.join(H.HERE,"..","site","data","push.js"),"w",encoding="utf-8") as out:
    out.write("window.PUSH = "+json.dumps({"fps":24,"balance":[round(v,4) for v in balance]})+";\n")
print("BALANCE range", round(min(balance), 4), round(max(balance), 4), "end", round(balance[-1], 5))

