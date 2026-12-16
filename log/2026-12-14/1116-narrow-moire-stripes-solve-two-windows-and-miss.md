## 2026-12-14 11:16 — Narrow moire stripes solve two windows and miss one


Prediction at 11:15 supported. From repo root run python volumes/moire_width.py
(NumPy, stdout matches volumes/results/moire_width.json after parsing).
python volumes/check_moire_width.py intersects stripe intervals independently
and replays the saved overlap masks. All 18 held-out error counts agree.
No fitting iterations. Each split shows all offsets once and holds out the
other 15 common rotations per offset. Seeds 11, 29, 47 reuse the same grid.

Balanced accuracy in percent, in seed order

    windows       half open             quarter open
    single        87.69 86.67 86.41     92.31 92.31 92.31
    opposite      50.00 51.33 50.00    100   100   100
    moved by 2    50.00 50.00 50.00    100   100   100

Total light always scored 50%. Adding the two patterns scored 46.92 to
49.67%. The quarter single-window detector always accepted offsets +2
and -2 just outside the target, all 30 errors. First miss (0,2).
Changing the labels requires fitting a new mask.

Why two can be easier. Fix dial A and advance B half a turn. At half
duty B complements itself, so the two transmitted images sum to A.
Every bin then sums to 2080. Every opposite pair straddles the same
score midpoint for ANY signed linear mask. A single threshold cannot
put both members of some pairs above it and both of others below it.
Quarter duty broke that constraint (sums 100 to 940). This explains
the obstruction, not a guarantee of success with narrower stripes.

Only overlap and bin integration are passive. The external learner
subtracts class means and a signed detector compares a weighted sum
to a threshold. This is a geometric feature for a fixed synthetic
relation, with no speed claim, physical test or unseen offset test.
Next freeze the mask and vary registration between gratings and bins
by fractions of a bin. Count failures at the two window edges first.
