## 2026-12-09 09:23 — Sleep probe in creatures: fruit fly +4 to +8 fruit at 1x-3x, grasshopper unchanged


Design and predictions: log/2026-12-09 07:59 (and its 08:40 addendum); part results: 08:23. Owner 12-09 08:38: "I like thinking of self
probes like the brain tidying up connections during sleep" -> the probe is called the **sleep probe** (code, site).

**Code.** `library/calib.py` `probe(strip, slots, knob)` works on any `DenseStrip`/`CalibStrip`; the probe grid now includes 1.0 itself
(the first grid, 21 log-spaced values 0.75-1.35, missed 1.0, so a 1x strip got 0.99 or 1.02; this touched only the fly runs' `cal`
arm at 1x: 18.9 vs 18.7 for seed 1). `library/density.py`: `CALIB=probe|probeg` probes every frozen averaged strip as it is built.
`fly/fly.py`: `CALIB=avg+probe` (adders), `EYECAL=1` (bearing eye scaled so its mean arrow on 72 static scenes, 24 bearings x 5/15/30 cm,
is 1). `fly/export_calib.py` -> `docs/fly/fly_calib.js` (gains for the toy + a calibrated reference flight).

**Fruit fly** (`ADDERS=part SEEDS=1,2,3 MS=1,2,3,0.5 WORLDS=10 python fly/fly.py eval`, four arms, TAG `_calib_{shelf,cal,eyecal,both}`;
raw `fly/results/fly_eval_calib_*.json`). Fruit per 20 s world, mean of 10 (world seeds 500-509, the same for all arms); shelf arm
reproduces log 2026-12-09 00:03 exactly.

| density | seed | shelf | adders probed | eye probed | both |
|---|---|---|---|---|---|
| 1x | 1 / 2 / 3 | 18.7 / 21.2 / 21.2 | 18.9 / 21.3 / 21.2 | 23.0 / 25.4 / 25.4 | 23.0 / 25.4 / 25.5 |
| 2x | 1 / 2 / 3 | 18.8 / 18.3 / 18.4 | 19.5 / 18.5 / 18.5 | 24.2 / 22.8 / 25.3 | 24.7 / 23.5 / 25.7 |
| 3x | 1 / 2 / 3 | 19.1 / 19.6 / 17.3 | 19.6 / 20.1 / 17.6 | 23.9 / 22.8 / 24.5 | 24.7 / 23.7 / 25.0 |
| ½x | 1 / 2 / 3 | 12.2 / 6.0 / 8.8 (0/5/20 crashes) | 11.3 / 5.7 / 6.2 (0/6/16) | 13.3 / 13.1 / 8.8 (4/0/48) | 12.4 / 12.7 / 7.1 (3/3/25) |

0 crashes at 1x-3x in every arm. Eye gains: 1.17-1.52 at 1x-3x (per eye copy, its own cloud), 1.35-2.65 at ½x.
- Prediction 6 (eye calibration +2 per seed at 1x, toward 25.1): **yes**, +4.2 to +4.3 at 1x, reaching 23.0-25.5 (perfect eye + exact adders 25.1).
- Prediction 7 (adder probe: < 1 at 1x, +0.5-2 at 2x-3x): at 1x yes; at 2x-3x only +0.1 to +0.7. With the eye calibrated it adds 0.4-0.9 in 5 of 6 cells.
- Prediction 8 (½x not rescued): **yes**. Eye calibration doubles seed 2 (6.0 -> 13.1) but seed 3 crashes 48 times.

**Fruit fly with the landing brake** (`BRAKE=part`, 1x, 10 worlds per seed; TAG `_calib_brake_{shelf,both}`): fruit / soft landings per
20 s / mean contact speed: shelf s1 10.4 / 8.2 / 3.7 cm/s, s2 14.9 / 9.8 / 8.0, s3 11.6 / 9.7 / 3.6; calibrated s1 11.7 / 9.5 / 4.1,
s2 16.3 / **0.0** / 9.4, s3 12.8 / 10.7 / 4.2. Seeds 1 and 3 better on both counts; **seed 2 loses every soft landing** (the longer eye
arrow leaves a residual speed its loom cell does not brake away). Not checked further. The brake was tuned around the short arrow.

**Grasshopper** (`[CALIB=probe] ARMS=parts KS=1|3 MS=1,2,3 WORLDS=10 python hopper/hopper.py eval`; raw `hopper/results/pond_eval_calib_*.json`):
relay delay line, adders and range cell all probed. Leaves per 90 s, shelf -> probed: k1 1x 9.6 -> 9.6, 2x 6.4 -> 6.6, 3x 6.6 -> 5.4;
k3 1x 10.5 -> 10.5, 2x 5.4 -> 5.8, 3x 8.5 -> 7.8; splashes 2x 41 -> 38 and 56 -> 55 of ~84 jumps, 3x 37 -> 48, 30 -> 43. **No help; a
little worse at 3x.** The grasshopper's eye (vision Stack, wiring gain 8 set by hand at 1x) is not probed; the loss is probably there.

**Toy.** `docs/fly/`: a "Sleep probe" switch (calibrated / as shelved; default calibrated): eye gain and each adder copy's gain (board and
brake adder; loom and number-to-angle cells as shelved). Checked in headless Chromium against `fly_calib.js`'s Python reference flight
(seed 1, 1x, brake off): positions within 0.085 mm over 0.6 s; no console errors. New page `docs/calib/` (live: the trained eye stepping
in the browser, raw and calibrated arrows), landing button, journal lines.

**Summary.** The no-retraining calibration that works is the self-probe against the part's own reference (its 1x answers, or its port's
spec). It is worth most where a part is off-spec in gain (the eye's arrow, 0.8 of a unit; the adder at 2x-3x). Eigen and geometric
corrections fail. ½x needs more points or a different part, not a gain. Next (my picks): a normalizer part (unit arrow by itself), a
probe stored with every shelf part, a probe for clocked chains (sine inputs), and probing the grasshopper's eye.
