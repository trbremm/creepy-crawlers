## 2026-12-09 09:36 — Bit school rounds 1-3: two-state ring bit holds 3,000 quiet ticks at every density, but flickers flip it; round 4 started


Cites the rung-1 results entry (log 2026-12-09, "Memory rung 1 results"). Code `memory/bitschool.py`; parts `library/parts/bit_ring_*`;
scores `memory/results/bit_ring_*.json`. Bar (written before round 1): sign right (|x| > .3) on ≥ 99% of scored ticks at 1×–3×,
n 3–16, gaps 60–400 (≤ 10× the trained 10–60), 30% flickers |c| ≤ .15 that must be ignored; 64 rows × 2,000 ticks per cell of the table.

| round | change | seeds | acc at 1× (n 3–16) | acc at 2×–3× | ½× |
|---|---|---|---|---|---|
| 1 ring (3 states: 0 before any write) | – | 3 | .89–.95 | .29–.95 | .10–.97 |
| 1 chain (control) | open tube | 1 | .90–.95 | .92–.97 | .02–.97 |
| 2 ring (2 states) | before-first-write not scored | 3 | s1 .73–.98, s2 .97–.99, s3 .88–.94 | s1 .94–.99, s2 .95–.98, s3 .06–.93 | .00–.96 |
| 2 chain | | 1 | .94–.97 | .92–.97 | .02–.93 |
| 3 from scratch | gaps 10–200, 300 ticks, 3,000 steps, ½×–3× | 4 | s2 only partly; s1, s3, s4 stuck at constant output (loss ≈ .64 = target variance) | | |
| 3 continue round 2 | from b2_s1/s2, ½×–3×, lr .003 | 3 | stopped: loss jumps to .3–.7 on ½× batches | | |
| **3x continue round 2, 1×–3× only** | from b2_s1/s2, lr .003, 1,500 steps | 2 | **.985–.995** | .955–.988 | .18–.97 |

- **Round 1 failure:** with "0 = nothing written" as a third resting state, slices far from the write slice stay at 0: the bit does not
  spread round the ring (trace: n = 8, a 4-tick write set 3 of 8 slices). Dropping the empty state (round 2) fixed the spread.
- **½× density** breaks training whenever it is in the mixture (rounds 3, 3-continue); as for the spider's KEEP cell (SCHOOLS §11),
  a precision part in a loop is schooled at 1×–3× (owner's earlier choice for the eye stack). ½× stays a known limit (.18–.97).
- **Where the last 1–4% go** (bit_ring_b3x_s2, n 8 at 2×): one-tick weak writes (|c| < .6) take 94% (61% at 3×, n 3); every write of
  ≥ 2 ticks or ≥ .6 takes 100%. Reading: 89% right in the first 20 ticks after a write (the bit spreads about one slice per 2 ticks),
  99.2–99.7% from 20 to 150 ticks, **96% after 150 ticks**.
- **The late errors are flickers, not decay.** Hold test (one write, then 3,000 ticks; 32 rows; n 3, 8, 16; 1×, 2×, 3×):
  **quiet: 100% right at tick 1,000 and 3,000 in all 27 runs** (b3x_s1, b3x_s2, b2_s2). With a flicker (|c| ≤ .15) every 20–60 ticks:
  34–100% at tick 1,000 and 16–81% at 3,000. A weak touch of the write line sometimes flips the bit. The school had 30% flickers
  at most every 10–60 ticks; too few to make the threshold sharp.

**Round 4 (running):** flickers 60% of events, |c| up to .2; continue b3x_s1, b3x_s2 (1,500 steps, lr .003) and 2 fresh seeds (3, 4;
3,000 steps, 500 at 1× first), all at 1×–3×. **Prediction:** the continued seeds keep ≥ 98.5% at 1× and reach ≥ 80% rows right after
3,000 flicker ticks; fresh seeds: 1 of 2 learns (as in rounds 2–3, about half of the fresh starts stick at a constant output).

**Toy (draft):** `docs/memory/` (engine.js = port.Strip in JS; RelayRing, BitRing), `memory/export_js.py` writes parts.json/parts.js and
`ref.json`; `node docs/memory/check.js`: relay ring memory 3.8e-7, clock 2.0e-6, bit ring 8.1e-6 worst |JS − Python| over 240–420 ticks.
