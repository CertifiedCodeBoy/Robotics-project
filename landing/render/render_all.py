"""Render every scene of the DexWM talk: Blender -> PNG sequence -> VP9 WebM.

Usage (from the repo root):
    python landing/render/render_all.py --blender "C:/path/to/blender.exe"            # all scenes
    python landing/render/render_all.py --blender ... --only "The 67" "Proof 3"        # some scenes
    python landing/render/render_all.py --blender ... --percent 50 --samples 32        # quick pass
Resumable: frames that already exist are skipped, so just run it again after a stop.
Frames go to landing/render/frames/<scene>/ (not committed); WebMs to landing/site/media/.
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STUDIO = os.path.join(ROOT, "landing", "studio")
FRAMES = os.path.join(ROOT, "landing", "render", "frames")
MEDIA = os.path.join(ROOT, "landing", "site", "media")
SETUP = os.path.join(os.path.dirname(__file__), "setup_render.py")

# Talk order. (blend file, output name, talk scene)
SCENES = [
    ("Hero Hands.blend", "01-hero", "1.1 opening shot (replayed at 4.4)"),
    ("Corners.blend", "02-corners", "1.2 corners"),
    ("Ring.blend", "03-ring", "2.1 into the ring"),
    ("Round 1.blend", "04-round1", "2.2 round 1"),
    ("Round 2.blend", "05-round2", "2.3 round 2"),
    ("Proof 1.blend", "06-proof1", "2.4 proof 1"),
    ("Share the Physics.blend", "07-particles", "3.1 particles"),
    ("Action and Prediction.blend", "08-action-prediction", "3.2-3.3 actions, DPI-Net, proof 2"),
    ("Training to the Ring.blend", "09-training-planning", "3.4-3.5 losses and planning"),
    ("Six Hands.blend", "10-six-hands", "3.6 scaling", 400),
    ("The 67.blend", "11-the-67", "3.7 sim vs human", 292),
    ("Proof 3.blend", "12-proof3", "4.1 proof 3"),
    ("Dap Push Draw.blend", "13-dap-push-draw", "4.3 fist bump and draw"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", required=True)
    ap.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    ap.add_argument("--only", nargs="*", help="blend names (without .blend) to render")
    ap.add_argument("--percent", type=int, default=None, help="override exact 1280x720 with a percentage of 1920x1080")
    ap.add_argument("--samples", type=int, default=48, help="EEVEE render samples (48 + ray-trace denoise is clean)")
    ap.add_argument("--skip-webm", action="store_true")
    a = ap.parse_args()
    os.makedirs(MEDIA, exist_ok=True)
    for blend, name, label, *cap in SCENES:
        if a.only and blend[:-6] not in a.only:
            continue
        size = str(a.percent) if a.percent is not None else "720p"
        profile = f"{size}-{a.samples}s-look{os.environ.get('LOOK', '1')}-trim{os.environ.get('TRIM', '1')}"
        cache_name = "07-particles-transparent" if name == "07-particles" else name
        out = os.path.join(FRAMES, profile, cache_name)
        os.makedirs(out, exist_ok=True)
        print(f"\n=== {label}: {blend} -> {out}", flush=True)
        cmd = [a.blender, "-b", os.path.join(STUDIO, blend), *(["-S", "Corners split"] if name == "02-corners" else []), "--python-exit-code", "1", "--python", SETUP, "-a", "--",
               out, size, str(a.samples), str(cap[0] if cap else 0)]
        r = subprocess.run(cmd, cwd=STUDIO)
        if r.returncode != 0:
            print(f"!! Blender failed on {blend} (exit {r.returncode})", flush=True)
            return 1
        if a.skip_webm:
            continue
        webm = os.path.join(MEDIA, name + ".webm")
        # Scrub-friendly VP9 (keyframe every 8), alpha kept when the PNGs have it.
        temp_webm = webm + ".partial.webm"
        ff = [a.ffmpeg, "-y", *(["-stream_loop", "5"] if name == "02-corners" else []), "-framerate", "24", "-i", os.path.join(out, "%04d.png"),
              # Tag and convert as BT.709 so browsers show the true colours (untagged VP9 looks faded).
              "-vf", "scale=out_color_matrix=bt709:out_range=tv",
              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
              "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
              "-g", "8", "-row-mt", "1", "-an", temp_webm]
        subprocess.run(ff, check=True)
        os.replace(temp_webm, webm)
        print(f"--> {webm}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
