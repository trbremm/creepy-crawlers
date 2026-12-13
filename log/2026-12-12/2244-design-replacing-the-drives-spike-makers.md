## 2026-12-12 22:44 — Design: replacing the drives' spike makers


Thread "Replace handwritten parts with trained ones", target 2b. PR 206 merged: counted drives plus trained comparators hold at 1x–3x (log 2223). The last handwritten piece on the meadow's decision inputs is the **spike makers** in `decide/integrator.py Drives.step`. They add a rate to a pending count q each tick and fire one chain tick when |q| ≥ .5, then subtract it.

Rates per brain tick (NS = 16, DT = .1, meadow constants):

| drive | direction | rate per tick | one chain tick every |
|---|---|---|---|
| hunger | up (time without food) | 16 · .1 / 50 = .032 | 31 ticks |
| hunger | down (a meal) | 16 · .35 = 5.6 ticks per meal | a burst |
| fatigue | up (effort) | 16 · .1 · v² / 45 = .036 v² | 28 ticks at full speed |
| fatigue | down (resting, v < .15) | 16 · .1 / 12 = .133 | 7.5 ticks |

So there are three different jobs:
1. **A steady clock** (hunger up).
2. **A burst of k ticks after an event** (a meal).
3. **A rate-controlled oscillator** (fatigue up ∝ v²; fatigue down while still: a clock gated by a comparator on speed).

What the shelf offers (memory/results/ring.json, 12-09): a shelf relay ring with one half-turn seam is a clock. At n = 4 it holds period ≈ 10 at ½x–3x (relay_avg_s2/s3: 9.7–11.2). At n ≥ 8 it breaks into a short-period mode (period 6–9 instead of 18–66) at most densities. Long clocks are not on the shelf, and neither are dividers.

**Plan, smallest first:**
- **(a) Hunger by an n = 4 ring clock.** One up tick per lap (≈ 1 s). The hunger chain gets NS_h = 50 slices so a full count still takes 50 s. The lap pulse is read by the trained compare part on the ring's arrow (a rising edge between two slices). Meal bursts and fatigue keep their hand spike makers. Test against the hand spike makers on the same worlds (3 seeds, 1x–3x, both boards). This needs the two-way chain bench at NS = 50 first (`INS=50 python decide/integrator.py`). Prediction: the 50-slice chain counts within 5% at 1x–3x, and the board ties.
- **(b) Meal burst** from a relay delay line that the 'ate' pulse runs along, with one down tick per slice it lights. The line length is the meal size, which is geometry.
- **(c) Fatigue.** The rest-down tick is the same clock gated by compare(STILL, speed). The effort-up oscillator is the real school: a ring whose lap time shrinks with drive. Candidate: sub-stepping the n = 4 clock ring by a trained gate. That needs its own design entry.

**What would change my mind:** if the 50-slice chain does not count (the twoway part was schooled at 16), (a) needs a two-stage counter instead, the ring lap feeding a 16-slice counter through a divide-by-3. A divider is a counter itself, so that would mean training a divider part first.

### Step (a) results: the hunger clock from shelf parts (written 12-13 00:10)

**50-slice chain bench.** `INS=50 PARTS=twoway_s1,twoway_s2,twoway_s3 TAG=_ns50 python decide/integrator.py` (output was not saved under results; numbers copied from the run). Level RMSE at 1x: .029, .012, .015. At 2x–3x: .010–.015, worst .030–.046. At ½x: .027–.23, which fails as at NS 16. Prediction held: the twoway part counts on a chain three times longer than it was schooled on.

**The clock.** `RingClock` in `decide/integrator.py` (`HCLOCK=1`, `HNS=50`): a 4-slice ring of `relay_avg_s3` closed through a half-turn seam, read by three copies of `compare_g4_avg_s1`. The ring's arrows are mapped to 0..1, the compare part's range. Then s1 = s(x0', .5), s2 = s(.5, x2'), and tick = s((s1 + s2 + 2)/4, .75), an AND. One tick per lap ≈ 1 s, and each tick moves the 50-slice hunger chain one slice.
- First readouts failed, with 0 ticks. Adjacent slices (x1/x2, then x2/x3) give a coincidence window of one tick. The compare part's settling (2–3 ticks) smears it away. I scanned all slice pairs and thresholds through the real comparators (1x/2x/3x, 2 draws). Slices 0 and 2 give 26 ticks in 260 (period 10) with runs of 1.00–1.04 ticks, so the count runs up to 4% fast at 1x.
- The meal burst (5.6 → 17.5 down ticks per meal on the 50-slice chain) still goes through the hand accumulator. Only hunger's *time* comes from parts.

**Hunger tracking** (`HCLOCK=1|0 DRIVES=chain python decide/drive_check.py`, 32 worlds 7000+, seed 1):

| m | clock RMSE | hand spike maker RMSE |
|---|---|---|
| 1x | .052 | .051 |
| 2x | .058 | .044 |
| 3x | .052 | .046 |
| ½x | .39 (fails) | .054 |

**Meadow** (`HCLOCK=1 DRIVES=chain LATCHES=cmp:compare_g4_avg_s{k} MS=1,2,3 SEED=1|2|3 TAG=_hclock python decide/latch_eval.py`, same 256 worlds). Points minus the hand-clock arm (counted drives + trained comparators, `_chain` rows), 9 cells:

| board | cells | mean |
|---|---|---|
| hand selector | +0.14, −0.16, −0.01, −0.43, +0.20, +0.03, +0.28, −1.09, +0.55 | **−0.06** |
| choice dial | +0.25, +0.02, +0.05, +0.15, −0.39, +0.02, +1.26, +0.29, +0.41 | **+0.23** |

Starved share: .230 vs .212 (hand board) and .218 vs .230 (dial).

**Reading.** The hunger clock from a shelf ring plus the shelf compare part ties the hand clock at 1x–3x. The paired sem per cell is about 0.45, and the pooled means are within ±0.25. ½x fails, because the 4-slice clock and the chain both fail there. Left by hand on hunger: the meal burst (accumulator), the birth kick of the ring (3 ticks), the readout's slice choice and thresholds (wiring constants, chosen by a scan), and HNS = 50 (matches the clock to the meadow's 50 s starvation time, a sense tuned to its body).

**Next:** (b) meal burst from a relay delay line, (c) fatigue rest-down as the same clock gated by compare(speed, STILL), then the effort oscillator.
