## 2026-12-13 18:03 — Pillbug accelerometer: a stall sense to care about stones, design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L147 (you changed pillbug/genome.json) A cost moves a choice only through a sense of its cause, and is learned right only if that cause is sensed: a pillbug learning costs from its tiredness blamed start-up and slope on
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner, 18:01, on the grown pillbug's stone result (LOG 2026-12-13 17:32, finding 5): "It would need to listen to its accelerometer to care about the stones". Signed claude:in2zza.

**Lookup.** `python lookup.py pillbug stones stall accelerometer`: L147 (a cost is learned right only if its cause is sensed), PR 329's second-order load (push minus what the body did). Same shape here: command minus felt motion.

**Looked first (3 worlds, 16 points, before any design).** `sim.mjs` now hands the brain an accelerometer reading (change of velocity per tick, body frame).
- The size of a jolt does not tell a stone from a step: walking free reads 2.2-2.3 (median, p90 5.0) because the gait itself shakes the body; ticks in stone contact read 1.13 (median).
- What does tell: among stones the walking bug's median acceleration is 0.01, because for seconds it does not move at all. Trace of world 1511: both front whiskers press alike (0.86, 0.85), the keep-off difference is zero, the bug pushes head-on for 5 s (240 contacts), need climbs to 1.
- So the stones cost time, which the energy learner cannot see, and a symmetric touch gives no turn.

**Design.** Sum the accelerometer into a felt velocity. Learn the usual speed of free walking (1 s running mean). Stall = legs pushing while felt speed is under half the usual; stall held 0.5 s is full frustration; frustration adds a turn (away from the harder-pressed whiskers; if they press alike, the way the scent leans; else the bug's handedness). Stalled ticks teach nothing about the floor. Five typed numbers in `genome.accelerometer`; the usual speed is learned.

**Predictions (naive grown bug, 72 stone trips; was 54 arrivals, 61.3 contacts per trip).**
- A1. Stones arrivals rise to 65 or more of 72.
- A2. Contacts per trip fall below the designed bug's 46.
- A3. The other five arenas stay 72/72 with energy within 1%: the stall never fires there. What would change my mind: walking uphill or on gravel reading as a stall.
- A4. Control `nostall` reproduces the old numbers; control `handed` (always the same side) does nearly as well as the full rule, because the head-on case is symmetric.
- A5. The lived bug stops being worse than the naive one on stones (was 49 against 54).

## Results (same day, 18:55)

**Evidence kind:** live body, frozen boards (seeds 1-3), nothing trained by gradient; the usual walking speed is learned in life. Stones: 72 trips per arm (4 densities x 6 worlds x 3 boards). `ARMS=hand,designed,nostall,naive,leaning,lived,lived_nostall node pillbug/grown-probe.mjs stones` -> `pillbug/results/grown-accel-stones-20261213.txt`. Other arenas and controls: `grown-accel-other-arenas-*.txt`, `grown-accel-controls-d16-*.txt`.

| Stones, 72 trips | arrived | bumps per trip |
| --- | --- | --- |
| hand | 45 | 38.8 |
| designed | 70 | 46.3 |
| grown, no accelerometer (`nostall`) | 54 | 61.3 |
| **grown, stall sense** | **60** | **11.4** |
| grown, stall sense, cleverer way out (`leaning`) | 52 | 29.9 |
| lived, no accelerometer | 49 | 72.9 |
| **lived, stall sense** | **62** | **13.1** |

Other five arenas: unchanged to three digits (72/72 each, same energies as LOG 17:32). Totals over the 432 trips: naive 420 (was 414), lived 422 (was 409); hand 405, designed 430.

What it took, in the order it failed (each kept as a control arm; 18 trips at 16 points):
1. **No expectation, no stall.** A newborn that meets a stone before it ever walked free has no usual speed to miss: 0 stalls, numbers identical to no accelerometer. The genome now carries a belief (0.1 m/s) that free walking corrects.
2. **Its own gait shakes it.** Read tick by tick, the felt speed dips with every stride: 70-130 stalls per trip in worlds with no stone contact; stones 8/18. Averaging over one beat of the grown clock (16 ticks = one stride) removes it. (`twitchy`, with the later fixes: 13/18, 16 bumps.)
3. **Getting going is not a stall** (`eager`: 4.1 gait switches per trip against 2.3, 12/18).
4. **A slow climb is not a stall.** Without a cause the bug turned aside on its first ramp: `notouch` ramp 14/18, hills slower. A stall now needs a pressed whisker: slow with nothing touching is the ground's doing. Per-slope usual speeds alone did not fix it (the belief for "up" is only corrected by climbing, and the stall interrupted the climb); with the touch condition `oneusual` makes no difference.
5. **The cleverer way out lost.** Turning away from the harder-pressed side, else the way the scent leans: 52/72 and 30 bumps. The scent leans back into the stone. A fixed handedness: 60/72 and 11 bumps.

**Predictions.** A1 failed (60, not 65+). A2 held (11.4 and 13.1, under the designed bug's 46). A3 held only after fix 4. A4 wrong in an instructive way: the plain rule beat the clever one. A5 held (lived 62 against naive 60; without the sense 49 against 54).

**What it says.** The owner's sentence was right about caring: touch says where a stone is, only the accelerometer says that it matters (the body stopped). And it is L147 a third time: slowness is learned right only with its cause sensed (stride, start, slope and stone all look alike to an accelerometer alone). But bumps were not what starved the bug: the remaining 10-12 failures run out a few steps short (worlds 1811, some 1511) because it walks 1.65-1.9 m where the designed bug rolls 1.75 m; its cost memory believes rolling among stones is dear (0.09-0.11/m against 0.055).

**Which cases selected the rule:** handedness was chosen over the leaning rule on these 72 test trips; the five fixes were found at 16 points on the same worlds. Not fresh.

**Written by hand for this:** 7 numbers in `genome.accelerometer` (tick, learn 1 s, patience 0.5 s, release 0.5, handed, usual 0.1 m/s, turn a quarter) and the rule "stall = pushing two strides + whisker pressed + under half the usual speed". Learned: the usual speed per slope. Reused: the grown clock's beat as the averaging window.

**Next.** Why it walks among stones: a bump while rolling should be booked to the stone (the stall sense for the shell), not to the floor.
