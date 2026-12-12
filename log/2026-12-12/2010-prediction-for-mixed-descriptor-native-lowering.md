## 2026-12-12 20:10 — Prediction for mixed descriptor native lowering

Predict one typed descriptor with relay, explicit local-x adapter and fly operations should match recorded relay plus independent Torch fly within 1e-10, both portable and one native library, startup and reset. Reject missing adapter and cycles. Change axes, check mixed-width batch layout and delayed feedback. Reuse existing compiler for scheduling. Fixed-input test only.
