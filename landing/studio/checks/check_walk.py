import bpy
import numpy as np

s = bpy.context.scene
objs = [o for o in s.objects if o.type == "MESH" and o.name.startswith("XHand")]
tips = {k: next(o for o in objs if n in o.name) for k, n in
        (("T", "thumb_rota_tip"), ("I", "index_rota_tip"), ("M", "mid_tip"), ("R", "ring_tip"), ("P", "pinky_tip"))}
box = s.objects["Box"]
loc = {}
for o in objs:
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    loc[o.name] = np.c_[co.reshape(-1, 3), np.ones(len(o.data.vertices))]


def pts(o):
    return (loc[o.name] @ np.array(o.matrix_world).T)[:, :3]


worst, rows = 0, []
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    allp = np.vstack([pts(o) for o in objs])
    lo = allp[:, 2].min()
    lowname = min(objs, key=lambda o: pts(o)[:, 2].min()).name.replace('XHand right_hand_', '')
    worst = min(worst, lo)
    tz = {k: pts(o)[:, 2].min() for k, o in tips.items()}
    tz["T"] = min(tz["T"], pts(next(o for o in objs if "thumb_rota_link2" in o.name))[:, 2].min())
    up = "".join(k if z > 0.002 else "." for k, z in tz.items())
    inbox = ((np.abs(allp[:, 0]) < 0.03) & (np.abs(allp[:, 1]) < 0.03) & (allp[:, 2] < 0.06)).sum()
    if 18 <= f <= 70 or lo < -0.0008 or inbox:
        rows.append(f"{f:3d} low {lo*1000:+5.1f}mm lifted[{up}] {' '.join(f'{k}{z*1000:+.1f}' for k, z in tz.items())} inbox {inbox} lowest:{lowname}")
print("\n".join(rows))
print(f"lowest point over all frames: {worst*1000:+.2f} mm")
