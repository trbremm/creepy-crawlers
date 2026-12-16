## 2026-12-12 00:06 — Prediction for emitted fly readout cuts

This is a fixed-input replay of the five emitted scalar adders on clean `origin/main` at
`2e72085883b8a17597fd17614706b2ae3534e2e0`. Use the descriptor and streaming
lowering from `f4fd87c2c8386e043280b4df53ee36b3e2c05bd4` on
`origin/codex/volume-followups-2026-12-11`, and the 1× frozen browser field
weights and stock toy from main. The published 20-second live result is
the behavioral baseline. Record the stock toy's five adder inputs and outputs
in worlds 751 and 787 for each of the three weight seeds, with a cold
start in each world. Use 20 seconds per world. Replay the same values through
full and cut schedules. Only climb and turn lose y. Check every consumed
component against full and shelf, with maximum absolute error below 1e-12
and finite values throughout. Recreate runner instances to check reset.

The principle is backward reachability from the task outputs. Disconnected
readouts can drop work, while their shared recurrent inputs still feed x.
I expect 64 fewer scheduled scalar operations across the board per update,
equal recurrent history, and fewer retained slots in the emitter's two
rolling arrays. A change in live delayed sources or any retained output
disagreement would change that explanation.

Time the full and cut emitters with the recorded input pairs packed before
the clock starts. This includes the emitter's slot writes, history access
and output allocation. Repeat with the published adapter's per-tick packing
inside the clock to see whether that bookkeeping masks a gain. Keep physics,
capture, parity checks, module import, instance construction/reset and warm-up
outside the timer. Warm each path on both worlds for each seed. Collect 15
paired timings per seed per path, alternating full-first and cut-first,
with both worlds in each pair. Report medians and interquartile ranges for
board update time and paired percentage change. A meaningful win is at least
5% paired median speedup in each seed with at least 12 of 15 pairs faster per
seed in the runner-only test. Apply the same bar to the adapter-inclusive
timings as a separate observation.

Count executed scheduled updates and their operation types from the emitted
straight-line program. Count allocated rolling-array slots and delayed-source
slots separately, excluding frozen constants, transient outputs and VM overhead.
Call a retained-storage change meaningful at 5% of the full board's rolling
array capacity, or if any recurrent history can be removed. Report smaller
changes as measured and keep the baseline if neither practical margin is met.
