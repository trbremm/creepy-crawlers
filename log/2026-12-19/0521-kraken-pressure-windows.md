# Which tick after contact matters?

Prediction before running. The [matched contact forks](0501-kraken-pressure-contact.md) found the first two ticks together shortened B's positive first hold to two samples while the first tick alone left it at 43. Reuse the Historian [swap witness](../2026-12-17/2157-swap-witness.md) and L231. Lookup returned no direct timing method. Pandora's storage-pressure route is unrelated.

Test all subsets of the first three post-contact ticks containing at most two active ticks, at onsets 112, 114 and 116 for A, B and C. Use the same two recipient-zero histories, native gain 4 and archived placements. Keep coupling off through initial contact. Compare controls, positions, velocities and contact samples through the first touch, then record uninterrupted hold and occupancy of that same side over the next 25 samples including the touch. First-step hits, simultaneous starts or misses are invalid and retained. Short means below ten consecutive samples. Report recontacts.

I predict tick 2 alone in B at onset 114 will fail to produce a short positive hold, while ticks 1 and 2 together succeed. If adjacent duration matters, the spaced pair 1 and 3 should be less effective than 1 and 2. Expect the two-tick positive shortening relative to disconnected in at least one of the two neighboring B onsets. Check how many other cases meet the same criterion. The memory and motor controller are unchanged. This tests coupling time in a simulator, not intentional release.

## Results

[Contact raster](../../kraken/results/wave-v1/windows.png) and [full records](../../kraken/results/wave-v1). Tick zero is the first contact sample. Windows control when the existing pressure signal modulates the eyes. Pressure generation continues, including when modulation is disabled. Within each posture and onset the two histories and all windows matched exactly through touch. In every intervention the first change in actuator commands occurred on the first enabled tick.

| Positive pressure in B | Off | 1 | 2 | 3 | 1+2 | 1+3 | 2+3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Onset 112 | 47 | 47 | 47 | 3 | 2 | 3 | 3 |
| Onset 114 | 43 | 43 | 3 | 3 | 2 | 3 | 3 |
| Onset 116 | 39 | 39 | 39 | 3 | 39 | 3 | 3 |

The prediction failed at 114. Tick 2 alone shortened the hold from 43 samples to 3. Tick 3 alone did that at all three B onsets. Ticks 1+2 transferred to 112 but failed at 116. Two consecutive samples of pressure modulation are unnecessary here. Negative-cue trials in B held for 39 to 48 samples. C retained first contact to the end of observation in every trial.

Across nine posture and onset combinations, a positive signal on ticks 1+2 shortened four holds below ten samples. The spaced 1+3 pair did so in five. The same counts using fewer than ten occupied samples in the first 25 were two and four. At A onset 114 both schedules gave a five-sample first hold. After 1+2 the animal recontacted the same target after one missing sample, giving 24 of 25 occupied samples. After 1+3 only five were occupied. No negative-cue window had a short first hold. Early A at 112 never had one even with positive pressure.

These are 126 deterministic trials, with no invalid first contacts in the selected neighborhood. The sign conditions also differ in amplitude. This is a timing comparison on a single learned pair, with three fixed starts and nearby phases. It cannot establish a special internal clock, purposeful rejection or transfer beyond those starts. Contact sampling is at 20 ms intervals, with shorter gaps unresolved.

### Replay

    node kraken/routes.mjs kraken/results/wave-v1 waveWindows 0
    node kraken/routes.mjs kraken/results/wave-v1 waveWindows 1
    node kraken/routes.mjs kraken/results/wave-v1 waveWindows 2
    python cajal/grove_windows_plot.py

The 114 single-first and first-two windows reproduced the previous contact tapes for every history and posture. Occupancies and command latencies were independently checked from the outputs. The plot uses Pillow and Windows Segoe UI. Next prioritize prospective selection of a hidden pressure relay in fresh worlds. A future motor check should balance signed opening magnitudes and separate visual timing from force at the touching segment.
