## 2026-12-12 21:11 — Merge gate on main: required checks for every PR

Owner's go 12-12 21:09 (thread "Housekeep the repo"). Debt item: `debt/tech/2026-12-12-merge-gate-required-checks-on-main.md`.

Why: on 12-12 about 20 PRs were self-merged; the toys pipeline (PR 179) re-exported the fly's weights on the CI machine, 1e-6 rounding broke the compiler's fly replay, and every PR was red until PR 184. Its own commits had not triggered the other workflows, so `main` looked green while broken (PR 185 stopped CI commits).

Change:
- Gating jobs get stable names: `quickstart`, `compiler-replay` (volumes.yml), `toy-boards` (toys.yml), `density`, `repo-checks`.
- `compiler-replay` and `toy-boards` now run on every pull request (path filters kept for pushes). A required check that does not run on a PR would leave it pending forever.
- AGENTS.md "Merge gate on main" + CLAUDE.md pointer: PR only, self-merge when green, merge `main` in when out of date, never skip a red check.
- Ruleset on `main`: see the next entry or the debt item for whether it could be set from the cloud session.

**Ruleset (21:20).** Creating it from this cloud session fails (HTTP 403 from the GitHub proxy, as with branch deletion), so it is written as `.github/rulesets/merge-gate-main.json` with apply steps in `.github/rulesets/README.md` for the owner. PR 187's run had all five named jobs green (quickstart, compiler-replay, toy-boards, density, repo-checks, which now includes `pool.py check --strict`). Until the owner applies it, the gate is only a written rule.

**Active (21:28).** The owner imported the ruleset in the browser. API check: ruleset 29380378 active on main, no bypass, the five required checks, strict up-to-date. The 12-12 'No force push' ruleset (29364597) stays disabled; the new one also blocks force pushes and deletion of main.
