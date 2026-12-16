# Which contacts can a sleeping brain spare?

[Prediction](../../log/2026-12-16/2028-question-pruning.md) · [Raw choices and removed contacts](results.json) · [Projection test](audit.json) · [Verification lead](../../debt/pool/2026-12-16-sleep-can-preserve-answers-to-internal.md)

Frankenbolt's own memories picked almost the same contacts for removal as a simple weight ranking. The larger discovery was what the memories failed to test.

## What was compared?

We reused the [earlier sleep experiment](../README.md) at visit 288 and grew four additional temporal learners with the same live simulation. Each seed tried both booth arrangements. The hive was disconnected. For every checkpoint, all four rules removed 256 of 1,024 contact rows from the inspection memory. They then restored site norms and rehearsed the same 48 question and answer pairs in the same order. No new feedback reached the reader.

Each question is one site's normalized pattern across contacts. Its answers are the projections of the other sites and itself onto that pattern. The [volume](../../volumes/question_pruning.py) tries each possible single removal and picks the smallest total squared change from the original answers, including the effects of earlier removals. It repeats 256 times. This is a supplied greedy rule with access to all sites. Only the question content comes from learning. A [validated recipe](../../mendel/question_pruning.py) selects the rule. Pandora sets the timing, comparison arms and probes.

* Weight ranking removes the lowest sums of squared site weights.
* The address control shifts each question by one contact during selection alone. Correctly addressed replay follows every cut.
* Random removal uses the earlier fixed permutation, shared across histories. This is one random mask.

## Does the choice survive?

For each pressure, a response pair records whether to inspect each booth under matched noise. We counted a change if either choice differed from its own pre-sleep decision. Twelve new pressure angles, 15° through 345° in 30° increments at radius .06, were each tested with 32 fluctuations. Each history supplies 384 pairs. The new pressures have no correct label. The separate familiar test requires choosing exclusively the useful booth under both old and recent pressures.

| Rule | Changed on eight fresh histories / 3,072 | Changed on 16 earlier histories / 6,144 | Familiar successes lost on fresh histories / 68 | Familiar successes lost on earlier histories / 163 |
|---|---:|---:|---:|---:|
| Internal questions | 68 | 147 | 0 | 3 |
| Weight ranking | 72 | 146 | 0 | 3 |
| Shifted questions | 191 | 334 | 0 | 5 |
| Random | 388 | 697 | 0 | 2 |

The fresh comparison met the written test by four decisions. The earlier histories went the other way by one. Questions and weight ranking shared an average of 250.625 removed contacts on fresh histories and 250 on earlier ones. Seed 1324 in its original assignment even chose exactly the same cut. The extra computation has no demonstrated practical advantage. The samples share seeds and noise. They are not independent trials.

## Why measure something besides rehearsal?

On the fresh histories, random removal had the largest internal error immediately after pruning (.13033 versus .00550 for the question rule). After replay it had the smallest (.000758 versus .000896). These are mean per-history RMS differences from pre-sleep answers. Meanwhile the random arm's external forecast drift on the earlier three probe contexts was .00861 versus .00232. Good rehearsal can coexist with a changed response to a new question.

## Which changes could the questions detect?

The 48 site patterns spanned only 8–12 independent directions at a relative singular-value cutoff of 1e-12. For a follow-up, the [evaluator](../../pandora/question_audit.py) put zeros back at the deleted contacts and checked that every random-arm choice still matched. It split the resulting weight change into two pieces. One lies along those question directions. The other is perpendicular to every original question. Adding the perpendicular piece alone changed the answers to the original fixed questions by less than 1e-15 in the projection test.

| Intervention on the pre-sleep reader | Fresh changes | Same new pair as random cut among its 388 flips | Earlier changes | Same new pair among its 697 flips |
|---|---:|---:|---:|---:|
| Visible component alone | 50 | 19 | 96 | 51 |
| Perpendicular component alone | 381 | 357 | 666 | 636 |

Thus 357 of 388 observed changes reappeared with just the component those questions could not detect. Each intervention can also introduce its own changes. Counts cannot be added because choices cross thresholds. These are full-width diagnostic interventions on frozen readers. No compressed creature received the original weights back.

Before tuning and replay, unfamiliar changes on fresh histories were 75 for questions, 77 for magnitude and 381 for random removal. The earlier histories gave 152, 152 and 627. The two selective cuts already behaved similarly before rehearsal.

## Try a single decision

Run `python -m pandora.question_witness --scale 0.5` and vary the scale from 0 to 1. This uses a separate least-squares calculation. Seed 1321, original assignment, 15 degrees, booth 1, third fluctuation. The request starts at −0.0000854 (skip), reaches +0.0001029 at half strength (inspect) and +0.0002912 at full strength. The actual random cut gave +0.0003148. The positive sign determines inspection. We have no evidence which choice was better.

## Reproduce

From the repository root with NumPy installed, run the following. To regenerate the four new seeds with PyTorch first run `python -m pandora.question_pruning --train`. Previous history checkpoints are in [the earlier study](../README.md).

~~~text
python -m pandora.question_pruning --check
python -m pandora.question_audit --check
python -m unittest pandora.test_sleep_cycle pandora.test_question_pruning
~~~

The main comparison replayed exactly, including the earlier baseline, weight and random motor requests. All 96 quiet midpoint restarts recovered the same memory and retained rows. Selection finished before each restart. The probes measure the inspection port after a live training history. This does not establish autonomous sleep, a learned pruning algorithm, improved navigation or savings in whole-body computation.
