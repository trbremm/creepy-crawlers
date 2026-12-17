# Can an adapter grow from the research itself?

Baseline b74bb4bb. L205 suggests a reset copy for an intervention. L38
suggests comparing numbers before pictures. The Chorus route knows its
field, material and input port by hand. Keep that route as a control.
Reuse the site writer, the DaVinci kits and bounded hive choices.

Prediction. One source grammar can recover scalar and packed state,
grow a different transition for each and find controls by testing pulses.
Compare the complete output with the original Python on fixed inputs,
including a third function with unseen names. Reject unsupported bodies
or a control that changes the picture without driving a state variable.
A missing transition cannot be recovered uniquely from saved scores.

## Outcome

From the repository root with Node and the local hive installed, run

    python -m pandora toy sphero/rocking.py --grow --live
    python -m pandora toy volumes/capacitor_probe.py --grow --live

Both started with existing Python source, no new metadata in either
research folder. The same extractor produced six feedback slots from a
tuple unpack and one from a scalar. It found eight tested routes on the
shell and four on the capacitor. The local hive selected motor → w and
drain → spill, both with facets. The rolling shell sends no commands
to a device. The pulse, initial state and unspecified parameter choices
are supplied. The original paper or experiment is not replayed.

Each route compares a held unit pulse for 18 ticks with a zero-input
twin, then releases it for 54 ticks. The score is the largest absolute
difference after release. For drain → spill it was 0.5. The states are
equal again after the transient. Requiring only a final difference would
discard this connection. The test can also miss real connections that
need a different initial state or a delayed input.

Edit feedback in research.genome.json to rewire returned values, then
rebuild by dropping --grow --live. Look at the new routes before changing
the toy's selection. No model is involved in saved rebuilds or playback.
A fresh growth resets the edits. The compiler always derives instructions
from the source. It ignores instruction edits in saved files.

Checks on this branch

- python -m unittest pandora.test_toy pandora.test_research_toy pandora.test_hive
  passed 19 tests. The generated numerical steps matched every returned
  value across 160 ticks per original with maximum absolute error 0 here.
  The comparison used varying motor signals and two grips on the shell,
  and fractional current, retention and drain on the capacitor.
- An unseen class with literal initialization and an import-time exception
  generated ten products in memory using a stubbed hive. Two steps at
  half retention gave 2 then 1. A separate indexed-state probe swapped
  feedback, changing [1,2] into [2,1] on release. Unknown calls, ambiguity
  and an inactive pulse were rejected. These are isolated compiler tests.
- python research-toys/check_pages.py passed offline in Chrome at 390
  and 1280 pixels, light and dark. On a one-tick pulse, tick two showed
  -0.0004109 for w and 0.5 for spill. Restart, another tested connection,
  drawing changes and genome download all worked.
- Repeating both commands with --check in place of --grow --live found
  no drift. Site check reported 182 entries and zero errors or warnings.

The boundary is the Python numeric step grammar, not arbitrary simulators.
The two tests support those steps at the tested inputs. They do not prove
automatic state inference on unknown code. Tensor libraries, external
solvers, general loops, hidden state and reports without runnable dynamics
need more evidence or additional compiler operations. No publication.
