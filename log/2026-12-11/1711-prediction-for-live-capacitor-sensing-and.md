## 2026-12-11 17:11 — Prediction for live capacitor sensing and moving contact

Run the four-arm spatial feeding game with the same scheduled prey
and kicks in seeds 11, 29 and 47. Compare raw touch, buffered touch,
buffered touch-confirmed joint load and a version that clears
charge on a falling-load release. Use the same frozen reflex and
give every arm the same 0.5 stimulus deadband. Run with native
touch and repeat with fixed staggered two-tick touch gaps. All
reflex commands drive the arm. Score catches, deliveries, time
with arm contact, contact episode duration and command pulses.
The joint proxy is MuJoCo constraint torque divided by one segment
length, rather than a hardware sensor. The controller does not get
the gap schedule or contact truth.

The bridge can use same-direction load for up to six ticks after
touch confirms the direction, provided the load is at least half
its reference level. It cannot initiate a new contact from load.
Test the rule separately with a held obstacle, one masked touch
gap and a physical release. Predict the bridge responds during
gaps and the falling-load rule clears charge earlier after release.
I expect buffered sensing to reduce pulses in the game. Compare
delivery totals and contact duration before calling that useful.

Also slide a sphere past adjacent capsule sections in MuJoCo.
Compare independent capacitors with a single transfer of charge
from a neighbouring section when contact moves in the same
direction within one tick. Separate nearby taps, including opposite
directions, are controls. Predict some earlier commands on a
continuous slide, with no transfer across the separated gaps.
Fixture follow-up: the one-tick transfer also links two adjacent
same-direction taps. Require both neighbouring touch signals to
be above threshold on the transfer tick. Predict this rejects the
two-tap control and preserves the faster command on slides with
measurable overlap. Brief nonoverlapping slides may lose the gain.
