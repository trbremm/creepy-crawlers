## 2026-12-12 21:35 — BOLT tap ear schooled on the hardest ear first: design and predictions


Thread "Harden BOLT with the toddler principle" (owner 12-12 21:30: "robustify bolt with the toddler principle to prepare it for the real world"). Role: RESEARCHER for BOLT's first-contact skill. Branch `claude/project-thread-x8753x`, base 91ce638.

**Why the tap ear first.** The first thing the real balls will do on arrival day is listen while still (`sphero/ARRIVAL.md`). That stage is the BOLT skill closest to real hardware and it is a handwritten scaffold: `docs/bolt/taps.js` `analyze()` (quiet-second median, threshold 3x baseline, bursts ≤ 0.15 s, 0.12 s quiet tail, rhythm gaps 0.18–0.46 s = follow and 0.65–1.1 s = stop, data gap > 0.16 s resets). Its own check (`check-taps.cjs`) already lets it fail quick and spaced pairs at 10 and 25 Hz. The toddler lesson (PR 192, log 21:08): school on the hardest plausible variant first, express inputs in the body's own units, and check the skill carries frozen to the easy variants.

**Design.** `sphero/tapear.py`, a stationary accelerometer twin plus a field ear.
- World ladder d ∈ [0, 1], every parameter interpolated easy → hard (small spread within a level): report interval 20 → 100 ms; per-axis noise 0.002 → 0.025 g; host jitter 0 → 25 % of the interval; single-sample dropouts 0 → 6 %; slow drift and sway 0 → 0.01 g; tilt 3° → 25°; tap strength 0.3–1.2 g → 0.03–0.3 g (far tap, couch). A tap is a fast ring (25–60 Hz, 8–30 ms) plus a slow rock of the ball on its contact (2.5–6 Hz, decay 0.08 → 0.35 s), on a 1 ms grid, low-passed by the sensor (one pole, τ = interval / 3) and point-sampled at the report times. These are generic guesses, not BOLT measurements: the floor trials must measure them.
- Recordings 4.2 s, first second quiet. Six classes: quiet, single tap, quick pair (gap 0.22–0.40 s), spaced pair (0.72–1.0 s), pose step (ball nudged to a new rest), sustained hum (8–12 Hz). Goal label as in taps.js: quick → follow, spaced → stop, the rest → listen.
- Ear: a field part over directions on the sphere (Fibonacci points, random rotation, jitter 0.05). Every point hears the projection of the deviation from the quiet median, **in units of the ball's own quiet noise** (median deviation over the first second; the body-unit lesson), and the report interval. One shared GRU rule (hidden 12) per point plus the **mean** of its neighbours' states (within 60°): density-averaged, any number of points is a sample of the same part. Readout: mean over points → "a tap just arrived". Base 16 points; after the first quarter each batch samples 8/16/32/48 points (½× to 3×).
- Rhythm stage R (named scaffold, the same for every arm): pulse times → gap rule of taps.js, without the data-gap reset (so it does not punish slow intervals; the original detector is scored separately with its own rule, through node, unchanged code).
- Arms, 3 seeds each (11, 29, 47), 1500 steps: **HARD** (d ∈ [0.75, 1], the toddler), **EASY** (d ∈ [0, 0.25]), **MIX** (d ∈ [0, 1]), **HARD-raw** (hard worlds, input in fixed g units instead of own-noise units: the units control).
- Exam: fresh worlds (seed 9000+), levels d = 0, .25, .5, .75, 1, 240 recordings per level (40 per class); final-goal accuracy, pulse recall, false pulses per quiet minute; learned ears at 8/16/32/48 points. Baselines: taps.js `analyze` as is (node), and its pulse stage + R.

**Predictions.**
1. HARD carries frozen to the easy end: ≥ 95 % goal accuracy at d = 0 and d = .25 on all 3 seeds, within 3 points of EASY there.
2. EASY fails the hard end: < 80 % at d = 1 on at least 2 of 3 seeds.
3. MIX is about as good as HARD (within 3 points everywhere). If MIX is clearly better at the easy end, "hardest first" is not the lesson here, only "cover the hard end".
4. HARD-raw is worse than HARD at the quiet end or the noisy end (fixed units cannot serve 12× different noise floors): ≥ 5 points lower at some level.
5. taps.js as is: ≥ 95 % at d = 0, < 60 % at d = 1 (the 0.16 s gap reset and 0.15 s burst limit both break at 100 ms intervals with dropouts and a slow rock).
6. Density: HARD ears within 3 points of their 16-point score at 8, 32 and 48 points.
What would change my mind: if HARD itself cannot reach 85 % at d = 1, the hardest world is past the information limit and "toddler first" does not apply (the toddler must be hard but learnable); then I report the ceiling and school at the hardest level that is learnable.

Debt: claims BOLT's tap detector scaffold (`docs/bolt/taps.js` pulse stage) for this comparison; the toy and the original code stay untouched until a result holds.

### Changes before any learned result (21:40)
- **The first hard end was past the information limit.** With noise 0.010 g and taps 0.08–0.4 g, the median tap peaked at 2.5 own-noise units at d = 1 against a quiet maximum of 1.9; only 2 % of taps rose above 6 units. A toddler must be hard but learnable, so before training I set the hard end to noise 0.004 g, drift 0.004 g, taps 0.12–0.6 g: tap peaks at d = 1 are now 2.7 / 6.1 / 14.6 units (10th / 50th / 90th percentile), 71 % above 4 units; d = 0.75: 5.5 / 11 / 24.7.
- **The slow rock broke taps.js even in the easy world** (pairs 12–15 % right at d = 0): a rocking ball keeps the deviation above threshold longer than its 0.15 s burst limit. Whether a real ball rocks after a knock is unknown (the phone trace shows sharp spikes). I made the rock part of the ladder: amplitude 3 % of the tap at the easy end (sharp taps, like the existing fixtures) → 35 % at the hard end. Recordings of the first pass are not used. Training restarted from scratch with these settings.

## Results (22:23)

Commands: `python sphero/tapear.py train ARM SEED OUT.pt [STEPS]` for ARM in hard, easy, mix, hardraw and seeds 11, 29, 47, at 1500 steps (`sphero/results/tapear/*.pt`) and 5000 steps (`sphero/results/tapear/long/*.pt`); `python sphero/tapear.py exam` on fresh worlds (exam seed 9000, never used in training, 240 recordings per level, 40 per class); taps.js through node, unchanged: `python sphero/tapear.py dump` + `node sphero/tapear-baseline.cjs`. Raw numbers: `sphero/results/tapear/exam-1500.json`, `exam-5000.json`, `exam-idle-1500.json`, `baseline-tapsjs.json`; tables: `python sphero/tapear_table.py FILE POINTS [BASELINE]`.

Goal accuracy over all six classes has a floor of 67 % (an ear that hears nothing gets the four "listen" classes right), so I report **pairs right** (quick → follow, spaced → stop) and **no false command** (quiet, single, nudge, hum) separately. 5000 steps, 16 points, mean over 3 seeds (range):

| pairs right | d = 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| taps.js as is | 95 | 34 | 34 | 21 | 24 |
| taps.js pulses + R | 95 | 30 | 32 | 30 | 44 |
| HARD (toddler) | 82 (75–86) | 58 (44–68) | 76 (69–82) | 76 (74–79) | 72 (70–75) |
| MIX (whole range) | 92 (91–92) | 86 (85–88) | 88 (84–90) | 81 (80–82) | 67 (65–69) |
| EASY | 94 (94–95) | 81 (81–81) | 48 (48–49) | 27 (21–34) | 11 (6–20) |
| HARD-raw (g units) | 79 (61–91) | 50 (36–74) | 77 (75–79) | 81 (80–82) | 73 (65–79) |

No false command: every learned ear 97–100 % at every level; taps.js 88–93 % (it follows a humming table: hum right 65–88 %).

At 1500 steps the order was the same but the hard end was much lower (HARD 49 %, MIX 40 %, EASY 12 % pairs at d = 1); the extra budget helped the hard-world ears most.

**Density** (points 8 / 32 / 48 vs 16): HARD 79 / 86 / 85 vs 82 at d = 0 and 73 / 69 / 70 vs 72 at d = 1; MIX 89 / 93 / 93 vs 92 and 70 / 67 / 68 vs 67; largest change 5 points (HARD at d = 0.5, 8 points). The field ear holds ½× to 3×.

**Against the predictions.**
1. HARD carries to the easy end at ≥ 95 %: **failed.** Overall accuracy 91–95 % at d = 0 but only 81–89 % at d = 0.25; pairs 82 % and 58 % against EASY's 94 % and 81 %.
2. EASY fails the hard end (< 80 % on ≥ 2 seeds): **held** (69, 73, 69 % overall; 11 % of pairs).
3. MIX about as good as HARD: **wrong.** MIX is 10–28 points better on pairs from d = 0 to 0.5 and 5 points better at 0.75; HARD is 5 points better at d = 1 (ranges 70–75 vs 65–69 do not overlap).
4. Own units beat raw g units by ≥ 5 points somewhere: **not shown.** On pairs HARD-raw is 8 points lower at d = 0.25 and 3 lower at d = 0, but its seeds spread widely (36–74 %); at the hard end they are equal. The quiet-second normalisation is not doing the work I expected; the field rule seems to absorb the scale.
5. taps.js ≥ 95 % at d = 0 and < 60 % at d = 1: held for pairs (95 %, 24 %); overall accuracy 93 % and 68 %, because hum false alarms cost it at d = 0 and the listen classes lift it at d = 1.
6. Density within 3 points: held within 5.
Information limit: HARD reaches 88–89 % overall at d = 1, so the toddler world is learnable.

**What it means.** The toddler principle did not carry for free for this sense. The toddler-schooled ears are the only ones that hear at the hard end, but the ear is worst at d = 0.25, where readings come every 40 ms and knocks are sharp: the ring falls between readings and there is almost no rock left to hear. The toddler world (100 ms, rocking knocks) never contains that case, so schooling there cannot teach it. In the biped the toddler body contained every problem the adult body has (a superset); here the hard sensor and the clean one are hard in different ways, and the ladder is not one axis of difficulty. Refined rule, for senses at least: school on the hardest variant **of each kind** of difficulty, or across the range; hardest-first is only free when the hard case contains the easy cases' problems. The range-schooled ear is the best all-round ear on the twin; the toddler ear is the specialist for a slow, rocking sensor.

**Side test (coordinator's suggestion, from the owner's question about photons and rods, 21:58).** An ear that idles on a steady 2.5 Hz rhythm and reports a knock as a dip of its output (arm `idle`, hard worlds, 1500 steps, 3 seeds; `exam-idle-1500.json`). Pairs at d = 0 / 0.25 / 0.5 / 0.75 / 1: 72 (34–91) / 59 / 72 / 65 / 44, against HARD at 1500 steps 89 / 67 / 74 / 63 / 49. On its own worlds it is about the same; it carries worse to the clean sensor, and one seed collapsed there (34 %). The "dip in a steady stream" design gave no advantage here. In a rate model the steady release is only a bias, so this does not test the photon-counting argument itself (that would need spiking or count noise).

**Odd or suspicious.** (1) Every number rests on my twin's guesses (filter, rock, ring, noise); the floor trials (`sphero/FLOOR_TRIALS.md`) measure them, and `python sphero/tapear.py place` places a real recording on the ladder. (2) The rhythm stage R is a handwritten scaffold shared by all ears; extra pulses (5–7 false pulses per minute at d = 1 for HARD and MIX) break pairs more than missed knocks do. (3) Changes to the ladder made before training are listed above (21:40); none after seeing learned results.

**Toy.** `docs/bolt/ear.html` ("The toddler ear"): draw a twin recording at any level, see the knocks and the pulses of the toddler-, range- and clean-schooled ears (seed 11, 5000 steps) and taps.js; open a real `listen` recording. The browser ear replays Python to 4.8e-7 (`node sphero/check-tapear.cjs`, 36 runs at 8, 16 and 48 points).

**Next.** (a) Arrival day: run the floor trials and place both balls on the ladder; school again with the measured ends and keep the real recordings as an exam nobody trains on. (b) A ladder with the hard kinds kept apart (sparse-and-sharp, slow-and-rocking, noisy) to test "hardest of each kind" against "the whole range" on equal budgets. (c) Replace R with a learned rhythm reader at the pulse port; Codex's fly cadence reader may fit there (debt note).
