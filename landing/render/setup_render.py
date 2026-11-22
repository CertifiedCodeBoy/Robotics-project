"""Run inside Blender before `-a`: sets the output folder, size and samples; keeps each scene's cameras,
timeline markers and transparency. Args after `--`: <out dir> <resolution %> <eevee samples>."""
import os
import sys
import bpy

out, percent, samples = sys.argv[sys.argv.index("--") + 1:][:3]
s = bpy.context.scene
for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        s.render.engine = engine
        break
    except TypeError:
        continue
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.resolution_percentage = int(percent)
try:
    s.eevee.taa_render_samples = int(samples)
except AttributeError:
    pass
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA" if s.render.film_transparent else "RGB"
s.render.filepath = os.path.join(out, "")          # frames named 0001.png ...
s.render.use_overwrite = False                     # resumable
s.render.use_placeholder = True
try:
    bpy.ops.file.find_missing_files(directory=os.path.join(os.path.dirname(bpy.data.filepath), "assets"))
except Exception as e:
    print("find_missing_files skipped:", e)
print("RENDER", bpy.data.filepath, s.frame_start, s.frame_end, s.render.filepath, flush=True)
