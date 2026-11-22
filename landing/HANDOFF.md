# DexWM landing talk — handoff

Last updated 2026-11-22. This file is meant for any agent (Codex, Claude, or another) picking up the work. It records what is built, what the user has approved, how the user likes to work, and the hard-won technical details. Read it with `AGENTS.md` (project root) and `docs/talk-script.md`.

## Current pickup — Codex to Claude, 2026-11-22

**Start here.** This section supersedes the older status table, "Next steps", and the old assumption that loss diagrams have to be HTML-only. The technical notes below are still useful. The user wants the original Blender Training and Planning diagrams followed by a transition into a real hand-and-box shot. Their latest instruction takes precedence over the exported script. They like grouping related beats in one playback. Review this edit before producing the next chapter.

### Current review

Open `landing/studio/Training to the Ring.blend` (24 fps, 882 frames); frame 390 is a good review entry point. Press Space. This is a new combined file. `Training and Planning.blend` is the liked original, preserved separately. The user asked for the writing to come out at the transition; the current interpretation keeps the opening diagrams readable and clears all type at frame 403.

- 1–402: original predicted/observed loss diagrams, planning paths, selected route and two-step replanning example.
- 403–469: type clears; the camera follows the box, then the box nudges toward its goal. The target and diagrams give way to a close-up.
- 469→470 (revised by Claude after user feedback): in the diagram the box stops BESIDE the goal square (turned 31°, in the exact relative pose the ring box has to its target). The match cut lines up box and square corners exactly; the reveal camera starts rolled by the target's yaw and unrolls on the pull-out. The square then stays fixed on the ring target, and the hand pushes the box into it. Ring planning paths: centre-of-box route sampled every frame that ends at the square's centre, thick blue selected line, predicted box-footprint outlines at the 4 steps, four dark alternatives that miss the square. Awaiting review.
- From 496: white XHand walks on its fingertips using the Ring animation. The black Ability Hand crouches and hops in once using the Round 1 animation, then gets ready to push. They overlap briefly.
- From 645: the camera settles into the ring planning shot. Candidate paths fan out, the selected path lights up, the hand executes two contact-driven pushes, the box pauses, and new paths appear from its observed pose. Planning paths are illustrative. Do not describe them as measured predictions or actual checkpoint rollouts.
- Verified headlessly in the saved combined file: projected box centres at frames 469 and 470 are both (0.5, 0.5). Sampled white rig translation, black rig entrance, camera handoff and the box's two-step pauses. Checked referenced file images resolve. User has yet to judge the combined edit visually. No final renders or WebM.

### 3.6 Six Hands (Claude, 2026-11-22) — approved ("looks good continue")

`build_lineup.py` -> `Six Hands.blend` (420 frames). User approved Training to the Ring's trajectory ("much better").
- `mjcfhand.py` loads MuJoCo Menagerie hands (MJCF + OBJ/STL, default classes, quats normalised). Allegro and Shadow come from the friend's repo vendor/menagerie; LEAP was downloaded with the user's OK to `external/menagerie_leap/` (right hand only).
- Lineup small to big: Ability, XHand, Allegro, LEAP, Shadow without forearm, Shadow. Fingers breathe.
- 48-72 room dims, red spot on Ability (UNSEEN). 84-180 the other five light up one by one; red trend falls steadily, spread bars shrink; dashed "trained on target itself" line at 200.
- 240-278 trend turns grey, spot moves to Shadow; 288-384 others light up; red trend flat then drops at 4-5 hands.
- Trend shapes are QUALITATIVE (paper shows plots only). No text in Blender; HTML adds labels.

### 3.7 The 67 (Claude, 2026-11-22, revised twice) — awaiting final look

`build_67.py` -> `The 67.blend` (300 frames). User asked for mirrored hands, a real balance scale and a pegasus easter egg.
- Scale: user's `assets/balance_scale.glb` (project root, Sketchfab bronze scale) -> `build_scale_asset.py` -> `landing/studio/assets/balance_scale_rig.blend` (46.9k verts from 371k: decimated, loose points removed, 1.6 MB). Rig: rotate "Beam pivot" local Y; "Hanger L/R" copy the beam-tip empties' location so chains and pans stay vertical. The bird was replaced by a small bronze pegasus (skin-modifier body, rearing, feather fans + wing web).
- Ability is mirrored (LEFT hand), XHand right; both palms up, fingers toward camera, open. User: the six-seven happens BEFORE the scale appears: hands see-saw in mid-air (40-104) with the scale sunk 1 m below the floor; it rises 102-128 and catches them in its pans (hand rigs are parented to the hangers and cancel the rise). Camera pulls out 100-134. Hands swapped per user: XHand (right hand) on the viewer's LEFT pan, Ability (left hand) on the RIGHT, as someone facing the camera; simulation pile on Ability (right), human on XHand (left). Pegasus = the user's CURRENT pegasus from `E:/job/pegasus_v2/logo_hover_blend/A_up50.blend`, final logo pose (frame 80) baked by `bake_pegasus.py` into `assets/pegasus_logo_pose.blend`, decimated, bronze, faces the camera. (Not the older `new pegas` files.)
- 148-180 simulation only (cobalt neat particles, left sinks), 188-232 human only (red scattered, right sinks), 244 both -> damped wobble to level. 312 frames. Metaphor only; no values.

### 4.3 Dap Push Draw + repo (Claude, 2026-11-22)

- `build_draw.py` -> `Dap Push Draw.blend` (210 frames): fist bump at 26, open and press palm to palm at 64, contact wobbles both ways and locks at 0 by ~150 (DRAW). Scene property "Push balance" (-1..1) is keyed for the HTML meter. 4.4 reuses Hero Hands (no file).
- Repo: https://github.com/CertifiedCodeBoy/Robotics-project (main). `.gitignore` drops .blend1, frames, presentation/, paper-flight/, and external/ except `external/menagerie` (copied shadow_hand + wonik_allegro) and `external/menagerie_leap`. All .blend paths made relative.
- Rendering is done on a friend's GPU PC: `RENDER.md` at the repo root + `landing/render/render_all.py` (resumable PNG -> VP9 WebM into `landing/site/media/`, 4,560 frames). Website still to build in `landing/site/` after the user's review.

### Presenter PDF

`docs/make_presenter_handoff.py` -> `docs/presenter-handoff.pdf` (run of show, each presenter's narration with on-screen cues, numbers, likely questions, production status). Rerun after script changes.

### 4.1 Proof 3 (Claude, 2026-11-22) — awaiting review

`build_proof3.py` -> `Proof 3.blend` (250 frames), same top-down page method as Proof 1. Page 7 rendered at 288 dpi to `assets/proof_page_7.png`.
- Both right hands rest fingertips on the sheet's right edge (holding it), then slide in at a shallow angle from the right margin so the 10/20 and 9/20 cells stay visible. Ability points at 18/20, XHand at 17/20 (Aggregated column; PDF word boxes in the script), two taps each, mint capsule highlight on each cell, zoom to Table I at 90-128, reading hold.
- Remaining Act 4: 4.2 limitations is HTML only; 4.3 dap -> push-down with red/blue meter -> DRAW; 4.4 handoff back to the opening shot.

### Other review files and status

| File in landing/studio | Use / status |
|---|---|
| Hero Hands.blend, Corners.blend, Ring.blend, Round 1.blend | Early production shots. Hero, ring approach and one-hop crawl were accepted earlier. Corners were deferred for a later pass. See notes below. |
| Round 2.blend | Accepted after correcting the **return** paper ball: it continues forward over the white hand, then rolls forward. Current classroom ending is a wag and return flick. Older gesture is in aside/ only. |
| Proof 1.blend | 295 frames. White XHand (user corrected the earlier black pointer), A4-proportioned sheet, scan left column then right, draw a mint highlight under the finger, zoom to actual page 1. Four-second reading hold. Continued at user's request. |
| Share the Physics.blend | Accepted opening to particles: surface samples, 50 per hand / 100 on box. This explains what the audience later sees in the demo. |
| Action and Prediction.blend | Latest accepted combined action + two-hand proof + camera turn + DPI-Net. Keep this as the review version of 3.2–3.3. |
| Share the Action.blend, DPI-Net.blend | Build inputs for Action and Prediction; avoid asking user to review these as separate chapters. |
| Training and Planning.blend | Original 2D training/planning scene. User explicitly likes it in Blender. Keep it. |
| Planning the Push.blend | Contact-driven hand/box shot used as the ending of Training to the Ring; no separate review necessary. |
| Training to the Ring.blend | Latest deliverable; awaiting review. Do not assume approval of the new join. |

### Accepted action-to-prediction choreography

Training's previous chapter is built from Share the Physics → Share the Action plus DPI-Net → Action and Prediction. Displacement arrows use FK pose differences. Black hand grips real page 3 with thumb toward camera; mesh folds near the grip and rebounds under the white hand's four quick taps (255, 264, 273, 282). The camera is already pushing into the paragraph as the taps land. The hand withdraws after the fourth. Hold for reading, pull back and turn through an 82-degree arc over eight seconds. The clapping cat starts at 502 before its first visible edge (505); then nine keyed scuba cats, irregularly spaced on a common plane, then the prediction graph. Keep the moving camera steady past the cats. The source clips are silent in this scene. Keep relative movie files `assets/cat_clap_wall.mp4` and `assets/scuba_keyed.mov` with the blend. Graph points use the pushing task's 4 cm threshold; the three waves illustrate selected edges and the object motion is schematic.

### Rebuild / verification

Run Blender headless from landing/studio with the executable from section 6. For these scripts the output names are built in. Rebuild upstream only if it changed.

- `build_proof1.py` uses `assets/proof_page_1.png`.
- `build_particles.py` → Share the Physics. `build_action.py` reads that blend, uses `assets/proof_page_3.png` and `proof_page_3_marked.png`, and writes Share the Action. `build_dpi.py` reads Share the Physics and writes DPI-Net. `build_action_prediction.py` combines Share the Action and DPI-Net.
- `build_training_planning.py` → original Training and Planning. `build_planning_push.py` reads Round 1 and writes Planning the Push. `build_training_ring.py` starts from Planning the Push, loads Ring + Round 1 for the entrance poses, loads Training and Planning for the graphics, and writes Training to the Ring. Preserve those filenames. A typical final rebuild is `blender -b --factory-startup --python-exit-code 1 --python build_training_ring.py`.
- Check playback cameras, markers, selected source transforms and contact numerically in the saved files. The user specifically **does not want preview renders**. Launch the actual visible Blender GUI at a useful review frame so they only have to press Space. Close only the previous known review window, gracefully, when its title matches and has no unsaved-edit marker. Leave unrelated/dirty windows alone. No final rendering until all approved. Run `graphify update .` after code edits; read handoff docs directly.
- Paper check: section IV-A gives 500 candidates, horizon 4, 10 refinement iterations, execute 2 then reobserve. Screen shows representative paths. Section III-C describes MSE with correspondence and CD or EMD for unpaired sets. Use the PDF as the authority for narration and figures.
- On Windows headless Blender may log a thumbnail-cache permission error while successfully saving. Reopen the actual saved file to distinguish a cache warning from a failed build.

### Remaining work in order

1. Get feedback on Training to the Ring. User plans a later timing/sizing pass when chapters are linked. Prefer one review per coherent presenter beat.
2. Presenter C, 3.6–3.7: six-hand lineup with held-out hand, real paper curves or qualitative trends; resolve missing LEAP mesh before claiming the full lineup. Then the palms-up "67" balance for sim/human mix. Check paper and script before building.
3. Act 4: real-hardware proof with both hands holding Table I, limitations on the web, dap → push-down contest with live meter → draw, return to touching-hands opener and handoff to the 10-minute solo demo.
4. Landing website assembly, live titles/stats/labels/results, cue timing with the three paper presenters; Blender-to-PNG-to-VP9 WebM after review. Respect the latest decision to keep Training and Planning's diagrams in Blender. Claude Doc itself has not been updated in Codex; its offline export and the older sections below include superseded details.

## 1. What this project is

The team is giving a university talk about the paper *Scaling Cross-Embodiment World Models for Dexterous Manipulation* (DexWM; PDF at `docs/scale_embodiment_research_paper.pdf`). The talk's slides are being replaced by a **landing-page website**. The site plays pre-rendered Blender animations (WebM) behind live HTML text while the presenters talk.

- **Time:** 30 minutes at most. Proposed split: 14 min paper story, 10 min demo, 5 min Q&A, 1 min buffer.
- **People:** three presenters share the paper part (A: story and problem, B: the AI method, C: experiments, results and close). One friend runs the 10-minute demo.
- **Characters:** the **Ability Hand** (dark, 6 DoF, 1-DoF fingers) and the **XHand** (white, 12 DoF). They "fight" in a boxing ring over pushing a box, which stands in for the paper's push-box task.
- **Script:** `docs/talk-script.md` is an offline export of the user's Claude Doc. The doc is the source of truth, but parts of it are outdated; see section 4.

## 2. How the user works (follow these)

1. **Build part by part, review in Blender.** Build one scene as a `.blend`. The user opens it, judges it, and sends changes. Only then move on. When they say "good, next", the scene is approved.
2. **Don't render until everything is approved.** No final PNG sequences or WebM yet. Small, low-resolution internal check stills (30–50%, few samples) are fine for your own verification. Keep them out of the project folder.
3. **Jokes are visual only.** No dialogue, no voices, no spoken gimmicks; the presenters narrate in a normal voice. Every scene must carry a paper concept, not just animation.
4. **Never name or allude to the painting** that the opening shot (two hands almost touching) resembles. This applies to file names, object names, comments and captions too. The audience is a Muslim community. Call it "the opening shot".
5. **Gags must be fine to show a professor.** The Round 2 flip-off was pulled for this reason. The user still likes it, so it is kept in `landing/studio/aside/` but unused.
6. **Design language ("three colours"):** one bold primary field, one neutral, and one saturated accent used on about three things. Poster-style heavy condensed capitals. The object sits centred and breaks its frame.
7. **"WebM" means a fixed pipeline:** scripted Blender scene → PNG sequence (resumable, own folder) → VP9 WebM via ffmpeg (`-g 8` if scrubbed; `-pix_fmt yuva420p` for alpha) → `<video muted playsinline>` on the page. Don't use live WebGL for the hero 3D.
8. The user often adds instructions mid-task and sometimes changes things from a separate chat (for example, making the Ability Hand a right hand in Act 2). When you notice such a change, keep it.
9. Keep things moving: make sensible decisions and present results to judge, rather than asking many questions up front.

## 3. Scene status (`landing/studio/`)

| Scene (script §) | Build script → file | Status |
|---|---|---|
| 1.1 Opening shot | `build_hero.py` → `Hero Hands.blend` | Approved (size tweaks may come later). Ability Hand mirrored (left hand). |
| 1.2 Corners | `build_corners.py` → `Corners.blend` | Built. Ask the user whether it is approved. Mirrored like the hero. |
| 2.1 Into the ring | `build_ring.py` → `Ring.blend` (216 frames) | Approved ("good, next"), then changed: the Ability Hand stands on its fingers, it is a right hand, and the XHand's stop moved. Writes `state/ring_2_1_end.json`. |
| 2.2 Round 1 | `build_round1.py` → `Round 1.blend` (arg = number of hops; use 1) | Approved with one hop ("keep one hop.. next"). Writes `state/round1_end.json` and `state/round1_ability_joints.json`. |
| 2.3 Round 2 | `build_round2.py` → `Round 2.blend` (392 frames) | Rebuilt 2026-11-22 with the flick-back ending. **Waiting for the user's review.** |
| 2.4 Proof 1 (the scan) | — | Next to build. |
| Act 3, Act 4 | — | Not started. |

Act 2 scenes chain: each one starts from the previous scene's `state/*.json`. If you rebuild an earlier scene, rebuild the later ones too.

**Both hands are RIGHT hands in Act 2** (`mirror=False` on the Ability Hand in `build_ring.py`, `build_round1.py` and `build_round2.py`). That way the dap and the push-down game in Act 4 are physically possible. The hero and corners scenes stay mirrored.

### Round 2 as built (frames at 24 fps)

- 4–40: the XHand turns on the spot to face the Ability Hand.
- 26–50: the Ability Hand's recorded command sheet (`assets/recorded_command.png`, real Round 1 joint angles) slides over.
- 44–150: **top-down insert camera.** Timeline markers switch cameras, and exposure is keyed to −1.3 for the insert because the white canvas washes out. The XHand leans in and taps the sheet twice (reading), then reaches its four fingers onto the far half and drags them back (100–134). The sheet balls up through a "Ball" shape key.
- 150–186: back to the ring camera. A beat, then the XHand cocks its index against its thumb.
- 187: flick. 201: bonk on the back of the Ability Hand.
- After the bonk: the ball pops up and lands at `REST_AT = (0.118, 0)`, right of the box, so it isn't hidden by the box from the low ring camera. The Ability Hand ducks, flinches away and shakes it off, while the XHand drums its fingers laughing.
- 226–269: the Ability Hand leaps over the ball, turning in the air (`walker.hop`, `legs=CRAWLERS`), and lands facing the XHand with the ball at its index.
- About 281–305: it rears back and wags its index (no, no, no). The XHand laughs again.
- Curl, small rock back, snap at about 322–326 (index 1-DoF sweep, contact found geometrically).
- 340: the ball bonks the laughing XHand. It jolts and sags flat; the ball bounces off past its fingertips. The Ability Hand taps its index twice. Ends at 392.

Known tight spots in Round 2:

- The Ability Hand's wrist clears the right-hand ropes by about 6 mm, at x = 0.34 (the ropes are at x = 0.35).
- Both bounces use high arcs. The script picks the lowest arc that clears each hand.

## 4. Changes since the script (the Claude Doc is out of date here)

- 2.3 no longer has the flip-off or pixelation. The Ability Hand flicks the ball back (see above), and the "laugh" is the XHand drumming its fingers.
- Act 2 now uses two right hands (see section 3).
- 2.1: both hands walk "like Wednesday's hand", on their fingertips. The XHand walks one finger at a time and uses its thumb as a leg; its get-up also uses the thumb. The Ability Hand stands on its four fingers with its thumb tucked.
- 2.2: the Ability Hand crouches and makes one hop with weight and gravity, then pushes the box by **crawling with its four fingers**. Closing the fingers pulls the hand forward; opening them shoves the box.
- Round 2 has a top-down insert for the reading and scrunch beat.
- Production list items for 2.1–2.3 should read "fingertip walk, hop and crawl push, sheet scrunch and flick, flick-back payback".

The Claude Doc hasn't been updated with these. Only edit it if the user asks.

## 5. Next steps

1. Get the user's verdict on `Round 2.blend` and iterate.
2. Build 2.4 Proof 1: the Ability Hand, index out and other fingers closed, slides down page 1 of the real PDF. A highlighter sweeps the line "joint-space actions are embodiment-specific". Render the pages straight from the PDF.
3. Act 3 (particles, displacement actions, DPI-Net, losses, MPC, scaling, "the 67" balance) and Act 4 (Proof 3 with Table I, limitations, dap → push-down game with a red/blue meter → DRAW, handoff). See `docs/talk-script.md` for content and the accuracy guardrails. Never invent numbers the paper only shows as plots.
4. Later: the HTML layer (stats, VS, ROUND labels, the MISMATCH gag, gradients), then final renders and WebM only after everything is approved. The LEAP Hand model is still missing for 3.6 (Allegro and Shadow are in `external/`).

## 6. How to build and check

Blender 5.1.1 runs headless. The machine has an Intel Iris Xe, so keep renders modest (EEVEE).

```
cd "landing/studio"
"E:/programs/blender-5.1.1-windows-x64/blender-5.1.1-windows-x64/blender.exe" -b --factory-startup --python build_round2.py -- "Round 2.blend"
# checks (open the built file, run a checker):
"<blender>" -b "Round 2.blend" --python checks/check_round2.py      # canvas dips, points inside box/ball, closest hand gap
"<blender>" -b "Round 2.blend" --python checks/maxx.py             # how close the Ability Hand gets to the right ropes
"<blender>" -b "Round 2.blend" --python checks/lowpart.py          # which part dips lowest at given frames
"<blender>" -b "Round 2.blend" --python checks/looks.py -- <outdir> <tag> 60,205,250   # 30% EEVEE check stills
```

`check_walk.py` and `check_round1.py` are the same kind of check for 2.1 and 2.2. Some checkers have frame lists hard-coded; edit them as needed. Already accepted and not bugs:

- XHand dips of up to 1.8 mm into the canvas (frames 17–18, 117, 187–194).
- The scrunching fingers and the flicking fingertip touching the ball (frames 132–133, 188).

Run each build, then its checker, and look at a few check stills before telling the user a scene is ready. Clean means nothing inside the box, no hand passing through the ball, canvas dips at most about 1 mm, and hands at least 3 cm apart.

## 7. Code map

- `handlib.py`: hand loading (`assets/hands.json`, GLBs), forward kinematics, `Hand` (rig → inner mirror → parts; `pose`, `place`, `key_frame`, `points()` → numpy world vertices, `lowest()`), scene/camera/light/material helpers, `ease_*`, `save`. glTF↔Blender axes go through `C`.
- `walker.py`: whole-body least-squares walker. Unknowns are palm z, pitch, roll and every leg's joints. Targets are `{leg: (point, xy weight, z weight)}`: `PLANTED = (1, 4)`, `STEPPING = (0.6, 1.5)`. A guard penalises any part going below the canvas, and a dip pass lifts a leg's target when its parts sink.
  - `solve(..., z_weight, pitch_nom, pitch_weight, roll_nom, roll_weight)`. The roll options were added 2026-11-22; the defaults behave as before.
  - `plan_steps` / `gait_targets`: one-leg-at-a-time gait.
  - `hop(...)`: wind-up, hold, push, constant-gravity flight, impact, damped settle. Its `legs=` option (added 2026-11-22) lets it stand on a subset of legs.
  - `ability_walker` and `xhand_walker` set up each hand.
- `ringset.py`: the shared ring.
  - Sizes: R = 0.35, rope heights, posts, red corner back-right and blue back-left, BOX = 0.06.
  - The low 0.5× ultra-wide ring camera: `CAM = (0, −R − 0.01, 0.062)`, lens 14, focus 0.46, f/4. Keep it identical across ring scenes.
  - `ring_scene(...)` makes a new file with the camera, lights, HDRI world and the ring. Also `make_box`, `target_outline`.
- `build_*.py`: one per scene. Each writes its `.blend`; Act 2 scenes also read and write `state/*.json`.

## 8. Technical lessons (things that broke before)

- **Ability fingers are 1-DoF with a coupled distal joint** (q2 = 1.0585·q1 + 0.7235). The standing pose is q1 ≈ 0.45. Curling an index planted on the canvas drives its tip *into* the canvas. A curled or flicking index has to start near q ≈ 0.6 at standing height and sweep toward extension (−0.15), which moves the tip forward and up. Lateral motion (a wag) can only come from rolling the palm; `roll_weight` is low and the ground track rocks sideways.
- **The Ability "palm" part is `thumb_base`**; `Ability base` is the wrist.
- **XHand thumb as a leg:** its two outer joints are nearly collinear, which makes the Jacobian singular. Drive it with (bend, rota1) and r2 = 0, and plant its whole last segment, not the knuckle.
- **Fingertip contact:** solve exact IK on a fixed contact vertex. Level the palm and solve each finger down separately, because the knuckles sit on an arch.
- **Hop "no gravity, no effort"** was fixed with a wind-up, a constant-gravity parabola (g = 3 m/s²), clamped flight pitch (±0.17 rad), a landing deeper than the crouch, and a damped bounce.
- **The box is contact-driven:** it moves only as far as the hand's front shoves it, never backward. The target outline sits at the box's final pose.
- **Paper ball:** the "Ball" shape key is centred on the origin, so `sheet.location` is the ball centre and spinning doesn't orbit it. The script integrates spin from velocity (rolling = distance / R).
- **Staging:** the box hides anything behind it below about 6 cm from the low camera. Keep key action at |x| > about 0.08 when it is behind the box. Keep hands inside x < 0.34 to stay clear of the ropes.
- **Tooling:**
  - Bash heredocs with quotes break easily; write patch scripts to a temp file instead.
  - `o.data.vertices[::n]` fails; use `list(o.data.vertices)[::n]`.
  - In Blender 5, `action.fcurves` may not exist (layered actions), so guard it.
  - Compositor trees go through `scene.compositing_node_group`.

## 9. Finding things with Graphify (saves tokens)

A knowledge graph of the whole project already exists in `graphify-out/` at the project root: 1,463 nodes, 74 labelled communities. Query it before grepping or reading whole files:

```
graphify query "how does the walker plant fingertips"      # BFS context for a question
graphify explain "Walker"                                  # a node and its neighbours
graphify path "build_round2.py" "hop()"                    # how two things connect
graphify update .                                          # refresh after code edits (no LLM, free)
```

`graphify-out/GRAPH_REPORT.md` has the community list (for example "Round 2 Scene", "Hand Walker Posing", "Ring Set Geometry", "Blender Hand Library"). If `graphify` isn't on PATH, use the interpreter path stored in `graphify-out/.graphify_python` with `-m graphify`. After editing code, run `graphify update .` so the graph stays current.

## 10. Other folders (context only)

- `presentation/`: the old ChatGPT-made deck, being replaced. Don't build on it.
- `paper-flight/`: a separate motion study, parked for a future project. Don't fold it in. It has its own `HANDOFF.md`.
- `external/`: a friend's DexWM reproduction repo (the source of the paper's code concepts and the Allegro and Shadow hand models).


