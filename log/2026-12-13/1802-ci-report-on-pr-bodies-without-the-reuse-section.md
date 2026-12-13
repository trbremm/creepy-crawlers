## 2026-12-13 18:02 — CI report on PR bodies without the reuse section

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L53 (you changed added line matches ~missing|overdue|deadline) Silence is evidence only over a window the sense covered: one hidden onset sample turns "missed" into "unknown"; a deadline learned from 32 gaps false-alarmed 11/246 (256 gaps: 0).
  reflex L38 (you changed .github/workflows/repo-checks.yml) Generated files differ across machines: float32 exports move ~1e-6 between torch builds (broke the fly replay); CRLF made five boards look stale (retired L39). **Do:** pin exports 
  reflex L41 (you changed .github/workflows/repo-checks.yml) `main` moves fast; most conflicts on merging it are appends (65/70: journal, LESSONS.md, generated files). **Do:** merge `main` in, keep both sides, take ids from `lookup.py -next
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-13 18:02: "Add the ci report" (after [17:43](1743-workflow-changes-on-real-prs-pr-bodies-16-of-20.md): the PR-body tool reached Claude threads 15/16 but Codex 1/4; every PR passes through CI, so a report there reaches every opener, L99).

Change: `lookup.py --pr-report EVENT.json` warns (GitHub annotation, never fails the job) when the PR body has no "## Lookup and reuse" section, an empty one, or only TODO lines; new step in `repo-checks` on pull_request events; tests in `test_lookup.py`; one sentence in AGENTS.md.

Replay on past bodies: flags PRs 320, 323, 330 (the three Codex misses of the 20 scored), passes 336, 337, 326.

Prediction: on the next 10 Codex PRs, the section appears in ≥6 (was 1/4). It is a report, not a gate: a PR still merges without it. If Codex PRs stay below 3/10, the report is not read at the act either, and the remaining wire is making it a failing check (a gate change, the owner's call). Score: `python results/workflow/pr_sections.py --after <this PR> --n 40` and filter `codex/` branches.
