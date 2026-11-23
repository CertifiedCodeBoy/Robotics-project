# Render job for the DexWM talk (instructions for Claude on the GPU PC)

You are helping render the Blender animations for a university talk tomorrow. Everything is already built; your job is to **render, encode, and push the videos back**. Do not change any scene, camera, timing or object in the `.blend` files.

## 1. Setup

1. Blender **5.1.1** is installed on this PC (ask the user for the path to `blender.exe` if it is not on PATH; typical: `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`).
2. Clone the repo and enter it:
   ```
   git clone https://github.com/CertifiedCodeBoy/Robotics-project.git
   cd Robotics-project
   ```
3. Check that `ffmpeg` is installed (`ffmpeg -version`). If not, install it (for example `winget install Gyan.FFmpeg`) or ask the user.
4. Python 3 is needed only to run the orchestrator script (standard library only).
5. In Blender, the GPU is used automatically by EEVEE. Nothing to configure.

## 2. Quick test first (2 minutes)

Render one short scene quickly to make sure everything works:
```
python landing/render/render_all.py --blender "<path to blender.exe>" --only "Proof 3" --samples 16
```
Expected: PNG frames in `landing/render/frames/12-proof3/` and `landing/site/media/12-proof3.webm`. Open the WebM to confirm it plays and shows a paper page with two robot hands.

## 3. Full render

```
python landing/render/render_all.py --blender "<path to blender.exe>"
```
- Renders all 13 scenes in talk order at **1280x720** (the chosen size), EEVEE, 48 samples, with the approved look applied automatically (`landing/render/fix_look.py`), then encodes each to VP9 WebM in `landing/site/media/`.
- The default canvas is exactly 1280×720. Frames are cached in `landing/render/frames/<size>-<samples>s-look<look>-trim<trim>/<scene>/` so changing samples or resolution starts a separate cache. Corners renders the two-camera split for one 24-frame cycle and repeats it six times when encoding the 144-frame video.
- **Resumable:** if it stops or the PC restarts, run the same command again; finished frames are skipped.
- To redo one scene: `--only "The 67"` (blend name without `.blend`). Several: `--only "Ring" "Round 1"`.
- Static holds at the end of scenes are skipped automatically (the website holds the last frame). If time is short: `--samples 32` is acceptable. Do not change the resolution unless the user asks (`--percent 100` = 1080p).
- Rough size: about 4,200 frames after trimming. Watch the first scene's speed per frame and tell the user the estimated finish time.

Scenes (file -> output):

| # | Blend file (landing/studio) | Output | Talk part |
|---|---|---|---|
| 1 | Hero Hands.blend | 01-hero.webm | 1.1 opening shot, replayed at 4.4 |
| 2 | Corners.blend | 02-corners.webm | 1.2 corners |
| 3 | Ring.blend | 03-ring.webm | 2.1 into the ring |
| 4 | Round 1.blend | 04-round1.webm | 2.2 round 1 |
| 5 | Round 2.blend | 05-round2.webm | 2.3 round 2 |
| 6 | Proof 1.blend | 06-proof1.webm | 2.4 proof 1 |
| 7 | Share the Physics.blend | 07-particles.webm | 3.1 particles |
| 8 | Action and Prediction.blend | 08-action-prediction.webm | 3.2-3.3 |
| 9 | Training to the Ring.blend | 09-training-planning.webm | 3.4-3.5 |
| 10 | Six Hands.blend | 10-six-hands.webm | 3.6 scaling |
| 11 | The 67.blend | 11-the-67.webm | 3.7 sim vs human |
| 12 | Proof 3.blend | 12-proof3.webm | 4.1 proof 3 |
| 13 | Dap Push Draw.blend | 13-dap-push-draw.webm | 4.3 dap, push, draw |

Notes:
- Scenes switch cameras with timeline markers; `-a` (animation render) handles that automatically.
- `Action and Prediction.blend` uses two movie files in `landing/studio/assets/` (`cat_clap_wall.mp4`, `scuba_keyed.mov`). They are in the repo; keep the folder structure.
- Some scenes render with a transparent background (Hero, Corners). The WebM keeps the alpha channel (`yuva420p`); that is intended because the website supplies the background colour.
- A Windows "thumbnail cache permission" warning in the log is harmless.

## 4. Check and send back

1. Open each WebM and scrub through it: no black frames, no missing textures (pink = missing texture: run `find_missing_files` is already done automatically; if pink still appears, tell the user which scene).
2. Commit **only the WebMs** (never the PNG frames, they are ignored by git):
   ```
   git add landing/site/media/*.webm
   git commit -m "Add rendered scene videos"
   git push
   ```
   If a WebM is over 100 MB, re-encode that one with `-crf 36` or tell the user.
3. Tell the user which scenes are done and the total render time.

## 5. If something fails

- "Blender failed on X": rerun with `--only "X"` and read the error. Most likely a wrong Blender path or version.
- Out of GPU memory: add `--samples 32`; if it still fails, `--percent 50`.
- Do not edit the `.blend` files or the build scripts (`build_*.py`); report the problem to the user instead.

## 6. The website (for whoever presents)

The talk runs from `landing/site/index.html`. The rendered WebMs go in `landing/site/media/` with the names in the table above; until a video exists the page shows a "render pending" placeholder that runs on the same clock, so it can be tested any time.
- Open it by double-clicking `landing/site/index.html` in Chrome or Edge (or run `python -m http.server 8765 --directory landing/site` and open http://localhost:8765).
- Keys: **→ / PageDown / click** next scene (works with a presentation clicker), **←** previous, **Space** pause, **R** replay, **F** fullscreen, **H** hide the bottom bar, **T** reset the talk clock, **?** help. `?scene=10` in the URL jumps to a scene.
- On-screen text and timings live in `landing/site/scenes.js`.

