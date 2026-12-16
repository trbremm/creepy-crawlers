# Atlas of distinctions

Read by problem. Each row points to the closest retained record. The numbered entries below follow the material experiments through their corrections. Scores describe the cited runs. Only the checks in [the verifier](verify.py) were repeated for this collection.

## Where did the computation live?

| Index and evidence | Mechanism and observation | Limit or decisive failure |
|---|---|---|
| A1 · [Clocked counter](source/log/2026-12-08/0739-imprecise-turing-machine-exact-for-20-000-ticks-at.md) and [ribbons](source/log/2026-12-08/1036-ribbon-tape-turing-machine-works-a-tape-ribbon.md) | A local point cloud learnt one tick on 12 cells. Nine volumes, seven lengths from 4 to 64 bits, two feedback modes, 20,000 ticks each without error under clean conditions. | **Comparison.** External feedback stored the tape and the volume reset. Noise first broke the head. Only 2/9 separately schooled head and tape pairs worked together. |
| A2 · [Topology and orientation](EARLY.md), 04:53 | Inverted end-around carry trained at eight bits. Half-turn and mirror joins each gave exact sums in three seeds across five lengths, 200 sums per length. | **Negative.** Plain loop scored 0/200 at 128 bits in all three. This task needs an inversion. An arbitrary bend has no such guarantee. |
| A3 · [Phase code](EARLY.md), 21:57 | Opposite patterns encode on and off. Mirror partners implement a sign swap. With direction 0.25, fractions of depth-seven trees with every node correct were 0, .535, 0. | **Fragile.** A clean local inversion can coexist with a weak off decision higher up. This use of phase is polarity. No oscillation is required. |
| A4 · [Homomorphism](EARLY.md) | Count filled slices. On filled prefixes a shift with incoming one implements saturated increment. The map must satisfy h(u(s)) = U(h(s)) and preserve the requested observation. | **Counterexample.** 1100 and 0011 both count two. The same shift gives 1110 and 1001. A gap breaks the abstraction. The learned relay also failed at half density. |
| A5 · [Entropy cuts](source/log/2026-12-11/0958-entropy-pruning-removes-two-split-paths-and-one.md) and [creature audit](source/log/2026-12-11/1051-creature-audits-keep-task-dependent-paths.md) | For a fixed sum, can port symbols reveal how it was split? Two wired paths and a duplicate adder could go. On 81 held-out pairs at width .0625 joint leakage fell from 3.170 to zero bits. | **Task dependent.** Removing mark input preserved 6/6 fixed-speed trajectories and 0/6 walks to a mark. A bug ate one more fruit after a mirror cut yet matched 0/6 trajectories. Protect the task and declare resolution. [Probe](source/energy/probe.js) · [Pruner](source/energy/prune.js) |
| A6 · [Hive question](source/log/2026-12-14/0147-can-moire-route-a-reversed-hive-question.md) | A 16/17 relative phase rejected shared drift. With both carriers shifted 120°, summed beat keys gave 24/24 versus 12/24 for a single carrier per model. The second harmonic split opposite pair collisions. | **Designed comparison.** Moving only 17 broke both. Sorting clean IDs also worked. The nearest-template router lost directed order by construction. |
| A7 · [One window](source/log/2026-12-14/1129-two-perfect-single-window-genomes-and-no.md) and [copied apertures](source/log/2026-12-14/1145-a-moire-genome-that-copies-a-window-and-its.md) | Two of 2,464 recipes solved the single window, none the opposite pair. A changed grammar copies apertures. [Exact overlap](source/volumes/moire_union.py) and [direct counts](source/volumes/check_moire_detector.py) agree on 64 edited cases and four threshold ties. | **Boundary.** The copies encode the relation. At equality the detector rejects. This is a geometric compiler with an imposed threshold. |
| A8 · [Mendel](source/log/2026-12-14/1140-mendel-banks-recipes-and-tests-letter-effects.md) | Two different widths gave the same decisions under all 13 shared single edits. Changing repeat and opening together split them in 14 of 90 double edits. | **Refuted first prediction.** An apparently silent letter can matter in context. Keep build identity alongside behaviour. |
| A9 · [Listening BOLT](source/log/2026-12-14/0232-growing-listening-frankenbolt-from-robot-genes.md) | The compiled assembly and rolling twin reference matched for 8 × 240 ticks. A shifted prefix put the packet on A and left forecasts a tick late after refolding. | **Simulation.** Shared organs, supplied growth and command rules. Parking preserved the offset. Agreement replicated a defect. No physical timing qualification. |
| A10 · [First want](source/log/2026-12-14/first-want.md) and [first body](source/log/2026-12-14/first-body.md) | In nine virtual runs of 96 choices, surprise spent 840 on noise, progress 221. All 432 post-checkpoint choices replayed. In seven supervised physical choices the progress cut changed only the seventh, east to wait. | **Historical comparison.** Hive chose the opening. JavaScript supplied prediction, memory and ranking in the body case. The relay had run in preparation. The next error increased. See [T1 limits](source/pandora/T1_BODY.md). |
| A11 · [Supplier test](source/log/2026-12-14/1400-pandora-rejects-the-toddler-shortcuts.md) | A controller, hand-grown nursery and separate network each gave an apparent route to a walking toddler. | **Rejected attribution.** None qualified as a live creature adapter. Use [Pandora's pipeline](source/pandora/PIPELINE.md) to trace every supplier. |

## Material experiments

### B1 · Can a pulse leave a mechanical memory?

[Strain replay](source/log/2026-12-14/t1-strain.md) · [Physiology plan](source/pandora/PHYSIOLOGY.md) · [Tissue](source/volumes/material.py)

Activity releases a diffusing signal that contracts bonds. A timed local pulse changes rest lengths above yield. Transfer only those lengths to a fresh matching cloud, equilibrate and probe. Five rolls left an effect and two waits did not on each of three seeds. In session 12 the effect vanished by a one-second pulse delay. Suppressing secretion or freezing coupling abolished it. Reflection reversed the lateral response, preserved forward response and a second reflection restored the first.

**Attribution.** Seven recorded episodes, reused. The host supplied the pulse. A field-generated discrepancy, endogenous modulation and benefit to choice remain open. The chemical terms are engineering analogues.

### B2 · Is an old cue gone or inaccessible?

[Tuning notebook](source/log/2026-12-14/volume-tuning.md) · [Saved heads and decisions](source/volumes/results/tuning_20261214) · [Audit](source/pandora/tuning_audit.py)

An old horizontal sign, recent vertical sign and horizontal query make eight balanced cases. Reset neural state while retaining shape. Score a linear reader on old, recent and old × query. Three clouds share twelve fresh blocks each. The first fading-link control had a silent input during interrogation. Routing the probe back through the active port repaired that comparison.

| Shared port | Old | Recent | Agreement |
|---|---:|---:|---:|
| Rigid | 50.0% | 50.0% | 50.0% |
| Elastic only | 50.0% | 89.6% | 51.4% |
| Both histories | 56.3% | 86.8% | 91.7% |
| Fading input links | 92.7% | 76.4% | 93.8% |

**Failed both bars.** The school required 75% per target per seed and a five-point agreement advantage. All three decisions were jointly correct on 45.8% for both histories. Giving the evaluator the query sign recovers old from agreement algebraically. At 1,500 ms an existing rest reader got 92.7% agreement where the full reader got 63.5%. Which question the reader can ask matters.

**Correction.** The histogram dropped raw scores outside ±2. Threshold first. Agreement information averaged 0.616 bits internally, replacing 0.664, and 0.021 at the two-number arrow. These are finite sample decoder estimates. Shuffling addresses preserved displacement energy yet gave 50.3% agreement. The two spectral halves separately gave 94.4% and 92.0%. The measured 1 Hz lag of roughly 53–58° is a forced response. Two quiet neural states still drifted at tick 100.

### B3 · Can a second volume read relaxation?

[Receiver school](source/log/2026-12-14/receiver-school.md) · [Frozen interventions](source/pandora/receiver_exam.py) · [Transfer data](source/volumes/results/receiver_01/transfer.json)

The experimenter sampled once and held the donor still for six receiver steps. Offline supervision trained contact directions and a head. No clock input. Across 384 decisions per seed the pair and a single mixed-delay reader both reached 100%. **Comparative bar missed.** On six new blocks per condition the rotated cues gave 93.4% versus 71.0%. Parameter count and raw displacement access differ.

Clamp, disconnect or omit the query and performance falls to 50%. Reverse addresses and get 53.7%. One lateral mirror gives 65.2%, two or a joint frame reflection restore 100%. Half mixing with norm restored gives 80.3%, equivalent attenuation 99.8%. Severe saturation gives 50%. Cutting twelve slow modes hurts more than cutting twelve fast ones, but removed energies differ. **Open.** Match energy, school with cross-talk, swap axes and test continuous mutual influence.

### B4 · Where should exchange stop?

[Plastic notebook](source/log/2026-12-15/plastic-seams.md) · [Seam](source/volumes/insulation.py) · [Fresh trials](source/pandora/seam_trials.py) · [Selected first records](source/volumes/results/seams_01)

Each edge blends 2.5% of a scaled relative displacement outer product into its state per observation. Passage is reciprocal one plus trace. Exposure places the boundaries. The law and sampling schedule are supplied. Eight exposure blocks then twelve fresh blocks per cloud, three clouds with shared draws. Clean local 98.3%, equal uniform 90.5%, permuted 89.5%, closed 100%. With noise σ .0005 local reached 71.1%, closed 68.8%. At σ .0001 local shape reconstruction was worse than best grid uniform by 32%, 19%, 41%. **Conditional value.** Rigid rotation can look like strain to relative XYZ. Length and hinge ignore it. Carry the kernel axis too when testing a change of coordinates.

### B5 · What survives a closed path?

[Transport](source/volumes/transport.py) · [Port contract](source/volumes/PLASTIC.md) · [Symmetry and restart tests](source/pandora/test_plastic_port.py)

Tilt a socket with extension and hinge change. Carry a tangent along shortest arcs. A circle leaves a turn. Reverse the stored path and phase conjugates while squared opening stays the same. Exact retracing erased the turn to about 6 × 10⁻¹⁶ in the notebook. Cloud 2 opened from .47 after eight loops to .53 after nine. **Negative.** This gate did not reliably beat uniform exchange. Actually driving the donor backwards changes the trajectory. Even opening alone read 85/96 directions, versus 96/96 for a trained head on the turned contact.

### B6 · The readers that got everything wrong

[Correction record](source/log/2026-12-15/plastic-seams.md) · [Opposed implementation](source/volumes/plastic_port.py) · [Precision](source/volumes/results/seams_02/precision-61183.json) · [Sign reader](source/pandora/coarse.py)

Closed tangent turns in a plane commute. Roll a free frame about different axes instead. For A followed by B the two compositions are BA and AB. Their difference reverses on exchange and vanishes on identical turns. The harness explicitly closes each excursion.

**Superseded.** The first opposed probe subtracted the initial vector twice, leaving force at rest. Discard all opposed and precision results in seams_01. After repair and retraining, fresh draw 61183 gave 132/192 single, 192/192 opposed, 89/192 rounding the frames first and 65/192 rounding their difference to hundredths.

**Precision test.** On draw 82194 the full reader at hundredths gave 79/192 and matched training 185/192. Sign after subtraction yielded 64/64, 0/64, 0/64 with the full readers. Each carried one empirical bit. On draw 90953 one training example per cloud set orientations +, −, − and gave 192/192 with those adjusted readers. The .001 dead band gave 172/192 with matched heads on 82194. A sign still demands access to a tiny difference.

**Fragile transfer.** Three reused T1 pairs and their swaps over three clouds yielded 10/18 opposed and 12/18 sign calibrated. Odometry already supplies direction. These recombinations cannot establish live recognition.

### B7 · The ending changed the answer

[Continuous increments](source/pandora/continuous_port.py) · [Frozen transfer](source/pandora/port_transfer.py) · [Corrected results](source/volumes/results/seams_02)

Without individual closures the frames compose every increment, including those within trips. Without a distractor the opposed reader got 29, 48, 24 out of 48 at pauses of 0, 400, 1500 ms. With a fixed diagonal ending and eight seconds of quiet even final shape got 144/144 in simulation. The two path readers also got 54/54 on repeated recorded combinations with that synthetic ending.

Freeze heads, change amplitudes, hold pause at 400 ms and round contact inputs to six decimals. Counts out of 48 across three clouds follow.

| Ending | Final shape | Fibre | Opposed increments |
|---|---:|---:|---:|
| Familiar diagonal | 24 | 48 | 48 |
| Quarter turn | 24 | 24 | 33 |
| Quiet | 24 | 24 | 32 |

Unrounded final shape got 47/48 on the familiar ending. **Open.** A final movement may serve as a question to a trace. Vary endings independently during school and withhold whole trajectory families. General order memory remains unqualified.
