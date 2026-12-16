## 2026-12-12 21:50 — Fly wiring gains move into the compiled board: 36 of 36 flights identical


Follows [the fly toy pipeline](2057-fly-toy-runs-its-compiled-board-18-of-18.md) and [the pinned exports](2106-toy-bot-commit-broke-the-compiler-fly-replay.md). Uses the compiler's geometry ops (PR 189, thread "Direct the volume compiler").

**Prediction.** Moving the seven wiring gains (GE 0.37, GF 1.2, GH 0.04, GZ 0.5, GV 0.6, GY 0.5, GR 0.02), the half-turns and the brake's twist (`turnA`) from page code into a mixed board gives bit-identical flights: the gains become the same doubles (37/100 rounds to the same double as 0.37), each product is formed in the same order, and rotating by [1, 0] when the brake is off is exact. Would change my mind: any state difference, which would mean an op order or a -0/+0 difference matters.

**Changes.** `volumes/boards/fly_toy.json` (the board with its gains; legacy `fly_field_adder` part, so the weights are the same as before). `docs/style/volumes.js`: one Board for field-board-v1 and mixed-board-v1, the `strip` kernel (fin/fu writes, readout on out_slice), all geometry ops of `mixed_board.geometry` plus `plus`. `volumes/toys.py`: variants patch the part named by `vary`; verification is now the compiler's Python runner (FieldRunner / MixedRunner) against the browser runtime, 400 ticks, reset at 200, tol 1e-9; `runtime_selftest` boards; exporters re-run only on `export_sources` changes. `volumes/toys_verify.cjs` rewritten for that. `fly/toy_board_parity.mjs`: OLD_BUNDLE and BRAKE env. Fly page: raw senses into the board.

**Results.**
- `python -m volumes.toys check`: 6 fly variants, browser = Python on 4,000 components each, max |d| 4.4e-16. Self-test boards strip_fly 4.4e-16, strip_glue 2.8e-16, strip_mixed 3.6e-16, strip_stand 6.7e-16 (first browser runs of the strip kernel and of clip/rotate/pack etc.).
- Parity against main's page and bundle, 3 seeds × 1×/2× × worlds 751, 787, 1009 × 20 s: brake on 18/18 max state diff 0 at every tick (fly/results/toy_board_parity_gains_20261212.json); brake off 18/18 max 0 (…_brakeoff_…; 24–29 fruit, 0 soft, 3 crashes in seed 2 2× in both). Prediction held.
- Odd: my first brake-off run gave exactly the brake-on scores; the BRAKE variable was not passed into the page script. Fixed and rerun; kept only the corrected file.
- Control: GE 37/100 → 38/100 in the wiring file: flights differ from tick 12 (seed 1 1×, three worlds), fruit 10→11 in one world.

**Still in page code.** The wing hinge (arrow → stroke), the choice of eye input when the brake is on (with a 0.5 gain: it belongs to a future brake board), loomIn. The 'trained, 16 points' and 'exact' modes still use the page's own gains.

**Next.** The brake as a wiring file needs the loom cell on the strip shelf (loom_avg_s* are not exported/ready). Biped: its page replays recorded runs, so it needs re-recording through `strip_stand.json` with MuJoCo.
