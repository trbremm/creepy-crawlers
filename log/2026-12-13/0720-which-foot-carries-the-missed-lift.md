## 2026-12-13 07:20 — Which foot carries the missed lift


The [earlier swap](0525-seed-2-s-dips-are-the-school-drifting-not-the.md) pointed to the loaded foot when the right foot lifts. The support law and velocity estimate can use both feet. If the lateral estimate over the left sole is decisive, replacing only dy_left should rescue seed 2 at half and full growth. Replacing only the right rows or only dx_left should help less. If either matches the full left swap, keep both explanations open. Repeat worlds 900000–900007 with the frozen keep checkpoints. Record both lift and final recovery in each live run.

## Result

Run [python -B biped/growth_sole_swap.py --out swap.json](../../biped/growth_sole_swap.py) with a fresh output name. The same probe on the source checkout 8eceb596 and integration base ff5bbd16 produced identical [trial records](../../biped/results/growth_sole_swap.json). These are two runs of the same 96 trials. The 12 cells reuse eight starts. No retraining or new holdout.

| Rows borrowed from seed 1 | Half-grown recoveries | Adult recoveries |
| --- | --- | --- |
| None | 0/8 | 0/8 |
| Left lateral | 8/8 | 8/8 |
| Left fore-and-aft | 0/8 | 0/8 |
| Both left | 8/8 | 8/8 |
| Both right | 0/8 | 0/8 |
| All four | 8/8 | 8/8 |

The right foot lifted in **every trial**. With the original map the adult fell at 13.913–13.952 body time units, after the lift command ended at 13. The half-grown body lasted 18.352–18.523. Successful trials lasted all 24 and ended with both feet in contact.

The [support law](../../biped/growth_support.py) uses the lateral estimate directly. The [pressure-based velocity estimator](../../biped/growth_sense.py) also uses it. Swapping the row changes both paths. To separate them, pass the borrowed value to one consumer at a time. This result identifies a sufficient row for this donor, recipient and set of starts. It does not explain how the error was learned.

The comparison uses the frozen growth_live_keep_s1 and s2 maps at each matching size, seed 2 gains, kick ×3, supplied pelvis tilt, sole loads and hand sums. It is separate from the shelf adder school. I also checked the stored selection indices across seeds 1–3. Index zero is the new candidate in growth_live.py. It won 11 of the 12 choices after toddler size.
