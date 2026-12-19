# Does an onset tag beat the slow tap deadline?

Refs #440, lab 400. Prediction at e8d821d68 before replay. Follow the
1946 tap-spacing handoff and its L13 six-slice relay. I expect the
three-tick delay alone to lose slow pairs. Saving one detector onset
per write should recover some retrospective scores but cannot make
delivery timely or restore merged events. Reject that account if equal
delay retains most slow pairs or if two-high confirmation is timely.
Keep seeds, densities, quiet trials, handwritten control, deadlines
and frozen probability crossings from the original simulation. This
is the earlier author's follow-up, with no independent verdict.

## One tag per write still drops events

Run python -B -m library.tap_deadline from the root with CPU PyTorch.
The assisted replay took 86.96 seconds. No training or hardware.
[Code](../../library/tap_deadline.py) and [per-gap counters](../../library/results/tap-deadline.json).
Reuse library.tap_spacing.taps and replay with seeds 11, 29, 47.
All original per-gap counters matched tap-spacing.json including
quiet, catch, handwritten, frozen ear and stretch. Repeated inputs
across densities are paired. Each row has 252 scheduled pairs per
density, seven gaps and 12 streams per seed. The two sensors have
nominal sample intervals 20 and 100 ms. Keep pulse_score unchanged,
from 50 ms early to max(150 ms, two nominal samples) late with no
extra pulses and one match per tap.

Compare direct detector onset with shifting the same detections by
three received samples (none clipped), the first high of a two-high
write, and its second high when qualification becomes knowable.
The external timestamp scaffold keeps the oldest unused detector
onset within six ticks before or at the first high, in order, one
per write. Untagged writes retain arrival time. No target matching
until scoring. A tag reports past time and grants no early access.

| Ear / sensor | Hand | Onset | Delay 3 | First high | Confirm | Tag at 0.5, 1, 2, 3x |
|---|---:|---:|---:|---:|---:|---|
| Easy / fast | 201 | 232 | 232 | 232 | 232 | 232 each |
| Hard / fast | 201 | 187 | 187 | 187 | 187 | 187 each |
| Easy / slow | 31 | 15 | 0 | 0 | 0 | 14, 15, 15, 15 |
| Hard / slow | 31 | 119 | 0 | 0 | 0 | 64, 65, 65, 64 |

All columns except tag were invariant across densities. On hard / slow,
only 57 of the original 119 passed with tags at every density. Each
density lost 62 and gained 7 or 8 previously failing pairs. None of
the retrospective successes passed at confirmation. Quiet controls
gave 142/144 clean records for each arm at every density, with both
false detector writes preserved. All 16804 away samples were quiet.

Delay alone suffices here. Keep direct event onsets available to the
deadline reader and test the stretched level separately for holding.
No evidence yet for live adoption, independent verification, new worlds,
a physical ear, downstream fly use or a learned timestamp pathway.
The existing pool lead stays open. No fly rerun or adoption decision.
