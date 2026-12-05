# Feelings school: results (2026-12-05, 4 conditions × 6 seeds)

**Question (owner):** can curiosity and other basic feelings be the operators that tie the schools together?
**Code:** `feel.py` (run with `RECORD=1`, curiosity = beating my own best, the fix from the seed-0 pilot), `score.py`.
**Predictions:** `PREDICTIONS.md`, written before any run; the pilot change is noted there before the main run.
**Runs:** seeds 1–6, two lobes per creature (push-pull canal volume V8, relative window), 3,000 steps per lobe, cloud CPU, about 70 minutes in all.
**Tables:** `results/main_score.txt` has every run; `results/pilot_summary.txt` has the pilot.

## Headline
**As built, the feelings did not help the creature learn.** On learning error, the feelings creature was worse than round robin and worse than shuffled feelings.
- Median error over the learnable exams (both lobes): shuffled feelings 0.22, round robin 0.32, feelings 0.40, raw-error curiosity 0.58.
- Comfort, the trust operator, is the one clear success: it held in 24 of 24 runs. But it picks the best lobe; it does not beat it.

## What went wrong, and what was learned
1. **The noise TV is not just a waste of time; it is poison.**
   - One block of practice on it pushes every other school's error up. For the volume: 0.06 → 0.73 relative error in round robin, and 0.56 → 0.91 with feelings, over 25–30 such blocks.
   - The window lobe goes 0.13 → 0.65.
   - The lobe learns "predict no motion" there, and that spills into every school.
2. **The feelings could only learn about a school by practising it.**
   - Frustration and boredom only build up on schools that were practised, so the noise TV stayed "novel" (bonus 0.5) until it had been tried.
   - Each try was damaging, and the feelings creature kept going back: 15% of practice after step 1,000, median over 6 seeds. Round robin spends 20%.
3. **The push-pull stall has a cause: starting on something hard or noisy.**
   - In 2 of 6 feelings seeds (4 and 5), the first blocks went to the noise TV and then strong gravity, with losses of 28 against about 0.2 normally.
   - The volume fell into "predict nothing" (relative error 1.00 on every school) and never left it.
   - Round robin always starts on steady motion and stalled 0 of 6 times, with the same starting weights.
   - The restart operator did not fire. Frustration was too slow to build up, and the restart was only allowed before step 1,000.
   - In shuffled seed 4, the same stall began, two restarts fired, and the volume recovered.
   - This is the "exact base skill first" lesson again: easy first.
4. **Raw-error curiosity is trapped by the noise TV, as expected.**
   - It spent 45–50% of practice there in 4 of 6 seeds, and both lobes were at 50% in 3 of them.
   - Its learning error was the worst of all four conditions.
5. **Comfort works as trust.**
   - After gravity switches mid-flight, the comfort-weighted mix was within 10% of the best single lobe in every run.
   - It was below the plain average in every run, e.g. 0.14–0.22 against 0.15–0.53.
   - Shuffled comfort did about as badly as the average.
   - Surprise (dropping trust at once on a sudden error) changed nothing measurable over comfort alone.

## Predictions
| | Prediction | Outcome |
|---|---|---|
| P1 | Feelings: noise TV ≤ 10% of practice after step 1,000, 5 of 6 | **Failed**, 1 of 6 (lobe average); median 15% |
| P2 | Raw-error curiosity: noise TV ≥ 30%, 5 of 6 | 4 of 6 (both lobes ≥ 30%); the 2 misses are the seeds where its volume stalled |
| P3 | Feelings ≥ 15% lower learning error than round robin, 4 of 6 | **Failed**, 2 of 6; median 0.40 against 0.32 |
| P4 | Volume stalls ≥ 2 of 6 without feelings, ≤ 1 of 6 with them | **Reversed**: round robin 0 of 6, feelings 2 of 6 |
| P5 | Comfort+surprise mix beats the best lobe and the average by 10%, 4 of 6 | **Failed**, 0 of 6. It beats the average in 6 of 6 and ties the best lobe |
| P6 | Shuffled feelings within 10% of round robin | **Failed**, 0 of 6. Shuffled was *better* than round robin (0.22 against 0.32). Random schedules happened to avoid long TV runs and recovered by restarts. Not a sign that the feelings carry information |

## Next (proposed, not run)
- **Feelings from watching, not only from doing.** Update frustration and boredom from the probes the lobe already makes on every school, so the noise TV is found unlearnable without practising it.
- **A new feeling, regret (or pain):** if practising a school makes the *other* schools' errors jump (surprise everywhere else), that school becomes aversive. This targets exactly the damage measured above.
- **Easy first, by feeling:** novelty weighted by comfort ("new, but close to what I know"), and frustration-restart allowed at any time when the error sits at 1.0 on every school.
- Same 6 seeds, the same controls, predictions written first. About 70 minutes.
