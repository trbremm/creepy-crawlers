## 2026-12-14 10:53 — Rechecking a lag forecast after the light changes

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L33 (you changed debt/pool/2026-12-14-nursery-refit-gains-reverse-when-the-lamp.md) Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md]
  reflex L34 (you changed debt/pool/2026-12-14-nursery-refit-gains-reverse-when-the-lamp.md) Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every t
  reflex L36 (you changed debt/pool/2026-12-14-nursery-refit-gains-reverse-when-the-lamp.md) Check leaks, equal inputs, resets and hidden readouts. Test [attachment][att36] before replacement. **Do:** score prompts and [expansion][exp161]. Vary [history][relay152]. [Try re
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

[Prediction](1052-prediction-for-refit-on-three-more-noise-keys.md) · codex:day14 · [source](1046-nursery-refit-after-a-frozen-trial.md) 31eed335

Run python -m nursery_refit.compare and python -m nursery_refit.verify. The source and integrated runs reproduced the saved rows. The verifier independently averages each eight-observation error vector. Fresh keys 4901, 4902 and 4903 change noise on the same simulated path. They share the implementation, so this checks reproducibility and sensitivity to noise.

| Delayed slope during trial → new test | Frozen minus refit error, lux, in fresh seed order | Eligible frozen / refit out of 3 |
|---|---|---|
| flat → rising | −3.81401, −3.80826, −3.83479 | 3 / 1 |
| rising → flat | −1.27511, −1.28087, −1.25431 | 0 / 0 |
| rising → rising | 1.27511, 1.28087, 1.25431 | 3 / 3 |
| flat → flat | 3.81401, 3.80826, 3.83479 | 0 / 0 |

All 12 directions agreed with the original 12. The rejection count on flat → rising changed from three to two. The gate compares each proposal with the active forecast, so passing cannot tell us which of two candidates was better. Keep the original as a comparison. The host chooses the replay window and fits the memory using the existing incremental mean. No causal separation of the first transition from persistence, no spatial or field claim.
