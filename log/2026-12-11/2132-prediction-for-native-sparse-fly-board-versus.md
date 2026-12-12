## 2026-12-11 21:32 — Prediction for native sparse fly board versus PyTorch

Predict the sparse compiled C++ runner wins small batches but CUDA wins large ones. Compare three shuffled paired rounds of host-visible p99 across 1, 8, 64, 80, 128 and 256 plus intermediate sizes. Check both flight traces including reset. Use measured winners, avoiding extrapolation across untested transitions.
