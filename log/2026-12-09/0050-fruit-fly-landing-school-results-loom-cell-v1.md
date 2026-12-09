## 2026-12-09 00:50 — Fruit fly landing school: results (loom cell v1 fails, v2 brakes the fly)


Design and predictions: log/2026-12-09 00:20. Code: `fly/loomcell.py` (school 2), `fly/fly.py` (Brake: loom -> shelf number-to-angle ->
two opposite twist joins -> one more adder), toy `docs/fly/` (brake switch). Raw: `fly/results/loom*_s*.json`, `fly/results/fly_eval_land_*.json`,
table `fly/results/summary_land.json`.

**Exact-brake check first (exact g from the true distance, exact twists and sums, 2 worlds):** a ramp ending at 6 cm still hit the fruit at
14-15 cm/s (the attitude and velocity loops lag ~0.1 s), so the ramp now runs from 10 cm (g = 1) to 1 cm (g = 0): 60% of contacts under
5 cm/s. A ramp ending at 0 cm gave no soft contacts (8-10 cm/s). D_FAR = 0.10, D_NEAR = 0.01 from here on.

**Loom cell v1 failed** (raw mean ring brightness x 3, ramp to 6 cm, sensor noise 0.01; 3 seeds, 3,000 steps): RMSE 0.12-0.20 at 1x,
0.13-0.29 at 2x-3x, 0 of 3 under 0.08. The input moves only 0.19 -> 0.24 between 40 and 6 cm: too flat for a tanh cell to read.
Kept as `library/parts/loom_avg_v1_s*` (not ready; their json still says loom_avg_s*), results `fly/results/loom_v1_s*`.
**v2:** the sense adapts to the far background and amplifies: 12 (mean - 0.114), clipped to [0, 1.2] (0 far, 0.06 at 10 cm, 0.36 at
4 cm, 0.96 at 2 cm); sensor noise 0.003; ramp to 10 cm. RMSE vs g (1x / 2x / 3x; within 8 cm in brackets):
seed 1 .080 / .093 / .103 (.09-.13); seed 2 .080 / .091 / .089 (.09-.10); seed 3 .075 / .082 / .081 (.08). ½x .28-.39.
Prediction 1 (<= .08 at 1x-3x in >= 2/3): **no**, 0 of 3 strictly (seed 3 .075-.082 is closest). Shelved `loom_avg_s1..3`, ready = false
by the bar; judged below by flight instead.

**Flight, 10 worlds per row (world seeds 500-509), 20 s.** soft = reached the fruit slower than 5 cm/s.

| brain | fruit | soft landings | share soft | mean contact speed | crashes |
|---|---|---|---|---|---|
| hand controller | 23.7 | 0 | 0 | 6.2 cm/s | 0 |
| trained parts, no brake, s1 / s2 / s3 | 18.7 / 21.2 / 21.2 | 0 / 0 / 0 | 0 | 25-29 cm/s | 0 |
| exact brake (exact adders, trained eye), s1 / s2 / s3 | 16.4 / 16.4 / 15.7 | 10.1 / 10.0 / 9.9 | 61-63% | 6.0-6.5 | 0 |
| **trained brake + trained parts, 1x**, s1 / s2 / s3 | 10.4 / 14.9 / 11.6 | **8.2 / 9.8 / 9.7** | 66-84% | 3.6-8.0 | 0 |
| trained, 2x density, s1 / s2 / s3 | 10.7 / 11.6 / 7.5 | 7.1 / 8.5 / 5.1 | 66-73% | 4.5-5.7 | 0 |

- Prediction 2: no brake gives no soft landings (yes); the exact brake makes most contacts soft (61-63%: yes, barely) and costs 20% of the fruit (20.4 -> 16.4: yes).
- Prediction 3 (trained within 25% of exact's soft landings in 3/3 at 1x): **yes**, 81-98%. The trained brake brakes earlier than the
  exact one (it overestimates closeness), so it lands softer but eats 9-37% less.
- At 2x density one world each in seeds 1 and 3 ate nothing: the fly hovered short of the fruit (g read as ~0 too early). Not seen at 1x.
- Toy: brake switch; JS matches Python with the brake to 0.06 mm for 1 s (then the fruit generators differ).

So the landing skill compounds as planned: one new small school (loom), the rest shelf parts and geometry (number-to-angle, two twists, an
adder). The loom cell misses its own bar but does its job in flight.
