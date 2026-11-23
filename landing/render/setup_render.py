"""Run inside Blender before `-a`: sets the output folder, size and samples; keeps each scene's cameras,
timeline markers and transparency. Args after `--`: <out dir> <resolution %> <eevee samples>."""
import os
import sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_look import fix_materials, look_pass, motion_end

args = sys.argv[sys.argv.index("--") + 1:]
out, percent, samples = args[:3]
cap = int(args[3]) if len(args) > 3 else 0
s = bpy.context.scene
print("materials fixed:", fix_materials())
split = s.name == "Corners split"
scale = 2/3 if percent == "720p" else int(percent)/100
for shot in ([s, bpy.data.scenes["Blue corner"], bpy.data.scenes["Red corner"]] if split else [s]):
    target_width = round((960 if split and shot != s else 1920)*scale)
    target_height = round(1080*scale)
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            shot.render.engine = engine
            break
        except TypeError:
            continue
    shot.render.resolution_x, shot.render.resolution_y = target_width, target_height
    shot.render.resolution_percentage = 100
    try:
        shot.eevee.taa_render_samples = int(samples)
    except AttributeError:
        pass
    if os.environ.get("LOOK", "1") == "1":
        print("look pass on", look_pass(shot), "materials")
    # Look: ray-traced reflections (denoised), better soft shadows, more contrast.
    e = shot.eevee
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
        shot.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
if split:
    for strip in s.sequence_editor.strips:
        strip.transform.offset_x = (-1 if strip.channel == 1 else 1)*s.render.resolution_x/4
        strip.blend_type = "ALPHA_OVER"
    s.render.film_transparent = True
    s.frame_end = 24
s.render.image_settings.file_format = "PNG"
s.render.image_settings.compression = 15
s.render.image_settings.color_mode = "RGBA" if s.render.film_transparent else "RGB"
s.render.filepath = os.path.join(out, "")          # frames named 0001.png ...
s.render.use_overwrite = False                     # resumable
s.render.use_placeholder = False
try:
    bpy.ops.file.find_missing_files(directory=os.path.join(os.path.dirname(bpy.data.filepath), "assets"))
except Exception as e:
    print("find_missing_files skipped:", e)
# Skip the identical hold at the end (TRIM=0 keeps every frame).
if os.environ.get("TRIM", "1") == "1":
    new_end = motion_end(s)
    if new_end < s.frame_end:
        print(f"trim: frames {new_end + 1}-{s.frame_end} are a static hold, not rendered")
        s.frame_end = new_end
    if cap and cap < s.frame_end:
        print(f"trim: slow tail after frame {cap} not rendered")
        s.frame_end = cap
    from hold_frames import install
    install(s)
print("RENDER", bpy.data.filepath, s.frame_start, s.frame_end, s.render.filepath, flush=True)

