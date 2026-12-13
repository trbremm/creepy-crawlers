## 2026-12-13 06:02 — Two supported toddler lifts after a smaller first offset

[Interactive replay](../../biped/results/toddler_first_offset.html) · [Prediction](0600-prediction-for-first-shoulder-offset-before.md) · [Probe](../../biped/toddler_first_offset.py) · [Development and fresh trajectories](../../biped/results/toddler_first_offset.json)

Only the first landing's planted shoulder pitch and roll changed, from +4° and −4° to +3° and −3°. The second movement was identical in the two conditions. The live MuJoCo body never reset. The same 4× angle gain and 2× damping ramp, softening, timed movements and motor caps remain. The handwritten servo consumes joint positions and rates. There is no learned balance reaction or pressure feedback on this path.

Development seeds 6681/6683/6687 left first including the known miss passed 0,3,3,2,0,0 of 3 at scales 0,.75,.875,1,1.125,1.25. The minimum load among the three supporting patches over 4.00–4.84 s selected .75 over .875. Zero had plenty of entry load but failed recovery.

On fresh 6711/6713/6717 and their physical mirrors, .75 passed 6/6 and original passed 2/6. Both conditions finished on four supports in every trial. The difference was continuous support entering the second lift. The original lost knee load on two pairs. The selected minimum through 4.84 s was 5.55–8.53% of body weight. First lifts lasted 236–246 ms and second lifts 234–264 ms with peak second clearance 71–82 mm. All selected trials retained posture limits and all supports for the final 300 ms at both 10 and 14 s. No command clipped after 1.4 s. The selected reference reproduced all stored 20 ms frames on both sides of 6711. Scoring used 2 ms ticks.

Use [alternating_pair](../../biped/toddler_return_reference.py) with Trial(return_advance=.12, duration=14) and pass its offsets and targets to run. The old single-lift and two-lift comparisons remain available. This establishes two supported lifts under small initial velocity jitters. Repetition and crawling remain open. Next try a third movement from the second landing, with no reset. Check whether the lower first offset or regular offset gives a useful intermediate posture before repeating.

    python biped/toddler_first_offset.py --out biped/results/toddler_first_offset_repeat.json
