## 2026-12-13 14:59 — Prediction: can the kneeling toddler feel the drift the oracle used

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L80 Perfect knowledge separates body from mind: given its true sideways drift during the hold, the kneeling toddler's third lift passed 19/20 fresh starts (clocks 6/20); upright toddler 144/144 with t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 14:58: "RESEARCH: replacing the perfect knowledge with what the toddler can actually feel, or a first forward step in 3-D with perfect knowledge." Acting as Research Manager; Treasurer and Specialist Coordinator roles done by the same agent, in sequence (disclosed).

**Treasurer's allocation.** The felt-drift test is cheap (about 1 s per 14 s trial, the hook and touch zones exist, the oracle result gives the bar) and decides the palm line's next step: spend most effort here. A forward 3-D step with perfect knowledge needs a new controller (step timing, swing, foot placement); a bounded probe only: reuse the upright support scaffold (ideal COM) and add a forward swing-and-place, one design, <= 16 starts per size, stop at the first screen. Reserve time to log and publish.

**Uncertainty.** The oracle fed back the true sideways COM offset c (Kp 30, Kd 0 to 10 all passed, so velocity is not needed). Rival: the soles/knees/palms report load, and load moves ahead of the weight when the body tips (L32, L70); with four contacts the load split may also depend on posture, not only on where the weight is.

**Comparison** (`biped/felt_palm.py`, same clock, same starts, same 6.5 s onset and fade-in, feedback along the same shift direction; only the signal changes):
- oracle c (control, reproduces 6/6 dev);
- load share: (planted side - lifting side) touch load, palm + knee zones, / body weight (Codex's touch zones, toddler_touch.py);
- knee share: the same with the knee zones only;
- felt pressure centre: touch-weighted sideways position of the touch zones in the pelvis frame (positions from the body's own joint angles), minus the zones' unweighted centre.
Each felt signal's reference is its own trajectory in 6741 (no simulator COM anywhere); gain grid scaled by the felt/true slope measured on 6741's hold (one number), then x{1/3, 1, 3}. First, offline: how well each felt signal tracks c during 6.5-9 s on dev starts (R^2).
Prediction: the pressure centre tracks c best (R^2 > .8) and passes >= 5/6 dev, >= 15/20 fresh; plain load share tracks worse (posture mixes in) but still beats the clock (6/20). If every felt signal fails while the oracle passes, the gap is a sense the toddler lacks (then: learn a map, as the upright toddler did).
