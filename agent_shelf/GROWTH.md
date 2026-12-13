# When should a brain grow?

A delayed reader sees the same message for histories **000** and **100**.
The first sign was different. If the owner later asks about that first
sign, the reader cannot reconstruct it. Where should another connection go?

At tick five the three existing outputs and one new relay say
`(0,0,-1,-1)` for both histories. A second relay attached to the first
new one adds -1 for 000 and +1 for 100. No second branch from the original
outputs can make this distinction at the tested precision. A two-step
buffer of the original third output also recovers it.

That last control changed the answer. **Grow access to the missing time
first.** This experiment found no need for additional learned volume when
the designer could store the previous values.

## A small autonomous decision

The builder replays a calibration set, finds histories that still share a
message, tries each allowed addition and keeps the one separating the most
previously confused pairs. Existing outputs remain available. Growth stops
at full separation, no improvement or two additions. Every new port can
itself become a source. Storage wins ties when available.

This is a hand-written search over compiled frozen parts. The signal travels
through the actual [shelf relay board](../volumes/boards/relay.json) and
its trained recurrent field dynamics. A Python reader and optional external
buffers supply the lookup and storage. The rules for generating candidates
and deciding when to stop are supplied by the experimenter. This tests
information criticality, defined here by which questions become impossible
if a distinction is lost. No claim about a dynamical phase transition follows.

## First give the reader the clock

A history is three independently signed pulses on ticks 0, 1, 2 followed by
silence. Read once at tick 3, 4 or 5. We vary the three existing output lags
between 123, 134 and 124 ticks by changing explicit delays after the head.
One extra relay can read the input or any output. Compare the nine combinations
at equal weight. Each decision sees the same calibration pulses.

| Rule | History accuracy | Separated pairs of 28 | Future questions of 127 |
|---|---:|---:|---:|
| Original tick-three reader | 30.6% | 22.67 | 19 |
| Recalibrate only | 50.0% | 22.67 | 19 |
| Uniform over four relay placements | 60.5% | 24 | 39.5 |
| Highest output variance | 58.8% | 24 | 33 |
| Most newly separated pairs | 89.1% | 27.11 | 100.33 |
| First missing lag available from the diagram | 89.1% | 27.11 | 100.33 |
| Store the selected source for one tick | 88.9% | 27.11 | 100.33 |

The diagram alone reproduced every placement including one abstention.
For weaker pulses targeted and stored accuracy both reached 88.9%. With
the middle pulse erased both gave 44.4%. No method can reliably infer an
independent sign that never reached the sensor. The measured breadth is
about possible decoders, so recalibration can raise accuracy without
changing that count.

## Now hide the clock

Pool all three read times, give a single reader no time label and select
one shared design per layout. With one addition all three designs separated
24 pairs, leaving seven questions available. The tick-four diagram rule
again chose the same first tap. Exhaustive search over two branches on
original sources still failed on 123. We therefore exposed the new port
and repeated the decision with fresh test amplitudes.

| Starting lags | Best pairs with up to two original-source relays | Growth allowed from new ports | What the storage-first builder chose |
|---|---:|---:|---|
| 123 | 24 | 28 | Store lag 3, then store the result |
| 134 | 28 | 28 | Store lags 1 and 4 |
| 124 | 28 | 28 | Store lags 2 and 4 |

For all three layouts, the recursive relay and storage designs each recovered
**all 1,728 test presentations** across three amplitude seeds, eight sign
patterns, eight repeats and three times per layout. Each reached all 127
questions. The relay version went from three to five 32-point modules.
The storage version retained three modules and added two scalar samples of
history. Both added two reader inputs. These alternatives have different
costs. The search evaluated temporary candidates and no energy advantage
was measured. Full recovery is limited to this finite family of pulses.

**One tick farther** exposes the boundary. At tick six the storage design
still separated 24 pairs. The shared reader identified only 12.5% correctly.
Recalibrating at six restored 50% on the same probes. The oldest sign had
fallen outside the nominal five-tick window. On these probes the remaining
codes could answer seven questions. A stale reader and a missing distinction
were both present.

## Replay and challenge

~~~text
python -m agent_shelf.information.growth
python -m agent_shelf.information.growth_clock
python -m agent_shelf.information.growth_recursive
python -m unittest agent_shelf.information.test_growth
~~~

[One addition](information/growth.json) · [Hidden clock](information/growth_clock.json) · [Growth decisions and trials](information/growth_recursive.json)

The frozen checkpoint is relay_avg_s3 at density one. Seed 34 generates four
amplitude samples per history, uniform from .45 to .85. Seeds 35–37 test
one-step and hidden-clock choices with eight samples each per history.
Seeds 38–40 test recursive growth. Seeds 41–43 test refitting at tick six.
These seeds vary stimuli, not trained weights. The weak range is .15 to .45.
Each trial resets the board. The three readings of one history are correlated.
The reader votes among nearest calibration examples in ternary Manhattan
distance with a ±.10 dead zone and first encountered label breaking ties.
Two histories separate if their observed code sets are disjoint. The
[incidence zeta](information/breadth.py) counts Boolean questions up to
complement recoverable after any one known sign flip or none. It is an
exact count on sampled messages. No loop score was used to select growth.

To replay the opening pair, use the test named test_hidden_sign. Try
changing the threshold in [growth.py](information/growth.py) and rerun
the three studies. A useful next challenge would hold the same tapped
values fixed while varying a past relation that a simple delay cannot
supply within the available storage. Compare the new dynamics with
an equal-memory control before claiming an advantage for learned tissue.
