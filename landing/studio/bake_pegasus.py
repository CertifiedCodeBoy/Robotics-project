"""Bake the user's current pegasus (E:/job/pegasus_v2, logo_hover_blend/A_up50.blend) in its
final logo pose (frame 80, facing the camera along -Y) into assets/pegasus_logo_pose.blend."""
import os
import bpy

SRC = r"E:/job/pegasus_v2/logo_hover_blend/A_up50.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "pegasus_logo_pose.blend")
bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
scene.frame_set(scene.frame_end)
src = bpy.data.objects["Pegasus"]
dg = bpy.context.evaluated_depsgraph_get()
mesh = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg)
mesh.transform(src.matrix_world)
mesh.name = "Pegasus logo pose"
obj = bpy.data.objects.new("Pegasus logo pose", mesh)
obj.data.materials.clear()
print("BAKED", len(obj.data.vertices))
bpy.data.libraries.write(OUT, {obj}, fake_user=True, compress=True)
