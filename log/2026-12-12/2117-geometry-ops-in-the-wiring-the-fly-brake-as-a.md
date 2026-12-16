## 2026-12-12 21:17 — Geometry ops in the wiring: the fly brake as a board


The toys thread listed the arrow glue the fly toy still does by hand in docs/fly/index.html (Brain.call, Brake, turnA): signed gains, a component moved into x, rotation by a variable arrow and its mirror, and a clip on the brake signal. These are geometry (no weights), so they belong in the wiring as typed operations, next to `dip_x`/`dip_y`.

**Code.** `volumes/mixed_board.py`: ops `x_of`, `y_of` (arrow → dip), `mirror_y`, `scale` / `scale_dip` (k v), `clip_dip` (clamp to ±k), `rotate` (v turned by atan2(u), the toy's turnA). A new port type `gain` exists only as a literal value at the operation that uses it (exact rational, may be a module parameter such as `{"value": {"param": "eye_gain"}}`); a gain port or module input is refused. `volumes/mixed_native.py`: the same ops in C++. `volumes/boards/strip_glue.json`: the fly brake as a wiring file. It clips g, the shelf number-to-angle cell (nangle_avg3x_s2) turns g into u, the heading is rotated by u and by its mirror, the shelf field adder (fsum_L1H3_s1) adds the two, and the sum is halved. All geometry ops are on live paths.

**Prediction.** The output is about g·v: cos θ = g, and the two twists add to 2 g v. g arrives three ticks late (angle cell 1, delayed read 1, adder 1) and the heading one tick late.

**Numbers** (probe drives, 32 ticks, from tick 6; |g| ≤ 0.45, so the clip never acts): RMSE against g(t−3)·v(t−1) is 0.007 on smooth drives and 0.006 on steps. With lag 2 or 4 it is about 0.05, so the timing is as predicted. Python and native C++ agree to 3.3e-16. The geometry ops' unit checks pass (quarter turn, atan2(0,0) = identity, zero gain, clip).

**Caveats.** This is the brake's arithmetic on fixed inputs with shelf parts at 1×. The toy's own brake uses its loom cell, and the loom input (loomIn) stays sensor glue. Nothing here is live in the toy until the toys thread switches it over.
