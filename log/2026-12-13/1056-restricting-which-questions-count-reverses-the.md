## 2026-12-13 10:56 — Restricting which questions count reverses the best first leaf

[Prediction](1054-prediction-for-forcing-signals-high-and.md) · [Study and reproduction commands](../../agent_shelf/LEAVES.md)

Lab #30. Reran the geometry sweep and the three-bit breadth search. Setting an input high reverses AND to OR with identical counts. The prediction that AND would survive exclusion of all goals with any constant edited response failed. Individual signals win, 6 vs 2 of 12 for three bits and 14 vs 6 of 50 for four. That rule also throws away legitimate goals such as stopping when a required signal disappears.

After that result the information adviser proposed weighting feasible goals by mean answer entropy after a single clear. AND again led individual wires, 12.075 vs 11.912 of 29.169 and 33.001 vs 27.201 of 163.410. Equal worlds, equal single edits, excluding identity from the weight, rounded to one billionth of a bit per goal before summing. The unweighted exact requirement still includes identity. No credit for a goal that cannot be answered exactly. No inference about utility.

The single-clear feasible set shrank to 43 and 235 with arbitrary sequences of clears. AND kept 23 and 59. One binary lookup gate total on the three-bit encoders instead makes raw wires win at 19. Five tests include independent decoder construction and exhaustion of partners on three signals. The CLI exposes the alternatives. No policy probabilities or neural costs were fitted.
