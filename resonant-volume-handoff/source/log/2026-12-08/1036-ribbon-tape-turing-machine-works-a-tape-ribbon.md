## 2026-12-08 10:36 — Ribbon-tape Turing machine works: a tape ribbon and a head ribbon trained apart run the counter exactly (12 bits to the halt, 64 bits for 1,000 ticks) when each part is good alone; 2 of 9 pairs; fragile to noise


**Run** (design: LOG 12-08 09:06; v1–v3 steps: 09:24 and the v2/v3 entry).
- Heads fine-tuned from v2: `V2=1 TAG=_v3 PART=head SEED=1..3 INIT=tmrib_head_s<s>_v2 TICKS=5,10 STEPS=1200 LR=0.003`.
- Joins of every v3 tape with every v3 head: `TAG=_v3 JOIN=1 TS=<t> HS=<h>` (`tm/queue_join.sh`).
- Long runs: `LONG=1` for the 2 working pairs.
- Noise: `tm/noise_rib.py`, 5 noise seeds per level, 8 bits, 1,200 ticks; it now also records where the first wrong cell is.

Results are in `tm/results/tmrib_*_v3*.json`, logs in `tm/logs/`.

**Parts alone:**
- Tapes v3: seeds 1 and 3 perfect (0 wrong cells in 200 writes; all right after 16,000 steps of hold, at 12 and 32 cells); seed 2 fails (43% wrong).
- Heads after longer lessons: final loss .004 / .28 / .25 for seeds 1 / 2 / 3. Only seed 1 learned to run 5–9 ticks without drifting. Seeds 2 and 3 already did worse on long lessons at the start of fine-tuning (.10, .38) and never recovered.

**Joined, no noise** (first wrong tick; "ok" = none):

| tape \ head | head 1 | head 2 | head 3 |
|---|---|---|---|
| tape 1 | **ok** at 4, 6, 8 bits (halts at 57 / 247 / 1,013) and 32 bits (1,000 ticks) | 1 | 4 |
| tape 2 (bad alone) | 3 | 1 | 1 |
| tape 3 | **ok**, same as tape 1 | 1 | 4 |

**Long runs of the two working pairs** (tape 1 or 3, head 1). Every one is exact:
- 12 bits to the halt: 16,369 ticks, halt at the exact tick.
- 32 bits for 3,000 ticks and 64 bits for 1,000 ticks (trained on 12 cells).
- The least sure tape cell over a whole run: .989 (tape 1) and .969 (tape 3).

**Noise** (neuron noise σ in both ribbons, 8 bits, first wrong tick in 5 noise seeds):

| σ | tape 1 + head 1 | tape 3 + head 1 |
|---|---|---|
| .02 | ok ×5 | ok ×4, 198 |
| .05 | 23–72 (median 31) | 23–72 (median 29) |
| .1 | 2–6 | 2–3 |

Where the first error is, in the 21 of 30 runs that failed: 17 in the head ribbon and 4 on the tape.
- In 13 of the 17 head errors, a **phantom head** (a second bump) appears 6–10 cells from the real head; in the other 4 the head itself slips.
- Of the 4 tape errors, 3 are at or next to the head; 1 is 5 cells away (σ .1).
- So written cells left behind are almost never lost; under noise, the quiet stretch of the head ribbon wakes up.

**Against the predictions:**
- **P1 (tape alone ≥ 2 of 3 perfect):** yes in v3 (seeds 1 and 3). v1 had 1 of 2, and v2 0 of 2.
- **P2 (head alone learns, ≥ 2 of 3):** no for long runs: 1 of 3.
- **P3 (≥ 5 of 9 pairs reach the 8-bit halt):** **wrong: 2 of 9.** But it took three rounds of school changes, and **every pair whose two parts pass alone works (2 of 2)**, and no other pair does.
- **P4 (writes stick; errors at the head):** **writes stick.** With no noise, no cell was ever lost, in runs up to 16,369 ticks. Under noise the tape slips first in 4 of 30 runs, 3 of them next to the head. The main new failure is not at the head but a phantom head far from it.
- **P5 (worse under noise than the clocked machine):** **yes, by a lot.** Exact at σ .02 but not at .05. The clocked machine with noise-trained volumes stays exact at σ .1 for 5,000 ticks.

**What this shows:**
- **A tape held in a still memory ribbon, and a head that is only a travelling bump in a second ribbon, compose into a working Turing machine.** Nothing is reset or rounded, the only outside signal is a two-beat clock, and the two parts were trained apart. It runs 16,369 ticks to an exact halt and extrapolates from 12 cells to 66.
- **It took matching schools.** Each part learns the timing and the signals of its school's imagined partner:
  - v1: the head's write was too brief for the tape;
  - v2: the tape never saw two neighbouring writes in a row;
  - v3: the head's schooling was too short for a long run.

  This is the private-code problem of the ports (12-07), in time rather than in code. The fix each time was to school a part on what its real partner does.
- **Seeds matter a lot:** 2 of 3 tapes and 1 of 3 heads pass. Joining did not rescue a weak part; it exposed it.
- **Weak spot:** the head ribbon's quiet region under noise. The head was schooled with noise .05 per step on lessons of at most 9 ticks.

**Not done:**
- No labelled port between the two ribbons (the per-slice wiring is the join).
- The OR-tree halt lamp was not re-run on this machine.
- No school against noise beyond .05.

**Next ideas:**
- Train the head with more noise and with phantom bumps placed on purpose, so the quiet region learns to stay quiet.
- More head seeds, to see how often a good one appears.
- A labelled port between the ribbons.

**Site:** `docs/tm/` (new page, linked from the landing page). It runs both machines with the real weights in the browser:
- the joined ribbons (tape seed 1, head seed 1, the default);
- the clocked machine (`tm_b_s1`).

Each is checked every step against the exact machine, with a noise slider. In the browser the ribbon machine ran exact to the halt at 6 bits (247 ticks) and the clocked one likewise. Weights are exported with `tm/export_web.py`.
