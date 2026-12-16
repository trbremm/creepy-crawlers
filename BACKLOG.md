# Handwritten parts to replace

For open experiments on information, space and observation, see [the research backlog](rationality/BACKLOG.md#r4-what-space-can-a-distinction-support).

## From a recovery to a reusable part

The [two-lamp flight](log/2026-12-13/0820-live-rhythm-fly-follows-a-stolen-beat-and.md) exposed two different questions. Can the owner change the animal's experience? Can the animal tell which experience belongs to which lamp?

| Start with one operation | First comparison | Later use |
|---|---|---|
| [Check a live control](docs/TOY_BACKLOG.md) | Switch the emitter after the same flight prefix. Does a new retinal sample reach the pilot? | Apply the same check to a dragged shelter and to a saved copy of either toy. |
| [Keep one distinction](rationality/BACKLOG.md#r3-which-differences-need-to-survive) | Give two apparently identical states the same next event. Save the first difference their consumer can use. | Keep evidence with a source, notice an omission, or ask a question by moving. |
| [Replace one decision](#rhythm-fly-pursuit) | Vary hunger while keeping the cue fixed. Read pursuit before wing control. | Swap one decision on the existing flight board. |

### How to split the next surprise

1. **Save a pair.** Point to the moment, the prior prediction and the smallest change that broke it. Preserve the awkward run as development evidence.
2. **Work backwards one join.** Name the next consumer and the earliest sample it can use. Write one job as `inputs + allowed state → observation, units, deadline`. If one half can fail while the other passes, give each its own test.
3. **Try the cheapest supplier.** Check [geometry and the shelf](PARTS.md), then a second creature. State what survives waiting, reversing or swapping. Find two cases the proposed summary merges. A trace that separates them can be handed on even if the original idea fails.
4. **Compose only at the consumer.** List dependencies by the outputs actually read. Give siblings independent fixtures. Freeze each supplier and swap, cut or delay one input at a time. Follow the [school rules](SCHOOLS.md) for a reusable part. Keep a negative finding with its probe and leave any unmet capability open.

Use the same split for a page, a creature or a future work breakdown. Put the portable question and evidence here or in the linked backlog. Keep owner, status and dependencies in [the queue](LAB.md). An entry is ready when someone can run its first comparison without guessing what another worker will build.

### Rhythm fly pursuit

Deferred as `fly-pursuit-drive`. The [worker pilot](fly/rhythm_handoff/results/20261212/worker-01/pilot.cjs) currently decides whether to pursue from hunger and cue length. It also scales direction, damps drift, stores bias and controls altitude. [Live consumer](docs/fly/rhythm-world.js) fixes hunger at one. Use the [arena](fly/creature_handoff/arena.cjs) to vary hunger.

First isolate the decision to pursue. Feed hunger and cue strength to a single graded pursuit output. Mirror the bearing and vary flow independently. The urge should follow hunger and evidence and stay invariant to side. Hold the existing steering, hover correction and altitude paths fixed. The handwritten decision can teach or serve as the reference. For retirement disconnect that decision, including fallbacks, test frozen starts on fresh weak and strong cues, then apply the [live capture, rejection and sated bars](fly/rhythm_handoff/API.md). Cut the new output to verify the consumer relies on it. This retires only the pursuit decision. The earlier single-source results below retain their original scope.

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
