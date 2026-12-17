# Cajal studies connections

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
