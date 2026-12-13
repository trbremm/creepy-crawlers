# Handwritten parts to replace

Future research on discovering executable abstractions lives in the [rationality backlog](rationality/BACKLOG.md).

For new assignments and deferred replacements, use the [local queue](LAB.md). Run `python lab.py list` for current status or `python lab.py paths` to find the generated Markdown view. The [reviewer](REVIEWER.md) records the active source, consumer, port, evidence, next test and retirement condition there. Active research decisions remain in [ROADMAP.md](ROADMAP.md).

The entries below preserve the original retirement evidence and its scope.

## Rhythm fly visual bearing

**Retired for worker-01 with p1 and s1, 12 December.** The [frozen bearing reader](fly/rhythm_handoff/bearing/README.md) replaces the retinal sensor's signed change and update rules at the steering arrow port. All three starts passed 36/36 live flights each. Disconnecting bearing lost all 12 captures. [Evidence and limitations](log/2026-12-12/2249-rhythm-vision.md).

## Rhythm fly cadence reader

**Retired for the worker-01 board, 12 December.** [Three frozen readers](fly/rhythm_handoff/school/README.md) passed replay and live flight with the rule disconnected. [Results and limits](log/2026-12-12/2239-learned-fly-cadence-in-live-flight.md). The original submissions remain unchanged as controls.

- **Current source and port.** The handwritten cadence reader accepts rising-edge events and tick duration and emits evidence in [0, 1] to gate visual steering. The six [frozen submissions](fly/rhythm_handoff/results/20261212/) provide working references.
- **Evidence.** Each submission rejected 12/12 grouped-rhythm lights in live flight. Holding the cadence port open lost all 12 rejections while preserving all food captures. [Rhythm fly handoff](log/2026-12-12/1147-blind-rhythm-fly-shelf-gap-comparison.md)
- **Next test and retirement.** Train on pulse events at the existing port. Check shared-prefix silence, fresh timings, a change of rhythm without reset and release after silence. Freeze the pulse extractor, pilot and flight board. Retire the rule when the frozen learned reader meets the fixed-input and live bars with the handwritten cadence rule disconnected.

## Rhythm fly retinal pulse detection

**Retired for worker-01 with learned cadence s1, 12 December.** [Frozen detectors](fly/rhythm_handoff/retina/README.md) each recovered 840/840 events on time with no extras in replay and live flight. [Results and weak-flash limits](log/2026-12-12/2243-retinal-pulses-reach-the-learned-cadence-reader.md). The original gap is recorded below.

- **Current source and port.** The visual sensor detects rising events from consecutive 12-column brightness rings and passes a boolean pulse and elapsed tick time to the cadence reader. The supervisor reference uses summed frame differences and a threshold. The live sensor also computes a bearing. [Reference sensor](fly/rhythm_handoff/preflight/sensor.cjs)
- **Evidence.** The live handoff depended on a handwritten retinal reader. One worker recovered a missed capture by changing the visual readout with the same cadence part. That establishes sensitivity to the visual path as a whole. A pulse-only comparison is still open. [Rhythm fly handoff](log/2026-12-12/1147-blind-rhythm-fly-shelf-gap-comparison.md)
- **Next test and retirement.** Replay matched rings with known rising events, steady clutter, motion and mirrored views. Measure missed and extra pulses and their timing at the cadence port. Keep bearing and cadence fixed during the pulse-only swap. Retire the detector when a frozen replacement, with the old detector disconnected, meets the cadence timing tolerance and preserves capture and rejection on fresh live scenes.
