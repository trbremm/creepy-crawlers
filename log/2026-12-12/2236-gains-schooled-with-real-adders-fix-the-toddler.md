## 2026-12-12 22:36 — Gains schooled with real adders fix the toddler but can lose growth


Follows LOG 2026-12-12 22:04 ("Next (running)": school the nine gains with the real adders in the loop).

**Run.** `python biped/growth_school.py toddler --parts <s> --gens 20 --out ...` for s = 1, 2, 3 (toddler body only, field adder `fsum_L1H3_s<s>`, density drawn per world from ½×, 1×, 2×, 3×; training scores .92–.97). Fresh-world test: `python biped/growth_parts.py --gains biped/results/growth_toddler_s<s>_parts<s>.json --seed <s> --out biped/results/growth_parts_pschool_s<s>.json` (8 test seeds 900000–900007 × 2 sides, kick ×3, stages g = 0, .5, 1). Results: `biped/results/growth_parts_pschool_s{1,2,3}.json`.

**Recovered / 16** (hand = exact sums, no lag; exact = 1-tick lag; part = shelf field adder at density m):

| gains | g | hand | exact | ½× | 1× | 2× | 3× |
|---|---|---|---|---|---|---|---|
| s1 | 0 (toddler) | 16 | 16 | 16 | 16 | 16 | 16 |
| s1 | .5 | 2 | 4 | 4 | 5 | 4 | 2 |
| s1 | 1 (adult) | 0 | 16 | 3 | 5 | 7 | 6 |
| s2 | 0 | 16 | 16 | 14 | 16 | 16 | 16 |
| s2 | .5 | 16 | 16 | 15 | 16 | 16 | 16 |
| s2 | 1 | 16 | 16 | 15 | 16 | 16 | 16 |
| s3 | 0 | 16 | 16 | 8 | 10 | 14 | 14 |
| s3 | .5 | 16 | 14 | 8 | 14 | 15 | 15 |
| s3 | 1 | 14 | 16 | 10 | 12 | 14 | 13 |

Against the shelf-gain toddler with parts (LOG 22:04): s3 went from 2/3/3/5 to 8/10/14/14 at ½×/1×/2×/3×; s1 from 13–16 to 16 everywhere.

**Compared with the prediction.** Predicted that schooling with the adders in the loop would let the gains route around the adder's cancellation error. True on the toddler for all three seeds (toddler with parts, summed over densities: s1 64/64, s2 62/64, s3 46/64). Not predicted: s1 paid for it with growth. Its toddler-tuned gains no longer carry to the grown body (g = .5: 2–5/16 on every backend; adult: hand 0/16). The first toddler schools (LOG 21:08) carried 16/16 to every stage. Here the toddler-only school over-fitted to the toddler plus its adder, the same way the adult-schooled gains failed the toddler. s3 is still weakest at ½×, as before (the ½× cloud is the adder's worst cancellation case, LOG 22:04).

**What it teaches.** The toddler-first gain carries only when the toddler school has no reason to specialise. Once the school has to cope with a noisy part, one seed in three found a toddler-only answer. Growth carry has to be part of the school (worlds drawn across g), or checked at the end as a gate. It cannot be assumed.

**Next.** (1) A gate in the school: keep the best generation that still recovers at g = .5 and 1 (cheap), or draw g per world from {0, .5, 1} with parts. (2) Move on to Part 2: a learned body sense (COM over the foot from joint angles, R² ≥ .999 linear offline) taught by sole pressure on two feet, which removes the ideal COM input instead of re-tuning around it.
