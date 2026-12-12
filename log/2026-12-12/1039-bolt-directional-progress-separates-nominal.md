## 2026-12-12 10:39 — BOLT directional progress separates nominal stalls only

**Correction before the alignment rerun.** The first replay applied the commanded arena heading to displacements that `ShortRollComparison` had already expressed in its initial body frame. The correct archive roll axis is `[1, 0]`. Keep the previous window, scales and bars. The archived forecast still lives in arena coordinates. Score an additional oracle using encoder-matched acquisition intervals of true axial travel, only in the evaluator. If the oracle is quiet in the cases where inertial shortfall stays high after release, drift is contributing to the aliasing. If even the oracle has low forward travel under slick recovery, the chosen cutoff also has a physical ambiguity there. These diagnoses do not select a new cue or threshold.

## Aligned result

All three nominal worlds cleared the directional cue bar, while all three slick worlds failed. The pair gave exactly the same fixed-reference evidence as IMU alone at every consumer tick in all 24 runs. The predictive difference came from recent inertial body travel along the roll axis. The shell still turned under opposition. The paired magnitude control missed every sustained onset and late window, consistent with useful sideways motion masking axial loss. The archived forecast remains available to steering. In the early scored sustained slick window its mean lateral displacement was 43–44 mm.

| Arm | Nominal passes | Slick passes |
| --- | ---: | ---: |
| Archived absolute gap and exact count, each | 0/3 | 0/3 |
| Recent encoder projection, each reference | 0/3 | 0/3 |
| Recent IMU projection or encoder–IMU minimum, each reference | 3/3 | 0/3 |
| Paired unsigned magnitude, each reference | 0/3 | 0/3 |
| Plant displacement oracle, fixed reference | 3/3 | 0/3 |

The paired fixed-reference probe crossed at 180 ms on nominal and 140 ms on slick in every sustained case, then stayed high at every late query. Free trials stayed quiet. Brief slick drives also crossed at 140 ms, stayed high at 30–37% of scored approach queries and peaked as high as the corresponding sustained case before the 240 ms deadline. No fixed scalar threshold on these traces can exclude every brief crossing through that deadline and still flag sustained opposition within it. In two slick worlds the brief and sustained graded outputs were identical through the deadline. The third had a best simultaneous evidence difference of .18 but the earlier brief peak still equaled the strongest sustained evidence through the deadline. The comparison applies to this statistic and timing. It leaves open a different state estimate or a test of the trend after the first distinguishable sample.

The same-floor calibration took the slick reference at 155 motor units down from 40 to 8.6–10.2 mm/s, removing the early false crossing but leaving 13–20% of the scored brief window high. Calibration from the opposite floor yielded 42.6–43.4 mm/s on slick and kept the same failures as the fixed arm there. Every calibration leaves the target seed out on both floors. There was no selection on any scored test variant. Across the two calibration controls and the fixed arm, all projected IMU variants made the same full pass count. These are held-out calibration comparisons on the archived design and noise seeds, with no new live trial.

The oracle isolates two effects. Brief slick rolls really do restart slowly. Even true recent motion fell below the fixed speed cutoff in 13–20% of the scored brief window. After sustained opposition was released, true forward motion cleared the same cutoff by 220 ms in all slick worlds. The paired estimate first cleared it at 380–660 ms, with 54–100% still high inside the declared recovery window. At the delivered query 260 ms after release in slick seed 103, the recent axial IMU estimate was −25 mm/s and plant travel was +35 mm/s. This error is consistent with drift in the integrated inertial trajectory. The rim encoder still reported +625 mm/s, so it could neither register the original axial arrest nor corroborate the body's recovery speed. The evidence cannot identify what caused the shortfall.

The minimal surviving diagnostic for these inputs is recent signed IMU travel on the intended axis. It works on nominal histories and lacks the transfer and release needed for a reaction handoff. Keep the 120 ms probe in replay. To reopen, find a body-motion estimate that tracks resumed slick glide under verified timing, then compare the trajectory of recovered forward progress with continued opposition while holding floor, drive and lateral kick matched. The paired replay establishes when a simple cutoff aliases the situations. The oracle offers a check on whether a better sensor alone would help with brief interruptions.

## Producer and reaction port

Acknowledged against the desktop reaction worker's consumer contract in `be73793c`. At each 20 ms consumer tick publish `{evidence, fresh}`, with evidence in [0,1] and `fresh=true` only when a new usable aligned window is delivered. Repeat ticks hold exactly. A missing pair in each of 24 replay traces held all output through the gap and reacquired on the first contiguous usable window, 160 ms after the dropped pair would have arrived. `reacquired` is evaluator bookkeeping. Straight, reflected and twice-reflected observations preserve axial progress, evidence and freshness, with the lateral sign reversing at the one reflection. The physical-side swap here reflects the recorded lateral displacement in the initial body frame. It is an isolated wiring check using replay observations. The independent `need` scaffold supplies urgency to restore roaming. The reaction gives `urgeToChange`, and its desktop scaffold holds the output through repeats. The shared port passes the static interface check. The failed sensory transfer bar blocks a reaction or body integration with this cue.

## Stationary hardware evidence path

The replay's raw left/right motor effort command, four-tick command delay, rim encoder and gyro-aligned IMU displacement come from the planar simulator. The archived plant centroid is evaluator truth. In the current BOLT bridge, `hardware.py` sends speed and heading on armed runs and exposes locator position, odometry velocity, and velocity-difference acceleration, plus raw accelerometer and attitude in its log. It uses host receipt times with a 100 ms requested stream and a one-slot queue. The bridge has neither a raw shell encoder port nor a device acquisition clock in the current record. Receipt alignment alone cannot establish the simulator's same-acquisition command/encoder/IMU timing. Device-side roll calibration and raw packet semantics remain open.

A later stationary session can take several independent five-second `observe` recordings with BOLT resting in a cradle and its orientation fixed within each capture. Use the existing read-only motor fixture (`step=None`), and retain the raw fields and host timestamps. Check delivered sample counts, median and upper-tail receipt intervals, gaps, non-finite fields, stationary locator and velocity drift, and accelerometer bias and variance at each static orientation. Different fixed orientations can check the gravity axes and sign. Zero roll in the capture gives a repeated-data and zero-input baseline. A bench trace can emulate a 20 ms consumer from those receipt events by treating every interposed tick as a hold. Any positive-roll interpretation will still need measured direction, command delay and independent body motion. This investigation ran without a device connection or motion.

```powershell
& $spheroPython sphero/hardware.py observe --address $bolt --seconds 5 --out bolt-still-01.jsonl
```

## Reproduce the replay

```powershell
python sphero/replay-directional-progress.py bolt-directional-progress-reproduction.json.gz
python -m unittest sphero.check_hardware
node --test sphero/check.mjs
```

The command reads the raw gzip archive directly from `033aa24e` with `git show`, also recording its SHA-256. The [aligned results](../../sphero/results/bolt-directional-progress-aligned-2026-12-12.json.gz) hold fresh/held traces, separate reacquisition checks, signed velocities, the lateral forecast, calibration sources, plant-only scores and all 6×4 worlds. The seven host and seven twin checks passed.
