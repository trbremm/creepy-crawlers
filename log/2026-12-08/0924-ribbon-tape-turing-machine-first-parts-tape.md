## 2026-12-08 09:24 — Ribbon-tape Turing machine, first parts: tape seed 1 holds perfectly, but the first join fails at tick 1 (the partners' timing does not match); v2 retrains both


**Run** (design: LOG 12-08 09:06). `PART=tape|head SEED=1,2 python tm/tmrib.py`, 3,000 steps. Seed 3 was stopped part-way when the join failed (below).

**Parts alone:**
- **Tape seed 1:** 0 wrong cells in 200 random writes (48,000 and 128,000 cell checks, at 12 and 32 cells). After 16,000 steps with no input, every cell is still right (1.00 at 12 and at 32 cells). The trained length was 12.
- **Tape seed 2:** fails: 14% / 8% wrong cells during writes, and .78 / .86 right after the hold.
- **Heads seeds 1 and 2:** training loss .006 / .0006 at the end.

So P1 (tape alone) holds in 1 of 2 seeds so far, and P2 (head alone learns) in 2 of 2.

**The first join fails at tick 1 for every pair tried** (tape 1 with heads 1 and 2, at 4 and 6 bits). I fixed one bug first: the counter's head walks onto the tape's end cells, where the head was never trained (lessons stopped there), so the joined tape now has one spare blank cell at each end. It still failed. A step-by-step look (tape 1, head 1, 4 bits):
- The head is placed right and, in ACT, asks for the right write (1) at the right cell.
- But it raises its write enable only in the last 1–2 steps of ACT (.79, then .98), because the head school scored it only at the end of ACT.
- The tape school only ever gave writes lasting at least half a phase. The tape ignores the short pulse, the cell stays 0, and from there the head reads the wrong symbol.
- In the next tick, the head correctly in R at the blank end asks for its write only weakly (enable .06–.25).

**Lesson:** each part learned the timing of its school's idealised partner, and the two timings don't overlap. This is the timing version of the private-code problem the port fixed for adders (LOG 12-07 14:17).

**v2 (`V2=1`, runs tagged `_v2`; v1 files kept):**
- The head school scores the write request at every step from a quarter of the way into ACT to its end, and scores the enable as off through MOVE.
- The tape school gives writes that start in the first half of the phase, last from a quarter phase to the end, and have strength .5–1.
- 3 seeds of each, then every tape with every head (`queue_rib.sh`).
