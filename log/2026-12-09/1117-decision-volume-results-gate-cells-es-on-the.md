## 2026-12-09 11:17 — Decision volume: results (gate cells, ES on the outcome, ring bit, shelf gating)


Design and predictions: log/2026-12-09/0914. Code: `decide/` (meadow.py world, choose.py boards, select_school.py, es_select.py,
evaluate.py, summary.py, export_js.py, toy_test.js). All runs in the cloud container (CPU, 1 thread per process, 4 in parallel).
Raw: `decide/results/eval_*.json`, `select*_s*.json`, `gate_*_s*.json`, `es_v2_s*.json`; table `decide/results/summary.md`.
Every number below: mean points per 120 s day (food − 5 × dead) over 256 fresh worlds 9000–9255 (never used for a choice), SEM ≈ 0.3–0.4.

**School v1, one selector cell for both gates** (`select_avg_s1..4`, 3,000 steps, ½×–3×): 0/4 meet the bar. RMSE .18–.20, choice
agreement .87–.97. The g_rest component never rose above .64: one slice's arrow cannot reach (1, 1)-like corners and holds two jobs badly.
**Split into two gate cells** (`JOB=flee` / `JOB=rest`, same port, output = arrow x): flee .11–.16, rest .15–.24 (0/8 by the bar),
agreement .83–.99. Check: the teacher two ticks late scores .04–.06 against one tick late, three ticks late .08–.10, so the bar was
reachable only within ~2 ticks.
**v2 (KEEP recipe: 1,000 steps at 1× first, then 1×–3× only, 5,000 steps)**: flee .028–.049 at 1×, ≤ .08 at 2× in 4/4, 2 of 4 ready
(s1, s4; s3 .106 at 3×). Rest .10–.13 at 1×, 0/4 ready (agreement .89–.96 recorded, .97–.99 synthetic). ½× fails both (as predicted).
Prediction 1 (>= 3/4 meet the bar): **wrong** (flee 2/4, rest 0/4).

**The eye at other densities (found on the way).** At 2× the hand board fell to 0.4–5.0 points. The hold cell was fine at ½×–3×. The
shelf eye `chi_mirpair_s*` gives an arrow on an EMPTY scene away from 1× (e.g. seed 2 at 2×: 0.55 × 9 forward): the danger ring reads a spider
that is always there, fear stays up, the bug flees until exhausted. Fix, no training: a **calibration probe** (each built eye looks at an empty
scene for 40 ticks; its resting arrow is subtracted). Hand board with the probe: 7.3–9.3 at 1×–3× (3 eye seeds). All rows below use it.

| seed (eye) | board | 1× | 2× | 3× | ½× | caught / starved, 1× |
|---|---|---|---|---|---|---|
| 1–3 (own eye) | today's blend (arrows summed, full speed) | 4.63 / 5.57 / 4.84 | 5.32 / 5.10 / 4.83 | 4.37 / 5.10 / 5.34 | 2.7 / 2.8 / 5.4 | .65–.68 / .11–.17 |
| 1–3 | hand rule (the teacher) | 7.77 / 8.66 / 9.34 | 8.34 / 8.39 / 7.79 | 7.32 / 7.83 / 8.76 | 5.0 / 3.0 / 5.1 | .07–.16 / .16–.25 |
| 1 / 2 / 3 / 4 | trained gates v2 (school) | 5.52 / 7.53 / 6.49 / 8.70 | 6.32 / 7.66 / 5.84 / 6.83 | 6.18 / 7.65 / 6.76 / 8.95 | 3.2 / −3.9 / 6.2 / 6.8 | |
| 1 / 2 / 3 / 4 | **trained gates + careful ES** | 5.46 / 7.88 / 8.88 / 8.21 | 6.72 / 7.34 / 6.38 / 7.50 | 6.63 / 8.10 / 6.23 / 9.52 | 2.9 / −3.9 / 6.9 / 6.8 | .12–.16 / .20–.37 |
| 1 / 2 / 3 / 4 | trained + ES, gating by shelf parts (8 sub-ticks) | 4.75 / 8.00 / 8.82 / 8.30 | 5.42 / 6.73 / 5.79 / 6.79 | 4.94 / 7.43 / 5.02 / 7.39 | 1.4 / −2.9 / −1.7 / 3.8 | .25–.32 / .12–.31 |
| 1 / 2 / 3 / 4 | trained + ES, **ring bit** for the latch | 5.52 / 8.25 / 9.73 / 8.27 | 6.91 / 8.49 / 7.74 / 6.23 | | | |
| 1–3 | hand rule, ring bit | 7.70 / 8.98 / 8.30 | 7.29 / 8.30 / 9.52 | | | |
(seed 4 stands on eye and hold seed 3, so its blend and hand rows are seed 3's.)

- Prediction 2 (hand beats blend by >= 1 point, halves catches; blend exhausted > 30 s): **held**: +2.5 to +4.5 points at 1×, catches
  .65–.68 -> .07–.16, blend exhausted 36–39 s per day (hand 3–15 s). Choosing is worth more than any single sense here.
- Prediction 3 (trained gates within 10% of the hand rule at 1×, >= 3/4): **wrong**. School v2: 1/4 (s4, 93%); after ES: 2/4 (s2 91%, s3 95%; s4 88%, s1 70%). Over 1×–3× (mean of the three) the ES gates reach 80 / 94 / 83 / 97% of the hand rule. **But all 4 seeds beat today's
  blend at 1×, 2× and 3×** (by 0.8 to 4.2 points; the smallest margin is seed 3 at 3×, 6.23 vs 5.34).
- **Careful ES** (σ .005, lr .002, 8 antithetic pairs, 48 training worlds 20000+ per generation at a drawn density 1×–3×, keep best on check
  worlds 30000–30127 at 1× and 2×; 30 generations, 62–69 min per seed): check score up in 4/4 (5.96 -> 6.62, 8.14 -> 8.25, 6.03 -> 8.82,
  7.63 -> 8.81). On fresh worlds the gain is smaller: mean over 1×–3× +0.26 / +0.16 / +0.80 / +0.25 points (4/4 up, but each within ~2 SEM;
  seed 4 lost 0.5 at 1× and gained 0.6 at 3×). Prediction 5 (small gain, < 10%): held, and it did not beat the hand rule.
- Where the trained gates lose: **starvation** (.20–.37 vs .16–.25). The rest gate is the imprecise one (it never met its bar): it rests when
  the hand rule would forage.
- **The ring bit** (memory thread, `bit_ring_b4_s2`, PR 72) in place of the hand latch, no retraining anywhere: equal within noise (trained + ES
  with the bit 5.52 / 8.25 / 9.73 / 8.27 at 1× vs 5.46 / 7.88 / 8.88 / 8.21 with the hand latch; hand rule 7.70 / 8.98 / 8.30 vs 7.77 / 8.66 /
  9.34). Alone on a fatigue ramp it agrees with the latch 98.6% of ticks (it lags a few ticks at each switch) at ½×–3×. The set/reset
  comparators (fatigue > .75 / < .15) are still hand.
- Noise warning: two boards that differ only in tiny details (hand latch vs ring bit) differ by up to ±1.7 points on the same 256 worlds
  (chaotic days: one early catch changes the rest). Differences under ~1 point between rows are not real.
- **Gating by shelf parts only** (number-to-angle + two twist joins + three arrow adders, as the fly's brake). First run: **failed**, caught
  .80–.87 per day, 1.0–2.6 points. Two causes, found by checks: (1) the adders were schooled on arrows |a| <= .5 and saturate at our 1.0–1.5
  (a wiring gain of .3 fixes the chain on fixed inputs, still caught .80–.86 in the meadow); (2) **lag**: the chain is 4 joins = 0.4 s in a
  steering loop that turns at up to 3 rad/s. Exact gating with 1/2/3/4 extra ticks of delay: 7.45 -> 6.67 / 5.61 / 4.58 / 1.95 points
  (64 worlds). Fix: run the gating chain **8 sub-ticks per brain tick** (inputs held), as the fly's brain runs faster than its world. Then
  4.75 / 8.00 / 8.82 / 8.30 at 1×: equal to exact gating in 3/4 seeds, below at 2×–3× (catches .25–.44). Prediction 4 (above the blend in
  >= 3/4, below exact): 1×: 3/4 above the blend (s1 4.75 vs 4.63, a tie); 2×–3×: 3/4 and 3/4; below exact mostly: held.
- **½×** fails in many rows (seed 2 starves: −3.9) as for every shelf part schooled 1×–3×; the eye's ½× is weak too.

**What the gates learned is not only the teacher.** The ES gates tie the teacher in 2 seeds and lose in 2; nothing here beats the hand rule.
Plainly: a decision volume trained on hand-written drives works, it beats summing, it accepts a trained memory part in the scaffold's slot
with no retraining, but it is an 80–97% copy of its scaffold teacher, not an improvement on it.

**Toy:** `docs/decide/` (new): the floating meadow in the owner's style; brain buttons (trained gates / hand rule / today's blend), memory
(trained ring bit / hand latch), seeds 1–3. The gates are the ES parts; gating exact (the shelf-gating chain is not in the toy). JS brain vs
Python on recorded senses: max difference 2.2e-4 over 300 ticks (seeds 1–2, both memories; `node decide/toy_test.js`).
**Shelf:** `gate_flee_es_v2_s1..4`, `gate_rest_es_v2_s1..4` (ready by the board bar: beat the blend at 1×–3×); `gate_*_v2_avg_s*` (school
v2), `gate_*_avg_s*` (v1 split), `select_avg_s*` (failed one-cell version) kept for the record.

**Next (my picks):** (1) a trained **integrator** for hunger and fatigue (owner 12-09: "the better integrator will solve a lot of things"):
a leaky-sum cell on the field port fed by "ate" and "effort" pulses, to replace the two drive scaffolds; (2) a rest-gate school on board
states (DAgger on the trained board) since the rest gate is the weak part; (3) the set/reset comparators as a small cell so the latch is
fully trained; (4) the gating chain with a faster clock in the toy.
