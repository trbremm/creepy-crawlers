# Horizon II · Which parent gets to grow a window?

In life 616 the shuffled winner paired all 30 imagined and felt vectors
with two samples missing. Only 15 imagined vectors were nearer their own
turn than the alternative. A tissue can keep track of which face spoke
while losing the detail of what it said.

The staged procedure improved the fine parent in every fresh life.
The same budget spent shuffling the edits beat it in every life too.
Keep both recipes. Reuse the comparison loop. Reconsider how it branches.

[Brief](../TRANSFER-PLAN.md) · [Prediction and limits](PREDICTION.md) · [Frozen choices](freeze.json)

## What transferred

[Pandora](../../pandora/horizon_transfer.py) evaluates every sibling on
the same histories, keeps the incumbent eligible, filters protected scores,
requires strict improvement, ranks eligible siblings and records ancestry,
cost and rejection reasons. The founder remains in row zero. A retained
row won its round. The selected ID identifies the final choice. The
variation operators, measures and protection rules belong to each school.
No weights or choices crossed between animals.

**Prediction.** On the saved worlds 101–112, ordinary/slippery vector RMSE
went from .01465/.02938 to .01078/.02656 to .00858/.01265 m/s². First keep
both fields fine and remove passive decay. Then add 240 plastic coefficients
on surface-relative axes. All 12 [records](prediction.json), both winning
edits and the full genome matched Horizon I exactly after selection. This
reconstructs development only. The original prediction holdout was not
used. [Mendel](../../mendel/design_school.py) supplies coordinates and
harmonics. The tissue acquires the correction from each world's residuals.

**Memory.** [Mendel](../../mendel/horizon_transfer.py) varies frequency
and the number of consecutive sensory samples seen per contact. Starts
rotate through the six lags, wrapping around. Every contact sees both
motor coordinates. At window two, roughly two thirds of the contacts keep
their original input when a sample disappears. The implementation uses
dense arrays with zeros, so fewer active inputs do not promise a speedup.
All genomes have 1,024 contacts, 48 axes, 98,304 resting scalars and as
many transient scalars. Multiplying frequency changes both motor and sensory
phases. Physical orientation, update law, receptive geometry and readout
are permanent parts by design. The [volume](../../volumes/horizon_transfer.py)
learns the actual paired pressures through deformation.

[Development](memory.json) replayed the same 18 writes in each saved fine
life. Both searches spent eight evaluations including the parent, or 24
life replays each. Both score 15 old episodes per life at two forks.
Pairing counts cases where matching the two faces to their true sources
beats exchanging them in squared error. Nearer counts imagined vectors
closer to their own fork than the other forecast. Ties within 1e-12 earn
no credit. Neither measure alone guarantees accurate vectors.

The most revealing rejected child had frequency three and window three.
It paired 87/90 incomplete cues, up from 60 for its immediate parent.
It also lost three complete pairs, one too many. Staging never tested
the original frequency five with shorter windows. The shuffled search
found frequency five with window two on edit two. It paired 88/90 with
either cue and kept 85/90 nearer, right on both protection boundaries.
Edit six tied on incomplete pairs and lost on summed complete RMSE.
The three extra evaluations after four changed neither search's chosen
recipe. Staging's material winner was already present at edit three.

## Frozen test

[Fresh lives and paired changes](fresh.json) use 12 fine-founder twin
trajectories, seeds 613–624, 500 ticks each. All candidate tissues receive
the same complete writes. Only the delayed prompt changes. A transplant
carries resting shape alone. Each replay checks the actual sample positions
changed after the sensory transform. Development masked lag 5. The primary
test masks each of 0–4 separately, then the stress test masks 1 and 4
together. These are new missing-coordinate relationships. They do not
establish generalization to new movement families or sensor noise.

| Recipe, frequency × window | Full source /360 | Full nearer /360 | Full RMSE | One missing /1800 | One missing RMSE | Two missing /360 | Two missing RMSE |
|---|---:|---:|---|---:|---|---:|---|
| Fine parent 5 × 6 | 356 | 334 | .01189 / .01641 | 940 | .03273 / .04523 | 196 | .03302 / .04522 |
| Broad 1 × 6 | 325 | 308 | .01625 / .02578 | 1585 | .01754 / .03053 | 306 | .02024 / .03574 |
| Staged 3 × 6 | 360 | 334 | .01142 / .01469 | 1178 | .03078 / .04306 | 207 | .03287 / .04514 |
| Shuffled 5 × 2 | 356 | 340 | .01007 / .01663 | 1764 | .01724 / .02578 | 340 | .02543 / .03468 |

Vector RMSE in m/s² lists imagined then felt. Broad failed all four
complete protections. Both selected children passed. The shuffled child's
complete felt error rose slightly. Its one-missing nearer count was
1546/1800, falling to 223/360 on the double mask. Each life supplies
150 dependent single-mask comparisons. There were no assignment ties.

| Gain per life in seed order | Differences in correct single-mask assignments | Wins / ties / losses |
|---|---|---|
| Staged over fine | 10, 18, 31, 19, 21, 16, 32, 19, 14, 29, 15, 14 | 12 / 0 / 0 |
| Shuffled over staged | 53, 61, 40, 52, 56, 48, 42, 28, 51, 51, 47, 57 | 12 / 0 / 0 |
| Broad over staged | 44, 54, 33, 38, 43, 42, 14, 18, 39, 26, 24, 32 | 12 / 0 / 0 |

On double masks staging beat fine in six lives, tied three and lost three.
The shuffled child beat staging in all twelve. One shuffle and a single
contact founder give no general ranking of search methods.

**Lesson for the designer.** Keeping the founder eligible to win did
not keep it eligible to *have structural children*. Next time reserve
one structural proposal for the unedited founder at the same budget.
Test that rule on a new family before claiming an advantage. Here the
winning structure is evidence for an interaction, and this proposed
branching rule remains untested. Stop after this cycle.

## What the trace does

Swapping input faces preserved even displacement and exactly negated
bending. One reversed seam exchanged the views. Swapped inputs and a
reversed read restored them exactly. Straight symmetric read and blank
tissue tied everywhere. With complete prompts the staged child went from
360 correct to zero on reversal, back to 360 after two reversals, and
to 208 with histories shifted by seven while retaining motor cues.
Cycling forecasts by nine before writing kept movements and sensations
fixed. The two recalled imagined vectors matched their respective
versions in 340/360 joint comparisons. Recalled sensation changed by at
most 2.8 × 10⁻¹⁷ m/s².

Independent closed-loop runs used intact sensors. The tree and memory
reloaded at tick 250, and the twin checked restored decisions. Replaying
all writes reproduced live resting shape exactly. The JS twin blocked
network calls and recorded zero attempts. Cutting bending changed all
216 post-initial motor probes for each of fine and staged. Median peak
changes were .00142 and .00141 mm/s respectively. Restoration was exact.
This shows a small causal influence on requests. The delayed masked
queries remain isolated diagnostics. Better driving and spontaneous
recall are open.

**Additional diagnostic after selection.** The [shuffled winner](flat-check.json)
also reached motor requests in 216/216 probes, with a median peak change
of .00154 mm/s. Its single-mask pairing went 1764 → 36 → 1764 across
the normal, reversed and doubly reversed seams. Wrong histories still
paired 1063/1800, so motor cues or shared structure carry information.
Forecast exchange scored 1720/1800 with at most 2.1 × 10⁻¹⁷ m/s² of
felt change. These controls replay the original matched histories.
The motor check uses the shuffled child's own trajectory. Neither fed
back into selection.

## Replay locally

From the repository root in PowerShell, with the original local founders,
NumPy, CPU-capable Torch and Node supporting permission mode, run

    $env:OPENBLAS_NUM_THREADS=1
    python -c "from pandora.horizon_transfer import reconstruct; reconstruct(True)"
    python -m pandora.horizon_memory --verify
    python -m pandora.horizon_audit --verify
    python -m pandora.horizon_flat_check --verify
    python frankenbolt-horizon/transfer/report.py

Verification compares against saved files. To create a clean run in a
separate checkout without generated JSON, run the four Pandora modules
in order with python -m and omit --verify. Creation refuses to overwrite
existing evidence. Keep assertions enabled. [Selection](../../pandora/horizon_memory.py),
[twin protocol](../../pandora/horizon_lives.py), [audit](../../pandora/horizon_audit.py).
No hardware or hive is required.
