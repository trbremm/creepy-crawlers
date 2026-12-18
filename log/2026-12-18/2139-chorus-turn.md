# Can Chorus carry the sign of a brief turn?

Prediction from fba4e74c9. Reuse the delayed rolling port from e958b0fa4
and the four-slice layout behind L233. Equal opposite turns should still
be distinguishable after a common ending. The single drive in
volumes/chorus_choice.py adds .6 times the cue to signed velocity, so
equal opposing input terms should erase the distinction before memory.

Run python -B -m pandora.chorus_turn with OPENBLAS_NUM_THREADS=1 and
python -B -m unittest pandora.test_chorus_choice. The existing binary
school fits two ridge projections for delays 4 and 22. Freeze each
before replay. Each seed has 64 pairs with identical noise inside a
pair. Require both projected signs correct. Columns printed at each
delay are binary history, graded two-sample turn ending in quiet and
the same turn with cancelling translation.

All layouts passed 64/64 per seed at delay 4 on binary and graded
inputs. At delay 22 the results for seeds 71, 72 and 73 were

| Layout | Binary | Graded |
| --- | --- | --- |
| Four slices, first driven | 28, 14, 29 | 50, 26, 56 |
| Flat, matched link count | 0, 3, 6 | 10, 29, 26 |
| Four slices, all driven | 10, 11, 3 | 38, 59, 19 |

On seed 72 both alternatives beat first-slice drive on the graded
question. With cancelling translation the paired states were identical
at every tick and no pair passed. This is a constructed ambiguity.
The signed coordinate is supplied and the test uses two specific delays.
It does not establish a gyro calibration, integrated angle, physical
stabilization model or self-motion attribution. Keep angular rate and
translation on separate inputs, then test matched passive and driven
rotations. No live board changes.
