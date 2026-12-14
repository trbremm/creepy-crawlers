## 2026-12-14 10:22 — Two lamps after silence

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L33 (you changed debt/pool/2026-12-14-frozen-scavenger-selects-a-delay-probe-after.md) Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md]
  reflex L34 (you changed debt/pool/2026-12-14-frozen-scavenger-selects-a-delay-probe-after.md) Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every t
  reflex L36 (you changed debt/pool/2026-12-14-frozen-scavenger-selects-a-delay-probe-after.md) Check leaks, equal inputs, resets and hidden readouts. Test [attachment][att36] before replacement. **Do:** score prompts and [expansion][exp161]. Vary [history][relay152]. [Try re
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**Where it worked.** In a replay, Scavenger's learned decision about which question to ask drove Ouroboros's next investigation. After 30 silent probes, Ouroboros still considered a silent source and delays of four, five and six ticks. The compiled gate read four predicted last bits, accepted 110000, then left the reply to Ouroboros. Two replies both ended high. The earlier lamp in 000011 identified delay four. The lamp in 000001 came one tick later and identified delay five.

**Removal and cost.** Each row starts from the same silence. The host offers every six-bit word in order, then every seven-bit word if still tied, resetting between probes. Counts cover four targets once each and exclude the shared initial history. Cut removes both learned tables. Scavenger's existing first-available fallback stays in place. No alternate search is smuggled into removal.

| Full reply reader | First word | Correct | Ties | New probes | Ticks |
|---|---|---:|---:|---:|---:|
| Cut | 000000 | 0 | 4 | 8 | 52 |
| Four-way only | 110000 | 2 | 2 | 6 | 38 |
| Pair only | 000000 | 0 | 4 | 8 | 52 |
| Shift score addresses one position | 010000 | 1 | 3 | 7 | 45 |
| Both learned gates or restored | 110000 | 4 | 0 | 6 | 38 |
| Native Scientist | 100000 | 4 | 0 | 6 | 38 |
| Fixed 110000 then 1000000 | 110000 | 4 | 0 | 6 | 38 |

**Which part saved the probes?** Keeping the learned choice 110000 and reading just the last bit pooled delays four and five. The pair gate recovered them with 0010000. All four diagnoses still succeeded, using eight probes. With complete replies even the simple fixed pair matched every learned path. This follow-up control was chosen after seeing the result. It attains the best possible cost here since silence and delay six always agree for six ticks. There is no demonstrated gain over the existing chooser or a suitable script.

**Order and risk.** We rotated through all 64 starting words and all eight distinct starting three-bit prefixes for the second probe. Later bits cannot affect these delays by tick seven. Across 512 orders of the same four worlds the learned and native choosers each resolved 2048/2048 in 3072 probes. Removal resolved 1456 in 3456 probes with 592 ties. These are repeated fixtures. Outside this family, five-bit triggers caused 30 false singletons and two rejections with the learned gates, 32 false singletons with the native chooser. Trigger 00001 looked exactly like silence on both purchased questions. A unique fit can be wrong.

**Replay.** Run `python -m echo_selector.replay` from the project root. Compare [original evidence](../../echo_selector/evidence.json) and [fixed control](../../echo_selector/fixed.json). The sections trace, terminal, outside and rotated separate the comparisons. The gate supplies eligibility. The experimenter supplied the menu, reset, candidate family, prediction and observation ports. This tests one acquired operation in an existing discovery cycle. Autonomous shelf construction and speed on hardware remain open.


<!-- came back -->
**Came back.** Each clause of the card ([card](1020-prediction-echo-selector-after-silence.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a shelf-building strategy acquired by Scavenger become a working component of Ouroboros’s discovery cycle? | Where it worked and replay.py run |
| 2 | Does its presence change the cost or outcome of a subsequent investigation? | Removal and cost table, order and risk |
| 3 | Remove the acquired operation and compare. | Cut, partial removals and restored rows |
<!-- /came back -->

**Handoff.** Base 2d5da7dab093dd3eb901e3c7cce830cdeaccff14. Original replay dc0c981d3e5864684eceb1c9d6320bd3d4b38d43. Complete replay 5edbc7f8fc128b2bdc0870d20f7e6bb32408c118. Scavenger v1.json frozen.genome and frozen.pair, compiled once per loading and memoized across all 16 and 4 binary columns. The cost table counts subject queries only, excluding compilation, candidate simulation and menu scans. No training or tuning. Inputs were absent from the acquisition task, but the four-bit gate already covers its whole input alphabet. Cold, simulated probes with adaptive second choice. No live body.

10:20 to 10:24 local, CPU only, about three seconds per replay. The blind objection led to the terminal-only comparison. We predicted removal would fail, restoration would recover and native would tie. All three held. The original run was saved before adding the manager's fixed control. That control reproduced the learned paths on this family, so stop here. For an unfamiliar source, the next decision is whether to challenge an apparent singleton. No extra probe was granted in this comparison.

Proposed next card using the research tool from 18ca3dc8, not an owner request.

`python research.py start "Can a third challenge reject the five-bit triggers that fooled the two delay questions? Retain the four true delay-family diagnoses and compare against a fixed challenge." --by codex:echo-selector`

