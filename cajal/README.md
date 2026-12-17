# Cajal studies connections

## When should Cajal stop?

A pulse travels down a trunk, splits into three branches and meets again at a junction. Any combination of A, B and C can be broken. Cajal can read each branch and the junction once each. At every turn he can spend another probe or name the whole fault set. He earns one point for an exact report and pays for every measurement, even on a miss.

~~~powershell
python -m pandora cajal-stop --seed 29 --network 73
python -m pandora cajal-stop --seed 29 --network 73 --force-count 3
python -m pandora cajal-stop --seed 29 --network 73 --price 0.40
python -m pandora cajal-stop --seed 29 --network 73 --uneven 2
~~~

Watch the BC row in the first run. The junction reads about one. A is carrying the pulse, so Cajal reports B and C broken after two measurements. When all three are broken he stops after one. In the last run, look at A alone. Making C stronger fools him into declaring the network healthy.

| Price during school | Exact reports | Mean measurements |
| --- | ---: | ---: |
| 0 | 480/480 | 4.00 rounded |
| 0.12 | 480/480 | 2.33 |
| 0.40 | 60/480 | 0 |

`--price` selects a separately trained pupil. A changed bill alone cannot change a frozen pupil's choices. At 0.12 the best fixed count was three probes at 0.64 net points per case. Learned stopping earned 0.72. When we moved two paths from A to C without recalibrating, accuracy fell to 378/480. The familiar fork and its calibration matter.

[The new genome](stopping/genome.json) develops a 175-site brain. [Twelve motor outputs](../volumes/cajal_stop.mjs) compete to request one of four measurements or submit one of eight diagnoses. The school supplies the instruments, their prices and the final correctness reward. No rule tells Cajal when he has enough evidence.

~~~powershell
python -m pandora grow "Let's give Cajal branching networks, multiple simultaneous faults and a cost for every measurement. Let him learn when he knows enough to stop investigating." --body Lab --test cajal_stop --out spawn/local/my-fork
python -m pandora verify cajal/stopping
python -m pandora.cajal_stop
python -m unittest pandora.test_cajal_stop
~~~

[Bench and prediction](../log/2026-12-17/0900-cajal-stop.md) · [Balanced scores](stopping/scores.json) · [Unequal branches](uneven.json). The numbered checkpoints include branch masks (A=1, B=2, C=4), ordered tap and voltage pairs (A=0, B=1, C=2, junction=3), reported mask and net score. Count histograms start at zero measurements.

## Give Cajal two probes

Move one break among four seams. Each run gives four copies of the same pupil identical starting randomness, wiring and noise. The only difference is the location of the break. Try another network number to change the specimen.

~~~powershell
python -m pandora cajal-investigate --network 73
python -m pandora cajal-investigate --network 73 --blind-choice
python -m pandora cajal-investigate --network 73 --seed 29
~~~

`source --1-- A --2-- B --3-- C --4-- end`

Watch the second probe. For pupil 11 on network 73 a quiet B sends him to A. A strong B sends him to C. Those four paths through the evidence let him find all four breaks. With the first reading hidden only during the second decision, he goes to C every time and misses break 1. Pupil 29 usually starts at A. For breaks 2 and 3 he hears the same strong A followed by the same quiet C. How could he tell them apart with those readings?

| Pupil | Two free choices | First reading hidden from second choice | First memory erased before report |
| --- | ---: | ---: | ---: |
| 11 | 117/120 | 83/120 | 105/120 |
| 29 | 82/120 | 71/120 | 79/120 |
| 47 | 116/120 | 89/120 | 102/120 |

Any two fixed taps divide the four possible breaks into at most three distinguishable groups. Even a perfect decoder can score only 75% in expectation on balanced cases. Two of three pupils beat that bound. The [school](../pandora/cajal_inquiry.mjs) supplies three accessible taps, calibrated first arrivals, exactly two choices and one final reward per lesson. The [brain](../volumes/cajal_inquiry.mjs) learns both choices and the four-way report. It gets no feedback during the exam. The exam changes the network wiring within the same layered family. One complete break is guaranteed, so the last seam can be inferred by elimination.

~~~powershell
python -m pandora grow "Let's give Cajal an unfamiliar network with several possible faults and a limited number of probes. Let him decide what to investigate next." --body Lab --test cajal_inquiry --out spawn/local/my-inquiry
python -m pandora verify cajal/inquiry
python -m unittest pandora.test_cajal_inquiry
~~~

[Genome](inquiry/genome.json) · [Scores](inquiry/scores.json) · [Design, controls and limits](../log/2026-12-17/0849-cajal-investigation.md). Numbered files contain the trained contacts, trace examples and exam rows. Each row gives the true break, first tap and reading, second tap and reading, report and reward. Tap and break indices in the files start at zero.

## Watch Cajal change his mind

~~~powershell
python -m pandora cajal-switch --seed 11
python -m pandora cajal-switch --seed 11 --freeze-probe
python -m pandora cajal-switch --seed 11 --fixed
~~~

Each line is one stretch of the same life. The first letter names the useful socket for the reader. Cajal sees only the voltage after his choice. Read his choices from left to right. The slash marks where feedback ends. On the sixth line he tries left nine times in a row before trying right. By the final sixteen cases he gets every diagnosis right. Freeze just his probe contacts and watch the first line instead. He tries right on all sixteen final cases and gets eight right.

[The new genome](reversal/genome.json) keeps the old report rule. On each graded trial, probe contacts retain 90% of their strength and learn from the direction of the chosen action and the local wave. A correct answer reinforces the action a little. An error weakens it more. Without feedback neither bank changes. No countdown or socket identity enters the learner.

| Correct reports without feedback | Six changes per life | Fixed wiring |
| --- | ---: | ---: |
| Original pupil with continued learning | 206/288 | 267/288 |
| Adaptive pupil | 265/288 | 261/288 |

Each pupil starts from a fresh genome and receives the same 480 lessons. Each change allows 32 to 56 graded attempts, then 16 ungraded ones. The adaptive pupil still needs feedback to adjust. Keep the original bench for stable wiring.

~~~powershell
python -m pandora grow "Improve it more" --body Lab --test cajal_reversal --out spawn/local/my-switch
python -m pandora verify cajal/reversal
~~~

[Prediction, costs and controls](../log/2026-12-17/0844-cajal-reversal.md) · [Scores](reversal/scores.json) · [School](../pandora/cajal_reversal.py)

## Grow a pupil

Cajal gets one pulse to spend. Which socket should he use to tell whether a seam is intact? One socket can give silence even when every wire works. Try the same trained brain twice, moving only the cables.

~~~powershell
python -m pandora cajal-bench --seed 29
python -m pandora cajal-bench --seed 29 --sockets 2 0
~~~

He chooses the right socket both times. On channel 2 he puts the chance of reporting intact at 98.5% for connected tissue and 5.2% for severed tissue. On channel 0 both readings vanish and he calls both severed. Try `--newborn` or `--cut split` to change the pupil. Each command runs two copies with identical starting randomness.

[Mendel](../mendel/cajal.py) develops a [validated genome](school/genome.json) into a 5 by 5 by 7 spring lattice using Spark's tissue interpreter. [The brain](../volumes/cajal.mjs) sends a pulse from the near face to ten plastic contacts. Their output moves the far face. Opposing displacements bias a sampled left or right choice. The chosen socket stimulates a separate specimen. A second pulse carries the signed difference between two sites on that specimen into the same brain, using a separate bank of contacts to report intact or severed.

[The school](../pandora/cajal_school.mjs) supplies the clock, resets fast motion between pulses and returns +1 or -1 after the report. Both banks learn from that single reward, weighted by local activity, orientation and how far the sampled action differed from its probability. Cajal never sees the graph or the correct label. The school defines the task and the available actions.

| Birth | First 80 lessons | Last 80 lessons | Fresh exam out of 160 |
| --- | ---: | ---: | ---: |
| 11 | 57 | 73 | 150 |
| 29 | 44 | 76 | 149 |
| 47 | 44 | 75 | 143 |

After 480 lessons each, the three brains scored 442/480 without feedback on new channels with altered lateral links. Swapping sockets after school gave 251/480. Separate pupils trained from birth with swapped sockets scored 454/480. This is a lead about choosing an informative intervention in one family of tissues. Cajal has yet to find an unknown break or decide for himself when to investigate.

### Replay or grow again

Use Node 22.17.1 and Python from the repository root. Give each new run a fresh output directory.

~~~powershell
python -m pandora verify cajal/school
python -m pandora grow "Let's try growing Cajal himself through Pandora. Give him his own genome, a volumetric brain and a school where he can learn to understand connectivity." --body Lab --test cajal_school --out spawn/local/my-cajal
python -m unittest pandora.test_cajal_school
~~~

[Prediction and controls](../log/2026-12-17/0826-cajal-school.md) · [Scores](school/scores.json) (correct reports, right socket choices). Each numbered file contains the genome, learned checkpoint, example traces and exam rows in order of intact flag, socket, channel, voltage, report and reward.

## Inspect the original reference instrument

Ask Pandora where a signal disappears. Cajal reads the graph that [Mendel](../mendel/voice.py) grew and measures what the [isolated tissue](../volumes/voice.mjs) actually transmits. This reference runs separately from the learner and the rolling loop.

~~~powershell
python -m pandora shelf cajal
python -m pandora cajal spark 0
python -m pandora cajal spark 2
python -m unittest cajal.test_probe
~~~

Compare the third pair of sites (163 and 161). Channel 0 is nine edges from both. Both moved by about .04133 at peak, yet their signed load stayed below 1e-12. Change to channel 2 and the load reaches −.03556. Channel 6 reverses the sign. Cutting the middle layer of edges leaves both sites still. An instrument that recorded only zero output would miss the distinction.

Each run starts from rest with one heard symbol and nine empty ticks. There is no self-signal. Each tap lists the two tissue sites, downstream bond IDs, minimum reciprocal edge counts (null if unreachable), largest absolute displacement per site, first tick above threshold (one-based or null) and signed load at the largest absolute response. The split uses the runtime's existing midplane cut throughout. Equal distances alone cannot establish cancellation. The experiment measures each difference at every tick.

[Prediction and limits](../log/2026-12-16/2130-cajal.md). For another organ, supply its reciprocal graph, source, paired readout and a matched cut in its own runtime. Directed connections need a different traversal. Send developmental changes back through Pandora and Mendel.

## Which neighbour did the Kraken learn from?

Run `python -m pandora.cajal_river` in the repository root with Node 22. Compare parsed JSON with [the record](river-results.json). The [protocol and controls](../log/2026-12-17/1234-cajal-kraken.md) describe how to regenerate paired measurements and change the probe polarity. Cajal observes frozen copies from the outside.
