import bpy, sys
args = sys.argv[sys.argv.index("--")+1:]
out, tag, frames = args[0], args[1], [int(x) for x in args[2].split(",")]
s = bpy.context.scene
s.render.resolution_percentage = 30
s.render.film_transparent = False
try:
    s.eevee.taa_render_samples = 12
except Exception:
    pass
for f in frames:
    s.frame_set(f)
    s.render.filepath = f"{out}/r2_{tag}_{f:03d}.png"
    bpy.ops.render.render(write_still=True)
    print("cam", f, s.camera.name)
