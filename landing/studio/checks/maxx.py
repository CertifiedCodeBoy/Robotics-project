import bpy, numpy as np
s = bpy.context.scene
A = [o for o in s.objects if o.type == "MESH" and o.name.startswith("Ability")]
mx = (0, 0)
for f in range(200, s.frame_end + 1, 2):
    s.frame_set(f)
    x = max(max((o.matrix_world @ v.co).x for v in list(o.data.vertices)[::7]) for o in A)
    mx = max(mx, (x, f))
print("ability max x", round(mx[0], 3), "at", mx[1])
