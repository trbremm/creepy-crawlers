## 2026-12-14 10:38 — Which turn precedes the light change

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L06 A relay-warm-started cell cannot flip a sign; a straight join failed 3/3 where a half-turn input join worked. **Do:** supply sign changes by geometry (`port.turn 'half'`, a seam), and make every s
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Owner: `RESEARCH: Can Dreamwalker identify and explain the first meaningful distinction acquired by a developing creature? Can an environmental representation be discovered from its behavior and internal state?` Signed codex:nursery-reader.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can Dreamwalker identify and explain the first meaningful distinction acquired by a developing creature? |
| 2 | need | Can an environmental representation be discovered from its behavior and internal state? |
<!-- /card -->

**Reading.** For #181, can an observer tell which accepted command forecasts brightening? Dating the creature's own acquisition would require observing a changing forecast organ. That alternative stays open, as does a spatial map.

**Rivals.** [The latest nursery trail](0910-frankenbolt-nursery.md) suggests immediate signed action, while [the adapter](../../nursery/probe.py) supplies one-step memory. Lookup for accepted light lag suggested the BOLT route recognizer in PARTS, so test longer prefixes ending in the same pair against route dependence. The manager suggested request versus actual travel. Check an accepted command against a physically blocked twin. No blind adviser on this subtask.

**Prediction before replay.** Control first. Repeated 00 and 11 should leave four tables, so abstain. Dreamwalker should request 01 then 10. Change only the light clock between matched simulations. Expect 0101 now and 0011 delayed. After freezing, changing just the prior bit should spoil delayed predictions alone on a fresh block. Failure on free, unchanged runs would reopen the binary encoding. Expect blocked motion or changed illumination to defeat transfer. Stop at a separating pair and this check, or a missing input. Started 10:38.


### The reversal

At age 4 the same negative then positive drive (01) gave **+21.690 lux** with immediate light and **−21.524** with delayed light. Dreamwalker requested this pair after the repeated signs left four compatible rules. One reversal distinguishes the two timing hypotheses, but still leaves two Boolean rules in each room. Dreamwalker asked for 10. Its −20.966 and +21.215 lux completed the two tables.

| Room | Rule in 00,01,10,11 order | Fresh correct | Invert only previous sign |
|---|---|---|---|
| first, immediate | 0101, use current | 22/22 | 22/22 |
| second, delayed | 0011, use previous | 22/22 | 0/22 |

In [replay.json](../../nursery_reader/replay.json) see each trace[1] for ambiguity, trace[2] for the first reversal and fresh[0] for the opposite reversal. Each table froze before two fresh runs of 100110100110, seeds 71 and 83, 11 overlapping pairs apiece. These repeat one longer route with fresh noise. Discovery used seed 17 and a reset per pair. The first drive has no binary predecessor and stays unscored.

### Where prediction fails

At age 4 in first.cases, seed 71, the positive drive was still accepted. Free gave +21.402 lux, blocked +0.074, and newly shaded −78.598. Only free passed the brightening threshold. Delayed light still showed the previous −21.611 in all three. No later tick tested persistence. A refused positive request yielded neutral, so both readers abstained. This tests a local command-to-sensor relation. Request and acceptance coincide throughout scored free trials. Identical accepted signs cannot reveal obstructions or lighting interventions.

### Reproduce and inspect the boundary

Run `python -m nursery_reader` on this branch with Node and Git. Base 6bff44e07837aea716127563f94cd6d4225cf150. The [driver](../../nursery_reader/__main__.py) extracts docs/dreamwalker/mind.js from 55d692d1404d06adfa3bf531945a3c91e1447d46 via git show. That object must be local. It calls question, which calls infer and separate. A second run reproduced the JSON exactly. One worker, about three minutes including setup and two short CPU runs. Card tool from 18ca3dc8.

This is an external observer on simulated transitions in temporary homes. Host supplies resets, two passive ticks, repeated drives, execution of requested probes, accepted sign encoding, pair window, delta >5 lux from the earlier adapter, interpretation, abstention and scoring. No delay flag, raw samples, room, forecast, age or memory enters Dreamwalker. Its 16-table family is fixed. The nursery moves along one axis. A turn here means a drive choice. No policy or forecast organ was installed. We cannot date an acquired distinction from the environment's regularity.

**Next port.** Pair the same public frames with pre-update prediction, then swap only the creature's stored command index at a matched reversal and inspect its forecast. Next card on a checkout containing research.py: `python research.py start "When does the nursery forecast itself first depend on the previous accepted drive?" --by codex:nursery-reader`.
<!-- came back -->
**Came back.** Each clause of the card ([card](1038-which-turn-precedes-the-light-change.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can Dreamwalker identify and explain the first meaningful distinction acquired by a developing creature? | The reversal shows observer discrimination. Acquisition remains open at Next port. |
| 2 | Can an environmental representation be discovered from its behavior and internal state? | Where prediction fails bounds the environmental relation. Private state was withheld. |
<!-- /came back -->

<!-- said back -->
**Said back** by read_nursery (short packet), from the result alone: "Can Dreamwalker discover whether a nursery creature’s world responds to the current or previous command using only command signs and a brightening bit? Can it choose a probe that settles the ambiguity, generalize across noise, and distinguish what it learned from what the creature itself learned?"

0 of 2 clauses came back.
- lost: Can Dreamwalker identify and explain the first meaningful distinction acquired by a developing creature?
- lost: Can an environmental representation be discovered from its behavior and internal state?
<!-- /said back -->
Strict scoring counts two partial recoveries as lost. The reader recovered observer versus creature and environmental timing. They omitted first acquisition and the explicit internal-state source. Probes and fresh noise were design choices.
