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
    ("Six Hands.blend", "10-six-hands", "3.6 scaling"),
    ("The 67.blend", "11-the-67", "3.7 sim vs human"),
    ("Proof 3.blend", "12-proof3", "4.1 proof 3"),
    ("Dap Push Draw.blend", "13-dap-push-draw", "4.3 dap, push, draw"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", required=True)
    ap.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    ap.add_argument("--only", nargs="*", help="blend names (without .blend) to render")
    ap.add_argument("--percent", type=int, default=67, help="resolution percentage of 1920x1080 (67 = 1280x720, the chosen size)")
    ap.add_argument("--samples", type=int, default=64, help="EEVEE render samples")
    ap.add_argument("--skip-webm", action="store_true")
    a = ap.parse_args()
    os.makedirs(MEDIA, exist_ok=True)
    for blend, name, label in SCENES:
        if a.only and blend[:-6] not in a.only:
            continue
        out = os.path.join(FRAMES, name)
        os.makedirs(out, exist_ok=True)
        print(f"\n=== {label}: {blend} -> {out}", flush=True)
        cmd = [a.blender, "-b", os.path.join(STUDIO, blend), "--python", SETUP, "-a", "--",
               out, str(a.percent), str(a.samples)]
        r = subprocess.run(cmd, cwd=STUDIO)
        if r.returncode != 0:
            print(f"!! Blender failed on {blend} (exit {r.returncode}); continuing", flush=True)
            continue
        if a.skip_webm:
            continue
        webm = os.path.join(MEDIA, name + ".webm")
        # Scrub-friendly VP9 (keyframe every 8), alpha kept when the PNGs have it.
        ff = [a.ffmpeg, "-y", "-framerate", "24", "-i", os.path.join(out, "%04d.png"),
              # Tag and convert as BT.709 so browsers show the true colours (untagged VP9 looks faded).
              "-vf", "scale=out_color_matrix=bt709:out_range=tv",
              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
              "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
              "-g", "8", "-row-mt", "1", "-an", webm]
        subprocess.run(ff, check=False)
        print(f"--> {webm}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
