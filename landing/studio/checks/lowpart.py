import bpy
s = bpy.context.scene
X = [o for o in s.objects if o.type == "MESH" and o.name.startswith("Ability")]
for f in (306, 308, 310, 312, 314, 316):
    s.frame_set(f)
    lows = sorted(((min((o.matrix_world @ v.co).z for v in o.data.vertices), o.name) for o in X))[:3]
    print(f, [(n, round(z * 1000, 1)) for z, n in lows])
