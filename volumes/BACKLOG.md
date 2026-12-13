# Compiler backlog

For the future question of when the compiler should introduce a new abstraction level, see the [rationality backlog](../rationality/BACKLOG.md).

This is the infrastructure sub-backlog of the [research backlog](../BACKLOG.md).

Start with the exact latch. From a fresh checkout, build it, verify its output, and change one connection to see how its delay affects the first tick. It needs only Python.

## What works today

Scalar circuits and the trained fly board share typed graph expansion and scheduling. Separate scripts compile scalar cases, bundle field weights, build a native library, and calibrate deployment. The five-adder board has fixed-input replay evidence for its outputs and reset behavior. The CPU/CUDA timings cover board execution on one machine. A live creature trial would also let its actions change subsequent sensations. [Compiler guide](README.md) · [Fly replay and three-way benchmark](../log/2026-12-11/2136-native-fly-replay-and-three-way-deployment.md)

## Completed milestone — one build and verification workflow

The [exact latch](README.md#build-and-verify-the-exact-latch) and
[frozen fly](README.md#build-and-verify-the-frozen-fly) now use the same
build and verify commands. The [root quickstart](../README.md#quickstart)
documents both examples, and GitHub Actions runs them from a clean checkout.

The exact scalar latch can now be built and verified using Python alone.
See the [latch quickstart and artifact contract](README.md#build-and-verify-the-exact-latch).
The existing fly runner is the next consumer to bring into this workflow.

| Order | Work | Acceptance check |
|---|---|---|
| 1 | Specify the public artifact contract. Document how to recognize each version, ordered ports and shapes, numeric precision, tick and reset behavior, delayed initial values, and trained-weight identity. | A reader can predict the latch’s first two outputs and identify which fly input reads the previous tick. An unsupported artifact version produces a useful error. |
| 2 | Expose `python -m volumes build <descriptor> --out <artifact>`. Route scalar and trained descriptors through their existing compilers. | The same command builds the latch and fly descriptors to fresh paths. Existing script entry points keep working. |
| 3 | Expose `python -m volumes verify <artifact>`. Reuse exact scalar checks and ship a short fly replay with the reference outputs, tolerance, and reset point. | Both artifacts pass. Changing an expected output makes verification exit unsuccessfully and identify the case, tick, port, expected value, and observed value. |
| 4 | Put a two-example quickstart in the root README and run its commands in clean-checkout CI. List dependencies per example. | A newcomer runs the latch with Python alone, sees a write take effect one tick later, changes the delay, and observes the difference. The fly example verifies on CPU without training, calibration, or a GPU. |

Use the [latch descriptor](examples/latch.json) and [frozen fly board](boards/fly-frozen.json) as the first public examples.

## Next — deployment and part reuse

- **Explain backend selection.** Expose the existing schedule report and calibration through the public CLI. Show the selected backend, batch size, profile match, and any fallback reason. Check a matching native build, a missing library, an unavailable GPU, and an out-of-range batch. [Deployment guide](README.md#deploy-the-sparse-native-cpu-runner)
- **Make another shelf part reusable.** Use a relay to exercise the part interface already used by the multi-input fly adder. Record frame, density, weight identity, state layout, and supported runners. Verify the isolated relay’s impulse response and delay, then verify its outputs in a composed board. [Shelf migration notes](README.md#shelf-migration-boundary)

The [live clock replacement workflow](QUICKSTART.md#replace-a-running-clock)
now searches three genome layouts and verifies swaps for finite scalar
schedules. The next boundary is replacing a submodule inside a larger running
board. Test that the surrounding feedback keeps its timing across a swap.
The existing plan switches whole schedules with a fixed input alphabet.

## Later — compiler guarantees and optimization

- **Prove the exact scalar transformations.** Start with same-tick alias resolution, then flattening and dead-node pruning. State the initial history and prove equality of declared output traces, including delayed feedback. [Verification plan](README.md#sanity-checks-for-descriptor-compilation)
- **Make pruning decisions auditable.** Report the edges, state, and executed updates removed. Check unquantized task-port curves on held-out inputs and measure savings in the emitted runner. For claims about behavior, also test the live body on held-out worlds. [Pruning acceptance cases](README.md#information-guided-pruning)
  The 1× fly replay preserved its task outputs and removed 64 scalar operations per board update, with less than 1% rolling-array capacity saved and no reliable speedup at the predeclared margin. [Fly cut measurement](../log/2026-12-12/0014-emitted-fly-readout-cut-costs.md)
- **Check memory contracts.** Start with a stateless gate, a one-bit latch, and a two-type bracket matcher. Use paired histories and test reset, output timing, and the declared memory depth. [Memory contract examples](README.md#memory-contracts-for-mini-schools)
