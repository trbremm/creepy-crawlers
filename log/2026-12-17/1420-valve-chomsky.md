# Can the second arrival tell when it was launched?

Lab 217, fixed replay at e916f3e55bf6abf97cde2f9e2b88ffc2acce7796.
Lookup branch valve echo returned L237. Reuse the [strict relay](1407-valves.md)
and two-tick paired walks on 237-239. Hold wiring fixed for both origins.
Prediction from intelligibility: a delayed copy of tick zero and a new
launch at tick two produce identical relay histories even when AB becomes
AD at tick two. Any differing pending wave or reply would refute this.
Supply B polarity at birth alongside the pulse and pass second replies
only on agreement with current B. Expect separation on switch alone.
Swap stamps as a negative control. Score silence for echo AND exactly
one correct renewal, ignoring first replies. Keep inhibition unchanged.

    python -m pandora.valve_chomsky

## Result

[Replay and witness printer](../../pandora/valve_chomsky.py). Each condition
weights repeated probes by multiplicity. On seed 237 port B the second
walk starts at (2,1,0) at tick 2. At tick 5 both histories emit -1 at
(4,1,-1) under AD. The copy carries +1 and renewal -1. Under AB both
emit +1 and both carry +1.

| After | Equal histories | Raw renewal right / multiple / wrong / silent | Joint bare | Joint B bit | Joint swapped |
|---|---:|---:|---:|---:|---:|
| AD | 1536 | 1513 / 8 / 4 / 11 | 0 | 1513 | 0 |
| AB | 1536 | 1514 / 10 / 4 / 8 | 0 | 0 | 0 |

This collision is constructed at the input boundary. The harness supplies
birth time and exact delayed transport, including an oracle association
of the birth bit with each arrival. Only the comparison of two polarities
is local. The switch makes this bit a perfect provenance oracle for all
1536 pairs. Zero extra bits cannot distinguish identical histories, so
one is minimal here. The other 23 failures remain renewal errors.
A constant question erases the distinction. No natural echo frequency,
learned tagging, live body or new shelf capability follows. Next test
a source contact that toggles on independent launches, including a
second toggle before return to expose aliasing.
