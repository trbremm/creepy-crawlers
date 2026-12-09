## 2026-12-09 08:57 — Memory rung 1 results: ring bit and clock by operation (2 of 5 relays); latch through the override only 87-95% (delay-line packets); bit school started


Cites the design entry (log 2026-12-09 08:47). Code `memory/latch.py`; results `memory/results/ring.json`, `latch.json` (partial: stopped),
`latch_weakest.json`.

**Ring bit and clock by operation** (`python memory/latch.py ring`; 5 averaged relay seeds × n 4, 8, 16, 32 × density ½, 1, 2, 3 jittered;
800 ticks; bit = every strong write ±0.6, ±1 kept with |x| > 0.3; clock = half-turn seam, period within 10% of 2(n+1), amplitude > 0.5):

| relay | bit kept (of 16) | clock right (of 16) |
|---|---|---|
| relay_avg_s3 (shelf) | 16 | 12 (½× runs 11–15% slow) |
| relay_dens_norm_s2 | 16 | 15 (n 8 at ½×: amplitude .47) |
| relay_dens_norm_s3 | 11 | 10 |
| relay_avg_s2 | 5 | 5 |
| relay_dens_norm_s1 | 5 | 5 |

Prediction (2 of 5 everywhere) held. The shelf relay is already a memory bit and, with one more seam, a clock whose period
is set by the ring's length (n 4 → 32, period 10 → 71): the clock the wave-invert ring could only make at n = 7 (SCHOOLS §3).

**Set/reset latch from relay ring + shelf override** (`python memory/latch.py latch`, pulses ±0.3–1 for 2–10 ticks, gaps 60–400, 2,000 ticks):
**failed the prediction (≥ 99%)**. First run without the override's mirror pair: 30–79% (bug: the override was schooled as a mirror
pair, `library/commit.py run_pair`; fixed). With the pair: 30–79% at n 4–32 (n = 4 best). Trace: a write shorter than one lap
(n + 2 ticks) leaves a **packet** of the new sign travelling round a ring that still holds the old one: a ring is a **delay line**
(it stores the last lap of input, like a mercury delay-line memory), not a bit, until the relays' own bistability evens it out, which
for n ≥ 8 takes laps or never happens (n = 8 kept two packets of opposite sign going round). Shorter rings (n = 1–3): 87–94% at
1×–3×, 0–94% at ½×; pulses ≥ 0.6: n 1–2 95%, n 4 87%. The remaining errors are short or weak writes (the override sums: s + 2c with
c = −0.3 against a held 0.9 does not flip; hysteresis, which is wanted for a commit but not for this teacher).
- Lesson: the delay-line ring is a memory of a **sequence** (the last lap), useful later (a tape), but a bit needs every slice set at
  once, i.e. the write must reach the whole ring, not one join.

**So: the bit school** (`memory/bitschool.py`), as `PLAN_basic_volumes.md` §1 proposes: a write field slice *inside* a tube of n part
slices; every part slice shows the bit (x = 0.8 × sign of last write, 0 before any write) and holds it; flickers |c| ≤ .15 ignored.
Mirror pair, averaged links, density ½–3× after 500 steps at 1×; n 3–6, 160 ticks, gaps 10–60; 2,000 steps. `library/density.py`
`DenseStrip` got a `loop=` option (a ring; checked equal to `port.Strip(loop=True)` at m = 1, max |ΔW| = 0).
Arms: SHAPE=ring (tube closed, slices wrap) seeds 1–3; SHAPE=chain (open) seed 1 as control.
**Predictions:** ring 2/3 seeds ≥ 99% at 1×–3×, n 3–16, gaps to 400 (10× trained); chain worse at n = 16 (the far end is 16 slices
from the write and has only one neighbour side); ½× weaker in both.
