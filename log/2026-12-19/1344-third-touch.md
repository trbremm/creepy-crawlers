# Does the third question still matter after reordering?

Refs #802, lab 425. Prediction before training at e8d821d68.
Reuse the question-birth handoff b9454356 and L10 matched follow-ups.
I expect at least one full three-touch tree among seeds 83, 101, 137
on fresh orders and fewer correct after substituting only the third
probe. Reject the first prediction if none qualify. Reject a sensory
explanation if substituted histories still separate every specimen.
Keep nonqualifying runs. Compare with the original confirmation book.
Keep the same 24000 lessons, 0.12 price, four-probe cap and repeated
access. For each seed use a different deterministic shuffle of rows
and ports from Random(802000 + seed), rows first. Use the same binary
words without complementing. These are familiar correlations.

## One paired comparison

Run python -B -m pandora.third_touch from the repository root.
[Assay](../../pandora/third_touch.py) and [raw rows](../../results/2026-12-19/1344-third-touch.json).
First require exact agreement with the archived confirmation records
for the same seeds, including checkpoints and restart. Then retrain
from initialization on each new order. Two seeds drew the same port
permutation, retained as drawn. This tests relearning, not frozen
transfer. Use the same offline Node worker with validated Mendel v4
and the original Cajal volume. The supplied book, report menu and
schedules in forced controls remain external. No new sensor or body.

On eligible trees (three informative forks and exactly three touches
for each case), compare forced native replay with forced substitution.
Only the third port changes to the one chosen by the other branch at
the second answer. Keep the actual case and read its actual bit.
Assert equal third-port histograms and 24 probes per arm. The first
two actions and answers match per case. Probes cost 2.88 per eight
cases in either arm. Revisit access remains enabled. All forced paths
are controls. The free paths came from the trained pupil. Frozen
contact equality and forced native identity are checked by the school.

Count unique sequences of (port, bit) offline. Under equal case weights
a perfect decoder can answer only one case correctly per distinct
sequence. This upper bound applies to the clean, deterministic fixture.

## Outcome

Full CPU wall time 256.22 s. All three archived confirmation records
matched exactly. Original seed 101 had no strict fork. On the new
orders all three showed a chain. Two met the stricter substitution gate.

| Seed | Port order | Correct | Touches | Forks | Mean net | Third swap | Swap ceiling |
|---|---|---|---|---|---|---|---|
| 83 | 0312 | 8/8 | 24 | 3 | .64 | 4/8 | 4/8 |
| 101 | 1023 | 8/8 | 24 | 3 | .64 | 4/8 | 4/8 |
| 137 | 0312 | 8/8 | 25 | 2 | .625 | ineligible | untested |

The eligible pupils got 16/16 before substitution and 8/16 after.
Each fell to .14 mean net. Each decoder achieved its substituted
information ceiling. For example seed 83 gives labels 0 and 2 words
1001 and 1000 in the new order. Both first ask ports 0 and 1.
Their chosen port 3 separates them. Substituting port 2 returns zero
for both. Seed 137 used one two-touch, five three-touch and two
four-touch paths. It cannot enter this paired contrast. There were
no repeated ports on any free path even though revisits were allowed.

The fixed-order early stopping oracle scored .61 on each fresh book.
New noise of amplitude .03 preserved 24/24. Naive pupils scored 4/24,
deaf 3/24 and frozen socket rotation 3/24. Seven cyclic exchanges of
entire schedules per pupil gave 120/168. Each pupil was trained on its
own new arrangement, with no transfer claim. The supplied ports and
these eight cases suffice to memorize a policy. No fresh task family,
density sweep, living body or compiler evidence. Codex assisted
instrumentation and accounting only. No pool verdict. Next match
the number of remaining distinguishable cases while changing just the
third port, to test the decoder on informative unfamiliar histories.
