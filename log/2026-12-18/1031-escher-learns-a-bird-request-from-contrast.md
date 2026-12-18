## 2026-12-18 10:31 — Escher learns a bird request from contrast


Goal from the owner

> We need to remove the scaffolding, you need to iterate with it top down so that it learns the abstractions, and so that you learn how to improve Escher from his limitations

Prediction before practice. The direct studio refuses bird at 77e8a7e5.
At 2eda0098 the author supplied every mark. Remove the author at inference.
Two requests swapping markings between eyes and wings give the same word bag.
I expect at least one failure. Can the pupil reuse a relation seen on
another subject without spoiling the bird? Score entire instructions and
inspect pixels. A change to both parts after editing one would count against it.

Lookup found no matching part for the full request. Oppenheimer returned
the owl control. Reuse the word grid idea from main's pandora/escher_ears.py
at 5f4d5663 and Mendel contrast via pandora.escher_vision.session. Try
predicting output tokens directly to avoid supplying named field decoders.
The studio remains a fixed hand and the teacher supplies examples.

Steering before the hive run

> Then replace yourself with the hive

L01 checked. Reuse local pandora.hive.consult and give it two turns on
seed 29 only. No injected labels per CREATURES. A validated Mendel change
can affect practice. Predict changing the rate or margin may repair lost
tokens but need not survive fresh founders 83, 107, 131. Compare every
proposal on those founders with the unchanged genome. Hold the school fixed.

## What changed

[Pictures and text](../../escher/bird/learning/README.md). Local school lead.
A human-designed teaching set has two decorated birds plus robots. The
short request is absent but its target matches one bird lesson. Stars are
only on robots in practice. No authored drawing plan enters at inference.
The full teacher plans still determine anatomy. Fixed positions, finite
per-position alphabets, bag and adjacent pair encoding, supervised cue
filtering and studio grammar are external aids. Each word position uses its
own Mendel contrast volume. Twenty-five inputs, six ticks to the middle
sheet, learned contacts, three ticks to thirteen motors including silence.
Unknown motor indices invalidate the whole string. No whole-body claim.

Original nine lessons on seeds 11, 29, 47. Entire instructions correct on
five development prompts per seed and four newer combinations per seed.

| School | Development /15 | Later /12 |
|---|---:|---:|
| Words | 8 | 3 |
| Adjacent pairs added | 10 | 11 |
| Two matched robot lessons added | 11 | 12 |
| Same lessons four times longer | 9 | 12 |
| Practise shared cues for equal output tokens | 15 | 12 |
| Frozen, split or muted separately | 0 | 0 |

Pairs initially exceeded the 25 inlets. Drop constants and reuse one cue
per equal training history. This merged “and star” with “star wings”.
The body could also turn red when borrowing a robot marking. Intersection
practice keeps only cues common to two requests when a particular output
word agrees. This is a supplied curriculum, with no change to rendering.

On reversing the phrases, 9/24 exact. Add robot reversals only, 14/24.
Drop every cue varying across identical pictures, 20/24. Restrict that
filter to reorders of the same words, 22/24. Original order fell from
27/27 to 25/27. The final pupil reproduced the same plan in both orders
even on errors. Two additional combinations in both orders gave 12/12
before and after. This is a small development set. See order.json.
The shape of the eye and the placement of stripes remain supplied.
Labels call side marks wings even when stripes cross the whole belly.

## Hive takeover boundary

The local Qwen hive saw copies of seed 29 errors only. Each of two rounds
allowed one bounded rate or margin proposal. Mendel validates, regrows,
and the same independent school teaches from scratch. No model in practice,
drawing, evaluation or restart. The hive repeated rate 0.15 both times.
That is one distinct proposal. Exact 13/17 to 17/17 with all 19 practice
examples retained. Every missed “its” produced identical canvas bytes.
Three fresh seeds had 63/63 in both arms. No visual or fresh advantage.
No promotion. The model gave no useful causal explanation.

The hive then proposed “Draw a bird with circular eyes and sparkling wings.”
A loose paraphrase, so no equivalence score. The swapped control reached
the same two active receptors, bird and and, as the proposal. Both became
dots and spots. The next missing supplier is a way to preserve unfamiliar
words and their attachments before asking what they mean. Merely changing
the contact rate cannot separate identical packets. The hive supplied
the challenge and developmental proposal. Codex still designed the
school, specified the comparison, swapped adjectives and audited results.
The pupil cannot yet notice this gap on its own.

## Replay

From the repository root with Node 22, Python, Playwright and Edge.
The Node worker blocks network calls and reads only the supplied modules.
Every reader call starts a separate process. Live model calls require
the local dish. Omit --replay on the tutor and challenge to consult again.
The two school commands produce the saved readers. Use a fresh output
directory instead of the recorded one when repeating.

```powershell
python -m pandora.escher_requests --out run
python -m pandora.escher_requests --order --out run
python -m escher.bird_reader --saved run/11.json --out run/plate.png
python -m escher.bird_reader --before run/11.json --saved run/reader-11.json --out run/order.png "Draw a bird with ring wings and star eyes." "Draw a bird with star wings and ring eyes."
python -m pandora.escher_tutor --out run/hive --replay escher/bird/learning/hive/conversation.json
python -m escher.bird_audit --folder run/hive
python -m pandora.escher_challenge --folder run/hive --replay escher/bird/learning/hive/probe.json
python -m escher.bird_reader --saved run/hive/pilot-1.json --out run/hive/challenge.png "Draw a bird with ring eyes and star wings." "Draw a bird with circular eyes and sparkling wings." "Draw a bird with sparkling eyes and circular wings." "Draw a bird with star eyes and ring wings."
python -m unittest pandora.test_escher_requests pandora.test_escher_vision
```
