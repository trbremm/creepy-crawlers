## 2026-12-12 16:47 — BOLT returns to a remembered thumper

[Prediction and pilot runs](1638-prediction-for-bolt-remembering-a-sound-field.md) · [nine paired simulations](../../sphero/results/bolt-sound-map-2026-12-12.jsonl) · base d25cb615

A failed approach can teach a return. At (1.23, .66), seeds 17 and 103 ended 31.4 and 24.1 cm away after three contacts each at the 22 s cutoff. Refitting all the places heard along those unfinished routes supplied (1.234375, .65625) on both returns. Both ended 1.2 cm away in five seconds without contact.

Three new sources by three sensor seeds. Matched initial histories, ordinary three stones, 12 J budget, equal loudness, 10.05 Hz. Each trajectory changes the next sample. Medians include timeouts. The idle 2.1 s simulated clock calibration is outside drive time and modeled energy.

| Trip | Within 15 cm | Drive seconds | Drive joules | Contacts total |
| --- | --- | --- | --- | --- |
| First | 7/9 | 15.42 | 5.17 | 6 |
| Return with sound | 9/9 | 5.66 | 1.52 | 3 |
| Return after erasing sound | 7/9 | 15.42 | 5.17 | 6 |

The [sound layer](../../docs/bolt/recall/sound-map.js) shares terrain places. The curved tree summarizes occupied patches and routes reads. Cutting either direction withheld recall. The ear writes drift-corrected phase, amplitude and three spectral bands. Only phase and position supply the range-change fit. The scorer and renderer know the source. Without propagation delay the control gave no fit. Without tuning the shifted tone also gave no fit. With tuning the control finished 3 cm away.

The survey legs, propagation speed (4 m/s), fit and single correction are scaffolding. All trips assume the same starting point and a stationary source. A single tone at equal ranges can sound identical in different places. Place recognition remains open. Test a mirrored pair with the same first leg and let the body choose a second leg. Obstacles can block the fixed probes. Try the passive [arrival check](../../sphero/ARRIVAL.md) before assuming a real surface preserves this signal.

Run node sphero/check-sound-map.mjs and python sphero/check-sound-browser.py (Playwright and Chrome). In the arena plant at 54% across and 22% down. Chrome showed four waypoints and 2 cm, then one waypoint and 3 cm on Return. Forget sound preserved the displayed terrain count and restored the survey.
