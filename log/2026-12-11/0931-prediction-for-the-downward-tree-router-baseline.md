## 2026-12-11 09:31 — Prediction for the downward tree router baseline

Build a hand router on the existing flat and hyperbolic frames (angle 0.7,
edge length 1). Each parent offers two output sockets, one at each predicted
child position. A child listens to the nearest socket in the preceding
three-phase layer. The same rule is used at every node. Compare geometries
with matched position jitter at seeds 1–3, from 8 to 128 leaves.

I expect exact one-hot routing at 8 leaves in all curved placements and
stronger routing in the curved tree at 128 leaves. Test each address fresh
and after every different address, with the old activity left in place.
The predicted settling time is one tick per edge with a continuously
driven root. This is a geometric baseline for the planned school.
