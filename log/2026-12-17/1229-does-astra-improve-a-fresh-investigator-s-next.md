## 2026-12-17 12:29 — Does Astra improve a fresh investigator's next test

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L197 A frozen challenger beat a frozen incumbent on flat light, yet the incumbent kept learning and won the next eight steps on all three seeds. **Do:** compare at the same memory age and give a refit
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Prediction before dispatch. L214 and Astra's tied replay suggest that full text will match weighting. Expect more specific mechanism tests than unaided. See oppenheimer/trial/protocol.md for criteria and disconfirmation.

## Lead from 18 decisions

Before dispatch I committed the [protocol](../../oppenheimer/trial/protocol.md)
and [questions](../../oppenheimer/decision.py) at 944eff3f. Three fresh Codex
subagents with no inherited conversation each received a neutral file and
instructions to read only that file. Each got all six questions in the same
order, with conditions rotated. They saw when notes were absent but were
not told how they were ranked. No debate or feedback before scoring.
These are proposals, not executions. The same agent answered twice per arm.

| Source of notes | Fly | Speech | Atlas | Heading | Gate | Kraken | Checks /12 | Designs /6 | Citing /6 | Note characters |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| None | 1 | 0 | 2 | 0 | 1 | 2 | 6 | 6 | 0 | 0 |
| Plain full text | 2 | 2 | 2 | 1 | 2 | 2 | 11 | 6 | 6 | 27487 |
| Astra weighted | 2 | 2 | 1 | 2 | 2 | 2 | 11 | 6 | 6 | 25591 |

Astra won four cases, tied one and lost one against unaided decisions.
Against plain search it won one, tied four and lost one. Four of six note
pairs used identical source sets across the two searches. A citation means
an in-packet ID appeared. Character counts exclude questions and framing.

The strongest contrast was the heading. Unaided, reader 1 rotated the cloud,
a reasonable test of geometry versus world bias. With Astra, reader 3 kept
the geometry fixed and changed only numbering, predicting the new signed
sum. That could reveal a hidden convention in how springs are read.
Conversely reader 2 unaided proposed a shared-address control on Atlas
where the weighted answer just called its baseline the earlier reader.

I scored with knowledge of the arms. The [marks](../../oppenheimer/trial/marks.json)
retain the two ordered bits, secondary judgement and reason for every answer.
If the earlier Atlas reader counts as fixed and predicting a reversal counts
as using the spring sum, both searches reach 12. Giving the unaided opposite
cue credit as a null raises it to 7, although an opposite cue is informative.
The broad design criterion saturated. The primary rubric rewards known lab
controls, so a good novel direction can score zero. The notes can supply
answers directly. No independent quality judge, fresh experiments, unrestricted
repository search, time savings or general improvement demonstrated.

Run `python -m oppenheimer.score_decisions` to reconstruct the manifest, check
citations and total the recorded marks. Regenerate inputs with
`python -m oppenheimer.decision NEW_DIRECTORY`. The archive contains the
[answers](../../oppenheimer/trial/reader1.txt) and sibling reader2.txt and reader3.txt.
For a stronger follow-up, hold out the solution, give the reader a fixed build
budget and score whether its proposed test actually exposes a planted fault.
