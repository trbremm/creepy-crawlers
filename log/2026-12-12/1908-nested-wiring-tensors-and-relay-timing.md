## 2026-12-12 19:08 — Nested wiring tensors and relay timing


Fixed-input replay, no training or live body. python -m volumes.tensor_demo batches two nested relay trees [2,2,6,6]. Clearing one child register kept the parent identical. Predicted and observed pulse-minus-quiet arrivals were [1,2,3] and [1,2,2]. Other ports matched exactly on both traces. Quiet startup alone rejected the edit at tick 1 on extra_tick (0.00071666 expected, 0.00193303 observed). Keep reset and quiet cases alongside timing tests. The flat relay, nested relay and fly round trips passed. 19 portable unit tests and 12 engine checks passed. See volumes/TENSOR_IR.md. Next compare equal-lag children with different gain before trusting a timing-only summary.
