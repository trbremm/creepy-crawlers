## 2026-12-12 00:10 — Bound the fly cut timing window

The initial run passed seed 1's two parity replays. I stopped it before
it reported any paired timing results. The generated runners take long
enough on full-length traces that each timed sample will use the first
1,024 board updates from each world after reset. Every retained output
still gets checked across all six 20-second traces. The paired timing
count, arm order, two-world pairing and decision margins stay as logged
in the [prediction](0006-prediction-for-emitted-fly-readout-cuts.md).
Timing characterizes those starting segments. The full traces establish
output parity through the later inputs and sensor changes.
