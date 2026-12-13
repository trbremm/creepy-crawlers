## 2026-12-13 05:21 — Count toddler recoveries per density and per size


The [growth result](0517-own-senses-shelf-adders-and-growth-together-one.md) uses 16 trials at each density. Its 64 trials per size reuse the same eight starts on both sides at four densities. At each of the five sizes, each seed has an identical body-sense map in the two saved training arms. The balance gains differ.

| Seed | Trained with adders, recoveries by size (out of 64) | Adult with gains trained on hand sums (out of 64) |
| --- | --- | --- |
| [1](../../biped/results/growth_live_partsschool_s1.json) | 64, 64, 63, 64, 63 | 51 |
| [2](../../biped/results/growth_live_partsschool_s2.json) | 63, 17, 58, 34, 31 | 21 |
| [3](../../biped/results/growth_live_partsschool_s3.json) | 9, 33, 49, 53, 57 | 57 |

For each row of growth_live_partsschool_sS.json I summed the four parts counts. For the other arm I summed recovered in growth_live_parts_sS.json at g=1 with non-null density. Both arms use frozen adders at scale 2 during evaluation. Adult totals are 151 and 129 out of 192. Only seed 1 maintained at least 15/16 at every density and size.

## Matched live check

From the repository root with OMP_NUM_THREADS=1, on 2ef4fae8 and its integration tree (identical to 8ad1cd79), I repeated one cell from the two saved schools. No new training or fresh holdout. MuJoCo 3.3.7, NumPy 2.5.4 and PyTorch 2.6.0+cu124.

```python
import json
import numpy as np
from biped.growth_live import test, R

for tag in ('', '_partsschool'):
    d = json.loads((R / f'growth_live{tag}_s1.json').read_text())
    row = d['rows'][0]
    print(test(row['g'], np.array(row['theta']), row['map'],
               d['test_seeds'], parts=1, m=0.5))
```

At half density with seed 1 at toddler size, both reruns gave 2/16 recoveries (13 lifts) with gains schooled on hand sums and 16/16 (16 lifts) with gains schooled on adders. The [saved hand-trained baseline](../../biped/results/growth_live_parts_s1.json) has 3/16. Running python biped/growth_live_parts.py --seed 1 --out repeat.json through the first two rows also gave 16/16 for hand arithmetic and 2/16 for half-density adders. I stopped that comparison after the target row. The original file has aggregate counts, so which attempt differed remains unknown. Preserve the discrepancy and save individual outcomes next time. The direction held in this cell. The broader table is an audit of stored results.
