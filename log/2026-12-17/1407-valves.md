# Does a one-way valve protect the next pulse?

Prediction at 5149a572 plus the [relay](1332-following.md), current
source a627bcf6. Lookup L237 and Astra point to the 0037 valve study.
[Zeta](../../chorus-zeta/README.md) measured zero defect both with
a one-way cut and with no crossings. Receiving capacity was 6.52
versus zero. [Growth](../../chorus-valve/README.md) made no more
one-way links by preferentially pruning returns than its blind
control. The grower favoured echoes. The Mozart follow-up at 6f731eed
also warns that a tidy phase ratio can survive a closed gate. Use
actual replies. Preserve the same input paths for every comparison.

Our forward relay already opens every direction seen during growth.
Test a strict valve on each neighbouring pair by comparing its two
learned counts. Open only with positive net traffic. Reverse every
valve at equal link count. Predict the same zeta and opposite utility.
Randomize orientation on the identical undirected support. Compare
strict with the existing relay and with normally open unused contacts.
Predict few changes from strict orientation if most edges were already
valves. Opening unknown edges should carry inhibition across unseen
detours but may suppress a following pulse. Score isolated and paired
walks at gap two separately. All seeds reused, no tuning.

## Result

[Assay](../../pandora/branch_valves.py), [raw counts](../../pandora/results/valves/branch-valves.json),
[volume](../../volumes/branch_field.py), [tests](../../pandora/test_branch_valves.py).
Use the frozen traffic from the [relay](1332-following.md). Each question
gets two copies of a self-avoiding walk two ticks apart. A pair succeeds
only when each pulse produces exactly one correct event. The field sees
active coordinates and a common question. It has no path or packet IDs.

| Inhibitory wiring | 189–212 | 213–236 | 237–260 | Total |
|---|---:|---:|---:|---:|
| Existing forward | 35420 | 35392 | 36113 | 106925 |
| Strict net flow | 35420 | 35392 | 36113 | 106925 |
| Reverse strict | 443 | 157 | 645 | 1245 |
| Shuffle strict directions | 574 | 904 | 1652 | 3130 |
| Strict plus open unused | 35570 | 35630 | 36316 | 107516 |

36864 pairs per column, 110592 total. Only 18 neighbour pairs among
20592 original directed links carried both directions. Comparing
growth traffic across each contact retained 20563 strict links.
An observed tie closes both directions. Strict and existing counts
match on all 72 boards. Most links were already valves.

The inverse valve graph is the exact transpose on every board.
For any z, det(I - zJ) equals det(I - zJ transpose), including on
each coordinate half. Reuse chorus_loops.factorization on binary
inhibitory adjacency scaled by 1/8, split at x=0 on 237–239.
The first two have zero measured defect. On 239 both orientations
give -5.9634e-8 with a nonzero fourth trace of 0.0009765625.
This measures potential transport wiring. It is not the Jacobian of
the nonlinear, contact-gated volume. Shuffling flips each undirected
pair with a seeded fair coin, preserving support and link count.
Only reversal guarantees identical zeta. No determinant directs growth.

Leaving unvisited contacts open both ways is a separate, higher
connectivity arm. It gained 591 correct pairs over strict, winning
55 boards, tying 13 and losing on 192 (-10), 238, 244 and 258 (-1
each). Second-pulse multiples fell from 678 to 6 but misses rose
from 2900 to 2989. This tradeoff matters when a miss costs more than
an extra reply. The result is a [lead](../../debt/pool/2026-12-17-zeta-equivalent-reversed-valve-wiring-separates.md).
Test independent walks and different speeds next. The supplied valve
law uses learned directional counts. No autonomous discovery of a
growth law, new training worlds or live creature is claimed.

    $env:OPENBLAS_NUM_THREADS = '1'
    python -m pandora.branch_valves --save replay.json
    python -m unittest pandora.test_branch_valves pandora.test_branch_relay pandora.test_branch_field

All ten tests passed, including a disconnected restart mid-wave on
seed 240 for original, strict and normally open passage.
