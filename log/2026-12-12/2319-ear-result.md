## 2026-12-12 23:19 — Listen for offset or change?

[Prediction](2318-ear-prediction.md) held. Run python cog/doppler_lag.py from root. [Probe](../../cog/doppler_lag.py) uses School 4 ear responses with an observer matching normalized templates for a known resting call. Isolated simulated spectra, stationary listener, air speed of sound assumed 343 m/s. Each condition reuses 3 noise seeds × 2,000 balanced trials, fixed random loudness per trial, independent .02 channel noise. Ties earn half. No trained decoder or live fly.

Steady ±1 m/s, broad ear direction from successive differences 51.40% at one step and 51.08% at four. Against rest 74.25% once and 86.26% averaging three estimates (extra comparison after initial run). Moiré respectively 50.08, 50.57, 72.13, 83.61%.

Increasing speed away or toward, 1 to 2 to 5 m/s at steps 0, 1, 4. Signed change accuracy rose from 69.60 to 96.04% broad and 65.94 to 92.76% moiré. The longer gap contains a larger speed change. A slowing approach can still have falling pitch. Next cross approach and retreat with speeding up and slowing down, then vary the emitted pitch. An unknown uniform shift of the source spectrum can exactly mimic Doppler.
