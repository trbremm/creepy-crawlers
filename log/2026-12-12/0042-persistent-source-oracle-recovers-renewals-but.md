## 2026-12-12 00:42 — Persistent-source oracle recovers renewals but fails the chooser gate

The [prediction](0040-prediction-for-a-persistent-source-in-foraging.md) was committed in `af0ccde4` before replay. Run `node memory/foraging_source_replay.cjs memory/results/foraging-source-replay-2026-12-12.json` with a fresh output path. The [raw replay](../../memory/results/foraging-source-replay-2026-12-12.json) records the writes, returned facts, decisions and scorer-only arrival labels. This fixed-input comparison used 13 cases on each of three fresh schedules, 39 queries and 156 arm scores. All reads used the same frozen toy checkpoint (`bit_ring_b4_s2`, three slices at 1×). The source observation was carried in the existing JavaScript visit history beside the ring sign. There was no training or live movement.

| Read | Useful visited returns | False revisits | Visited misses | Unfamiliar misses |
|---|---:|---:|---:|---:|
| None | 0 | 0 | 18 | 3 |
| Timeless | 12 | 12 | 6 | 3 |
| Visit age | 9 | 3 | 9 | 3 |
| Visit age plus source oracle | 14 | 7 | 4 | 3 |

The age-only arm had 3 false revisits on the fresh schedules. It had 6 on the original schedules, which paired silent removal with repeated harvests. Here the removal followed a single harvest. The original replay still reproduced the committed JSON exactly. The JS/Python ring comparison passed separately over 420 ticks with a worst ring-mean error of `4.15e-7`.

| Lookahead | Oracle useful visited | Oracle false revisits | Timeless false revisits | Gate |
|---|---:|---:|---:|---|
| 1 s | 5/6 | 2 | 4 | Pass |
| 3 s | 5/6 | 3 | 4 | Too many false revisits |
| 4 s | 4/6 | 2 | 4 | Below 75% of visited opportunities |

All three schedules admitted the steady ripe control. The oracle kept every age-only admission, recovered all three single-harvest renewals and two of three fast renewals, and left all three one-off items quiet. It also admitted all three silently removed sources. Each of those queries read exactly the same facts as its renewed counterpart. One additional early return was empty at an arrival age of 18 s, while the missed fast return was ripe at 17 s. A single elapsed-time cutoff for the source cue cannot admit the ripe 17-second case while rejecting the empty 18-second case.

**Decision.** Stop at replay. The source observation restored five useful returns but failed the preregistered chooser gate on two schedules. The [toy eye input](../../docs/critters/index.html#L3110) includes ripe berries and moths. Bush centers and unripe berry state are available to `drawBerries` and the simulator. The feelers probe obstacles and other bodies, and the danger eye samples hazard rims. The body needs a sensory channel that can pick up a source after its fruit is gone. Before another chooser test, measure whether a local observation can distinguish a bare source from a one-off item, and whether it provides any evidence of readiness. A source confirmed on departure cannot reveal a removal that happens out of sight.
