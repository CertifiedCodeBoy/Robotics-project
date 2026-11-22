# Agent instructions — Robotics project (DexWM talk)

**Start here:** read `landing/HANDOFF.md` first. It holds the full state, the user's preferences, scene status, build and check commands, and technical lessons. The talk script is in `docs/talk-script.md`.

## Use the knowledge graph before searching

`graphify-out/` holds a prebuilt Graphify knowledge graph of this whole project. To save tokens and context, query it instead of grepping or reading whole files:

- `graphify query "<question>" --budget 1500`: context for a question
- `graphify explain "<symbol>"`: a node, where it lives (file and line) and its neighbours
- `graphify path "<A>" "<B>"`: how two things connect
- `graphify update .`: run after you edit code (AST only, free, no API key)

Read only the lines the graph points to. `graphify-out/GRAPH_REPORT.md` lists the 74 communities. If `graphify` isn't on PATH, use `"$(cat graphify-out/.graphify_python)" -m graphify ...`.

## Non-negotiables

- Work part by part. Build a scene as a `.blend` (in `landing/studio/`) for the user to review in Blender, and wait for their verdict before moving on.
- No final renders or WebM until the user approves everything. Small low-res check stills are fine, kept out of the project folder.
- Jokes are visual only: no dialogue or voices. Every gag must be fine to show a professor; no rude gestures.
- Never name or allude to the painting that the opening shot (two hands almost touching) resembles, anywhere, including code comments and object names.
- In Act 2 both hands are right hands (`mirror=False` for the Ability Hand). Keep it that way.
- Never invent paper numbers. Values shown only in plots stay qualitative.
- `presentation/` (the old deck) and `paper-flight/` (a parked side project) are not part of this work.

Blender: `E:/programs/blender-5.1.1-windows-x64/blender-5.1.1-windows-x64/blender.exe`, run headless with `-b --factory-startup --python <script> -- "<out>.blend"` from `landing/studio/`.
