## 2026-12-08 09:06 — Turing machine with a ribbon tape and a navigating head: design and predictions (before running)


**Owner (08:58–08:59 via the project chat):** "Can't navigation be used to seek and write?"; "Yes. Then animate a small machine for the website". The plan: the tape stays still in a memory ribbon and the head is a separate moving part, so moving and remembering are done by different parts. The baseline is the clocked machine (`tm/tm.py`, LOG 12-08 07:39), whose tape is its own read-out fed back each tick and whose volume is reset every tick.

**Code: `tm/tmrib.py` (new).** Same machine (counter that halts on overflow), same point-cloud slices (16 points, D = 4, distance bands, no wires). Two parts are trained apart:

- **Tape ribbon** (`PART=tape`). Per slice it takes a write enable (0..1) and a write value (0/1/blank), and its read-out is the stored symbol.
  - Its job is to hold every cell with no input and to take a new value where the enable is on.
  - School: 12 cells. Every cell is written first, then 4–6 phases alternate between a write at one random cell (enable .6–1, starting at a random step in the first half, value blurred up to 30%) and a hold of 16–32 steps with no input. Every cell is scored at the end of each phase.
  - Test alone: 200 random writes, then 16,000 steps with no input, on 12 and 32 cells.
- **Head ribbon** (`PART=head`). Per slice it takes the symbol under it, a clock (two global numbers: ACT, MOVE) and a set code used only to place the head. It puts out a head code (none/C/R/H), a write enable and a write value.
  - In ACT it asks for the table's write where the head is. In MOVE it moves the head one slice (or not) and changes its state.
  - Its school uses an ideal tape (exact symbols, blurred up to 30%). The symbol under the head switches to the written value at a random step in the second half of ACT, as a real tape would. Each lesson runs 2–4 ticks from random tapes and heads; a sample stops counting once its head reaches a tape end.
  - The head part never sees the tape ribbon.
- **Join.** Each slice of the head is wired to the same slice of the tape, both ways, as probabilities with no cleaning. A tick is ACT for 16 steps, then MOVE for 16 steps. Nothing is reset and the clock is the only outside input. This is per-slice wiring between two parallel ribbons, not the labelled two-slice port.
- **Tests** (`JOIN=1`): every tape seed with every head seed (9 pairs). Counters run to the halt at 4, 6 and 8 bits, and for 1,000 ticks at 32 bits. Noise at 8 bits: σ .1, σ .2, and ε .3 (blur on what the parts pass to each other). With `LONG=1`, the matched pairs also run 12 bits to the halt (16,369 ticks), 32 bits for 3,000 ticks and 64 bits for 1,000 ticks.

**Predictions:**
- **P1. Tape alone:** in at least 2 of 3 seeds, no cell error during 200 writes, and at least 99% of cells right after 16,000 steps of hold, at 12 and 32 cells. Loop memory held about .95 of an analog pattern; a symbol needs only its sign kept, which is easier.
- **P2. Head alone:** learns (loss below .01) in at least 2 of 3 seeds. The hard part is keeping the decision once the symbol under it changes mid-ACT (latching, which here is wanted).
- **P3. Joined, no noise:** at least 5 of the 9 pairs run the 8-bit counter to the exact halt (1,013 ticks). Fewer than all 9: the parts were trained on idealised partners (a sharp tape, sharp writes), and real partners are soft and a few steps late.
- **P4. Do writes stick?** Wherever a joined run fails, the first error is at or next to the head (a late or weak write, or a head handed off badly), not on tape the head left long ago, as in the clocked machine.
- **P5. Noise:** worse than the clocked baseline, which stays exact at σ .1 for 5,000 ticks. Here each part's noise passes to the other part, with no clean read-out between them.
