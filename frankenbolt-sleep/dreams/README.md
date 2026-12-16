# Can Frankenbolt dream up a better test before pruning?

[Prediction](../../log/2026-12-16/2042-dream-pruning.md) · [New histories](fresh.json) · [Earlier histories](previous.json) · [Coverage](coverage.json) · [Sensory follow-up](sensory.json) · [Independent verification request](../../debt/pool/2026-12-16-more-independent-rehearsal-questions-from.md)

The extra questions expanded what Frankenbolt could ask himself. They left almost the same contacts in place and provided no dependable protection for decisions in unfamiliar circumstances.

## Try changing a dream

Run from the worktree root with NumPy. Both commands use the original single-trial reader. Change the angle or the fluctuation index (0–31).

~~~text
python -m pandora.dream_play
python -m pandora.dream_play --swap 1 --angle 315 --trial 16
~~~

Both examples come from seed 1452, chosen after the experiment. At 15 degrees on fluctuation 23 the first booth's request was +.00000910 before sleep. Ordinary questions kept the inspection (+.00004302). Adding products skipped it (−.00000110). In the exchanged assignment at 315 degrees the first booth was originally skipped. Ordinary questions tipped it into inspection (+.00000085) while products preserved the skip (−.00000412). Positive requests cross the threshold. Neither unfamiliar situation has a known right answer.

## What was supplied?

The [genome extension](../../mendel/dream_pruning.py) couples sites in angular order. The [volume](../../volumes/dream_pruning.py) multiplies the normalized deformations of each pair of successive sites, contact by contact, then normalizes each product. These are interference patterns in memory space. No simulated scene or external event is fed to the sleeper. Linear controls alternate sums and differences. The distant control pairs sites 23 positions apart. A rotation moves only product addresses by one contact. The noise control adds 48 normalized Gaussian vectors from one fixed draw.

The original 48 questions remain in every question-based selection. The new rules add 48 more during the search for spare contacts. After selection every pruned reader uses the identical 48 original rehearsal targets. This isolates selection. The [earlier greedy rule](../questions/README.md) removes one contact at a time until 768 of 1,024 remain. All readers start at visit 288 and have the same weight budget, norm restoration and replay duration.

[Pandora](../../pandora/dream_pruning.py) trained eight additional seeds 1451–1458, each with both booth assignments, using the existing live strip simulator with the hive disconnected. It also checked 24 histories from 12 earlier seeds. Frozen probes test 12 unfamiliar pressure angles, two booths and 32 matched fluctuations. A pair counts as changed if either choice differs from its pre-sleep decision. Trials share histories and fluctuations. The separate familiar test requires the right exclusive inspection in both old and recent contexts.

| Selection rule | Fresh changes / 6,144 | Earlier changes / 9,216 | Fresh familiar successes lost / 166 |
|---|---:|---:|---:|
| Original questions | 130 | 215 | 2 |
| Add linear mixtures | 128 | 238 | 2 |
| Add neighbouring products | 130 | 224 | 2 |
| Add distant products | 131 | 223 | 2 |
| Rotate product addresses | 130 | 223 | 2 |
| Add noise questions | 124 | 223 | 1 |
| Remove weakest rows | 133 | 218 | 1 |
| Remove random rows | 682 | 1,085 | 2 |

The product rule and original rule gave different decisions on ten fresh pairs despite tying on total changes. Their cuts differed by only 0.625 replacements on average. Seven of the 16 fresh cuts matched exactly. Random removal lost two familiar successes but gained five, another warning that total scores can hide changes.

## What did the extra questions cover?

A singular-value cutoff of one trillionth of the largest value gives 10.31 independent directions on average for fresh original questions and 57.94 with products. [Projection testing](../../pandora/dream_coverage.py) used the actual 48 sensory keys for the twelve pressures, two booths and two motor options. The original span missed 96.57% of their squared length. Products captured 4.84% of that missing portion, noise captured 4.76%, and linear mixing added zero. This measure describes geometry. A small component can still decide a threshold crossing.

In an [exploratory follow-up](../../pandora/dream_sensory.py), each site modulated its memory by the cosine of an inherited sensory frequency. For a cosine feature this averages two equal and opposite displacements in one encoded sensory coordinate. We cycled across all 12 coordinates, without supplying test angles. Aligned modulation covered 4.96% of the missing portion versus 4.75% after shifting the mask by one row. Fresh changes were 133 versus 126. Earlier changes were 220 versus 230. There was no consistent choice advantage.

## What other lines contributed

Aster's planes study in the main lab found that a split useful on one bond could hurt its neighbour. Pooled predictions still beat the local splits in aggregate. The rare-contact study tested swapping protection at equal force. Its surprise follow-up (research/frankenbolt-surprise, b6d5b295) showed that an older prediction can undermine protection of a correction. These are separate preparations. Here we moved addresses and counted individual losses. We did not test the value of forgetting a harmful memory.

## Reproduce

~~~text
python -m pandora.dream_pruning --check
python -m pandora.dream_pruning --previous --check
python -m pandora.dream_coverage --check
python -m pandora.dream_sensory --check
python -m unittest pandora.test_sleep_cycle pandora.test_question_pruning pandora.test_dream_pruning
~~~

To regrow the eight fresh seeds with PyTorch, run `python -m pandora.dream_pruning --train` first. The batched evaluator checks against the ordinary readout on the first history of each group and against all earlier archived baselines and three cuts. All 320 main and 80 sensory midpoint restarts reproduced the retained rows and memory. Sleep onset, mixing law, duration and pruning budget were supplied. No autonomous dreaming, live post-sleep navigation or energy advantage is established.
