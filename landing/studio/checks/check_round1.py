import bpy
import numpy as np

s = bpy.context.scene
BOX = 0.06
box = s.objects["Box"]
groups = {k: [o for o in s.objects if o.type == "MESH" and o.name.startswith(k)] for k in ("Ability", "XHand")}
loc = {}
for objs in groups.values():
    for o in objs:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        loc[o.name] = np.c_[co.reshape(-1, 3), np.ones(len(o.data.vertices))]


def pts(objs):
    return np.vstack([(loc[o.name] @ np.array(o.matrix_world).T)[:, :3] for o in objs])


h = BOX / 2 - 0.004       # inside the bevelled box by more than the bevel
rows, worst = [], {"floor": 0.0, "inbox": 0}
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    inv = np.array(box.matrix_world.inverted())
    out = []
    for k, objs in groups.items():
        p = pts(objs)
        lp = (np.c_[p, np.ones(len(p))] @ inv.T)[:, :3]
        inside = int(((np.abs(lp) < h).all(axis=1)).sum())
        # distance from the box surface (positive outside), for the nearest point
        d = np.maximum(np.abs(lp) - BOX / 2, 0)
        gap = np.sqrt((d ** 2).sum(axis=1)).min()
        lo = p[:, 2].min()
        worst["floor"] = min(worst["floor"], lo)
        worst["inbox"] = max(worst["inbox"], inside)
        out.append(f"{k[:2]} low {lo*1000:+5.1f} gap {gap*1000:5.1f} in {inside}")
    if True:
        rows.append(f"{f:3d}  " + "   ".join(out))
print("\n".join(rows))
print(f"lowest point {worst['floor']*1000:+.2f} mm, most points inside the box on one frame: {worst['inbox']}")
