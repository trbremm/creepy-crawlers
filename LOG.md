# Lab log (Claude in VS Code)

Current day only. Earlier days are in `log/` (one file per day the entries were added; `python log/rotate.py` moves finished days):

- [2026-11-30](log/2026-11-30.md): 1 entry (2026-11-30)
- [2026-12-01](log/2026-12-01.md): 28 entries (2026-12-01)
- [2026-12-02](log/2026-12-02.md): 37 entries (2026-12-02)
- [2026-12-03](log/2026-12-03.md): 26 entries (2026-12-03)
- [2026-12-04](log/2026-12-04.md): 45 entries (2026-12-01 ×4, 2026-12-02 ×7, 2026-12-03 ×7, 2026-12-04 ×27)
- [2026-12-05](log/2026-12-05.md): 101 entries (2026-12-04 ×36, 2026-12-05 ×65)
- [2026-12-06](log/2026-12-06.md): 87 entries (2026-12-06)
- [2026-12-07](log/2026-12-07.md): 83 entries (2026-12-06 ×9, 2026-12-07 ×74)



## 2026-12-08 05:38 — Imprecise Turing machine from one local volume: design and predictions (before running)

**Owner (04:29–04:34 UTC):** "What do you think of a Turing machine as a poc of integration"; "I like the idea of an imprecise Turing machine"; "Main has an or now".

**Reading of "imprecise":** the cells carry soft values, never cleaned to bits between steps; we measure how long the machine stays right and how errors grow with steps and tape length. The precise control cleans every cell to its most likely value after each step.

**Machine:** a binary counter that halts on overflow. Symbols 0, 1, blank; head states carry (C), return (R), halted (H). The full table is in the docstring of `tm/tm.py`. The tape is blank, n zeros, blank, with the head on the lowest bit. It counts through every value up to 2^n − 1 and halts when the carry runs off the top. Exact machine checked: halts at tick 26 / 57 / 247 / 1,013 for n = 3 / 4 / 6 / 8 (about 4 · 2^n), and passes 1, 2, 3, ... in order.

**Volume (`tm/tm.py`, new):** an open point-cloud chain as in `ribbon/wave2.py`.
- One slice per tape cell, plus a clamped blank cell at each end.
- 16 points per slice with learned positions; D = 4 numbers per point; links by distance bands with the axis term; no wires.
- One shared local rule everywhere; 1,159 weights.

**One tick:**
- Each cell's 7-number code (symbol 0/1/blank, head none/C/R/H) drives its slice.
- The volume settles 16 steps from rest.
- The read-out gives the next code (two softmax groups), which drives the next tick.
- The volume holds nothing between ticks: the tape register is the loop from read-out back to input. So this is a clocked machine, and the memory-ribbon parts are not used yet.

**Training:** only single ticks (arm c: 3 unrolled ticks) of random local configurations: 12-cell tapes, random symbols, one head in a random state (none in 10%). The machine never sees a whole run, a counter tape or a tape longer than 12.

**Arms** (3 seeds each, 3,000 steps):
- **a:** clean one-hot inputs.
- **b:** blurred inputs (each cell mixed with a random distribution, up to 30%), neuron noise 0.05, scored at two settle counts (16–24 and +8). These are the tricks that made long addition work.
- **c:** b, plus 3 ticks unrolled on the volume's own soft output.

A smoke run (seed 9, 250 steps) already gets 100% of single ticks right on 12-cell tapes (arm a; arm c 99.8%). So one tick is easy; the question is the long run.

**Test** (`EVAL=1`): counter tapes n = 4, 6, 8, 12, 16, 32, 64 bits, up to 20,000 ticks. We record:
- the first tick where any cell's most likely value differs from the exact machine;
- the largest blur (1 − max probability);
- whether it halts at the right tick.

Soft and clean feedback are run separately.

**Predictions:**
- **P1.** Clean feedback: every arm with a perfect one-tick score is exact for all 20,000 ticks at every length. The rule is local and shared, so length should not matter. A machine with clean feedback is only as good as its worst single tick.
- **P2.** Soft feedback, arm a: drifts. Blur grows with ticks and causes a first wrong tick within 1,000 ticks in at least 2 of 3 seeds. Long stretches of tape far from the head are fed their own soft output thousands of times, so nothing pulls them back to clean values.
- **P3.** Soft feedback, arms b and c: blur stays bounded (each tick restores levels, like the gate in the adder); exact for 20,000 ticks in at least 2 of 3 seeds, and c at least as good as b.
- **P4.** Halting: wherever the run is exact, the halt comes at the exact tick (n = 4, 6, 8, 12) and the halted state holds.

**Then:** use main's OR tree (ready, exact to 128 inputs in 3/3) as a separately trained halt light that pools each cell's "halted" flag. Next, try the memory ribbon as the tape register in place of the read-out loop.
