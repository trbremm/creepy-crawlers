## 2026-12-13 01:07 — Toddler frees either hand but tips after touchdown

[Prediction](0104-prediction-for-freeing-a-toddler-hand-from-the.md) · [Offline replay](../../biped/results/toddler_weight_shift.html) · [Trajectories](../../biped/results/toddler_weight_shift.json) · [Development search](../../biped/results/toddler_shift_search.jsonl)

In live MuJoCo the wide tuck reached three-point support on 6/6 starts. Three fresh velocity jitters (6131, 6133, 6137) and their physical mirrors freed the left and right hands for 376–380 ms with peak gaps of 79.1–79.8 mm. The same moving shoulder pitch and elbow flexion alone passed 0/6. The remaining hip, trunk and planted arm targets alone passed 0/6. This comparison supports coordination, without isolating which individual joints are necessary.

Watch seed 6131 at 0.82 s. The center of mass moved 35 mm toward the planted hand and 22 mm back from the start. The free palm was 79 mm up. The other palm carried 31.9% of body weight and the knee regions carried 35.4% and 32.0%. By 1.06 s the palm was down. The first extra floor contact came at 1.898–1.906 s across the combined runs. Stable returns were 0/6. Next keep entry fixed and compare earlier hand return with the current timing to see whether the palm can catch weight before balance is lost.

The [probe](../../biped/toddler_weight_shift.py) used 392 candidate joint offsets on seed 101, stopping at the first generation with zero development penalty. The development objective scored through 1.2 s, with a target gap during 0.72–0.94 s. It sampled every 20 ms and did not optimize the full return. Fresh tests scored every 2 ms and saved frames every 20 ms. A timed posture servo with static tuck preload supplied motion. Simulated contact loads scored it offline. No learned pressure reaction, added root force, friction change or stronger motor was used.

Run from the repository root with MuJoCo 3.3.7 and NumPy. Use a new search path to repeat development.

    python biped/toddler_weight_shift.py --search biped/results/toddler_shift_search.jsonl --out biped/results/toddler_shift_repeat.json
