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

## 2026-12-08 07:39 — Imprecise Turing machine: exact for 20,000 ticks at every tape length in 9 of 9 volumes; noise-trained volumes stay exact under their training noise; every error starts at the head; main's OR tree works unchanged as a halt light

**Run.** `tm/tm.py` (arms a, b, c × seeds 1–3, 3,000 steps). Then `EVAL=1` (counter runs at n = 4–64 bits, 20,000 ticks, soft and clean feedback), `SWEEP=1` (noise dial, n = 8 and 32, 5,000 ticks, 3 noise seeds), `tm/halt.py` (OR tree halt light, tree seeds 1–3, neuron noise 0 and 0.1) and `tm/where.py` (where the first error happens). The queue is in `tm/queue*.sh`. Training took 3 min (a) to 20 min (c) per run on 1 thread; each long evaluation took about 25 min. Pooled in `tm/results/tm_summary.md` (`python tm/summarize.py`); raw JSON in `tm/results/`, logs in `tm/logs/`.

**Single ticks:** 9 of 9 volumes get 100% of 1,000 random 12-cell tapes exactly right (clean inputs).

**Long runs, no added noise** (9 volumes × 7 tape lengths × soft and clean = 126 runs):
- No wrong cell in any run, from 4 to 64 bits (trained on 12 cells), over 20,000 ticks.
- The 16–64-bit counters reached 5,000 by tick 20,000, all in order.
- Halting came at the exact tick wherever the machine halts within the run: n = 4 / 6 / 8 / 12 at ticks 57 / 247 / 1,013 / 16,369. The halted state then held to tick 20,000.
- Soft feedback stays crisp on its own: the worst blur (1 − top probability) over a whole run was ≤ .002 in arm a, ≤ .008 in b and ≤ .015 in c.

**Noise dial** (soft feedback; first wrong tick in 3 noise seeds, of 5,000; "ok" = none). The tape blur ε mixes every cell with a random distribution each tick; σ is neuron noise while settling. Medians over 3 seeds × 3 noise seeds:

| n, ε, σ | a (clean-trained) | b (noise-trained) | c (b + 3 unrolled ticks) |
|---|---|---|---|
| 8, .3, 0 | 2 | ok in 5 of 9 | ok in 8 of 9 |
| 32, .3, 0 | 6 | ok in 3 of 9, median 1,547 | ok in 3 of 9, median 2,103 |
| 8 and 32, 0, .1 | 1–78 | **ok in 18 of 18** | **ok in 18 of 18** |
| 8, 0, .2 | 2 | 87 | 194 (c_s2: 4,699 / ok / ok) |
| 32, 0, .2 | 1 | 142 | 147 |
| any, ε ≥ .5 or σ = .3 | 1–3 | 1–40 | 1–76 |

**Where the first error happens** (`where.py`, b_s1 at ε .3 and b_s3 at σ .2, n = 32, 8 runs each): 14 of 16 at the head or the cell next to it. The other 2 (both at σ .2) are a phantom head appearing on idle tape, 25 cells and 3 cells from the real one.
- With tape blur, 8 of 8 errors are at the lowest bit, where the carrying head sits next to the right-hand blank. Six of the 8 are a false halt: the rule takes "carry reading 1" for "carry reading blank".
- With neuron noise, 5 of 8 errors drop the head while it is handed to the next cell. That is the travelling signal failing, not the memory.
- This fits the lengths: at ε .3 the 32-bit tape fails no sooner than the 8-bit one, so errors do not scale with tape length.

**Halt light** (`halt.py`). Main's curved OR tree (`ribbon/tree`, TASK=or, trained apart, untouched) gets every cell's soft "halted" probability on its leaves (2p − 1). Unused leaves are off. The root is read each tick.
- Without noise: exact in 9 of 9 machines × 3 tree seeds × 4 counter sizes (108 of 108). Each run lit first at the true halt tick, with no false alarm in up to 16,368 ticks before the halt and no miss in 201 ticks after.
- With σ .1 in the machine: b and c machines are still 72 of 72 exact.
- The a machines break under σ .1 and none is exact (0 of 36). Most a_s1 and a_s2 runs never halt; a_s1 at 12 bits and every a_s3 run halt too early (a_s1 at tick 15,172 of 16,369). The light reports what the machine did, so its errors are the machine's errors.
- The join is plain wiring (a probability onto a leaf), not a geometric port.

**Predictions:**
- **P1 (clean feedback exact everywhere): yes**, 9 of 9.
- **P2 (soft arm a drifts within 1,000 ticks): wrong.** The read-outs saturate (top probability ≥ .998), so soft feedback is as good as clean when nothing disturbs it. The machine is only imprecise when noise is put in, which is what the dial measures.
- **P3 (b, c bounded and exact): yes**, trivially without added noise. Under σ .1, 18 of 18. c is no worse than b and slightly better at ε .3 on 8 bits (8 vs 5 of 9 exact) and at σ .2 on 8 bits (median 194 vs 87). There is no difference on 32 bits.
- **P4 (halts at the exact tick): yes.**

**What this does and does not show:**
- One small local part (1,159 weights), trained only on single ticks of 12-cell tapes, composes over space and time into a machine that runs 20,000 ticks on 64-bit tapes without an error. A separately trained part (the OR tree) reads it with no retraining.
- **Errors do not creep; they arrive as single events at the head.** The chance per tick depends on the noise level, sharply, with a cliff just past the noise used in training (σ .1 → no error in 5,000 ticks; σ .2 → about 150 ticks).
- **The memory is not in a volume:** the tape is the loop from read-out back to input, and the volume is reset every tick. So the memory ribbons are not part of this machine yet; that is the next integration step.
- The table is fixed: one volume runs one machine.

**Next (proposals, not started):**
1. **Tape in a memory ribbon.** No reset between ticks: the volume holds the tape itself, and a clock signal stands in for the external loop.
2. **Program as input.** Give each cell the transition table, as the AND/OR tree gets its gate labels, so one trained head part runs many machines (incrementer, busy beaver).
3. **Recovery.** After an error, does the counter carry on from a wrong but valid value, or does it fall apart?
