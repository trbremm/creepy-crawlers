## 2026-12-13 01:38 — Prediction for braking direction from recent acceleration


Independent falsification attempt for the proposed brake. Does integrating 32 body-forward samples estimate direction, or merely recent velocity change? Reuse 144 prior exam cases, score only at repeat onset against simulator truth held outside the estimator. Predict at least one wrong direction or missed brake since the window starts after the ball has moved. Compare accumulating from rest excluding three samples beginning at the first detection. Check sensitivity to a hypothetical constant +0.005 g offset and show first failure. No tuning, no physical sensor claim.
