## 2026-12-13 03:01 — Planted toddler shoulder bias delays drift without recovery

[Prediction](0300-prediction-for-sustained-planted-toddler.md) · [Live probe](../../biped/toddler_planted_hold.py) · [Grid and trajectories](../../biped/results/toddler_planted_hold.json)

None of 25 pitch/roll offsets on three development jitters sustained six seconds (0/75 at 20 ms sampling). The lowest worst-case penalty selected +4° pitch and −4° roll at the planted shoulder from 1.40 to 1.80 s and held thereafter. The reference servo exposes this as optional planted targets with no bias by default.

On three fresh jitters and physical reflections the selected command reduced lateral displacement toward the returning hand at 2.60 s by 7.6–8.0 mm versus the moving shoulder correction alone. Extra contact came 88–216 ms later. Reversing both signs increased drift and brought contact earlier. All kept 234–240 ms of supported lift. At 3 s selected and zero passed 4/6 each, reversed 0/6. At 6 s all three failed 6/6, checked every 2 ms. The biped-night claim remains open.

At 2 s, selected left-lift seed 6383 already bore 35.9% on its left rear patch versus 19.4% on its right. Seed 6381 shared 26.7% on each. Those simulator forces are diagnostic. Next compare the existing local touch reader and paired pressure field against these load changes in the moving body. Test whether the rear pressure difference gives earlier warning than the palms and survives the mirrored join. Keep the original delayed-fall control. A signed response will need a stronger movement than this small fixed bias.

    python biped/toddler_planted_hold.py --out biped/results/toddler_planted_hold_repeat.json
