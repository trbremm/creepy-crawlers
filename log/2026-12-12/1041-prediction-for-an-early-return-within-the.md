## 2026-12-12 10:41 — Prediction for an early return within the tripod window

The initialized tripod satisfies strict three-contact support for more than 1.2 s, though it misses the full endpoint stability bar. Relax the prerequisite that a tripod hold for three seconds before attempting a path. Test returning from the measured transient window with the same capped local interpolation, starting the return at .28 s and blending to the tuck by .98 s. Compare with the predeclared two-way path from the supported tuck, keeping the 0.16 s three-contact release window, 80% restored four-contact final window and all drop, tilt and incidental-contact bars. No force or pose reset acts during a rollout.

Predict early return from the initialized tripod is easier than entry from four contacts. The stance palm needs to move about 10 cm inward from its wide placement. If it stays planted through the joint interpolation, friction should inhibit this motion. Then the next movement should step the future support palm inward while the other palm still helps, rather than trying to reassign the support and lift the opposite palm simultaneously.

Run `python biped/toddler_tripod_probe.py --transient-path --out biped/results/toddler_tripod_path_20261212.json`.

