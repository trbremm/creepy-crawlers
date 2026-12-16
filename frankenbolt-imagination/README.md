# Half a second inside Frankenbolt

[Prediction](../log/2026-12-16/0000-imagination.md) · [Reader](../mendel/imagination.py) · [Brain](../volumes/extrapolator.mjs) · [Test](../pandora/imagination.mjs) · [Sampled horizons](results.json) · [Full window](window.json)

At 20 points in each of three simulated lives, the test supplies three initial motor copies. Continue, release drive, or reverse. The live predictor estimates acceleration for each. A private copy of the integrator, both lobes, stem and learned field receives that forecast as its next sensation. Its stem then supplies the next imagined command. Repeating this process gives 25 forecasts separated by 20 ms. Learned contacts stay frozen in the copy. A second version holds the first command for all 25 steps.

Only after all six branches are complete does an evaluator copy the true body pose. It plays each branch's commands in a separate noise-free twin to measure the sensory consequences. No future measurements enter the brain. This tests the predicted consequences of those command sequences. Independent real-world choices might diverge. There is no ranking or selection of plans.

## What did recurrence add?

The first prediction is shared. Across steps 2–25 in the 180 free branches, pooled acceleration vector RMSE was 0.05169 m/s². Holding the original sensation and inferred velocity fixed while supplying the same changing command sequence gave 0.05298. Repeating only the first forecast gave 0.07919 and predicting zero gave 0.05916. Most of the gain over repetition came from knowing the changing action.

A post-run split found 27 branches with no simulated wall contact. Recursive error was 0.00871 versus 0.01107 with fixed sensory evidence. In 153 branches with contact it was 0.05594 versus 0.05727. These groups differ in initial conditions and actions. This comparison cannot isolate the cause. The body provides no wall-distance sensor.

Free branches changed their motor requests in all 180 cases. At 500 ms, RMS error in the predicted change in velocity was 3.62 mm/s. A held drive gave 5.84 mm/s. With held drive at that last instant, predicting zero acceleration slightly beat recurrence. Half a second is the tested duration, not a guarantee of accuracy.

All 4,500 live frames matched the earlier one-step lives including motor requests, positions and next sensations. Midpoint brain restart and a fresh process replay matched. No hive, hardware or physical movement. Each compressed trace has lives and probes. Plans 0–2 are free and 3–5 held, in continue, release, reverse order. Run python -m pandora verify frankenbolt-imagination from the project root.
