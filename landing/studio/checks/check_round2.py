import bpy
import numpy as np
from mathutils.kdtree import KDTree

s = bpy.context.scene
BOX, R = 0.06, 0.016
box, sheet = s.objects["Box"], s.objects["Recorded command"]
key = sheet.data.shape_keys.key_blocks["Ball"]
groups = {k: [o for o in s.objects if o.type == "MESH" and o.name.startswith(k)] for k in ("Ability", "XHand")}
loc = {}
for objs in groups.values():
    for o in objs:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        loc[o.name] = np.c_[co.reshape(-1, 3), np.ones(len(o.data.vertices))]


def pts(objs):
    return np.vstack([(loc[o.name] @ np.array(o.matrix_world).T)[:, :3] for o in objs])


h = BOX / 2 - 0.004
bad, worst = [], {}
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    inv = np.array(box.matrix_world.inverted())
    P = {k: pts(v) for k, v in groups.items()}
    ballc = np.array(sheet.matrix_world.translation)
    notes = []
    for k, p in P.items():
        lo = p[:, 2].min()
        lp = (np.c_[p, np.ones(len(p))] @ inv.T)[:, :3]
        inbox = int((np.abs(lp) < h).all(axis=1).sum())
        inball = int((np.linalg.norm(p - ballc, axis=1) < R * 0.8).sum()) if key.value > 0.95 else 0
        worst[k] = min(worst.get(k, 0), lo)
        if lo < -0.0008 or inbox or inball:
            notes.append(f"{k[:2]} low {lo*1000:+.1f} inbox {inbox} inball {inball}")
    if notes:
        bad.append(f"{f:3d} " + " | ".join(notes))
print("\n".join(bad[:40]))
print(f"problem frames: {len(bad)}; lowest: " + ", ".join(f"{k} {v*1000:+.2f} mm" for k, v in worst.items()))
# closest the two hands get (sampled)
s.frame_set(1)
best = (1.0, 0)
for f in range(1, s.frame_end + 1, 3):
    s.frame_set(f)
    xp = pts(groups["XHand"])[::2]
    kd = KDTree(len(xp))
    for i, p in enumerate(xp):
        kd.insert(p, i)
    kd.balance()
    d = min(kd.find(p)[2] for p in pts(groups["Ability"])[::4])
    best = min(best, (d, f))
print(f"closest hand-to-hand {best[0]*1000:.1f} mm at frame {best[1]}")
