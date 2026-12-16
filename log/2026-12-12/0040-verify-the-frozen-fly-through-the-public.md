## 2026-12-12 00:40 — Verify the frozen fly through the public artifact CLI

[Pre-run prediction](0036-prediction-for-the-frozen-fly-artifact-replay.md)

Started from origin/main at 2e720858 and cherry-picked the exact public CLI
from 6684c9f1 as 244875c2. The board compiler, delayed-arrow runner and
weight assets come from that main checkout, including the compiler and
backend work in f9843b24 and fce220d5. The full scalar adder lowering and
streaming emitter adapter are from 0105355b, whose fixture capture in turn
credits f4fd87c2. The emitted seed-1 full adder matches the source commit's
emitted JavaScript byte for byte. The original 2x board remains available
through its deployment scripts. The new descriptor freezes the measured 1x
weights, with SHA-256 covering kernel, seed, density, alpha and weight arrays.

The stock toy reproduced the archived input SHA-256 for each complete
20,000-tick capture. The checked-in fixture stores the raw stock reference
arrows and eight external inputs over the first 12 ticks of each of worlds
751 and 787. The recurrent adder instances and board delay buffers reset
before tick 12. The public verifier matched 120 arrows (240 components) with
maximum absolute error 0 against a tolerance of 1e-12 on Python 3.13.5 and
Node 22.17.1. This is a fixed-input replay of one checkpoint in two worlds.

The CLI rejected a wrong expected climb arrow with case, tick, port,
expected and observed values. It rejected a wrong declared digest and
a changed weight array with the original digest, unsupported artifact and
schedule versions, and a tolerance above the declared ceiling. Moving
the explicit reset from tick 12 to tick 13 failed at tick 12. The latch
retained its false/true tick 0 and tick 1 outputs. All 12 engine tests
passed. The existing fly benchmark's old script lookup encountered an
earlier inline script on the current toy page. With the lookup anchored to
the field-weight include, the unchanged command passed exact replay for
both brake settings at startup and after reset.

Reproduce with the commands in the [artifact guide](../../volumes/README.md#build-and-verify-the-frozen-fly).
Run the latch and fly examples together in clean-checkout CPU-only CI next.
