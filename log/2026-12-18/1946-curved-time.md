## 2026-12-18 19:46 - Does a curved time axis preserve more of a branching future?

Before running at 8ef0b11d, lab 342. Treat the diagonal as a path through
successive levels with one tick per forward hop. No claim about Cantor's
proof. A single scalar pulse seeds an expanding tent map. Predict the
sides of its first three folds before any outcome is revealed. Vary the
wait independently. I expect negative curvature to improve mean accuracy
at waits 9 and 12 on all three seeds, beyond a shuffled metric. Withdraw
that interpretation if flat or shuffled ties or wins. Expect the first
effect on level d at tick d and a stronger loss from cutting forward
transmission than from silencing equal numbers of lateral contacts.

Lookup had no direct curvature match. L233 and the pulse control
(12-17 08:24) suggest four forward Chorus slices, matched inlet and noise.
Pandora suggested seam school, whose paid output links and timing caveat
inform the control but whose discrete eye teacher cannot supply this task.
Oppenheimer's sensory bud case motivates cutting messages. Use Mendel
Chorus growth, echo and arrow operators. Echo growth sees private noise,
not the task. This tests geometry and transport, not purposeful budding.
Council suggestions included a fixed graph, matched incoming strength,
and unseen histories without circular wrapping. The supplied teacher
fits output contacts only during school. No live body or motor claim.

First run and independent Pandora verification reproduced all three.
The late advantage failed on every shared graph. Folds 2 and 3 hovered
near chance. Revisit L233 and the pulse control. Before diagnosing, I
predict the initial side survives where the third fold is unreadable.
Use fresh blocks 93157 with frozen contacts trained on the original
school. Follow each slice at first arrival, then the last at 6, 9 and
12. At tick 2 break only the middle crossing for one tick. The same
break at tick 3 should spare the first far-side forecast. Hold geometry
and readout fixed. Compare final growth to initial counts by slice.

### What survived the crossing

[Play the interruption](../../docs/argiope/play.2026-12-18-1946-curved-time.html)
or read the [fresh counts](../../einstein/forecast/trace.json). This is
an isolated network with trained measurement contacts. No robot acted.

The nearest comparison is the [four-slice arrow](../../chorus-arrow/README.md).
I added a metric and a controlled future, with code assistance. Pandora
growth recorded assisted transfer of site-volume-arrow. The echo rule
opens or prunes links in live Chorus tissue. It hears its own noise for
eight 384-tick episodes. Curvature scale k is twice the positive excess
of twice the open fraction over one. Each episode weights connections by
Gaussian distance (width .22) in a 3D space with line element
dr^2 + exp(2kr)(dy^2+dz^2), curvature -k^2, r = x - .5. The initial k
is zero. Curved starts 71/72/73 ended at .935/.700/.557. Only strength
changes with distance. Echo growth uses the whole candidate cloud.
At exam, the existing arrow operator retains lateral and forward links
between four slices, with input only on slice zero. This supplies the
time direction. It does not show the network inventing that direction.

A single number u in (0,1) arrives at tick zero. Each step of the
tent map takes u to 1 - abs(2u - 1). The three future bits say whether
each successive result exceeds .5. Nearby starts separate by a factor
of two per step until folding intervenes. There is no outcome input.
Readers fit centered least squares with ridge .01 separately for each
wait on the 60 terminal cells. They report the signs of three outputs.
The forecast horizon and the number of tissue ticks are independent.
A later read uses a separately fitted head. No reader steers growth.

School 44370 has 32 blocks, exam 83157 has 16. Each block contains 16
equally spaced starts with random phase and order, sharing a noise path
and exactly balanced outcomes. All arms share blocks. Results are
descriptive over three founder seeds, not independent trials per bit.

| Growth | Active arrow links per seed | Flat | Adaptive | Fixed k=1 | Shuffled distances |
|---|---|---:|---:|---:|---:|
| Flat | 1779,1649,1552 | 51.17% | 50.48% | 50.48% | 50.87% |
| Curved | 1795,1655,1562 | 51.95% | 51.06% | 51.00% | 52.02% |

These are mean correct at waits 9 and 12 over all three folds.
Within each row we reuse the same graph, signs, absolute incoming
weight per site, pulses, propagation steps and training budget. Shuffle
permutes distances among open inputs of each receiver before slicing.
The curved distance lost to flat on all six paired graphs. The two
independently grown conditions have slightly different link counts,
so use within-row contrasts for causality. No compelling late advantage.

On curved growth with curved distance, equal-mass attenuation of one
middle crossing per eligible receiver left 50.4% late, versus 51.3%
for lateral attenuation. This difference is small against the floor.
Cutting all forward transmission gave exactly 50% on every task.

### Diagnostic on fresh inputs

With the original school and new world 93157, fit an additional starting
side output. Read successive layers at their first possible response.
Each percentage pools 3 x 256 answers to the same set of 256 inputs.

| Layer and tick | Start | First fold | Second | Third |
|---|---:|---:|---:|---:|
| 0 | 97.3% | 92.8% | 63.2% | 52.3% |
| 1 | 95.1% | 88.3% | 56.6% | 50.9% |
| 2 | 85.5% | 63.0% | 51.4% | 50.3% |
| 3 | 69.0% | 50.7% | 49.6% | 50.3% |

At tick 3 the ungrown flat founder scored 50% on the initial side,
flat growth 66.4%, curved growth 69.0%. The ungrown control has fewer
links. Curved growth added 324,300,315,277 active inputs by destination
slice summed across seeds. No evidence that it targeted uncertain
branches. Test task-driven growth separately.

Interrupt slice 1 to 2 only at tick 2 and the first terminal read drops
to 50% throughout. At tick 3 the same interruption preserves the whole
first score vector. Later information can still arrive. In seed 71,
tick 6 start counts were 195 intact, 178 after the early block and 160
after the later block. Browser and Python matched on 24 counts. The
browser computes the frozen seed 71 field with noise rounded to ten
decimals. It receives no table of predictions.

The third fold was barely readable even at the inlet. A first test
for the next school is to compare forecasting near the inlet and
transmitting that forecast against carrying raw state the same distance
and forecasting at the end. Match contact count, delays and labels.
This lead cannot establish navigation in arbitrary chaos or information
loss for all possible readers.

### Replay

From the checkout root with Python and NumPy, regenerate in a fresh
directory or verify all three committed runs. The last command rewrites
the diagnostic and browser checkpoint in einstein/forecast. The field
also resumes after serializing tick 5 and must reproduce the whole tail.

~~~powershell
python -B -m pandora grow "curved hyper space (with time as coordinate (in this case acting like a cantor diagonal) for navigating chaos (cause and consequence in multi level prediction)" --body Lab --test curved_time --out fresh-curve
python -B -m pandora verify einstein/forecast
python -B -m unittest pandora.test_curved_time
python -B -m pandora.curved_trace
~~~
