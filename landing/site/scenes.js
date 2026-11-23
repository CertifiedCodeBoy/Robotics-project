/* The talk, scene by scene. Edit text and timings here; app.js does the rest.
   video: file in media/ (written by landing/render/render_all.py). Missing -> a placeholder runs on the same clock.
   frames: length at 24 fps (used when the video is missing, and for the end hold).
   field: page colour behind the video (shows through transparent renders).
   delay: seconds of text before the video starts (cue times may be negative = during the delay).
   back: put the text BEHIND the video (only for transparent renders, so the hands pass in front of it).
   cues: [startSec, endSec|null, html, class]. Times are seconds into the video (frame / 24).
   Numbers below are from the paper (see docs/talk-script.md "Accuracy guardrails"). */
const F = (frame) => (frame - 1) / 24;

window.TALK = [
  { id: "hero", act: "Act 1", who: "A", title: "Opening shot", video: "01-hero.webm", frames: 168, field: "cobalt", back: true, delay: 3.5,
    cues: [
      [-3.3, null, `<h1 class="mega type">CAN ONE HAND<br>TEACH ANOTHER?</h1>`, "center"],
      [-1.6, null, `<p class="paper"><b>Scaling Cross-Embodiment World Models for Dexterous Manipulation</b><br>Zihao He, Bo Ai and colleagues · UC San Diego, Shanghai Jiao Tong, Stanford, Harvard</p>`, "bottom"],
    ] },
  { id: "corners", act: "Act 1", who: "A", title: "The corners", video: "02-corners.webm", frames: 144, field: "arena",
    cues: [
      [F(1), null, `<div class="tape-names"><span class="chrome cool">XHAND</span><span class="match-vs">VS</span><span class="chrome warm">ABILITY HAND</span></div>`, "top tape-top"],
      [F(14), null, `<div class="tape-row"><span class="val cool">ROBOT ERA</span><span class="plate">MAKER</span><span class="val warm">PSYONIC</span></div>`, "tape r1"],
      [F(26), null, `<div class="tape-row"><span class="val cool">12</span><span class="plate">DOF</span><span class="val warm">6</span></div>`, "tape r2"],
      [F(38), null, `<div class="tape-row"><span class="val cool">3</span><span class="plate">THUMB DOF</span><span class="val warm">2</span></div>`, "tape r3"],
      [F(50), null, `<div class="tape-row"><span class="val cool">BLUE</span><span class="plate">CORNER</span><span class="val warm">RED</span></div>`, "tape r4"],
      [F(1), null, `<div class="ticker"><span>DEXWM · ONE WORLD MODEL, TWO BODIES · CAN ONE HAND TEACH ANOTHER? · THE PAPER TESTS BOTH ON REAL ROBOTS · TONIGHT: PUSH THE BOX · DEXWM · ONE WORLD MODEL, TWO BODIES · CAN ONE HAND TEACH ANOTHER? · THE PAPER TESTS BOTH ON REAL ROBOTS · TONIGHT: PUSH THE BOX ·</span></div>`, "ticker-wrap"],
    ] },
  { id: "ring", act: "Act 2", who: "A", title: "Into the ring", video: "03-ring.webm", frames: 216, field: "ring",
    cues: [[F(120), null, `<div class="chip">THE TASK · PUSH THE BOX TO ITS TARGET</div>`, "top"]] },
  { id: "round1", act: "Act 2", who: "A", title: "Round 1", video: "04-round1.webm", frames: 223, field: "ring",
    cues: [
      [F(1), F(60), `<div class="round">ROUND 1</div>`, "center"],
      [F(70), null, `<div class="chip">ITS ACTION = <b>6</b> JOINT ANGLES</div>`, "top"],
    ] },
  { id: "round2", act: "Act 2", who: "A", title: "Round 2", video: "05-round2.webm", frames: 392, field: "ring",
    cues: [
      [F(1), F(40), `<div class="round">ROUND 2</div>`, "center"],
      [F(60), F(150), `<div class="chip">12 JOINTS · 6 NUMBERS PER STEP</div>`, "top"],
      [F(110), F(150), `<div class="stamp">MISMATCH</div>`, "center"],
    ] },
  { id: "proof1", act: "Act 2", who: "A", title: "Proof 1", video: "06-proof1.webm", frames: 295, field: "ring",
    cues: [[F(1), F(60), `<div class="chip red">PROOF 1 · PAGE 1</div>`, "top"]] },
  { id: "particles", act: "Act 3", who: "A", title: "Share the physics", video: "07-particles.webm", frames: 192, field: "ring",
    cues: [
      [F(36), null, `<div class="count"><b>50</b> points per hand</div>`, "left"],
      [F(70), null, `<div class="count"><b>100</b> points on the box</div>`, "right"],
      [F(114), null, `<div class="chip">ONE SHARED STATE: PARTICLES</div>`, "top"],
    ] },
  { id: "action", act: "Act 3", who: "B", title: "Action, prediction, proof 2", video: "08-action-prediction.webm", frames: 856, field: "neutral",
    cues: [
      [F(20), F(178), `<div class="chip">ACTION = PARTICLE DISPLACEMENT</div>`, "top"],
      [F(200), F(240), `<div class="chip red">PROOF 2 · LOOK</div>`, "top"],
      [F(655), null, `<div class="chip">DPI-NET · NEIGHBOURS WITHIN <b>4 cm</b></div>`, "top"],
    ] },
  { id: "training", act: "Act 3", who: "B", title: "Training and planning", video: "09-training-planning.webm", frames: 882, field: "neutral",
    cues: [
      [F(12), F(112), `<div class="chip">KNOWN PAIRS → MSE</div>`, "top"],
      [F(112), F(208), `<div class="chip">UNPAIRED POINTS → CHAMFER + EMD</div>`, "top"],
      [F(208), F(403), `<div class="chip">PLAN: <b>500</b> SAMPLES · HORIZON <b>4</b> · <b>10</b> ROUNDS · RUN <b>2</b>, REPLAN</div>`, "top"],
      [F(649), null, `<div class="note">Paths are illustrative</div>`, "corner-br"],
    ] },
  { id: "six", act: "Act 3", who: "C", title: "Does variety help?", video: "10-six-hands.webm", frames: 420, field: "neutral",
    cues: [
      [F(1), F(48), `<div class="chip">SIX SIMULATED HANDS · 100 TRAJECTORIES EACH</div>`, "top"],
      [F(48), F(240), `<div class="chip red">UNSEEN: ABILITY HAND</div>`, "top"],
      [F(200), F(240), `<div class="note">With five other hands it often matches a model trained on the target</div>`, "bottom"],
      [F(240), null, `<div class="chip red">UNSEEN: SHADOW HAND</div>`, "top"],
      [F(300), null, `<div class="note">Big hands improve late, at 4 to 5 training hands · trends are qualitative</div>`, "bottom"],
    ] },
  { id: "the67", act: "Act 3", who: "C", title: "Simulation or humans?", video: "11-the-67.webm", frames: 312, field: "neutral",
    cues: [
      [F(136), F(188), `<div class="pan left blue">SIMULATION ONLY</div>`, "top"],
      [F(188), F(232), `<div class="pan right red">HUMAN ONLY</div>`, "top"],
      [F(232), null, `<div class="mix"><span class="blue">SIMULATION</span> 1 : 1 <span class="red">HUMAN</span></div>`, "top"],
      [F(252), null, `<div class="note">Sim only: worst · human only: better · 1:1 mix: best</div>`, "bottom"],
    ] },
  { id: "proof3", act: "Act 4", who: "C", title: "Proof 3: real robots", video: "12-proof3.webm", frames: 250, field: "neutral",
    cues: [
      [F(1), F(60), `<div class="chip red">PROOF 3 · TABLE I · REAL ROBOTS, CLAY LETTERS</div>`, "top"],
      [F(128), null, `<div class="scores"><div><b>ABILITY HAND</b><span class="big">18/20</span><span class="vs-small">vs 10/20 human-only</span></div><div><b>XHAND</b><span class="big">17/20</span><span class="vs-small">vs 9/20 human-only</span></div></div>`, "bottom"],
    ] },
  { id: "limits", act: "Act 4", who: "C", title: "Limitations", video: null, frames: 240, field: "neutral",
    cues: [
      [0, null, `<h2 class="section">THREE LIMITS</h2>`, "top"],
      [0.6, null, `<div class="cards"><div class="card"><b>SLOW</b><p>About a minute per planning update on an RTX 4090</p></div><div class="card"><b>HAND-DESIGNED</b><p>Actions come from motion primitives</p></div><div class="card"><b>GRAPH DENSITY</b><p>How much a hand gains depends on how dense its point graph is</p></div></div>`, "center"],
    ] },
  { id: "draw", act: "Act 4", who: "C", title: "Fist bump and draw", video: "13-dap-push-draw.webm", frames: 210, field: "neutral", meter: "PUSH",
    cues: [
      [F(23), null, `<div class="meter"><span class="side red">ABILITY</span><div class="track"><div class="needle"></div></div><span class="side blue">XHAND</span></div>`, "top"],
      [F(120), null, `<div class="draw">DRAW</div>`, "center"],
      [F(165), null, `<div class="note">One model, two bodies</div>`, "bottom"],
    ] },
  { id: "handoff", act: "Act 4", who: "C", title: "Handoff to the demo", video: "01-hero.webm", frames: 168, field: "cobalt", back: true, delay: 3.5,
    cues: [
      [-3.3, null, `<h1 class="mega">IT'S NOT THE JOINTS.<br>IT'S THE PHYSICS.</h1>`, "center"],
      [F(110), null, `<div class="chip light">OVER TO THE DEMO →</div>`, "bottom"],
    ] },
];

