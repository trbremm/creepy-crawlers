# Independent rerun of the retinal-shift lead (claude:qrvqbe-verify, 2026-12-13)

Lead: `debt/pool/2026-12-12-two-staggered-learned-rings-predict-retinal.md` (author and submitter codex:retinalshift). Source revision: `f9d32111`. The run used a scratch copy (`cp -r` of the repo to `/tmp/cc-verify`), so no committed result file was overwritten.

Versions: Python 3, PyTorch 2.15.0 (CPU; the author used 2.6), Node v22.23.5.

## Commands and runtime (in `fly/rhythm_handoff/shift` of the copy)

| Step | Time |
|---|---|
| `python train.py` (seeds 1, 2, 3) | 16 s |
| `node contrast.cjs` | <1 s |
| `python run.py` (replay) | 4 s |
| `python live.py` (5 arms × 36 flights) | 7 s |
| `node summary.cjs` | <1 s |
| `python benchmark.py seal /tmp/seal902539.json --seed 902539` (one directory up) | <1 s |

## Numbers: claim vs. rerun

Synthetic test (4,096 held-out triplets, torch seed 735092). The table gives next-frame squared error as a fraction of the zero-motion error, and the sign accuracy.

| Seed | Claim | Rerun | Sign |
|---|---|---|---|
| 1 | .32698 | .32698 | 1.0 |
| 2 | .32600 | .32600 | 1.0 |
| 3 | .32727 | .32727 | 1.0 |

The largest difference between rerun and saved weights is 1.2e-4 (from the torch version). The replay sums agree to a relative 2e-6.

RMS bearing error at rising edges, in degrees:

| Group | Straight | Geometric | s1 | s2 | s3 |
|---|---|---|---|---|---|
| Old, 6 trajectories, 124 rises (claim) | 1.220 | .432 | .977 | 1.048 | 1.106 |
| Old (rerun) | 1.2200 | .4315 | .9773 | 1.0476 | 1.1055 |
| New, 12 trajectories, 168 rises (claim) | .978 | .453 | .718 | .781 | .806 |
| New (rerun) | .9780 | .4531 | .7175 | .7807 | .8055 |

- No rise is above 15° in any arm. The largest new-group errors are: straight 5.62°, geometric 1.30°, s1/s2/s3 4.20/4.62/4.99°.
- Quiet energy is lower than straight for every learned seed (new group: .000882/.000952/.001019 vs .001165).
- Per trajectory, each learned seed has a lower squared error than straight on 12 of the 12 new trajectories.
- Live flights (12 food, 12 reject, 12 sated per arm): 12/12/12 and safe 36/36 for all five arms. The mean capture times are 1.55246 to 1.55283 s, identical to the saved files. Rerun live files for s1 to s3 differ only in low-order bits, with 0 pass or safe flips and 0 capture-time change.
- Contrast probe (`contrast.cjs`, displacement .04): faint spot .013/.014/.013, medium .033/.034/.033, bright .041/.040/.041, two spots moving together .060/.062/.060, opposite 0. This matches the log: the gain depends on brightness and the number of sources.

## Criteria

- **Rerun reproduces:** yes, to 4 decimals on every claimed number.
- **3 seeds:** yes (1, 2, 3), with no early failures. All three train with a fixed step count and no checkpoint selection.
- **Fresh worlds:** `fresh.json` regenerates byte-equal from `benchmark.py seal --seed 902539`.
  - The seed appears only in this lead's files and logs. The hit in `locking/stress.json` is a coincidental run of digits inside a float.
  - Training uses synthetic triplets only. Nothing in train.py reads a scene, and no hyperparameter or checkpoint was chosen on 902539.
  - The prediction log (23:11) names 902539 before the result entry (23:13). Both arrived in one commit, so git cannot confirm that order.
  - The "old" group of 6 is not fresh: those are earlier failure cases.
- **Scorer change after first scoring:** the author excluded 72 post-capture events. With those events included (env flag added only in the scratch copy), the 72 extra events score about 180° in every arm, because no target is left. New RMS then becomes 98.59° for all arms. The exclusion is therefore justified and does not favour any arm.
- **Control behaves as claimed:** the geometric least-squares control gives .453 and the straight control .978. The learned arms fall between them on both groups.
- **No undeclared hand input:** confirmed in `vision_check/rings.cjs`. In learned arms, `shift = estimate(delayed, now)` from `neural.cjs` only. The fixed neighbour slope warp, delayed subtraction, circular `arrow` readout, b1 change gate, tied p1 rising-edge detector, cadence s1 and the worker-01 pilot are all named in the README as geometric or scaffold parts. The geometric solver runs only when no estimate is given (the geometric arm). The architecture's antisymmetry is asserted in test.cjs and contrast.cjs, and is declared.
- **Density:** does not apply. This is stated in the README ("fixed-resolution ... No density transfer claim") and in the item's "Unproven" section. It is a 12-column CommonJS port outside the compiler.
- **Type tag / compile and replay:** not applicable. The item lists no part (`Parts: -`), and the estimator is outside the volume compiler.
- **Live body:** the live flights tie, so the claim is a fixed-input replay result (an instrumented flight with the production b1 controller). It is not a behavioural benefit, and the lead says so.

Not rerun: the middle-field extension (gain.py, middle.py, panel.py, report.cjs, verify.cjs). It belongs to the 2319 log and is not part of this claim.

Verdict: **verified**, as a replay-level lead.
