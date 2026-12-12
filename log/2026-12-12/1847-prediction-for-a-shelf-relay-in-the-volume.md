## 2026-12-12 18:47 — Prediction for a shelf relay in the volume compiler


From the shelves, relay_avg_s3 declares x dip code and one tick per slice. Export [F,P] at density one using the averaged DenseStrip placement. Keep its actual float32 coefficients and evaluate state updates at binary64 for comparison with the portable runner. Predict the first difference from a matched quiet trace at ticks 1, 2 and 3 for the isolated relay, the relay fed directly from it, and the same join with one extra tick. Require both named traces to match the independent field computation within 1e-10 through reset. Failure means inspect lag, zero initialization and x-only coupling. Fixed-input adapter test, no qualification of long chains.
