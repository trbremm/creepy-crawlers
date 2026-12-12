## 2026-12-12 00:36 — Prediction for the frozen fly artifact replay

The latch artifact already checks declared values through a public command.
The fly has separate compiler and replay commands. Test whether the same
public artifact can carry ordered binary64 arrows, a frozen checkpoint, and a
reset on the running board while preserving the separately recorded output.

The principle is to hold the sensory inputs fixed and change only how the
compiled schedule and checks are packaged. Use the full measured adder with
both axes, seed 1 at 1x, and the stock-browser capture from worlds 751 and 787.
Freeze the first 12 ticks from each world after reproducing the measured
input fingerprints. The acceptance bar is absolute component error at most
1e-12. Reset the live runner between worlds and check both axes of all five
ports at every tick. Removing a reset should expose retained state. Changes
to a checked output, weight identity, or public artifact version must fail.

If full outputs diverge from the capture, use the separate cell parity to
locate the problem in delayed board wiring or recurrent reset before trying
another board. If both runners verify and the controls fail as predicted,
the next combination is the latch and fly quickstart in clean CPU-only CI.
This is fixed-input evidence for one frozen checkpoint and two recorded worlds.
