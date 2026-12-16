## 2026-12-11 22:52 — Shared gravity predictor locates fixed pose contact

[Pre-run prediction](2249-prediction-for-gravity-expectation-and.md) · [Contact-fixture repair](2250-repair-gravity-school-contact-fixture.md). Ran `python biped/gravity_expectation_school.py` and `python biped/gravity_expectation_controls.py`. The first run's colliders made 0/256 planned contacts; its obstacle result was invalid and is preserved separately. The repaired mocap walls produced the results below. No pose, threshold, learned rule or seed changed after that repair.

A fixed-pelvis spatial biped with straight knees supplied 512 random unobstructed training poses and 128 fresh poses. At each pose, the same learned linear rule at both hips predicts gravity holding torque from hand-built geometric features of hip angle and the ideal body-frame gravity vector, normalized by 10 N m. Three independent weight initializations used the same training poses, 1,200 Adam updates each. They are trained scalar local rules, not density-averaged neural volumes, standard field-port parts, strain sensors or body-map inference. The raw-load scaffold is MuJoCo gravity bias minus generalized contact constraint torque, with ideal pose and ideal gravity available; no measured tissue deformation is used. It is not a dynamic muscle-force sensor.

| Check | Result |
|---|---|
| No-wall holdout gravity-torque RMSE | 0.0087 / 0.0019 / 0.0085 N m, three starts |
| Zero prediction / no-orientation fitted baseline | 17.48 / 8.22 N m RMSE |
| Right wall | 123/128 made contact; 121/123 exceeded 3 N m at right hip, 0/128 flagged left |
| Left wall | 117/128 made contact; 116/117 exceeded 3 N m at left hip, 0/128 flagged right |
| No wall and gravity ×0.7 or ×1.3 | 0/128 poses flagged for each condition |

Contact and false-positive counts were identical across all three learned starts; these are 128 poses, not independent trained seeds for each fixture. Lower/higher gravity is supplied explicitly to the predictor, so this is not gravity inference from vestibular input. The five right and eleven left missing-contact fixtures are included in totals and never count as localization successes. The experiment isolates fixed, unloaded limbs; there is no moving controller, floor support, acceleration, varying knee pose or extra carried mass.

Symmetry control: swapping the physical left and right hip angles at fixed body pitch swapped their gravity loads to 3.6e-15 N m maximum difference. Two algebraic reflection seams restored the input exactly. One front/back reflection did not simply negate the expected output: its maximum discrepancy was 1.18 N m for each seed, matching a 1.18 N m maximum discrepancy in the physical front/back reflection control. The biped's feet extend forward, so this reflection is not a symmetry of the unchanged body; no trained mirror-seam volume was tested.

Decision: pose and gravity can predict the static joint-load scaffold and reveal the contacted side in this limited fixture. The result does not yet show that the creature has a learned strain sensor or recognizes blockage. The next test must vary knee pose, support/contact and motion, replace ideal gravity/pose and holding-torque inputs through their ports one at a time, and test the mismatch's effect on a frozen reconsideration reaction in a live body. [Fixture data](../../biped/results/gravity_expectation_contact_20261211.json) · [Controls](../../biped/results/gravity_expectation_controls_swap_20261211.json) · [Replay](../../docs/biped/index.html#gravity-replay).

