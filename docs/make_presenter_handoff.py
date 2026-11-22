"""Build docs/presenter-handoff.pdf for the three paper presenters and the demo presenter.
Narration comes straight from docs/talk-script.md; screen cues reflect the Blender scenes as built."""
import html
import os
import re
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
script = open(os.path.join(HERE, "talk-script.md"), encoding="utf-8").read()


def section(num):
    """Narration under '### <num> ...' up to the next heading, cleaned of blank lines."""
    m = re.search(rf"^### {re.escape(num)} (.+?)$\n(.*?)(?=^##)", script, re.S | re.M)
    title, body = m.group(1), m.group(2)
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    return title, paras


A = [("1.1", "Hero Hands.blend: two hands glide in, fingertips almost touching. HTML title + authors."),
     ("1.2", "Corners.blend: red corner Ability Hand waves; blue corner XHand drums its fingers. HTML: names, VS, DoF stats."),
     ("2.1", "Ring.blend: both hands walk on their fingertips into the ring to the box."),
     ("2.2", "Round 1.blend: Ability Hand hops once, then pushes the box by crawling its four fingers."),
     ("2.3", "Round 2.blend: XHand reads and scrunches the Ability Hand's command sheet, flicks it; the Ability Hand flicks it back (no rude gesture in this version)."),
     ("2.4", "Proof 1.blend: XHand scans page 1; mint highlight under 'joint-space actions are embodiment-specific'; zoom to the page."),
     ("3.1", "Share the Physics.blend: hands and box become surface points (50 per hand, 100 on the box).")]
B = [("3.2", "Action and Prediction.blend: displacement arrows; black hand holds page 3, white hand taps four times while the camera pushes in."),
     ("3.3", "Action and Prediction.blend (continued): camera turn, clapping cat + scuba cats easter egg, prediction graph."),
     ("3.4", "Training to the Ring.blend: predicted vs observed loss diagrams (Chamfer / EMD)."),
     ("3.5", "Training to the Ring.blend (continued): candidate paths, selected path, execute two, replan; box nudges beside the goal square, match cut into the ring, the hand pushes it into the square.")]
C = [("3.6", "Six Hands.blend: six hands line up small to big; red spot = UNSEEN hand. Others light up one by one; red trend falls (Ability: early). Then Shadow is held out: trend flat, then drops at 4-5 hands. Trends are qualitative."),
     ("3.7", "The 67.blend: hands do the six-seven in mid-air, a bronze scale rises and catches them (pegasus on top). Simulation data tips it one way, human data the other, a 1:1 mix settles level."),
     ("4.1", "Proof 3.blend: Table I on page 7. Each hand points at its own score (18/20, 17/20); both cells highlight; zoom in."),
     ("4.2", "HTML only: three limitation cards."),
     ("4.3", "Dap and push-down with a red/blue meter that locks in the middle, then DRAW. NOT BUILT YET."),
     ("4.4", "Back to the opening shot, then hand over to the demo.")]


def block(items):
    out = []
    for num, cue in items:
        title, paras = section(num)
        out.append(f"<h3>{num} {html.escape(title)}</h3>")
        out.append(f"<p class='cue'><b>On screen:</b> {html.escape(cue)}</p>")
        for p in paras:
            out.append(f"<p>{html.escape(p)}</p>")
    return "\n".join(out)


css = """
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.35; }
h1 { font-size: 20pt; margin-bottom: 2pt; } h2 { font-size: 15pt; margin-top: 14pt; color: #1E4FD8; }
h3 { font-size: 11.5pt; margin: 9pt 0 2pt 0; } p { margin: 2pt 0 5pt 0; }
.cue { background-color: #F4F5F7; padding: 3pt; font-size: 9.5pt; }
.warn { color: #C8191B; } td, th { border: 1px solid #999; padding: 2pt 4pt; font-size: 9.5pt; }
table { border-collapse: collapse; }
"""
body = f"""
<h1>Can One Hand Teach Another? Presenter handoff</h1>
<p>DexWM: <i>Scaling Cross-Embodiment World Models for Dexterous Manipulation</i>. Talk on the landing-page site, 30 minutes.</p>

<h2>Run of show</h2>
<table>
<tr><th>Time</th><th>Who</th><th>Covers</th></tr>
<tr><td>0:00-5:00</td><td>Presenter A</td><td>Act 1 tale of the tape, Act 2 the ring + Proof 1, scene 3.1 particles</td></tr>
<tr><td>5:00-9:45</td><td>Presenter B</td><td>3.2-3.5 the AI: displacement actions, DPI-Net, losses, planning (MPC), Proof 2</td></tr>
<tr><td>9:45-14:00</td><td>Presenter C</td><td>3.6-3.7 experiments, Act 4 real robots + Proof 3, limitations, close</td></tr>
<tr><td>14:00-24:00</td><td>Demo presenter</td><td>Your own live demo (two hands and a box)</td></tr>
<tr><td>24:00-29:00</td><td>All four</td><td>Questions</td></tr>
</table>
<p>Speak in a normal voice at about 140 words a minute. The hands never speak; every joke is visual. Do not add numbers that are not below: values the paper only shows as plots stay qualitative ("often", "falls", "jumps late").</p>

<h2>What each of you does</h2>
<p><b>Everyone:</b> read your section below aloud twice with a timer. Your cue is the scene on screen; the animation does the boxing, you explain the paper. Know the three numbers in your part cold.</p>
<p><b>Demo presenter:</b> you start at 14:00 when C says "Over to the demo." Have the demo running before the talk; the last screen is the opening shot of the two hands.</p>

<h2>Presenter A (0:00-5:00)</h2>
{block(A)}
<h2>Presenter B (5:00-9:45)</h2>
{block(B)}
<h2>Presenter C (9:45-14:00)</h2>
{block(C)}

<h2>Numbers you may say (all from the paper)</h2>
<table>
<tr><th>Claim</th><th>Paper</th></tr>
<tr><td>Ability Hand 6 DoF, XHand 12 DoF, on an xArm 7</td><td>Sec. IV-A</td></tr>
<tr><td>Pushing: 50 points per hand, 100 on the box</td><td>Sec. IV-A</td></tr>
<tr><td>Graph radius 4 cm (0.04 m)</td><td>Sec. III-C, IV-A</td></tr>
<tr><td>Planning: 500 samples, horizon 4, 10 refinements, execute 2, replan; about 60 s per update on an RTX 4090</td><td>Sec. IV-A</td></tr>
<tr><td>Six simulated hands, 100 random trajectories each</td><td>Sec. IV-A</td></tr>
<tr><td>Five source hands "often approaches or surpasses" target-only training (say "often")</td><td>Sec. IV-B</td></tr>
<tr><td>Shadow and LEAP jump from 4 to 5 hands (graph density)</td><td>Sec. IV-B</td></tr>
<tr><td>Sim only worst, human only better, 1:1 best</td><td>Sec. IV-C</td></tr>
<tr><td>Table I: Ability 18/20 vs 10/20, XHand 17/20 vs 9/20 (clay letters X R T A, 5 trials each)</td><td>Sec. IV-D</td></tr>
<tr><td>30 minutes of human demos per skill</td><td>Sec. IV-A</td></tr>
</table>

<h2>Likely questions</h2>
<p><b>Real time?</b> No, about 60 s per planning update. <b>Why particles, not pixels?</b> Pixel models struggle with accurate contact; particles carry physical structure. <b>Why a graph network?</b> Locality and equivariance help it generalise to new hand shapes; a Point Transformer gained less. <b>Why not just a policy?</b> A model plus planning serves any goal without retraining, from random interaction data.</p>

<h2>Production status (as of the night before)</h2>
<p>All scenes from 1.1 to 4.1 exist as Blender files in landing/studio and have been reviewed in Blender, except 4.3 (dap/push/DRAW), which is not built. <span class='warn'>Final renders, WebM videos and the landing website are not done yet.</span> Plan: render each scene to PNG then WebM, then place them on the page with live HTML titles. If time runs out, the fallback is to play the rendered clips in order from a folder and narrate over them.</p>
"""

story = pymupdf.Story(html=body, user_css=css)
out = os.path.join(HERE, "presenter-handoff.pdf")
writer = pymupdf.DocumentWriter(out)
mediabox = pymupdf.paper_rect("a4")
where = mediabox + (42, 42, -42, -42)
more = True
while more:
    dev = writer.begin_page(mediabox)
    more, _ = story.place(where)
    story.draw(dev)
    writer.end_page()
writer.close()
print("wrote", out, len(pymupdf.open(out)), "pages")
