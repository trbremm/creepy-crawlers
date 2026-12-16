## 2026-12-12 00:14 — Emitted fly readout cut costs

[Pre-run prediction](0006-prediction-for-emitted-fly-readout-cuts.md) ·
[Timing window amendment](0010-bound-the-fly-cut-timing-window.md) ·
[Raw timings, replay fingerprints and schedules](../../volumes/results/fly_cut_emitted_20261212.json)

The base was the clean `origin/main` checkout at `2e72085883b8a17597fd17614706b2ae3534e2e0`.
The descriptor, streaming adapter and browser fixture loader derive from
`f4fd87c2c8386e043280b4df53ee36b3e2c05bd4` on
`origin/codex/volume-followups-2026-12-11`, whose
[archived live comparison](https://github.com/trbremm/creepy-crawlers/blob/f4fd87c2c8386e043280b4df53ee36b3e2c05bd4/results/fly_compiled_20s.json)
matched six 20-second trajectories. Main has the same frozen `fly_field.js`,
`fly_parts.js`, `fly_norm.js` and `fly_calib.js` blobs as that probe's
`f51f9e33` fixture base. This run captures from main's current stock toy and
uses main's scalar emitter. The raw report fingerprints the fixture files
as read and the exact generated input traces. The protocol is fixed-input
replay, with the live body supplying inputs before the timer.

To reproduce from the repository root with a fresh output directory:

```powershell
New-Item -ItemType Directory .fly-cut-replay
python -B fly/compile_field_probe.py .fly-cut-replay
node fly/compiled_flight_probe.mjs .fly-cut-replay .fly-cut-replay/timings.json
```

The Python probe lowers the same frozen 1× weights for each full/cut pair.
Both arms use dead-node elimination. Climb and turn declare only x in
the cut arm, while lean, level and steady still declare both axes. The
Node probe records all five shelf adders' input pairs and outputs, then
checks the unquantized output components after a cold reset in each world.
The benchmark runs only the five emitted adders. Physics, sensory
computation, capture, input prepacking for the packed arm, import,
construction, reset, warm-up and correctness checks sit outside the
timer. Both timing paths include a checksum of the consumed outputs,
checked after timing every fresh replay. The adapter path additionally
packs new slot/value pairs per adder call. The same output use and
frame order apply to both variants.

### Executed work and retained storage

Each board update executes every assignment in its five emitted schedules.
The cut deletes 32 additions, 32 multiplications and 94 reads from
numbered slots per board update. The tanh and delayed-read counts stay
equal. Both arms read the same 48 delayed source slots per adder, 240
across the board. The emitter retains two JavaScript arrays per adder.
The cut removes 128 slots of rolling-array capacity across the board,
all for transient calculations whose values were stored with the history.

| Weight seed | Scalar operations per board update, full → cut | Rolling-array slots, full → cut | Capacity saved |
|---|---:|---:|---:|
| 1 | 7,750 → 7,686 | 15,540 → 15,412 | 0.82% |
| 2 | 8,520 → 8,456 | 17,080 → 16,952 | 0.75% |
| 3 | 7,500 → 7,436 | 15,040 → 14,912 | 0.85% |

These are array lengths and recurrent source counts. V8 backing-store
bytes, frozen constants, and transient output allocations are outside
the storage measurement. The cut misses the 5% storage margin and
preserves every recurrent source.

### Output parity and wall time

The six replays covered seeds 1, 2 and 3 in worlds 751 and 787, with
20,000 board updates and 40,000 physics ticks per world. Every retained
component matched the other arm and the shelf exactly. The stock capture
also reproduced all six archived score tuples, totaling 71 fruit, 41
soft landings and zero crashes. This run measures fixed-input parity.
The archived run supplies the live full/cut trajectory comparison.

Timed on the Ryzen 7 3750H under Windows with Node 22.17.1 and Python
3.13.5 for emission. Each of the 15 trial pairs per seed and path timed
2,048 board updates per arm, using the first 1,024 updates in each world
with a fresh instance at each boundary. Times are medians with
interquartile ranges. Positive paired savings mean the cut was faster.

| Weight seed | Timed path | Full μs/update [Q1, Q3] | Cut μs/update [Q1, Q3] | Paired savings [Q1, Q3] | Cut faster |
|---|---|---:|---:|---:|---:|
| 1 | Prepacked | 430.9 [423.0, 448.3] | 423.5 [419.0, 433.1] | +2.14% [−0.87, +3.06] | 10/15 |
| 1 | Adapter | 435.0 [422.1, 447.5] | 440.1 [432.8, 459.6] | −4.23% [−5.89, +1.01] | 5/15 |
| 2 | Prepacked | 480.3 [465.1, 495.8] | 476.7 [466.5, 495.6] | −1.10% [−5.68, +5.20] | 7/15 |
| 2 | Adapter | 499.6 [480.5, 532.2] | 512.5 [481.3, 555.3] | −1.41% [−7.28, +4.19] | 5/15 |
| 3 | Prepacked | 698.5 [600.5, 739.7] | 691.1 [614.1, 753.8] | −0.27% [−10.76, +10.42] | 7/15 |
| 3 | Adapter | 478.5 [441.4, 524.6] | 493.7 [444.9, 554.1] | −3.79% [−12.26, +6.90] | 6/15 |

Neither path met the timing margin in any seed. Seed 1's small
runner-only improvement disappeared with adapter packing included.
With the adapter, the paired median favored full in all three seeds.
Every paired interquartile range spans zero, and absolute timings
shifted between paths, especially for seed 3. The timings cannot isolate
the cause of that shift or how much time packing alone consumed.
Keep the full runner as the baseline. This cut is a parity and
operation-count example for the scalar emitter on this host.

Independent checks matched all replay scores to the archive, counted
assignments and array widths in the emitted JavaScript, and recomputed
the paired statistics from the raw times. All 12 existing engine tests
passed.
