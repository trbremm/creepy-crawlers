## 2026-12-08 10:08 — Ribbon-tape Turing machine, v2 and v3: timing fixed, the tape learns to take a head's writes (2 of 3 seeds perfect), the head drifts over long runs


**Run.** `V2=1` heads and tapes (seeds 1–3; tape seed 3 v2 stopped, head seed 3 v2 retrained alone after I stopped it by mistake). Then `V2=1 V3=1` tapes (seeds 1–3, tagged `_v3`). Code changes are in `tm/tmrib.py`:
- **`V3`:** in the tape school, the writer walks like a head (each write lands on or next to the last one, holds of one phase in between), and cells that are not being written get random values with an enable of up to .1, as a real head's read-out gives.
- **`INIT`, `TICKS`, `LR`:** fine-tune a trained head on lessons of other lengths.

**Tapes alone** (200 random writes, then 16,000 steps of hold, on 12 and 32 cells; wrong cells during writes / share right after the hold):

| tape | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| v1 (09:24) | 0 / 1.00 | 14% / .78–.86 | stopped |
| v2 (writes may be short) | 15% / .76 | 11% / .87 | stopped |
| **v3 (walking writer)** | **0 / 1.00** | 43% / .47 | **0 / 1.00** |

A tape that is perfect alone exists in 3 of the 7 finished runs, and seed 2 fails in every version.

**Joined, no noise** (first wrong tick, at 4, 6 and 8 bits, the same each time):
- v1 tape 1 with v2 heads 1 / 2: 4 / 5.
- v3 tape 1 with v2 heads 1 / 2: 12 / 5.

Step-by-step looks:
- **v1 tape:** a write at one cell spilled into the neighbour, which had itself been written one tick earlier. The v1 school never wrote two neighbours in a row. This is what v3 fixes, and with the v3 tape no spill was seen.
- **v3 tape, head 2:** at tick 5 the head (state R reading 0) went left as C, where it should have gone right as R. The tape under it was right (confidence 1.00). The head is wrong after a few ticks of its own dynamics; its school only ever ran 2–4 ticks from a fresh start.
- **v3 tape, head 1:** a false halt at tick 12.

**So far on "do writes stick":** yes, once the tape is schooled on head-like writes. Seen in the joined runs: no cell the head had left changed. The failures are now in the head.

**Next:** fine-tune the v2 heads on lessons of 5–9 ticks (`INIT=tmrib_head_s<s>_v2 TICKS=5,10 STEPS=1200 LR=0.003`, tag `_v3`). At the first step the longer lessons already show the drift: loss .004 / .10 / .38 for seeds 1 / 2 / 3.
