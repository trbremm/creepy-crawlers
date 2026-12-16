# Zeta says the two halves are separate. One of them still knows everything.

[Rounds 1 and 2](../chorus-criticality/README.md) · [Log](../log/2026-12-17/0002-zeta-factorization-does-not-see-one-way.md) · [Instruments](../volumes/chorus_loops.py) · [Route](../pandora/chorus_zeta.py)

Owner, 2026-12-17 00:00 Amsterdam: *What about the zeta function and factorability?*

## What ran

One chorus volume of 600 points, split by the plane x = 0.5. Each half hears its own independent bit stream at the same loudness. A reader is fitted afterwards on one half's own points and scores the *other* half's bits over 12 delays, on a fresh stream. It only measures.

A volume's dynamical zeta is an Euler product over its prime loops: 1/ζ(z) = det(I − zJ). Two parts that share no loop have a zeta that is exactly the product of theirs, so the gap

    defect = log|det(I − J)| − log|det(I − J_A)| − log|det(I − J_B)|

is what the crossing loops contribute, and tr(Jⁿ) − tr(J_Aⁿ) − tr(J_Bⁿ) counts the crossing closed walks of each length.

Links are zeroed; the geometry and every point stay. `across f` cuts a fraction of the crossing links both ways. `oneway f` cuts only the crossing links that carry B into A, so no loop can cross while every A-to-B path stays. `random f` cuts the same number of links anywhere. Seeds 11–13, 9,000 ticks.

## What happened

| Cut | links cut | defect | A knows b | B knows a |
|---|---:|---:|---:|---:|
| none | 0 | −9.38 ± 1.92 | 6.40 ± 0.31 | 6.24 ± 0.19 |
| across .5 | 242 | +0.03 ± 0.60 | 6.10 ± 0.52 | 5.76 ± 0.17 |
| across .75 | 351 | −0.85 ± 1.21 | 5.00 ± 0.29 | 5.36 ± 0.32 |
| across 1.0 | 467 | **0.000 ± 0.000** | **0.00** | **0.00** |
| **oneway 1.0** | 234 | **0.000 ± 0.000** | **0.00** | **6.52 ± 0.14** |
| random .5 | 233 | −0.42 ± 0.44 | 6.50 ± 0.29 | 6.30 ± 0.05 |
| random 1.0 | 467 | −0.12 ± 0.38 | 6.34 ± 0.30 | 6.50 ± 0.07 |

**Factorability is exact, and it is about loops only.** Under `oneway 1.0` every crossing closed walk is exactly 0 at every length, so the volume's zeta is exactly the product of its two halves' zetas, in all 3 seeds. By zeta the two halves are separate systems. Meanwhile B knows A's bits as well as it did before any cut (6.52 against 6.24), because A-to-B paths that never return carry everything. A knows nothing about B's bits, which is the half of the statement zeta does get right.

**Cutting the same number of links at random changes nothing**, neither the factorability nor the cross-talk, so the `oneway` result is about which links were cut.

**The defect's value is not a measure of leakage.** Over all 30 runs its Spearman correlation with total cross-talk is −0.03. Uncut it is −9.4 ± 1.9 and at `across .5` it is +0.03: det(I − J) sits near zero for a volume with spectral radius near 1, so the number swings wildly while the structure does not. That is the same lesson as round 1's zeta at 1 ranking nothing (−0.11 over 867 runs), seen from the inside: the useful part of zeta here is the Euler product's *support* (which loops exist), not the number it sums to.

So for the project's orthogonal channels: **"their zetas factor" means they cannot talk back to each other, not that they are independent.** Mutual information needs a loop; one-way information does not. A test for separate channels has to measure the flow in each direction, because the factorization is blind to half of it.

## Replay

```
python -m pandora grow "What about the zeta function and factorability?" --body Frankenbolt --test chorus_zeta --out my-zeta
python -m pandora verify chorus-zeta
```
