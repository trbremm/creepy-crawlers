# DrFrankenstein compiler backlog

For the future question of when the compiler should introduce a new abstraction level, see the [rationality backlog](../rationality/BACKLOG.md).

The long-term goal for **DrFrankenstein** is to turn a natural-language description of a creature or robot into verified binaries for its target hardware. The existing volume compiler handles one stage of that process, turning typed circuits into execution schedules.

The [public compiler](QUICKSTART.md) builds and verifies the latch, the shelf relay and the trained fly. The [mixed board](boards/mixed.json) connects both trained kernels through a typed adapter in one portable schedule or native library.

## What works today

The [DrFrankenstein shelves](../docs/catalog/frankenstein/index.html) group existing library checkpoints by capability. [Query the index](SHELVES.md) before choosing a candidate. The compiler still needs to verify that its port and timing fit the board.

Scalar circuits and the trained fly board share typed graph expansion and scheduling. Separate scripts compile scalar cases, bundle field weights, build a native library, and calibrate deployment. The five-adder board has fixed-input replay evidence for its outputs and reset behavior. The CPU/CUDA timings cover board execution on one machine. A live creature trial would also let its actions change subsequent sensations. [Compiler guide](README.md) · [Fly replay and three-way benchmark](../log/2026-12-11/2136-native-fly-replay-and-three-way-deployment.md)

## Public build and verification

Implemented locally. The [clean checkout workflow](../.github/workflows/volumes.yml) still needs a hosted run.

| Order | Work | Acceptance check |
|---|---|---|
| 1 | Build and verify the latch through `python -m volumes build <descriptor> --out <artifact>` and `python -m volumes verify <artifact>`. Reuse the scalar compiler and exact checks. Document version, ordered ports, tick and reset behavior, and delayed initial values. | From a fresh checkout with Python alone, the latch shows a one-tick write delay. A changed expected output fails with the case, tick, port, expected value, and observed value. An unsupported version produces a useful error. Existing script entry points still work. |
| 2 | Add the trained fly to the same entry points. Document shapes, precision and weight identity. Include a short reference replay with its tolerance and reset point. | The fly example builds and verifies on CPU without training, calibration, or a GPU. |
| 3 | Add the two-example quickstart to the root README and run it in clean-checkout CI. | The documented commands pass and illustrate the difference when the latch connection delay changes. |

Use the [latch descriptor](examples/latch.json) and [fly board](boards/fly.json) as the first public examples.

## After the build workflow

The [live clock replacement workflow](QUICKSTART.md#replace-a-running-clock)
now searches three genome layouts and verifies swaps for finite scalar
schedules. The next boundary is replacing a submodule inside a larger running
board. Test that the surrounding feedback keeps its timing across a swap.
The existing plan switches whole schedules with a fixed input alphabet.

- **Explain backend selection.** Expose the existing schedule report and calibration through the public CLI. Show the selected backend, batch size, profile match, and any fallback reason. Check a matching native build, a missing library, an unavailable GPU, and an out-of-range batch. [Deployment guide](README.md#deploy-the-sparse-native-cpu-runner)
- **Extend mixed boards.** The relay and fly replay together through an explicit axis adapter. A future board could select multiple weight sets per kernel. [Shelf migration notes](README.md#shelf-migration-boundary)

## Later — compiler guarantees and optimization

- **Prove the exact scalar transformations.** Start with same-tick alias resolution, then flattening and dead-node pruning. State the initial history and prove equality of declared output traces, including delayed feedback. [Verification plan](README.md#sanity-checks-for-descriptor-compilation)
- **Measure task-specific cuts in the emitted runner.** The fly probe already matched six held-out live trajectories and counted 32 fewer operations per cut adder at 1×. Keep that parity result. The remaining work is to measure runtime and retained state, then test the biped mark cut separately in fixed-speed and walk-to-mark modes. [Fly parity trial](https://github.com/trbremm/creepy-crawlers/blob/f4fd87c2/log/2026-12-11/1517-fly-compiler-routed-tape-and-regrasp-results.md#fly) · [Pruning checks](README.md#information-guided-pruning)
- **Check memory contracts.** Start with a stateless gate, a one-bit latch, and a two-type bracket matcher. Use paired histories and test reset, output timing, and the declared memory depth. [Memory contract examples](README.md#memory-contracts-for-mini-schools)
