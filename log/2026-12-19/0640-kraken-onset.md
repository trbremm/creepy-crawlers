# Which clock changes the newborn outcome?

Supplemental check #848 on 6f4d17a33. L231 links the [newborn
study](0540-kraken-bank.md). Keep all four candidate slots per
receptor preallocated in every new trial. Compare the original
staged activation schedule (0, 32, 64, 96 earlier paid returns),
immediate accumulation with eligibility at 800, and immediate
accumulation with eligibility at 896. At 896 local purchases,
the staged fourth slot has 800 observations. Preserve the 256-step
evaluation cadence and all existing feedback rules.

Train all three seeds in worlds two and three for 12,288 trials.
Require the staged and immediate controls to reproduce #846 exactly
apart from allocation size and CPU. Test both 512-trial exam grids
after restart. Predict delayed eligibility closes more than half
the staged advantage in order two on each grid. Report order three
separately, all per-seed reversals, first selections and update
counts. No tuned thresholds or motor claims.

Exploratory checkpoint check, declared after primary scoring. In
world two the staged seed 307 changed two orders on the very last
training encounter. The delayed seed 307 did not. Test the same
two exams one encounter earlier and one 256-step period earlier
for all order-two arms. Predict that the delayed advantage over
staged at the final exam shrinks. Keep the primary gate fixed.

## Method

Lookup L140 calls attention to write time. No Pandora case
supplied the timing contrast. The same Voice volume and local
learner as #846 receive only the waves, their own chosen returns
and payment. No selected order enters the pupil. All four slots
are present from birth in each receptor, 578 serialized bytes
per newborn. Two optional research settings in kraken_fringe
control staged slot updates and minimum observations. Defaults
retain the original behavior. The settings must be specified
again to continue training. A saved state alone suffices to
replay the frozen exam. This is a local tissue comparison.

From the root with Node 22 and Python 3, offline.

    foreach ($i in 0..2) { node kraken/k19_bank.mjs $i onset-verify }
    python -B -S -m kraken.k19_onset
    python -B -S -m unittest kraken.k19_onset_test
    foreach ($i in 0..2) { node kraken/k19_bank.mjs $i repeat }

Use onset instead of onset-verify only to regenerate the files.
All six staged and six immediate controls reproduced #846 stored
states, blocks, updates and exams exactly. All 18 runs reproduced
after restart, including the earlier exam checks. Repeating #846
also matched all nine original pairs apart from CPU. The first
audit expected CPU timing in a deterministic file. Split accounting
from timing and reran. A check before regeneration finished lacked
the new earlier fields. Complete regeneration passed. The three
new tests reject unequal storage, bad update counts and off-cycle
selection. Growth check passed 43 tests.

## Results

Per seed there are 512 exam decisions. Net is correct minus .075
per opening. Each triplet is staged, immediate, delayed. The
first grid repeats 64 phases. The finer grid uses 512 phases.

|World|Seed|Original grid|Fine grid|Candidate updates|
|---|---:|---|---|---|
|2|101|410.2 / 357.6 / 393.4|395.125 / 361.2 / 378.175|63536 / 63160 / 63696|
|2|211|407.6 / 358.6 / 407.6|398.875 / 362.225 / 398.875|66092 / 61444 / 66860|
|2|307|355.8 / 336.6 / 400.4|346.1 / 349.525 / 394.25|63548 / 67352 / 67612|
|3|101|440.2 / 445.8 / 441|438.575 / 453.075 / 448.075|71812 / 71768 / 75004|
|3|211|430 / 443.4 / 447.6|431.925 / 445.65 / 446.5|69584 / 69760 / 70364|
|3|307|430.4 / 442.6 / 430.4|437.475 / 447.95 / 437.475|74092 / 71140 / 74860|

**Order two passed the declared gate.** With immediate accumulation,
waiting to select raised net 1052.8 to 1201.4 versus staged 1173.6.
That closed 123 percent of the original 120.8 gap. On the fine grid
it raised 1072.95 to 1171.3 versus staged 1140.1, closing 146 percent.
All three improved over immediate selection on both exams. Against
staged, 101 lost, 211 tied and 307 won. The aggregate lead over
staged depends on 307. The delayed arm bought 49,542 training
openings versus 47,989 immediate and 48,870 staged. The schedule
changes the evidence the pupil later seeks. It is not a free gain.

Order three goes the other way. Delaying selection lowered net by
12.8 on the original grid and 14.625 on the finer one, driven by
101 and 307. Seed 211 improved. The delayed arm bought 55,057
training openings versus 53,167 immediate and 54,448 staged.
A universal instruction to wait longer is unsupported.

## First selections and the failed checkpoint explanation

In order two, staged and delayed matched on the first selected
order and step in all twelve cells. In receptor order the choices
were 2244 for 101, 2222 for 211 and 4422 for 307. Immediate selected
2224, 2222 and 4422. The audit prints every first selection and
time for both worlds. Matching initial choices did not lock in
subsequent updates. For example, on 307 receptor two (one-based)
first changed from four to two at 5632 staged versus 5120 delayed.

The two final switches on staged 307 did not explain its deficit.
At 12,287 its original score was already 355.8 versus 400.4 delayed,
unchanged at 12,288. At 12,032 the gap was larger, 349.4 versus 402.
The aggregate delayed lead over staged was 29.8, 27.8 and 27.8 at
those three checkpoints in chronological order. On the fine grid it
was 21.125, 32.275 and 31.2. This exploratory check is mixed on the
fine grid and rejects a last-step explanation on the first.

## Overnight handoff

Proceed to the bounded #849 window check. Reserve #836 for the first
pass from 07:30 Amsterdam. Keep the pressure result separate from the
failed recovery and receiver controls. The 896 rule is supplied.
No learned maturation policy, anatomical necessity or motor claim.
Independent verification remains open.

Supplemental 0640 has one completed local check, Codex-assisted,
zero GPT-free passes. Other help and turns unknown. Eleven other
members unmeasured. Keep 0141, 0540 and 0610 separate.
