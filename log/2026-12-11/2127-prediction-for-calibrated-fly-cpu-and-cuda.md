## 2026-12-11 21:27 — Prediction for calibrated fly CPU and CUDA crossover

Predict a noisy crossover and a sustained CUDA advantage above it. Measure synchronized host-visible p99 for the same binary64 board and input streams, one CPU thread, alternating device order over three rounds. Fit a cutoff only across a consecutive upper range of sampled sizes where CUDA wins at least two rounds and median paired p99 is at least 10% lower. Validate independently including intervening sizes. Default to CPU outside the calibrated range or on profile mismatch.
