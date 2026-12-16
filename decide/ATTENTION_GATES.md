# How do the meadow gates behave with attention?

The [prediction](../log/2026-12-12/1759-prediction-for-four-meadow-gate-architectures.md) compares four short schools. The [frozen probe](../log/2026-12-12/1802-prediction-for-switching-the-frozen-gate.md) follows one odd start. The existing meadow board and shelf stay unchanged.

![Measured fear curves](results/attention_gates/fear.svg)

## Replay

From the repository root with Python, NumPy and torch, run the summary to read the saved evidence. The tests compare the trained and deployed computations, check both delays, run the living board with the hand teacher disabled and verify saved scores.

~~~powershell
python -B decide/attention_summary.py
Push-Location decide
python -B -m unittest test_attention_gates
Pop-Location
~~~

For a fresh run, choose a new output directory name. Use default meadow settings with no drive or latch overrides. Training refuses to replace an existing run. Evaluation writes to the selected directory. Omit training and use the default directory to evaluate the supplied checkpoints again.

~~~powershell
$env:GATE_RUN = "attention_repeat"
python -B decide/attention_gates.py
python -B decide/attention_eval.py
python -B decide/attention_bias.py
python -B decide/attention_plot.py
python -B decide/attention_summary.py
Remove-Item Env:GATE_RUN
~~~

## Port and limits

The selector receives two field arrows, (hunger, fatigue) and (fear, held). Hunger and fatigue come from the simulated body. A shelf eye and hold cell supply fear. The hand latch supplies held. One field tick later the port emits flee and rest. The same hand motor blend consumes them one more tick later. The existing selector teacher supervises training and fixed replay. It never supplies live commands. The first output of each fixed-width model comes from zero fields. The volume starts at zero activity and can retain earlier drives.

The attention block encodes the two fields into four numbers each with learned slot embeddings, one self-attention head, a residual path and a shared feed-forward sublayer. The first output token controls flee, the second rest. Spatial attention subtracts squared field separation divided by twice 1.5 squared from each attention logit. Only two positions exist. This is a fixed cross-field penalty, not a 3D neighbourhood model. Each plain and spatial pair starts with identical weights.

The standard volume uses two independent 73-parameter cells. The MLP has 20 hidden units. The new networks take the same 1,200 batches of sixteen 16-tick windows, with 13 scored ticks after warmup. Each pair of output channels shares one mean squared loss. The shelf ES pairs 1, 2 and 3 supply historical references. Their training objectives and exposure differ. No school was tuned after evaluation.

For the volume the density test resamples field and internal points. For the other three cores only the field rings change. Their standard readout reconstructs both input arrows to floating-point precision at all densities. The shared damage test removes fear from the inputs and preserves the original targets. It tests a lost sensory wire, not internal neuron death. Timing measures the Python gate adapter for 32 bodies, one CPU thread, median of seven blocks of 100 calls after warmup. It excludes eyes and physics.

The two live board seeds change the eyes and fear cell together. Every controller sees the same 32 initial worlds on each board. The worlds repeat across training starts. The 960 trajectories are paired comparisons. Food gives one point per item. Death costs five points regardless of cause.

## Transplant the two outputs

[Prediction](../log/2026-12-12/1810-prediction-for-crossing-flee-and-rest-in-seed-29.md) and [results](../log/2026-12-12/1812-the-transplanted-flee-gate-changes-food-and.md). The transplant uses the default seed29.pt. Leave GATE_RUN unset to use that checkpoint.

![Outcomes of four gate pairings](results/attention_gates/transplant/outcomes.svg)

To rerun on the same initial conditions with a new output directory, run from the repository root. Omit the directory argument on the scoring and plotting commands to analyze the saved data.

~~~powershell
python -B decide/gate_transplant.py decide/results/transplant_repeat
python -B decide/transplant_scores.py decide/results/transplant_repeat
python -B decide/transplant_plot.py decide/results/transplant_repeat
Push-Location decide
python -B -m unittest test_gate_transplant test_attention_gates
Pop-Location
~~~

Both frozen networks run for every creature. Each receives only the fields from that creature. Column zero supplies flee and column one supplies rest. An independent fixed-input test compares each channel with the original network called directly. The live test disables the teacher and checks the steering and speed equations on every tick. Worlds remain paired across all arms and both sensor boards in the bootstrap. Higher, equal and lower counts are per board-world pair. The two boards reuse worlds.

The body1.npz and body2.npz traces sample just before the physics step at seconds 0 through 119. Index trace by second, arm A-D, world offset from 53100, then field. The fields array lists the channels. The stored fear is current and the gate commands include both delays. Use scores.json for final outcomes at 120 seconds.

## Separate baseline from the change with fear

[Prediction](../log/2026-12-12/1815-prediction-for-crossing-baseline-caution-with.md) and [results](../log/2026-12-12/1818-fear-sensitivity-drives-captures-while-baseline.md). Leave GATE_RUN unset to use the original seed 29. All four creatures use plain rest. Baseline is the frozen flee output when fear alone is set to zero. Response is the difference between the output at sensed fear and that zero-fear output on the same hunger, fatigue and latch. Both readings use the same one-tick field delay. The two crossed combinations sum components from different networks before clipping to the normal motor range. Each intact combination passes its original output through directly after checking equality.

![Baseline and fear response](results/attention_gates/fear_cross/fear_outcomes.svg)

From the repository root, scoring and plotting with no argument read the saved run. The plot uses the earlier frozen sweep for its left panel. To repeat in a new directory use the following commands.

~~~powershell
python -B decide/fear_cross.py decide/results/fear_repeat
python -B decide/fear_scores.py decide/results/fear_repeat
python -B decide/fear_plot.py decide/results/fear_repeat
Push-Location decide
python -B -m unittest test_fear_cross test_gate_transplant test_attention_gates
Pop-Location
~~~

The saved per-second traces use the transplant format above and start at world 58100. The limits files count every live tick by arm and world, including the last tick before a death. Counts track raw commands below zero, above one and above one half. These counts refer to the delayed command actually being consumed.

## Can recent experience improve the choice of baseline?

[Control prediction](../log/2026-12-12/1822-prediction-for-scaling-fear-by-headroom-before.md) · [Regulator prediction](../log/2026-12-12/1823-prediction-for-a-history-dependent-meadow.md) · [Results](../log/2026-12-12/1827-headroom-scaling-and-a-cautious-regulator-that.md)

![Memory probe and live results](results/attention_gates/adaptive/memory.svg)

Start at the repository root with GATE_RUN unset. To read saved outcomes run the commands below. The probe passes four separate 19-second histories through the same memory update, then gives every branch identical fields for a second and queries the next decision. The chart uses the recorded probe and summary.

~~~powershell
python -B decide/caution_scores.py headroom
python -B decide/caution_scores.py adaptive
python -B decide/caution_probe.py
python -B decide/caution_plot.py
Push-Location decide
python -B -m unittest test_caution test_fear_cross test_gate_transplant test_attention_gates
Pop-Location
~~~

To repeat inference and training with new output directories use the following. Both use the saved seed29.pt gates. The two experiments have different sets of worlds and a different startup period. Compare arms within each.

~~~powershell
python -B decide/fear_headroom.py decide/results/control_repeat
python -B decide/caution_scores.py headroom decide/results/control_repeat
python -B decide/adaptive_caution.py train decide/results/adaptive_repeat
python -B decide/adaptive_caution.py test decide/results/adaptive_repeat
python -B decide/caution_scores.py adaptive decide/results/adaptive_repeat
python -B decide/caution_probe.py decide/results/adaptive_repeat
python -B decide/caution_plot.py decide/results/adaptive_repeat
~~~

For a positive change, divide by the distance from the source baseline to one. For a negative change divide by its distance to zero. Apply that signed fraction to the corresponding distance at the new baseline. A zero change stays zero. The adjustable version mixes the two zero-fear baselines and keeps the plain response fraction and plain rest output. A handwritten eight-second exponential memory feeds the six-unit tanh network. Its sigmoid output is the fraction toward the spatial baseline. The mixer uses that probability directly, without a threshold or sampling. Decision updates every 20 seconds use the previous tick's history. The existing motor delay is unchanged.

The training CSV contains both scores earned after the split. Networks use identical pairs and different initializations. The test stores five decisions, in order, in each board's changes array indexed by decision, policy, world and channel (recent fear, recent hunger, mix). For dead creatures ignore later entries. The held controls keep the memory inputs at the training mean with the rest of the board running normally. This comparison tests short-term conditioning. It does not update weights in play.
