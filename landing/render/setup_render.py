"""Run inside Blender before `-a`: sets the output folder, size and samples; keeps each scene's cameras,
timeline markers and transparency. Args after `--`: <out dir> <resolution %> <eevee samples>."""
import os
import sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_look import fix_materials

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
print("materials fixed:", fix_materials())
# Dim the bright lab environment so black plastic reads black and the key lights shape the form.
WORLD_SCALE = float(os.environ.get("WORLD_SCALE", "1.0"))
if s.world and s.world.node_tree:
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            sock_ = n.inputs["Strength"]
            fc = s.world.node_tree.animation_data and s.world.node_tree.animation_data.action
            if not fc:
                sock_.default_value *= WORLD_SCALE
# Smaller light sources: tighter highlights instead of a grey sheen over glossy black plastic.
LIGHT_SIZE = float(os.environ.get("LIGHT_SIZE", "1.0"))
for o in s.objects:
    if o.type == "LIGHT" and o.data.type == "AREA" and not o.data.get("_sized"):
        o.data.size *= LIGHT_SIZE
        o.data["_sized"] = True
# Look: ray-traced reflections (denoised), better soft shadows, more contrast.
e = s.eevee
for attr, val in (("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("use_shadows", True),
                  ("shadow_ray_count", 3), ("shadow_step_count", 10), ("use_fast_gi", True)):
    try:
        setattr(e, attr, val)
    except Exception as err:
        print("skip", attr, err)
try:
    e.ray_tracing_options.use_denoise = True
    e.ray_tracing_options.resolution_scale = "1"
except Exception as err:
    print("skip ray options", err)
try:
    s.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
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
