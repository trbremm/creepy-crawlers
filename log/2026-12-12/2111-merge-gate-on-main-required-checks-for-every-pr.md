## 2026-12-12 21:11 — Merge gate on main: required checks for every PR

Owner's go 12-12 21:09 (thread "Housekeep the repo"). Debt item: `debt/tech/2026-12-12-merge-gate-required-checks-on-main.md`.

Why: on 12-12 about 20 PRs were self-merged; the toys pipeline (PR 179) re-exported the fly's weights on the CI machine, 1e-6 rounding broke the compiler's fly replay, and every PR was red until PR 184. Its own commits had not triggered the other workflows, so `main` looked green while broken (PR 185 stopped CI commits).

Change:
- Gating jobs get stable names: `quickstart`, `compiler-replay` (volumes.yml), `toy-boards` (toys.yml), `density`, `repo-checks`.
- `compiler-replay` and `toy-boards` now run on every pull request (path filters kept for pushes). A required check that does not run on a PR would leave it pending forever.
- AGENTS.md "Merge gate on main" + CLAUDE.md pointer: PR only, self-merge when green, merge `main` in when out of date, never skip a red check.
- Ruleset on `main`: see the next entry or the debt item for whether it could be set from the cloud session.
