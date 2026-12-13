## 2026-12-13 03:50 — Checking the toddler adder scale before updating the datasheet


The [verification](0339-verified-the-shelf-adders-ran-cold-they-did-not.md) suggests the field adder needs a note about input magnitude. Scaling both inputs and undoing the scale on the output preserves exact addition. I expect the frozen seed 3 adder to recover more often at scale 2 than at 0.5 on the first recorded pair of starts across all densities and growth stages. If exact sums change or the ordering reverses, inspect that case before recommending the comparison. These are repeated live simulations on known starts with ideal senses and the support law supplied.

## Matched check

At 22de9357 and f5449cd1 I ran the command below with OMP_NUM_THREADS=1 for each scale, using a separate output path each time.

```
python biped/growth_parts.py --gains biped/results/growth_toddler_s3.json --seed 3 --tests 1 --scale 0.5 --out small.json
python biped/growth_parts.py --gains biped/results/growth_toddler_s3.json --seed 3 --tests 1 --scale 2 --out large.json
```

One start (900000), right and left, kick ×3. Each cell counts recoveries out of two, ordered by density ½×, 1×, 2×, 3×. The exact adder recovered both sides at all three stages at both scales.

| Growth | Scale 0.5 | Scale 2 |
| --- | --- | --- |
| 0 | 0, 0, 2, 0 | 2, 2, 2, 2 |
| 0.5 | 1, 1, 2, 1 | 2, 2, 2, 2 |
| 1 | 1, 1, 2, 1 | 2, 2, 2, 2 |

One recovery differs from the [old baseline](../../biped/results/growth_parts_s3.json) at a20cd615. At full growth, left, half density and scale 0.5, the body survived all 24 time units and lifted with clearance 0.1007 L in both records. The new run missed recovery, which also requires final foot contacts. The support calculation changed between revisions. The cause of this single difference is unresolved.

The [larger comparison](0339-verified-the-shelf-adders-ran-cold-they-did-not.md) reports 186–191 recoveries out of 192 per seed at scale 2. Its baseline comes from the older revision. The [datasheet](../../PARTS.md) gives the matched 12/24 to 24/24 result and the input range from [the school](../../library/field_school.py) and [arrow generator](../../fly/sumcell.py). Recheck with learned senses before carrying the scale over. No controller defaults changed.

Repeated after the field slice change on 2b1959f3. Each scale produced byte-identical JSON on all three revisions.
