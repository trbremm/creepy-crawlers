## 2026-12-12 00:03 — Build and verify the exact latch artifact

Prediction for a fixed-input replay. Verification should get `held=false` at
tick 0 and `held=true` at tick 1 in `early_write`, because the set link reads
the previous tick and starts at false. `quiet_history` should begin false,
even though the previous case ends true. A wrong expectation must identify the
case, zero-based tick, port, expected value and observed value. A wrong artifact
version should fail before replay. A different first tick, inherited state, or
a failure reported as a pass would invalidate the artifact contract.

The CLI in `volumes/__main__.py` writes the versioned artifact defined in
`volumes/artifact.py`. The two commands share case compilation and replay
with `volumes/engine.py`. The artifact stores ordered port rows and a compiled
timeline per case. The compiler guide gives the Python-only commands and the
same-tick comparison.

Ran the CLI and `python -S volumes/check_engine.py` on Python 3.13.5 with
site packages disabled. The engine suite passed all 12 tests. Fixed-input
replay of the latch passed two cases with nine ticks and six checks per case.
Key CLI output from the baseline follows.

```text
early_write, tick 0, held = false
early_write, tick 1, held = true
early_write, tick 7, held = true
quiet_history, tick 0, held = false
quiet_history, tick 1, held = false
Verified 2 cases
```

Changing the set link to a same-tick read moved the first true result to
tick 0. Changing the compiled tick 1 expectation to false exited 2 with
`case early_write: tick 1, port held: expected False, observed True`.
Artifact version 99 and schedule version 99 both exited 2 and identified
the unsupported version. Building over an existing file exited 2 and
preserved its bytes.

A separate two-output case confirmed declaration order after JSON object keys
were sorted. Its two-tick link read `1/3`, `1/3`, then `9/2` after the
source descriptor was removed. The legacy scalar script emitted its usual
JSON and JavaScript. Node 22.17.1 replayed both nine-tick latch cases with
zero error, and the legacy fly bundle script still built the example board.
The next step is to route that trained bundle and its reference replay
through the public commands.
