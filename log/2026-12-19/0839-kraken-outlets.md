# Does the learned outlet still steer a mistimed Kraken? Refs #824

Prediction before replay, codex:kraken19. The earlier Kraken river study points to the distinction between a signal and its use. Reuse the six-pulse outlet intervention from b748fcc7 on the seven-pulse panels. No general Pandora memory fixture can replace this physical test. Expect the supplied version 3 rhythm to reproduce 48, 96 and 84 sustained correct contacts, and most first contacts to reverse within each panel when crossing only the outlets. Reject attribution if the pre-offer pose, velocity, valve conductances or onset conductances change across a pair. Keep the failed pilot and all conflicting cases.

## Method

Base 4ab0f71b0. Fetch the source branch containing b748fcc7dfafafcc433d8f1c45b2fa05674b8f51, then run `python kraken/replay_824.py` from this checkout with Python 3.13 and Node 22.17.1. Normal Python assertions must be enabled. Two initial archive attempts missed Mendel dependencies (the genome colonies JSON and CommonJS reader). Both dependencies now come from the frozen source. No changes to the earlier swimmer or ongoing tentacle work.

The original log at b748fcc7, log/2026-12-18/2125-kraken-routes.md, describes a six-pulse outlet test (43/48 first contacts reversed). This extends the same operation to seven pulses. The live MuJoCo body moves after each observation. The stimulus schedule is fixed. Three earlier cortical backgrounds each receive two mirrored schools and all eight three-block words. Shift the middle pulse of block zero, one or two according to background, testing both directions when shifted. An external evaluator alone holds the target. An immediate contact, tie or miss fails. A hold needs 25 consecutive samples touching the first correct food.

The harness extracts the pinned source into a temporary directory, adds pre-offer observation and toggles only the existing reverseValve cut for each v3 trial. With identical initial conditions it repeats each school in a separate process. Check the entire original uncrossed result against archived JSON, then match the pulse schedule and state within each pair. The old runner denies network connections. No model supplies actions. Codex coordinated and wrote the harness and report, with the original Pandora study, Mendel reader and Node runtime as local suppliers. The general growth brief suggested a return-memory test on a different pupil. Lookup found no matching shelf job. Oppenheimer surfaced the earlier forecast test (1205-kraken-forecast), which asks whether changes reach delivered commands. The Librarian led to site-kraken-phase and the earlier river comparison in log/2026-12-17/1224-kraken-river.md motivates checking the receiver separately.

The five- and seven-tick rings, harmonic orders one and two, and pressure sensor are supplied. Offline design selected the beat after v2 held 75/96 at ±20 ms. Only ±40 ms was withheld from that design search. Local increases in light modify weights using the stored timing trace in docs/kraken/routes.js at the source revision. Crossing reroutes flow in docs/kraken/free.js. This checks downstream use of learned conductances. It cannot show discovery of a beat, acquisition of the earlier touch memory or novel transfer.

## Where the replay broke

The pilot again sent every first contact to the lower food, only 4/8 nominally right. At ±40 ms the intact animal held correctly on all 48 late cases and only 36/48 early cases. All twelve failures required the changed clue to break a tie between the other two. More specifically, every failure came from moving the 11-tick middle event to tick 9. There were eleven sustained wrong choices and one simultaneous contact, 46 steps after placement. Pooling early and late hides this asymmetry.

The exact failed rows use the original integer bit mask (bit j set means gaps 6+18, clear means 11+13). Take both schools (+1 and -1) for every listed mask, delta -2 throughout. Background 0 failed on masks 2 and 4, background 1 on masks 1 and 4, background 2 on masks 1 and 2. The simultaneous contact was background 0, school +1, mask 2. The script prints the matched crossed outcome for each.

Next separate the index of the shifted block from background and retain both signs. The operative question is whether the specific early 11-to-9 failure follows the gap across backgrounds. These are related branches of six schools in a supplied geometry. A fresh independent verification and the browser integration portion of #824 remain open. The genome is a draft for that integration.

## Matched outlet comparison

Every intact row reproduced the archived data exactly. All 240 pairs matched the full pre-offer position and velocity arrays, the eight pre-offer conductances and all eight onset conductances. The number of correct first contacts equaled the number of correct holds in every column.

| Timing | Intact correct | Crossed correct | Opposite first sides |
| --- | ---: | ---: | ---: |
| On time | 48/48 | 0/48 | 48/48 |
| ±20 ms | 96/96 | 0/96 | 96/96 |
| ±40 ms | 84/96 | 11/96 | 94/96 |

Across all 240 pairs the only two exceptions to a sign flip involved simultaneous hits. Crossing changed the intact tie into a correct hold. The crossed tie came from an intact wrong hold at background 1, school +1, mask 1, delta -2. This supports a causal role for the outlet mapping even when the animal follows the wrong clue. No lead is qualified by this replay.
