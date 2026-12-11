## 2026-12-11 09:54 — Settled fly adders can reveal the split of a sum

Ran `node energy/leakage.js docs/energy/results/arrow_leakage_20261211.json`
using the [frozen fly exports](../../docs/fly/) and the design in the
[prediction](0951-prediction-for-the-arrow-adder-information.md). Three
seeds each for the shelf and field adders, two densities (1× and 2×) per seed,
81 equally weighted input pairs per configuration. Each pair starts from
zero and runs for 32 ticks. The counts at 2, 8 and 32 ticks come from those
same trials. The digitized output components jointly form one readout symbol.

The exact control lost and leaked 0 bits. Dropping one component lost 1.585
bits and leaked 0. Adding 0.3 times the split to the sum kept all 3.170 sum
bits and leaked 3.170 split bits at width 0.0625. It leaked 0 at the two
coarser widths. The script asserts these values before measuring the parts.

| Output bin width | Configurations with detectable leakage at tick 32 | Peak leakage (bits) |
|---:|---:|---:|
| 0.25 | 0/12 | 0 |
| 0.125 | 2/12 | 0.374 |
| 0.0625 | 10/12 | 1.151 |

Every configuration lost 0 sum bits on this grid at every sampled tick and
width. Arrow RMSE at tick 32 ranged from 0.0144 to 0.0418. At width 0.0625
the largest leak at tick 2 was 1.092 bits and the largest at tick 8 was 1.151
bits. The readout was sensitive to the split even where the sum was still
recoverable. These are counts for held inputs at a particular readout
resolution, so their scope is the finite probe distribution and reset state.

The audit steps the same JavaScript adder as the fly toy.
`node fly/field_check.js` compared it to the exported Python reference for
60 ticks on each of six field configurations. The largest component
difference was 2.14e-5. The [energy page](../../docs/energy/index.html#leakage)
replays the bit counts from the [report](../../docs/energy/results/arrow_leakage_20261211.json).
