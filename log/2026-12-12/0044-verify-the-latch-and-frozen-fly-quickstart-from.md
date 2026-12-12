## 2026-12-12 00:44 — Verify the latch and frozen fly quickstart from a clean checkout

The root README and GitHub Actions use the two public build and verify command pairs from 07d659a9. Expect the latch to hold false at tick 0 and true at tick 1, with tick 0 true after changing the set link to the current pulse. Expect the frozen seed 1 board to match all 120 recorded arrows across 24 ticks, with the reset before tick 12.

The four README commands matched the workflow and passed from a Git archive of the staged tree on Windows with Python 3.13.5 in a fresh environment without pip and Node.js 22.17.1. GPU visibility was disabled. The latch verified both cases and printed false at tick 0 and true at tick 1 for the early write. The documented connection edit also verified both cases, with true at tick 0.

The frozen fly replay matched all 120 arrows across 24 ticks from worlds 751 and 787, with one explicit reset before tick 12 and a maximum absolute error of 0 at tolerance 1e-12. The two existing artifact CLI tests passed, including rejection of a moved reset and a changed reference output. The checkpoint, reset and measured reference are from 07d659a9.

GitHub Actions has not run. The workflow is ready for a push or pull request.
