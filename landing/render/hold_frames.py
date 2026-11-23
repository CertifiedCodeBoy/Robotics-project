"""Reuse identical frames in the audited, keyframed talk scenes."""
import os
from pathlib import Path
import shutil

import bpy


def held_ranges(scene):
    name = Path(bpy.data.filepath).stem
    if name == "Share the Physics":
        return [(1, 36), (114, scene.frame_end)]
    if name == "Action and Prediction":
        # The equation is fully exposed before the turn to the movie wall.
        return [(316, 461)]
    if name not in {"Training to the Ring", "Six Hands", "The 67", "Proof 3", "Dap Push Draw"}:
        return []
    # These builders animate with actions and camera markers. Movies, simulations
    # and drivers can change a picture independently of action values.
    if any(image.source in {"MOVIE", "SEQUENCE"} for image in bpy.data.images):
        return []
    curves = [curve for action in bpy.data.actions for layer in action.layers
              for strip in layer.strips for bag in strip.channelbags for curve in bag.fcurves]
    cuts = {marker.frame for marker in scene.timeline_markers if marker.camera}
    anchor = scene.frame_start
    holds = []
    for frame in range(anchor + 1, scene.frame_end + 1):
        if frame in cuts or any(c.evaluate(frame) != c.evaluate(frame - 1) for c in curves):
            if frame - anchor > 1:
                holds.append((anchor, frame - 1))
            anchor = frame
    if scene.frame_end > anchor:
        holds.append((anchor, scene.frame_end))
    return holds


def install(scene):
    holds = {a: min(b, scene.frame_end) for a, b in held_ranges(scene)
             if scene.frame_start <= a < scene.frame_end}

    def reuse(frame):
        source = Path(scene.render.frame_path(frame=frame))
        if not source.is_file():
            return
        with source.open("rb") as stream:
            if source.stat().st_size < 12:
                return
            stream.seek(-12, os.SEEK_END)
            if stream.read() != bytes.fromhex("0000000049454e44ae426082"):
                return
        for other in range(frame + 1, holds[frame] + 1):
            target = Path(scene.render.frame_path(frame=other))
            if not target.exists():
                try:
                    os.link(source, target)
                except FileExistsError:
                    continue
                except OSError:
                    shutil.copyfile(source, target)

    def after_write(render_scene, *_):
        if render_scene == scene and render_scene.frame_current in holds:
            reuse(render_scene.frame_current)

    for anchor in holds:
        reuse(anchor)  # A resumed render skips its already completed anchor.
    bpy.app.handlers.render_write.append(after_write)
    print("Reusable hold ranges:", holds, flush=True)
