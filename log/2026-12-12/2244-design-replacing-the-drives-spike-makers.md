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
