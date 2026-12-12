# BOLT velocity school results

The temporal field helped during packet gaps, but **zero of three seeds met the full school bar**. The bounded reference beat both learned arms on the firm-floor gaps, and all learned seeds struggled to separate shell motion from ground motion during slip. The motor loop continues to use its existing observer.

## What was schooled

The [packet front end](../../sphero/school-motion-data.cjs) issues one record every 40 ms, 120 ms after the sample time. It uses a declared stationary interval to estimate bias and exposes projected shell velocity, gravity-resolved acceleration and presence flags. It advances past dropped packets. The handwritten leveling, calibration, packet deadline and gyro hold remain part of the baseline. Simulator velocity labels the exam only.

The [temporal field](../../sphero/school-motion.py) applies shared local rules along a bounded time axis, at each direction of a ring. The fixed dipole reads the velocity vector from the final field. There is no trained output projection. The current-only control uses the same parameter budget and replaces delayed input with current input. The school ran 360 CPU steps per seed on 140 routes, with seeds 11, 29 and 47 in each arm. Densities used 8, 16, 32 and 48 points, with 0.05 rad angular jitter away from the 16-point reference. Both exams used 70 fresh routes, 10 per profile. The second exam used identical frozen weights with larger reversed bias, stronger tilt, longer outages and different delay jitter. [Initial prediction](1632-bolt-motion-school-pre-run.md) · [Stress prediction](1632-bolt-motion-school-stress-pre-run.md)

## Accuracy and timing

One route passed if every scored sample was present and its vector RMSE was at most 0.10 m/s. The school required at least nine of ten passing routes in every profile and every seed. Learned-arm counts below pool the three models at stock density. Each exact reference ran once per route.

| Result | First exam | Unseen disturbances |
|---|---:|---:|
| Temporal field, all profiles | 138/210 | 129/210 |
| Current-only field, all profiles | 119/210 | 110/210 |
| Temporal field, firm-floor packet gaps | 16/30 | 6/30 |
| Current-only field, firm-floor packet gaps | 6/30 | 0/30 |
| Bounded encoder/IMU reference, firm-floor gaps | 10/10 | 10/10 |
| Temporal field, sustained slip | 10/30 | 8/30 |
| Temporal field, mixed disturbances on slick floor | 6/30 | 8/30 |

Across the 2,706 stress timestamps common to the legacy and school outputs, the legacy integrator had 0.223 m/s RMSE and the three temporal fields had 0.089–0.093 m/s. The legacy output covered about 9–11% of timestamps in the two gap profiles after it stalled. This pooled comparison includes the bias failure. In the stress slick-only profile, the legacy IMU estimate had full coverage, mean per-route RMSE of 0.056 m/s and 10/10 passes. Each temporal seed there had mean per-route RMSE of 0.131–0.161 m/s. The bounded reference passed 50/50 firm-floor stress routes and 2/20 slick or mixed routes.

## Information complexity

The [shelf probe](../../energy/probe.js) quantizes the two velocity components as one symbol. Five target motion amplitudes are crossed with five nuisance configurations, with identical true velocity across nuisances for each amplitude and time. Reset each trial. Probe ticks 34, 52 and 86 at 0.025 and 0.05 m/s resolution on independent selection and validation grids. The audit measures retained target bits, conditional nuisance leakage and unquantized response curves. This is a finite probe of the declared port, times and grids.

On the fresh stress validation grid the temporal outputs retained 2.00–2.32 of the available 2.32 bits, with 0.97–1.89 bits of nuisance leakage. The result identifies sensitivity to bias, noise, tilt or delivery changes as a group. It does not isolate a particular nuisance source. Cutting history changed the actual response curves by up to 0.184–0.221 m/s across the three seeds on the stress validation grid, exceeding the 0.05 m/s tolerance. Reject the cut in all three seeds. In the paired-history test, opposite earlier inputs followed by the same absent-sensor record produced first-suffix outputs 0.194–0.313 m/s apart in the temporal field. The current-only field gave identical outputs. This demonstrates use of bounded history, with no claim about how much state a longer task needs.

## Next school

Keep the bounded encoder/IMU reference for firm-ground packet handling. The next local skill is to estimate **when shell speed is trustworthy**, including sustained slip and the return to firm ground. Use matched shell speeds at different true ground velocities, and matched true velocities with different shell speeds. Compare a frozen traction-confidence port against encoder-only and IMU-only references, then test substitutions in the velocity school. This experiment used a known starting aim and stationary interval, one class of planar physics, and separate short episodes. Position, confidence and closed-loop motor gains have yet to be tested.

## Reproduce

From the repository root with Node and NumPy/PyTorch:

```sh
node sphero/school-motion-data.cjs school.json
python sphero/school-motion.py school.json school-trials.json.gz
node sphero/check-motion-information.cjs school-trials.json.gz school-information.json
node sphero/school-motion-data.cjs stress.json --stress
python sphero/school-motion.py stress.json stress-trials.json.gz --frozen school-trials.json.gz
node sphero/check-motion-information.cjs stress-trials.json.gz stress-information.json
```

[First exam, weights and traces](../../sphero/results/bolt-motion-school-2026-12-11.json.gz) · [First information audit](../../sphero/results/bolt-motion-information-2026-12-11.json) · [Frozen stress exam](../../sphero/results/bolt-motion-stress-2026-12-11.json.gz) · [Stress information audit](../../sphero/results/bolt-motion-stress-information-2026-12-11.json)
