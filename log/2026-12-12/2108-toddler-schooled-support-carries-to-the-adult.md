## 2026-12-12 21:08 — Toddler-schooled support carries to the adult; adult-schooled gains do not carry down


Tests the [prediction](2048-prediction-does-a-toddler-schooled-support.md). Code: `biped/growth_support.py` (support stand-in, scaffold), `biped/growth_school.py` (gain school and eval), `biped/export_growth_js.py` (toy replay). MuJoCo 4.1.0, cloud container, one CPU thread per run.

**Stand-in development (pilot, not a test).** Seeds 101/202 at g = 0 and 1 picked the stand-in's structure: a stiff joint servo alone tipped over the outer edge of the support foot in single support (an ankle cannot hold the body beyond half the foot's width); then the pelvis drooped toward the lifted leg (a Trendelenburg fall) until hip roll followed pelvis tilt; the toddler's light foot rang numerically until explicit PD damping was capped at half the joint inertia per 2 ms step; the toddler rolled back over its short heel until the ankles pitched the COM over the mid-foot. Base gains then lifted at every stage and never recovered (0/16 at every stage on the test seeds below).

**Schools** (30 generations, 6 antithetic pairs × 4 worlds, kick ×3). Training fitness, first generation with mean ≥ .95 and mean of the last five:

| Arm | seed 1 | seed 2 | seed 3 |
| --- | --- | --- | --- |
| toddler (g=0) | gen 23, .97 | gen 6, .99 | gen 8, .99 |
| adult (g=1) | gen 6, .92 | gen 7, .97 | gen 7, 1.00 |

Every schooled vector pushed the shift target to the clip (tf 1.1: centre of mass slightly past the foot's centre line) and raised the lateral damping (Kd 4–5 from 2).

**Carry (by design only, no tuning).** Frozen toddler gains, fresh seeds 900000–900007 × 2 mirrored sides = 16 starts per stage ([raw](../../biped/results/growth_eval_carry.json)):

| Gains | g=0 | .25 | .5 | .75 | 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| base (pilot) recovered | 0/16 | 0/16 | 0/16 | 0/16 | 0/16 |
| toddler s1, s2, s3 recovered | 16/16 each | 16/16 each | 16/16 each | 16/16 each | 16/16 each |
| adult s1 recovered | **8/16** | 8/16 | 16/16 | 16/16 | 16/16 |
| adult s2 recovered | **10/16** | 16/16 | 16/16 | 16/16 | 16/16 |
| adult s3 recovered | 16/16 | 16/16 | 16/16 | 16/16 | 16/16 |

All arms unloaded the swing foot in 16/16 and lifted it ≥ 5% of leg length in 14–16/16. Mirrored sides gave identical outcomes (the fixture is mirror-exact). Raw: [adult s1](../../biped/results/growth_eval_reverse_s1.json), [adult s2](../../biped/results/growth_eval_reverse_s2.json), [adult s3](../../biped/results/growth_eval_reverse_s3.json).

**Against the predictions.** (1) held: 3/3 toddler seeds ≥ .93. (2) held and more: 16/16 at every stage, 240/240. (3) half held: the adult schools reached .95 as early as the two fast toddler seeds; toddler seed 1 was slow. The toddler start buys no learning speed. (4) untestable: carry left nothing to fix, so the grow and jump arms were started and stopped after one generation (grow: .97–.99 fitness at g=.125 in 3/3 seeds; jump stopped before its first generation finished). **What the toddler buys is generality:** gains schooled on the hardest body carry up through growth 3/3; gains schooled on the adult fail on the toddler in 2 of 3 seeds (8/16, 10/16; seed 3 16/16). Three seeds per arm is a small count for that difference; it is a direction, not a settled rate.

**Limits.** The stand-in reads ideal COM, ideal pelvis orientation and solver sole loads; only nine gains are learned; no volume part, so no density result. The task saturates: kicks up to ×15 on seed 1 still recovered 6/6 at g=0 and 1. The lift is forced; there is no step or gait.

**Next.** Replace the ideal signals one at a time with sensed ones (sole pressure patches, the vestibular head), which is where growth should start to need live retuning; then a real step. Molting bugs filed as `debt/research/2026-12-12-molting-bugs-discrete-growth-steps-for-an.md`. Codex's Pascal degree elevation (log 20:50) is the tool for growing the volume parts that replace this scaffold.
