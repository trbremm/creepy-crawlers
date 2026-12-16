# Learning which memories to follow

[Prediction before the runs](PREDICTION.md) · [Explorer](../../pandora/recall_consequences.py) · [Learning records](learning.json) · [Results](results.json) · [Audit](audit.json)

## What changes

In the [first experiment](../README.md), following the second association
instead of repeating the first changed 129 proposals. It helped 22 times and
hurt 22 times. This time the offline designer remembers what happened after
it followed each route. The same six-recipe budget and arithmetic judge apply.

The frozen associative explorer offers two ways to spend the final trial.
Both see the same first five recipes, resting geometry, tradeoff table,
first recall and random draws. One continues to the learned successor.
The other reuses the first response with the sixth draw. The key is the
fifth edit's role paired with the strongest still-eligible role in the
second recall, before geometry, tradeoff bias and sampling. A role is a
parent rank crossed with an edit position. The actual trial may differ
from that strongest role.

When the proposals differ, the explorer samples one route. If the judge
keeps the existing winner, the consequence is zero. Otherwise a later
training world measures both the incumbent and the selected replacement.
Credit is tanh of four times the fractional decline in error relative to
the incumbent. A regression gives negative credit. Training never scores
the untried sixth proposal. Each route keeps a mean with two initial zero
observations. Softmax sampling at gain eight allows later experience to
change which route is tried. Test uses the greater mean, following on ties.

This is a scalar memory attached to the offline explorer. The original
association weights and the creature remain frozen. No LLM chooses edits
or scores searches. This measures the ability to select between two recall
routes. It does not show a live creature learning to value its own thoughts.

## Separate training and exam

Each of eight histories per task sees 256 menus drawn from the preceding
experiment's four design and twelve later worlds. Those older exam worlds
now serve as training feedback only. A JSON restart at step 128 must give
an identical remaining trajectory. The new [movement](motion.json) and
[memory](memory.json) worlds come from the Horizon simulators. Each task
has four new design worlds and twelve new exam worlds. All histories see
32 matched draws per design world. The 1,024 panels share worlds. Average
over panels within each exam world. Loss is mean acceleration error in
mm/s², lower is better. Memory changes which sensory samples are omitted
between design and exam. Movement covers ordinary and limited traction.

The controls reuse the sampled training history. Shuffling reassigns the
same rewards to the recorded choices 100 times per history. Rotation moves
the learned successor columns while preserving the fifth role. Role alone
pools over the fifth role. Global pools over both. Immediate feedback
measures the change on the design world. These controls test stored credit
conditional on the acquired history. They do not train their own adaptive
trajectories. Score and relational are separate six-trial search references
whose fifth proposal can differ.

## Reproduce from the repository root

The first two commands regenerate the fresh tables. Train uses only the
previous experiment's files. Test writes [panels](panels.jsonl.gz) and scores.
Run the last two commands alone for a cold replay and independent checks.

    $env:OPENBLAS_NUM_THREADS=1
    $env:MKL_NUM_THREADS=1
    python -m pandora.consequence_worlds motion
    python -m pandora.consequence_worlds memory
    python -m pandora.recall_consequences train
    python -m pandora.recall_consequences test
    python -m pandora.recall_consequences verify
    python -m pandora.consequence_audit

## Outcome

The prediction failed. Learning changed later decisions. Always repeating
the first response achieved lower mean error than the learned choice on
both tasks. The difference on memory was small.

| Sixth trial rule | Movement | Memory |
|---|---:|---:|
| Stop at five | 13.31645 | 18.52723 |
| Follow second association | 13.08870 | 18.15721 |
| Repeat first | 13.07260 | 18.15276 |
| Delayed learned choice | 13.08943 | 18.15357 |
| Rotate successor addresses | 13.08810 | 18.15714 |
| Successor role alone | 13.08216 | 18.15495 |
| Global preference | 13.08236 | 18.15157 |
| Immediate feedback | 13.07486 | 18.15453 |
| Shuffled feedback mean | 13.08173 | 18.15570 |
| Separate score explorer | 13.05758 | 18.16304 |
| Separate relational explorer | 13.21250 | 18.22732 |

Out of 100 shuffled runs, 93 beat delayed learning on movement and 21 on
memory. The learned rule beat repeating on 0/12 movement worlds and 5/12
memory worlds. This gives little support for a general benefit.

The [independent audit](../../pandora/consequence_audit.py) found 234 movement
and 268 memory disagreements during training. Only 51 and 96 earned
nonzero feedback. Learned probabilities changed 13 and 28 actual training
draws compared with neutral sampling at the same random numbers. Midpoint
restoration and cold test replay were exact.

| Fresh panels out of 1,024 each | Movement | Memory |
|---|---:|---:|
| Different proposals | 114 | 107 |
| Different final winners between routes | 33 | 49 |
| Different proposals with unequal route values | 63 | 53 |
| Switched to repeating when proposals differed | 24 | 38 |
| Improved winner versus following, averaged over exams | 3 | 15 |
| Worsened winner versus following, averaged over exams | 5 | 3 |

### A collision in memory

History 1 on design life 69202 remembered six earlier disagreements at
role pair (3,4). The explorer tried following twice and repeating four
times. Only two outcomes changed the score. Step 166 rewarded repeating
(+.128) and step 236 penalized following (−.247). Its final preferences
were −.06173 for following and +.02130 for repeating.

| Search seed | Follow | Repeat, chosen |
|---|---:|---:|
| 2310115 | 18.621 | 17.019 |
| 2310131 | 17.504 | 20.134 |

Same explorer, world and stored credit. The first menu offered the choice
between trying (3,2) and (2,1). The second offered (0,1) and (0,2).
The abstract role pair erased a distinction needed to choose correctly
in both cases. This post hoc example establishes a collision, not its
frequency or a cure. A fresh comparison could retain which concrete edits
are available while holding the total learning budget fixed.
