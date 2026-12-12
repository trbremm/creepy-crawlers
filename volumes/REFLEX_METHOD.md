# A reflex assembled from volumes

This note records the circuit pattern that emerged from the 10 December experiments. Its strongest closed-loop result is on a driven two-spring plant. A rolling history confirmed travel, then forgot that confirmation and drove the actuator again. A separate completion bit stopped the repeated drive and still admitted the next request.

## Circuit roles

| Part | Interface and responsibility |
|---|---|
| Supercritical trace | A stimulus can start an act when it grows past a threshold. The exact bench uses a return gain of 9/8. A separate relief signal can move the act into a quiet, subcritical regime. |
| Pending act | A local hold records that an attempt is outstanding. An actuator report can distinguish acceptance from rejection before slow relief returns. |
| Clock and phase reference | Two unequal clock paths produce a beat. An attempt can write a phase origin while the two paths keep running. This supplies elapsed phase to a waiting rule. |
| Travel and load | Hub-relative travel records that the actuator moved. Local axial strain records load. In a jam, load can rise without travel. In free movement, travel can continue after early load fades. |
| Nested history | Two independently addressed delay rings retain recent load and travel in order. The outer sockets specify when each sample enters. |
| Completion | A bit remembers that travel confirmed this request after the confirming sample leaves the history. A fresh request clears the bit and rearms the circuit. |
| Load limit | An independent accumulator stops sustained loaded drive. A load-limit stop has its own outcome and leaves the completion bit clear unless travel confirms. |

These interfaces can be used separately. The beat deadline was tested in the delayed abstract reflex. The dynamic spring closure used a powered-load sample budget and the completion bit. It did not put the entire clocked reflex back into the plant.

## Evidence ladder

| Bench | Result and boundary | Lab notebook |
|---|---|---|
| Exact reflex | A 9/8 return grew a single subthreshold pulse. A critical return of 1 held it, so two pulses could still reach threshold. Switching down on one-tick relief gave one act per pulse. Three-tick relief arrived after multiple acts had already entered the loop, and produced an opposite act. | [Exact reflex](../log/2026-12-10/2138-fundamental-reflex-crosses-threshold-and.md) |
| Delay geometry | The same intrinsic ring retained its timing in 2D and 3D. A proximity shortcut reduced an opposite-site delay from eight ticks to one in the 16-site fold, while the normalized uniform-mode gain stayed at 9/8. | [Ring geometry](../log/2026-12-10/2141-ring-wiring-survives-embedding-and-proximity.md) |
| Writable beat phase | The exact 12/14-tick stack retained an 84-tick beat while a phase write removed a two-tick starting offset. With two shelf rings at 1× density, the write reduced median offset error from 0.890 to 0.343 rad. Frequency drift and density sensitivity remain. | [Beat reference](../log/2026-12-10/2151-a-phase-reference-socket-removes-startup-offset.md) |
| Wait and retry | The exact beat matched the integer timer in 48/48 cases. With nine-tick relief and a six-tick deadline, retries could run before the first outcome. A separate lossless actuator report gave one realized act in 72/72 cases. Losing an initial blocked report stalled all 36 corresponding report-only cases. | [Beat retry](../log/2026-12-10/2157-beat-timed-pending-reflex-recovers-until-relief.md) · [Local confirmation](../log/2026-12-10/2230-local-confirmation-resolves-late-relief-when.md) |
| Local mechanics | Hub-relative travel matched the oracle in all 288 closed-loop cases of the prescribed-motion fixture. Strain reported load and missed unloaded strokes. In the dynamic spring bench every fixture showed early strain, while travel distinguished movement, persistent jams, and late release. | [Measured confirmation](../log/2026-12-10/2251-local-actuator-travel-confirms-while-strain.md) · [Dynamic plant](../log/2026-12-10/2255-dynamic-patch-load-precedes-stroke-completion.md) |
| Nested buffer | Named sockets preserved the first ring through writes and an erase in the other ring in 54/54 cases. Ambient coupling failed all 54 retention checks, including layouts where the inner rings shared a shell and had no direct links. Aligned load and travel histories matched all 349,056 direct samples. A one-tick port skew delayed all 108 travel confirmations. | [Nested rings](../log/2026-12-10/2302-nested-sockets-preserve-both-traces-while-the.md) · [Paired histories](../log/2026-12-10/2306-nested-buffers-preserve-aligned-load-and-travel.md) |
| Completion in a dynamic loop | A rolling-only controller repeated 216/216 completed requests. The held controller repeated 0/216, completed all 108 new requests on operable plants, and stopped all 72 permanently jammed requests through its separate load limit. Both arms had the same completion counts. | [Held completion](../log/2026-12-10/2309-held-completion-prevents-repeats-on-the-dynamic.md) |

The first transfer to another plant used the stock articulated tentacle with one proximal motor and two requested bends. Both arms completed 48/48 clear requests. The hold removed all 48 repeats and kept every successful second request. Both arms stopped on contact load at the wall. [Tentacle transfer](../log/2026-12-10/2314-held-completion-transfers-to-an-isolated.md)

A buffered version of the tentacle's stock wrap rule held 65/108 objects versus 67/108 with rolling contact, while eliminating its 30 joint restarts. It missed the pre-registered holding criterion by one object beyond the allowed loss. A finished curl and a continuing grip may need different lifetimes. [Tentacle wrap comparison](../log/2026-12-10/2325-tentacle-wrap-completion-needs-a-regrasp-event.md)

The [signed capacitor trace](examples/capacitor.json) reproduced the existing reflex in 192/192 abstract cases when its effective gains matched the original. Passive retention of 3/4 filtered all 18 sparse pulse trains and kept all 18 compact bursts, with a one-tick delay. It lost all 18 isolated subthreshold requests and all 18 blocked-then-released requests. This supports a passive capacitor as a timing filter on a local socket. The existing growth and pending behavior remain the reference for a replacement trace.

## What to preserve when replacing a scaffold

1. **Keep the reference circuit executable.** Preserve the named sockets, units, signs, update order and delays. The hierarchy is declared in JSON. Exact arithmetic and Lean checks cover specific timing and seam laws.
2. **Check the join before closing the loop.** Replay measured inputs through the proposed replacement. Check orientation, matched latency, interference, output in silence, and whether writes or clears reach only their intended targets.
3. **Change one role at a time.** Replace the completion bit while keeping the inputs, history and plant fixed. Then compare state, first completion, repeats, rearming, and load-limit stops on the same fixtures.
4. **Deliberately break an assumption.** Skew one socket, borrow neighbors across the boundary, withhold a report, or lengthen the relief delay. Record which behavior fails and whether the observer can detect the failure.
5. **Keep the proof and measurements distinct.** The exact circuit is a reference. A shelf part has measured tolerances across density, direction and starting state. A calibrated scalar gain cannot compensate for a changed path length or directional bias.

## Schooled reflex

Joint training with a three-site recurrent rule preserved silence and regularly oscillated on its own feedback. Fitting the capacitor, arming and pending transitions in separate schools reproduced all 648 fresh abstract fixtures per seed, including the reference's wrong-way acts. The frozen part owns those states and its learned output boundary.

A separate learned transition takes actuator acceptance through a one-tick socket. All three fits then delivered the expected acts in 108/108 trials each for silence, clear, blocked, two-request and compact cases. Spaced pulses could rearm the learned completion. Disconnecting acceptance restored the reference trajectories. [Run the browser comparison](../docs/memory/index.html#trained-reflex)

A dynamic-body completion school still needs to confirm actual travel, preserve completed requests during quiet, and maintain a separate load limit.

## Reproduce the central comparison

From the repository root:

```sh
python volumes/check_engine.py
python volumes/engine.py volumes/examples/nested_buffer.json
python volumes/engine.py volumes/examples/reflex_history_buffer.json
python volumes/reflex_history_probe.py volumes/results/dynamic_patch_20261210T215510365081Z.json
python volumes/dynamic_reflex_probe.py
```

The Python probes need NumPy for the plant geometry and sensor noise. Results use new filenames under `volumes/results/`. The logs above carry the pre-run protocols, seed counts, and raw artifact links.

- [Compiler and descriptor contract](README.md)
- [Recorded examples in the memory toy](../docs/memory/index.html#held-completion)
- [Raw closed-loop runs](results/dynamic_reflex_20261210T220811358678Z.json)
