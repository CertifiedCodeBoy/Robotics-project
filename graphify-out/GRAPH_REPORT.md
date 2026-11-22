# Graph Report - Robotics project  (2026-11-22)

## Corpus Check
- 125 files · ~131,207 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 155 file(s) not represented in the graph (top: .obj 32, .stl 25, .blend 20)
- WARNING: 155 of 344 files seen (45%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1657 nodes · 3313 edges · 85 communities (71 shown, 14 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 233 edges (avg confidence: 0.87)
- Token cost: 896,123 input · 0 output

## Community Hubs (Navigation)
- build_story3d_data.py
- build_scene.py
- DexWM Story Page Data
- DexWM Reproduction
- numpy
- Paper Related Work
- Site Film Engine
- train.py
- hand_fk.py
- world.ts
- DPINet
- clamp
- Ring Scene Build
- DexWM landing talk — handoff
- Blender Hand Library
- Can One Hand Teach Another? — Talk Script
- Site Screenshots Story
- Deck Builder Script
- story.js
- Walker
- .constructor
- Round 2 Scene
- .update
- Presentation Slides
- torch
- package.json
- Paper Flight Prep Utilities
- SAPIEN Hand Agents
- Hand Baking & Showcase
- Home Page Scroll Story
- Site TypeScript Config
- DexPushBoxEnv
- Paper Action Representations
- Corners Scene
- Hand
- model_demo.py
- Paper Flight Assets
- init
- build_67.py
- Figures: Hands & Planning
- Round 1 Scene
- Paper Embodiments & Scaling
- Env Particle Accessors
- Hand Renders & ORM Textures
- build_round2_bird.py
- Figures: Clay & Outcomes
- EpisodeRecorder
- SceneCanvas.tsx
- Contours
- math
- MPC Config
- Box Particle Sampling
- Task Config
- Paper GNN World Model
- Model Config
- Training Config
- StoryWorld
- build_planning_push.py
- Robotics Research Talk
- Colab Bundle Builder
- build_proof3.py
- build_lineup.py
- hand_fk.py
- Paper Perception Pipeline
- Data Collection Config
- Loss Curve Figure
- Graph Radius Config
- Wrapped
- build_scale_asset.py
- bl.py
- samples
- MjHand
- Leap Hand Description (MJCF)
- Paper Flight Motion Study
- scripts
- showcase.py
- layout.tsx
- GLBoundary
- FilmCanvas.tsx
- json
- Agent instructions — Robotics project (DexWM talk)

## God Nodes (most connected - your core abstractions)
1. `Scaling Cross-Embodiment World Models for Dexterous Manipulation` - 78 edges
2. `HandFK` - 45 edges
3. `clamp()` - 33 edges
4. `StoryWorld` - 28 edges
5. `DPINet` - 28 edges
6. `Film` - 27 edges
7. `DexPushBoxEnv` - 23 edges
8. `emd_distance()` - 23 edges
9. `chamfer_distance()` - 21 edges
10. `ss()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `7. Code map` --references--> `save()`  [INFERRED]
  landing/HANDOFF.md → landing/studio/handlib.py
- `Headline: Can one hand teach another?` --semantically_similar_to--> `Headline: Can one hand learn from another?`  [INFERRED] [semantically similar]
  presentation/Preview.jpg → paper-flight/presentation/Opening preview.jpg
- `Ability hand ORM texture atlas (landing studio)` --semantically_similar_to--> `Ability hand ORM texture atlas (site HD)`  [INFERRED] [semantically similar]
  landing/studio/assets/ability_orm.webp → external/dexwm-cross-embodiment/dexwm-site/public/film/hd/ability_orm.webp
- `XHand ORM texture atlas (landing studio)` --semantically_similar_to--> `XHand ORM texture atlas (site HD)`  [INFERRED] [semantically similar]
  landing/studio/assets/xhand_orm.webp → external/dexwm-cross-embodiment/dexwm-site/public/film/hd/xhand_orm.webp
- `Round 2 as built (frames at 24 fps)` --references--> `hop()`  [INFERRED]
  landing/HANDOFF.md → landing/studio/walker.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Hands sharing one particle world model** — external_dexwm_cross_embodiment_readme_ability_hand, external_dexwm_cross_embodiment_readme_xhand, external_dexwm_cross_embodiment_readme_allegro_hand, external_dexwm_cross_embodiment_readme_shared_50_point_hand_representation, external_dexwm_cross_embodiment_readme_dpi_net [EXTRACTED 1.00]
- **Simulation embodiment scaling study (Q1)** — docs_scale_embodiment_research_paper_embodiment_scaling_law, docs_scale_embodiment_research_paper_zero_shot_embodiment_transfer, docs_scale_embodiment_research_paper_graph_density_effect_on_scaling, docs_scale_embodiment_research_paper_point_transformer, docs_scale_embodiment_research_paper_mean_squared_error [EXTRACTED 1.00]
- **Particle-space world model + FK-based MPC control pipeline** — docs_scale_embodiment_research_paper_unified_particle_based_state_and_action_space, docs_scale_embodiment_research_paper_end_effector_particle_displacement_field_action, docs_scale_embodiment_research_paper_forward_kinematics_action_mapping, docs_scale_embodiment_research_paper_dpi_net, docs_scale_embodiment_research_paper_sampling_based_model_predictive_control [EXTRACTED 1.00]
- **Real-world co-trained deployment on Ability Hand and XHand (Q2/Q3)** — docs_scale_embodiment_research_paper_sim_real_co_training, docs_scale_embodiment_research_paper_real_world_deployment_results, docs_scale_embodiment_research_paper_ability_hand, docs_scale_embodiment_research_paper_xhand, docs_scale_embodiment_research_paper_plasticine_reshaping, docs_scale_embodiment_research_paper_human_only_training_baseline [EXTRACTED 1.00]
- **Scroll-driven chapter render pipeline** — external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_scroll_conductor, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_frame_render_loop, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_handpose_chapter_hand_state, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_boxstate_chapter_box_state, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_predstate_model_box_state, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_per_chapter_camera_keys [EXTRACTED 1.00]
- **Points to graph to rollout to MPC narrative** — external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_point_based_embodiment_representation, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_contact_graph_message_passing, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_rigid_box_motion_output, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_open_loop_multi_step_rollout, external_dexwm_cross_embodiment_dexwm_repro_scripts_story_story_template_mpc_planning_by_imagination [EXTRACTED 1.00]
- **DexWM collect-train-plan pipeline** — external_dexwm_cross_embodiment_dexwm_repro_data_collection_collect_push_box, external_dexwm_cross_embodiment_dexwm_repro_models_dpi_net, external_dexwm_cross_embodiment_dexwm_repro_models_graph_builder, external_dexwm_cross_embodiment_dexwm_repro_train, external_dexwm_cross_embodiment_dexwm_repro_planning_mpc_planner, external_dexwm_cross_embodiment_dexwm_repro_eval_mpc [EXTRACTED 1.00]
- **Report sections: overview, training, planning** — external_dexwm_cross_embodiment_docs_screenshots_07_report_overview_image, external_dexwm_cross_embodiment_docs_screenshots_08_report_training_image, external_dexwm_cross_embodiment_docs_screenshots_09_report_planning_image [EXTRACTED 1.00]
- **Manipulation primitive candidate set** — presentation_source_figures_candidates_fingers_pinch, presentation_source_figures_candidates_thumb_pinch, presentation_source_figures_candidates_palm_press [EXTRACTED 1.00]
- **DexWM presentation surfaces** — external_dexwm_cross_embodiment_readme_dexwm_site_interactive_3d_showcase, presentation_index_dexwm_browser_slide_viewer, paper_flight_presentation_index_paper_flight_scroll_story_page, presentation_readme_dexwm_futuristic_research_presentation_pptx [INFERRED 0.75]
- **Embedded result data feeding the page** — external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_story3d_embedded_dataset, external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_training_history_80_epochs_best_54, external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_per_hand_one_step_mse_vs_static_baseline, external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_closed_loop_results_imagine_vs_mpc, external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_fresh_held_out_rollout_metrics, external_dexwm_cross_embodiment_dexwm_repro_outputs_dexwm_story_loss_chart_svg_train_vs_held_out_log_scale [INFERRED 0.85]
- **Landing page story: hands, point cloud, graph training, MPC, unseen hand, finale** — external_dexwm_cross_embodiment_docs_screenshots_01_hero_hands_image, external_dexwm_cross_embodiment_docs_screenshots_02_point_cloud_dissolve_image, external_dexwm_cross_embodiment_docs_screenshots_03_graph_training_image, external_dexwm_cross_embodiment_docs_screenshots_04_mpc_planning_image, external_dexwm_cross_embodiment_docs_screenshots_05_unseen_allegro_mpc_image, external_dexwm_cross_embodiment_docs_screenshots_06_three_hands_finale_image [INFERRED 0.85]
- **Pipeline: point cloud to graph dynamics to MPC** — external_dexwm_cross_embodiment_docs_screenshots_02_point_cloud_dissolve_point_cloud_representation, external_dexwm_cross_embodiment_docs_screenshots_03_graph_training_graph_dynamics_model, external_dexwm_cross_embodiment_docs_screenshots_04_mpc_planning_mpc_box_pushing [INFERRED 0.85]
- **Paper-flight zoom: page to macro to fibers** — paper_flight_presentation_assets_page_image, paper_flight_presentation_assets_macro_image, paper_flight_presentation_assets_fibers_image [INFERRED 0.85]
- **Empirical evidence slides (sim generalization, real hardware, qualitative)** — presentation_assets_slide_5_image, presentation_assets_slide_6_image, presentation_assets_slide_7_image [INFERRED 0.85]
- **Method: particle representation driving MPC over a shared world model** — presentation_assets_slide_3_particle_action_space, presentation_assets_slide_4_model_predictive_control, presentation_assets_slide_1_cross_embodiment_world_model [INFERRED 0.85]
- **Hand particles + object particles -> predicted outcomes** — presentation_source_figures_particles_image, presentation_source_figures_object_image, presentation_source_figures_outcomes_image [INFERRED 0.85]
- **Real-world dexterous clay manipulation** — presentation_source_figures_contact_image, presentation_source_figures_cover_image, presentation_source_figures_contact_deformable_object [INFERRED 0.85]
- **Talk arc: problem, shared representation, control, evidence, demo, takeaway** — presentation_assets_slide_1_image, presentation_assets_slide_2_image, presentation_assets_slide_3_image, presentation_assets_slide_4_image, presentation_assets_slide_5_image, presentation_assets_slide_6_image, presentation_assets_slide_7_image, presentation_assets_slide_8_image, presentation_assets_slide_9_image [INFERRED 0.95]

## Communities (85 total, 14 thin omitted)

### Community 0 - "build_story3d_data.py"
Cohesion: 0.10
Nodes (15): HandFK, open_fk(), actuated_joint_links(), contact_frame(), finger_q(), fk_links(), hero_frame(), lane_fit() (+7 more)

### Community 1 - "build_scene.py"
Cohesion: 0.23
Nodes (6): at_key(), grid(), label(), obj(), softbox(), visible_after()

### Community 2 - "DexWM Story Page Data"
Cohesion: 0.06
Nodes (56): Ability Hand data (12 links, 6 DOF), Canonical box points (100), Closed-loop results: imagine vs MPC, DexWM Story Page (rendered), Fresh held-out rollout metrics, Hand link meshes (mesh_b64), Loss chart SVG (train vs held-out, log scale), model_demo_3d.html 3D viewer link (+48 more)

### Community 3 - "DexWM Reproduction"
Cohesion: 0.06
Nodes (42): Ability Hand URDF License, dex_urdf Modifications, psyonicinc ability-hand-api URDF, Allegro Unseen MPC 3D Viewer, Dexterous Hands 3D Viewer, Three.js r128 OrbitControls Viewer Template, World Model in Action 3D Viewer, Model-Believed vs Real Cost Gap (+34 more)

### Community 4 - "numpy"
Cohesion: 0.05
Nodes (37): farthest_point_sampling_np(), _parse_urdf_visuals_and_limits(), _rpy_to_matrix(), acc(), centroid(), main(), rpy(), xhand_frame() (+29 more)

### Community 5 - "Paper Related Work"
Cohesion: 0.04
Nodes (50): A Review of Learning-Based Dynamics Models for Robotic Manipulation, AdaptiGraph, AnyDexGrasp, Bo Ai, CAGE, Contact-Invariant Optimization, Contact Trust Region, DexDeform (+42 more)

### Community 6 - "Site Film Engine"
Cohesion: 0.04
Nodes (56): Cam, CAMERAS, E1, easeOut(), FAN, FAN_BEST, FP0, FP1 (+48 more)

### Community 7 - "train.py"
Cohesion: 0.12
Nodes (7): main(), ParticleRolloutDataset, evaluate(), main(), resolve_datasets(), set_seed(), train_world_model()

### Community 8 - "hand_fk.py"
Cohesion: 0.11
Nodes (8): eval_closed_loop(), k_goal_str(), main(), MPCCandidateResult, SamplingMPCPlanner, _wrap_angle(), save_episode(), render_particle_animation()

### Community 9 - "world.ts"
Cohesion: 0.08
Nodes (24): setText(), HandData, AMBER, coveGeometry(), decodeTrack(), DIM, Graph, HANDS (+16 more)

### Community 10 - "DPINet"
Cohesion: 0.09
Nodes (13): build_mlp(), DPINet, euler_to_rot_matrix(), WorldModelConfig, build_radius_graph_batched(), 4 cm Contact Graph, dexwm_colab.ipynb, DexWM Small Cross-Embodiment World Model (+5 more)

### Community 11 - "clamp"
Cohesion: 0.11
Nodes (27): metadata, Report(), LossChart(), pow(), DATA, geometries(), MODELS, SceneCanvas() (+19 more)

### Community 12 - "Ring Scene Build"
Cohesion: 0.12
Nodes (20): all_points(), finger_joints(), foot_local(), lowest_tip(), pad_at(), part_points(), rest_curl(), tip_low() (+12 more)

### Community 13 - "DexWM landing talk — handoff"
Cohesion: 0.08
Nodes (21): 10. Other folders (context only), 1. What this project is, 2. How the user works (follow these), 3.6 Six Hands (Claude, 2026-11-22) — approved ("looks good continue"), 3.7 The 67 (Claude, 2026-11-22, revised) — awaiting review, 3. Scene status (`landing/studio/`), 4. Changes since the script (the Claude Doc is out of date here), 5. Next steps (+13 more)

### Community 14 - "Blender Hand Library"
Cohesion: 0.08
Nodes (16): ability_coupled(), ability_fingers(), about(), area_light(), basis(), camera(), collection(), flat_material() (+8 more)

### Community 15 - "Can One Hand Teach Another? — Talk Script"
Cohesion: 0.07
Nodes (26): 1.1 Opening shot (0:00 to 0:30), 1.2 The corners (0:30 to 1:30), 2.1 Into the ring (1:30 to 1:50), 2.2 Round 1: the Ability Hand (1:50 to 2:40), 2.3 Round 2: the XHand (2:40 to 3:20), 2.4 Proof 1: the scan (3:20 to 4:00), 3.1 Share the physics (4:00 to 5:00, Presenter A), 3.2 Share the action, and Proof 2 (5:00 to 6:15, Presenter B) (+18 more)

### Community 16 - "Site Screenshots Story"
Cohesion: 0.13
Nodes (26): Ability Hand, Hero: Ability Hand and XHand reaching, Scroll-driven 3D landing page, XHand, Hands dissolving into point clouds, Point-cloud / particle representation, Graph-based particle dynamics model, Particle graph with training loss curve (+18 more)

### Community 17 - "Deck Builder Script"
Cohesion: 0.09
Nodes (19): C, candidatePath, connector(), deck, footer(), label(), noLine, notes (+11 more)

### Community 18 - "story.js"
Cohesion: 0.29
Nodes (11): boot(), chapter(), drawFlatInk(), fallback(), go(), paint(), pause(), play() (+3 more)

### Community 19 - "Walker"
Cohesion: 0.18
Nodes (5): ability_walker(), joints(), body_matrix(), Walker, xhand_walker()

### Community 20 - ".constructor"
Cohesion: 0.09
Nodes (11): FatLines, glowTexture(), Grains, lerpMatrix(), poolTexture(), pose7(), Rig, surfaceNoise() (+3 more)

### Community 21 - "Round 2 Scene"
Cohesion: 0.11
Nodes (13): clamp01(), a_body(), arc(), clear_arc(), fwd(), hand_pts(), laugh(), lerp_track() (+5 more)

### Community 22 - ".update"
Cohesion: 0.15
Nodes (8): cameraAt(), easeInOut(), easeOutExpo(), Film, V(), clamp(), lerp(), ss()

### Community 23 - "Presentation Slides"
Cohesion: 0.12
Nodes (22): Cross-embodiment world model, Slide 1: Can one hand teach another? (title), Ability Hand (6 DoF), Embodiment-specific joint command spaces (DoF mismatch), Slide 2: Different hands speak different action languages, XHand (12 DoF), Slide 3: One shared geometric language, Particle-based state and action space (+14 more)

### Community 24 - "torch"
Cohesion: 0.12
Nodes (13): collect_hand_trajectories(), main(), build_push_qpos_batch(), compute_box_approach_xy(), compute_box_approach_xy_batch(), compute_fingertip_offset_xy(), FingerPostureConfig, sample_finger_postures() (+5 more)

### Community 25 - "package.json"
Cohesion: 0.13
Nodes (19): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.4.6, @types/node@^20, @types/react@^19, @types/react-dom@^19, @types/three@^0.187.0 (+11 more)

### Community 26 - "Paper Flight Prep Utilities"
Cohesion: 0.17
Nodes (4): fiber_tile(), landscape_fall(), page_assets(), figure()

### Community 27 - "SAPIEN Hand Agents"
Cohesion: 0.16
Nodes (5): HandSpecConfig, FloatingAbilityHandRight, FloatingAllegroRight, FloatingTwoHandBase, FloatingXHandRight

### Community 28 - "Hand Baking & Showcase"
Cohesion: 0.08
Nodes (4): reveal(), sample_surface(), entrance(), load_scene()

### Community 29 - "Home Page Scroll Story"
Cohesion: 0.18
Nodes (15): Home(), easeInOut(), FilmCanvas, ScrollStory(), STOPS, webglAvailable(), sceneIndex(), SCENES (+7 more)

### Community 30 - "Site TypeScript Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 32 - "Paper Action Representations"
Cohesion: 0.15
Nodes (13): Chamfer Distance, Earth Movers Distance, FingersPinch, GRASP Taxonomy of Human Grasp Types, Human Hand, Human-Only Training Baseline, PalmPress, Plasticine Reshaping (+5 more)

### Community 33 - "Corners Scene"
Cohesion: 0.15
Nodes (10): ability_frame(), add_obj(), arena_lights(), corner_scene(), level(), measure(), relink(), ring_corner() (+2 more)

### Community 34 - "Hand"
Cohesion: 0.12
Nodes (4): fk(), Hand, material(), upright()

### Community 35 - "model_demo.py"
Cohesion: 0.18
Nodes (10): _flat(), main(), run_hand(), capture(), model_step(), build_viewer_from_dir(), fit_rigid_pose(), hand_mesh_payload() (+2 more)

### Community 36 - "Paper Flight Assets"
Cohesion: 0.15
Nodes (17): Paper fibers texture, Macro paper texture with vignette, arXiv:2511.01177v3, Cross-embodiment learning, Embodiment scaling and sim+real co-training findings, Graph-based world model with model-predictive control, DexWM paper first page render, Scaling Cross-Embodiment World Models for Dexterous Manipulation (+9 more)

### Community 37 - "init"
Cohesion: 0.24
Nodes (4): init(), photo(), upload(), sample()

### Community 38 - "build_67.py"
Cohesion: 0.14
Nodes (4): beam_state(), ease(), pile(), seesaw()

### Community 39 - "Figures: Hands & Planning"
Cohesion: 0.13
Nodes (16): Ability Hand (carbon-fibre prosthetic-style dexterous hand), Ability Hand on robot arm (hardware photo), White 7-DoF collaborative robot arm, Candidate action sampling / planning over primitives, Fingers Pinch, Candidate manipulation primitives (Fingers Pinch, Thumb Pinch, Palm Press), Palm Press, Thumb Pinch (+8 more)

### Community 40 - "Round 1 Scene"
Cohesion: 0.20
Nodes (8): box_matrix(), box_pose(), gap_to_box(), low_ground(), planted(), push_ground(), record(), stand_until()

### Community 41 - "Paper Embodiments & Scaling"
Cohesion: 0.21
Nodes (11): Ability Hand, Allegro Hand, D(R,O) Grasp, LEAP Hand, Mean Squared Error, PointWorld, Shadow Hand, Shadow Hand without Forearm (+3 more)

### Community 43 - "Hand Renders & ORM Textures"
Cohesion: 0.21
Nodes (14): Blender Cycles rendering, Cross-embodiment dexterous hands, Three robot hands Cycles render, Ability Hand, Ability hand ORM texture atlas (site HD), Allegro Hand, Allegro hand ORM texture atlas (site HD), ORM texture (occlusion/roughness/metallic) (+6 more)

### Community 44 - "build_round2_bird.py"
Cohesion: 0.09
Nodes (17): 7. Code map, fwd(), lerp_track(), pixelate_bird(), turn_track(), wrap(), build_ring(), cylinder() (+9 more)

### Community 45 - "Figures: Clay & Outcomes"
Cohesion: 0.16
Nodes (14): Deformable Clay Object, Object Point Cloud (red clay particles), Predicted Outcomes: hand particles pressing object (blue hand, red object, purple motion arrows), World-Model Outcome Prediction / Action Sampling, Hand Particle Representation (blue point cloud), Particle-based Hand/Object Representation, Error decreasing with more training embodiments/data (1 to 6*), Shadow Hand Pushing Results Plot (log-scale error vs setting 1-6*) (+6 more)

### Community 47 - "SceneCanvas.tsx"
Cohesion: 0.15
Nodes (13): dependencies, react@19.3.0, react-dom@19.3.0, @react-three/drei@^10.7.9, @react-three/fiber@^9.8.2, @react-three/postprocessing@^3.2.2, three@^0.187.0, react (+5 more)

### Community 49 - "math"
Cohesion: 0.19
Nodes (7): dot(), norm(), plan(), stroke(), ability_degrees(), foot_target(), gait_targets()

### Community 50 - "MPC Config"
Cohesion: 0.17
Nodes (12): cd, emd, mpc, cost_weights, elite_frac, exec_steps, horizon, max_plan_cycles (+4 more)

### Community 52 - "Task Config"
Cohesion: 0.18
Nodes (11): task, box_density, box_dynamic_friction, box_half_size, box_static_friction, control_freq, hands, name (+3 more)

### Community 53 - "Paper GNN World Model"
Cohesion: 0.20
Nodes (5): DPI-Net, Graph Neural Network World Model, Particle-Based World Model from Human for Dexterous Manipulation, Point Transformer, RoboCraft

### Community 54 - "Model Config"
Cohesion: 0.20
Nodes (10): model, euler_angle_bound, has_rigid_motion, hidden_size, n_layers, non_rigid_scale, prop_steps, rigid_only (+2 more)

### Community 55 - "Training Config"
Cohesion: 0.20
Nodes (10): training, batch_size, epochs, grad_clip, loss_type, lr, rollout_steps, seed (+2 more)

### Community 56 - "StoryWorld"
Cohesion: 0.17
Nodes (8): local(), HandName, blendState(), HandRig, HandState, Pose, sampleTrack(), StoryWorld

### Community 57 - "build_planning_push.py"
Cohesion: 0.36
Nodes (6): appear(), dot(), draw_path(), fan(), footprint(), step_poses()

### Community 58 - "Robotics Research Talk"
Cohesion: 0.36
Nodes (8): Scaling Cross-Embodiment World Models for Dexterous Manipulation, Ambient Particle Field, DexWM Browser Slide Viewer, slides.js talk data, DexWM Futuristic Research Presentation.pptx, Robotics Research Talk, source/build.mjs, Two-Hand Box Comparison Demo

### Community 60 - "build_proof3.py"
Cohesion: 0.24
Nodes (7): animate(), capsule(), direction(), orient_for(), point(), shader_math(), smooth()

### Community 61 - "build_lineup.py"
Cohesion: 0.17
Nodes (10): breathe(), dashed(), key_energy(), light_on(), mj_relax(), pose_at(), poly(), show() (+2 more)

### Community 62 - "hand_fk.py"
Cohesion: 0.12
Nodes (13): measure_error(), cost(), chamfer_distance(), emd_distance(), mse_distance(), position_loss(), _solve_lap_single(), main() (+5 more)

### Community 63 - "Paper Perception Pipeline"
Cohesion: 0.33
Nodes (4): FoundationPose, Intel RealSense Cameras, POEM-v2, Poisson Surface Reconstruction

### Community 64 - "Data Collection Config"
Cohesion: 0.33
Nodes (6): data_collection, action_noise_std, action_step_size, num_trajectories_per_hand, steps_per_trajectory, z_push_clearance

### Community 65 - "Loss Curve Figure"
Cohesion: 0.40
Nodes (5): cotrain_both training configuration, DPI-Net world model, DPI-Net world model loss curve (cotrain_both), push_box task, Validation loss plateau (overfitting gap)

### Community 66 - "Graph Radius Config"
Cohesion: 0.40
Nodes (4): graph, max_num_neighbors, r_inner, r_outer

### Community 68 - "build_scale_asset.py"
Cohesion: 0.12
Nodes (5): bake_with(), join(), pegasus(), split(), step()

### Community 70 - "samples"
Cohesion: 0.67
Nodes (3): samples(), tangent(), val()

### Community 75 - "MjHand"
Cohesion: 0.19
Nodes (5): MjHand, attrs(), body(), walk(), _vec()

### Community 76 - "Leap Hand Description (MJCF)"
Cohesion: 0.20
Nodes (9): Both Hands, Changelog, Leap Hand Description (MJCF), Left Hand, License, Overview, Publications, Right Hand (+1 more)

### Community 77 - "Paper Flight Motion Study"
Cohesion: 0.18
Nodes (6): Can one hand learn from another? Opening Question, Paper Flight.blend, Paper Flight Motion Study, paperstory:end Event, Four Chapter Navigation, Paper Flight Scroll Story Page

### Community 78 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 83 - "layout.tsx"
Cohesion: 0.20
Nodes (6): metadata, sans, viewport, nextConfig, next@16.4.6, next

### Community 85 - "FilmCanvas.tsx"
Cohesion: 0.39
Nodes (7): FilmCanvas(), geometries(), Lights(), MODELS, SURFACES, World(), shownTime()

### Community 86 - "json"
Cohesion: 0.11
Nodes (12): allegro_assets(), export_glb(), hand_assets(), main(), material(), training_pushes(), urdf_tree(), add() (+4 more)

### Community 87 - "Agent instructions — Robotics project (DexWM talk)"
Cohesion: 0.50
Nodes (3): Agent instructions — Robotics project (DexWM talk), Non-negotiables, Use the knowledge graph before searching

## Ambiguous Edges - Review These
- `Scaling Cross-Embodiment World Models for Dexterous Manipulation` → `DexWM`  [AMBIGUOUS]
  docs/scale_embodiment_research_paper.pdf · relation: references

## Knowledge Gaps
- **92 isolated node(s):** `dexwm_colab.ipynb`, `Generalisation to unseen embodiment`, `MPC planning results (73% / 78% reduction)`, `Optical Breadboard Studio Bench`, `Per-chapter camera keys` (+87 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 667 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DexWM Presentation Site` connect `DexWM Reproduction` to `Home Page Scroll Story`, `numpy`, `FilmCanvas.tsx`, `json`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `HandFK` (e.g. with `DexPushBoxEnv` and `SamplingMPCPlanner`) actually correct?**
  _`HandFK` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dexwm_colab.ipynb`, `Generalisation to unseen embodiment`, `MPC planning results (73% / 78% reduction)` to the rest of the system?**
  _92 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `build_story3d_data.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10121951219512196 - nodes in this community are weakly interconnected._
- **Why does `DexWM Small Cross-Embodiment World Model` connect `DPINet` to `Graph Radius Config`, `model_demo.py`, `DexWM Reproduction`, `train.py`, `hand_fk.py`, `json`, `torch`, `Robotics Research Talk`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `DexWM Story Page Data` be split into smaller, more focused modules?**
  _Cohesion score 0.06271186440677966 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Scaling Cross-Embodiment World Models for Dexterous Manipulation` and `DexWM`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._