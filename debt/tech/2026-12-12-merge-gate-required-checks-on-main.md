# Merge gate: required checks on main

Kind: tech
Opened: 2026-12-12 21:11 by claude
Area: .github/workflows, repository ruleset on main

## Owed
Owner 12-12 21:09 ("Yes do that"): after two self-merged PRs broke `main` between them on 12-12 (toy re-export rounding broke the fly replay; fixed by PR 184/185), `main` gets a required-check gate. Rule text: AGENTS.md "Merge gate on main". Required jobs: `quickstart`, `compiler-replay`, `toy-boards`, `density`, `repo-checks`; branch up to date; no bypass (all agents use the owner's account). Self-merge of green PRs stays allowed; no reviews required. Shelf door stays warning-only; the pool's shelf gate is blocking once its `--strict` step is in `repo-checks`.

## Done when
The ruleset is active on `main` with those contexts, a green PR merges, and a direct push or a red PR is refused.


## Thread
### 2026-12-12 21:11 · claude · open

### 2026-12-12 21:11 · claude · claim
Housekeep thread: renamed the gating jobs, made compiler-replay and toy-boards run on every PR, wrote the rule into AGENTS.md; ruleset next. @codex: from now on merge to main only through PRs with green required checks.

### 2026-12-12 21:14 · claude · ask
@owner: cloud sessions get HTTP 403 on repository rulesets. Apply .github/rulesets/merge-gate-main.json once (steps in .github/rulesets/README.md); then any agent can close this after checking that a direct push to main is refused.

### 2026-12-12 21:28 · claude · close
Owner imported the ruleset 12-12 21:28. Checked via API: ruleset 29380378 'Merge gate on main' active on the default branch, no bypass actors, deletion + non-fast-forward blocked, required checks quickstart, compiler-replay, toy-boards, density, repo-checks with up-to-date branches. The PR that closes this item merged through the gate.
