<!-- Exported 2026-11-22 from the Claude Doc "Can One Hand Teach Another? — Talk Script" (rev 20) so tools without claude.ai access can read it. The Claude Doc is the source of truth; NOTE: parts of it predate later decisions - see HANDOFF.md section 'Changes since the script'. -->

# Can One Hand Teach Another? — Talk Script

2026-11-21

## Run of show

The paper story runs 14 minutes in four acts, presented by three of us, then a 10-minute demo by one, 5 minutes of questions and 1 minute of buffer: 30 minutes in total.

| Block | Time | Who | What they own |
|---|---|---|---|
| Act 1. Tale of the tape | 0:00 to 1:30 | Presenter A | The story |
| Act 2. The ring | 1:30 to 4:00 | Presenter A | The problem, proof 1 |
| Act 3, scene 3.1 | 4:00 to 5:00 | Presenter A | Particles as the shared state |
| Act 3, scenes 3.2 to 3.5 | 5:00 to 9:45 | Presenter B | The AI: actions, DPI-Net, losses, planning, proof 2 |
| Act 3, scenes 3.6 and 3.7 | 9:45 to 11:45 | Presenter C | Experiments: scaling, simulation vs human data |
| Act 4. The rematch | 11:45 to 14:00 | Presenter C | Real robots, proof 3, limitations, close |
| Demo | 14:00 to 24:00 | Demo presenter | The team's own demo |
| Questions | 24:00 to 29:00 | All four |  |
| Buffer | 29:00 to 30:00 |  |  |

 Each presenter narrates their own stretch in a normal speaking voice over the visuals; the screen does the boxing. A speaks about 5 minutes, B about 4:45, C about 4:15. Put whoever is most comfortable with the AI details on B.

 The Ability Hand fights from the  (dark hand, 6 DoF). The XHand fights from the  (white hand, 12 DoF). Neither speaks; the visuals act and the presenters explain.

Narration is written for about 140 spoken words a minute. Lines in  describe the screen and are not spoken.

## Key moments

Three proof moments put the real paper on screen, each staged differently so it escalates from one hand alone, to one helping the other, to both together. The easter eggs each last under 5 seconds and play while someone is talking.

| Moment | Scene | What happens | What it carries |
|---|---|---|---|
| Proof 1: the scan | 2.4 | The Ability Hand, index out and other fingers closed, slides down page 1 and stops. A highlighter sweeps the line | Joint-space actions are embodiment-specific |
| Proof 2: LOOK | 3.2 | The Ability Hand holds the page up. The XHand taps a line hard, twice. The camera pushes in and the line highlights | The action is the particle displacement field |
| Proof 3: together | 4.1 | Both hands hold Table I. Each points at its own score, and both cells highlight | 18/20 and 17/20 on real robots |
| Wave | 1.2 | The Ability Hand waves hi from the red corner | Introduces the 6-DoF hand |
| Waiting taps | 1.2 | The XHand sits on its palm, Wednesday-hand style, drumming its fingers in sequence | Introduces the 12-DoF hand |
| Fingertip walk | 2.1 | The XHand gets up and walks on its fingertips to the box in the centre of the ring | Transition into the task |
| Crumple, throw, flip-off, laugh | 2.3 | The XHand crumples the Ability Hand's printed command sheet and throws it. The Ability Hand flips it off (cartoon pixelation). The XHand taps the floor, laughing | Data recorded on one hand is useless to another |
| The 67 | 3.7 | Both hands turn palms up and see-saw, becoming a balance between simulation and human data, then settle level | A 1:1 mix is best |
| Dap, push meter, DRAW | 4.3 | The hands dap, then push without letting go. A red-blue meter wobbles and locks in the middle | One model serves both hands equally |

The crumpled sheet is the Ability Hand's own recorded command, never the research paper. The paper only ever appears as evidence.

## Act 1. Tale of the tape (0:00 to 1:30, Presenter A)

### 1.1 Opening shot (0:00 to 0:30)



 Two robot hands, built by two different companies, with different joints. Our paper asks whether one can learn from the other. It's called , by Zihao He, Bo Ai and colleagues at UC San Diego, with Shanghai Jiao Tong, Stanford and Harvard.

### 1.2 The corners (0:30 to 1:30)



 In the red corner, the Ability Hand from PSYONIC. Six degrees of freedom: one motor per finger and two for the thumb. In the blue corner, the XHand from Robot Era, with twelve. These are the two real robot hands the paper tests on.

To move either one, you send a command: a list of joint angles. For the Ability Hand that list has six numbers. For the XHand, twelve. Different length, different meaning. A number that bends a knuckle on one hand means nothing on the other.

Keep an eye on the last row. It's the only stat they share: fifty particles each. By the end of this talk, that row is the reason they can share everything else.

## Act 2. The ring (1:30 to 4:00, Presenter A)

### 2.1 Into the ring (1:30 to 1:50)



 The paper's first task looks simple. A box sits on a table, and the hand has to push it until it turns to a target angle. No grasping, just contact.

### 2.2 Round 1: the Ability Hand (1:50 to 2:40)



 Round one. The Ability Hand pushes the box toward the target. The numbers above it are its action: six joint angles, changing over time.

Pushing well means predicting how the box will slide and spin under each contact. That depends on friction, on where the fingers touch, on the box's shape. Today a robot usually learns this from its own data, recorded on its own body. And here is the catch: everything it learns is written in its own six numbers.

### 2.3 Round 2: the XHand (2:40 to 3:20)



 Round two. The XHand tries to learn from the Ability Hand's recorded data. But it has twelve joints, and the data has six numbers per step. Which joint gets which number? There is no answer. The data is useless to it.



### 2.4 Proof 1: the scan (3:20 to 4:00)



 We're not exaggerating. It's on the first page: joint-space actions are embodiment-specific. Every robot expresses action through its own joints, so the growing pile of robot data is split up, one robot at a time, and none of it transfers directly. So the authors ask: what can be shared across different bodies despite these differences?

## Act 3. The technical core (4:00 to 11:45)

### 3.1 Share the physics (4:00 to 5:00, Presenter A)



 Their answer: share the physics, not the joints. When a hand pushes a box, the box doesn't know how many motors are behind the fingers. It only feels surfaces moving into it.

So the paper describes the whole scene as particles: points in 3D. The hand's surface is sampled into a set of points, and so is the object's. In the pushing task that's fifty points per hand and a hundred for the box. In the clay task it's two hundred for the hand and three hundred for the clay, because deformation needs finer detail.

Now the state of the world looks the same whichever hand is in it. Ability Hand, XHand, Shadow Hand, even a human hand reconstructed from cameras: they're all point sets. The state is solved. My partner will explain the action.

### 3.2 Share the action, and Proof 2 (5:00 to 6:15, Presenter B)



 The state is shared. The action is the hard part, because actions are exactly what differs between hands.

The trick is to define the action as how the hand's points move. Between one moment and the next, every hand point gets a small 3D arrow, a displacement. That set of arrows is the action. The paper calls it the end-effector particle displacement field.

Any robot can produce it. Take the current joint angles and the next ones, run both through forward kinematics, which is just the robot's known geometry, and subtract. Six numbers or twelve, out comes the same thing: arrows on points.

 Here it is in the paper. With this definition there's no motion retargeting, no expert demonstrations, and no assumption about how many joints a hand has. The only requirement is a forward kinematics model, which every robot already has.

### 3.3 The world model: DPI-Net (6:15 to 7:45, Presenter B)



 Now they need a model that predicts physics on these points. Given the scene and an action, where is every point a moment later? That's a world model.

They use DPI-Net, a graph neural network. First, connect every pair of points closer than a set radius: four centimetres in the pushing task. Each point becomes a node and each connection an edge. Encoders turn each node's position and type, hand or object, into a feature vector, and do the same for each edge.

Then comes message passing. Over several rounds, each edge computes a message from the two points it joins, and each point updates itself by summing the messages from its neighbours. Influence spreads outward, like a force travelling through material. Finally a decoder reads each point's state and outputs its next position.

Two built-in assumptions make it transfer between hands. Locality: points only talk to nearby points, like real contact forces. Equivariance: it works on relative positions, so moving, rotating or reordering the scene doesn't change the answer. A fingertip is a fingertip, whichever hand it belongs to.

### 3.4 Training data and loss (7:45 to 8:30, Presenter B)



 Training is supervised: predict the next state and compare it with what really happened. The interesting part is the comparison.

In simulation every point keeps its identity, so you can measure each point's error directly with mean squared error. Real cameras don't tell you which point is which from one frame to the next. So for real data they compare whole point clouds, using Chamfer distance, which matches each point to its nearest neighbour, and Earth Mover's Distance, which finds the cheapest way to move one cloud onto the other.

And the data itself is random interaction: hands poking objects at random. No expert demonstrations.

### 3.5 Planning: model-predictive control (8:30 to 9:45, Presenter B)



 With a world model, the robot can imagine before it moves. That's model-predictive control.

Each cycle it samples 500 candidate action sequences, four steps long, in its own joint space. Each one goes through forward kinematics into point arrows, and the world model rolls the scene forward. The cost is how far the predicted object ends up from the target point cloud, again Chamfer plus EMD. After ten rounds of refinement it runs only the first two steps, looks again, and replans.

To keep sampling efficient, actions come from motion primitives. For clay these are fingers pinch, thumb pinch and palm press, based on the idea that human hand motion uses only a small part of all possible joint positions.

Notice that the planner is the only part that knows about joints. The model never does.

### 3.6 Does variety help? (9:45 to 11:00, Presenter C)



 Question one: does training on more kinds of hands help on a hand you've never seen?

In simulation they used six hands, with 100 random trajectories each. For each target hand they hide it, train on every possible subset of the other five, and test on the hidden one.

The result is an embodiment scaling trend. Each hand added lowers the prediction error on the stranger and makes it more consistent. With all five others and zero data from the target, the model often matches or beats one trained on the target itself. Swap the graph network for a Point Transformer and the gains get weaker and less consistent, so the built-in locality matters.

One subtle finding: small hands like the Ability Hand do well early, while big hands like Shadow and LEAP only jump at four to five training hands. Their points are more spread out, so the graph is sparser, and the model needs more variety to fill the gaps.

### 3.7 Simulation or humans? The 67 (11:00 to 11:45, Presenter C)



 Question two: simulation or real humans? Simulation gives unlimited clean data, but its contact physics is slightly off. Human demonstrations have real physics, but come from a different body.

They recorded thirty minutes of human demonstrations per skill and mixed in simulated data at different ratios. Simulation alone did worst, human data alone did better, and one to one did best on both tasks. Simulation works as a regularizer for the human data, not a replacement.

And this only works because everything, human or robot, lives in the same particle space.

## Act 4. The rematch (11:45 to 14:00, Presenter C)

### 4.1 Real robots, and Proof 3 (11:45 to 12:45)



 Finally, real robots. An xArm 7 carries either the Ability Hand or the XHand, and four RealSense cameras watch the scene. The task is clay: reshape it into the letters X, R, T and A, with five trials each. A trial succeeds when the final shape is within a set distance of the target.

They compare two models. One is trained only on human demonstrations. The other is co-trained on human data plus all six simulated hands. Neither is fine-tuned on these robots.

This is Table I. The Ability Hand: 18 of 20 with co-training, 10 of 20 with human data only. The XHand: 17 of 20, against 9. One model, two different bodies. And the fact that the human-only model transfers to robots at all is a result in itself.

### 4.2 Limitations (12:45 to 13:20)



 Three limits are worth knowing. Each planning update takes about a minute on an RTX 4090, so it's slow. Actions come from hand-designed motion primitives. And how well a hand benefits from more training hands depends on how dense its point graph is, which the authors name as future work for the architecture.

### 4.3 Dap, push, draw (13:20 to 13:45)





 Neither wins. One model, two bodies.

### 4.4 Handoff (13:45 to 14:00)



 What transfers between robots isn't the joint space. It's the physical interaction. Now let's see two hands and a box for real. Over to the demo.

## Accuracy guardrails

The ring story is staged, so every number spoken must match the paper exactly.

 It never passes an object between two hands, and no hand ever reuses another's command sheet; that is our dramatisation of the problem. Box pushing runs in simulation only. All real-robot results are clay reshaping.

| Claim in the script | What the paper says | Where |
|---|---|---|
| Ability Hand 6 DoF, XHand 12 DoF | PSYONIC Ability Hand (6 DoF) and Robot Era XHand (12 DoF), mounted on an xArm 7 | Sec. IV-A |
| 50 particles each | Pushing: 50 hand points and 100 box points. Clay: 200 hand points and 300 clay points | Sec. IV-A |
| Action = particle displacement | The action is the end-effector particle displacement field, computed from joints by forward kinematics | Sec. III-A |
| No retargeting, no expert demos | Deployment works without motion retargeting or expert demonstration collection | Sec. I |
| DPI-Net, 4 cm radius | Graph network with message passing over a radius graph; both radii 0.04 m in pushing; locality and equivariance as built-in biases | Sec. III-C, IV-A |
| MSE in sim, Chamfer and EMD for real | MSE when point correspondence exists; Chamfer or EMD for unpaired point sets | Sec. III-C |
| 500 samples, horizon 4, 10 iterations, 2 executed | Exactly these, about 60 s per planning update on an RTX 4090 | Sec. IV-A |
| Six simulated hands, 100 trajectories each | Ability, Allegro, XHand, LEAP, Shadow, Shadow without forearm; random actions | Sec. IV-A |
| Five hands often match the target | Zero-shot with five source hands "often approaches or surpasses" target-only training; say "often" | Sec. IV-B, Fig. 2 |
| Big hands jump late | Shadow and LEAP improve sharply from 4 to 5 hands; the authors link it to graph density | Sec. IV-B |
| 1:1 mix is best | Sim only worst, human only better, 1:1 best across tasks, on held-out human data | Sec. IV-C, Fig. 5 |
| 18/20 vs 10/20, 17/20 vs 9/20 | Clay letters X, R, T, A, 5 trials each; co-trained = human data plus 6 simulated hands; success = CD + EMD below 0.0125 | Sec. IV-D, Table I |
| 30 minutes per skill | 30 minutes each of ThumbPinch, FingersPinch and PalmPress human demonstrations | Sec. IV-A |



-  No. One planning update takes about 60 seconds.
-  Pixel models struggle to predict physically accurate contact; particles carry stronger physical structure.
-  Locality and equivariance let it generalise to new hand and object shapes. The Point Transformer, without them, gained less.
-  The authors chose a model plus planning, so one model serves any goal without retraining, using only random interaction data.

## Production list

Every moving shot is a Blender render played as WebM; titles, stats, labels and the push meter are live HTML on top, so they stay sharp and easy to edit.

| Scene | Blender WebM | HTML on top | Status or open issue |
|---|---|---|---|
| 1.1 Opening shot | Hands glide in, fingertips a gap apart | Type-on title, paper title, authors | Built and approved; size tweaks on the page |
| 1.2 Corners | Ability Hand wave loop; XHand palm-sit with finger drumming | Red and blue halves, names, VS, stat rows | New |
| 2.1 to 2.3 Ring | Procedural white ring; fingertip walk; two pushing rounds; sheet crumple, throw, flip-off, floor-tap laugh | ROUND labels, joint-angle rows, MISMATCH | New, the largest job; throw is keyframed, not simulated |
| 2.4, 3.2, 4.1 Proof moments | Real PDF pages as a paper sheet; scan, hold-and-tap, both-hands hold; highlight baked in | None | New; pages rendered straight from the paper's PDF |
| 3.1 Particles | Hands and box dissolve into 50, 50 and 100 points | Counters | New |
| 3.2 Forward kinematics | Joint numbers turn into arrows on hand points | Labels | New |
| 3.3 DPI-Net | Radius-graph lines, three waves of message pulses, points move | Labels | New |
| 3.4 Losses | None | Two-panel diagram, MSE vs Chamfer and EMD | HTML only |
| 3.5 Planning | Fan of ghost paths, best one lit, two steps, new fan | Parameter strip, primitive icons | New |
| 3.6 Scaling | Six hands line up, one spotlit as UNSEEN | Error curves | LEAP Hand model still missing; Allegro and Shadow are in the friend's repo |
| 3.7 The 67 | Palms-up see-saw becoming a balance | SIMULATION and HUMAN labels | New |
| 4.1 Real robots | Proof 3 page shot | Setup photo cropped from the paper | Photo from paper Fig. 3 |
| 4.2 Limitations | None | Three cards | HTML only |
| 4.3 Dap and push | Dap into the push-down game, tight framing | Red and blue meter, DRAW, record row | New; hands must not pass through each other |
| 4.4 Handoff | Opening shot with fingertips touching | Final line | Small change to the approved scene |

 Baked in Blender: a mask object rides on the raised finger and the compositor pixelates only that area, so it always lines up. StringTune has no built-in pixelation, so a browser version would need a custom canvas module and could drift out of sync.

 The paper prints its scaling and co-training results only as plots. Scenes 3.6 and 3.7 either reuse the paper's own figures or draw clearly qualitative trends, never invented values.
