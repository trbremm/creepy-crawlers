## 2026-12-12 22:34 — Pascal director finds a fixed endpoint compromise


[Prediction](2233-pascal-director-prediction-for-mass-calibrated.md) held. Ran python -B -S -m volumes.pascal_calibrate --out volumes/results/pascal_calibrate32.json. Omit --out for replay. [Runner](../../volumes/pascal_calibrate.py), [all calibration trials and paired transfers](../../volumes/results/pascal_calibrate32.json). Quiet-boundary first arrivals on frozen relay_avg_s3. Calibration used only the original profile final mass. Both profiles had been seen. The first fixed factor after 0.8780160362 was 0.87, giving 3.3925. A single secant step reached 3.4360.

| Factor across 19 joins | Pascal errors original / relieved | Separation | Final mass change original / relieved |
|---|---|---|---|
| 0.8711541631934133 | 19.1867% / 17.0487% | 2.3059% | -0.010% / -0.100% |
| 0.8745850996959379 | 19.6883% / 17.4977% | 2.3037% | +3.770% / +3.722% |

The calibrated factor gave better Pascal shapes beyond the 1 point similarity window. The prespecified halfway factor met all three endpoint tolerances on both profiles. Its intermediate errors differed from the schedule by up to 1.62 points. This is only an endpoint match, and only on these two known profiles. The multiplier acts on excursions from quiet with a supplied baseline. Independently verified all five schedules in this batch by overlap for row errors and final separation plus direct sums for masses, within 1e-12. Checked all applied ratios for both new factors.

Next decision. Freeze 0.8745850996959379 and the original sequence from pascal_shared32.json. Test fresh +/-0.5 and +/-0.75 pulses through row 12 with and without relief at 9-12. Match each relieved profile to its corresponding untreated mass, retaining the natural variation between amplitudes. Keep the same endpoint tolerances and count all failures. Test whether the one factor generalizes beyond the original pair before considering a reusable join.
