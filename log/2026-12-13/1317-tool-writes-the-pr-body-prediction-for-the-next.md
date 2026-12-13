## 2026-12-13 13:17 — Tool writes the PR body: prediction for the next 20 PRs

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L99 A workflow rule holds where it is wired to the act it guards, not where it is written: log entries made by `log/new.py` (which pastes the lessons in) named a lesson 12/14 times, hand-written ones 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-13 13:15 (decision card, follow-up to [12:12](1212-workflow-as-a-volume-rules-hold-where-they-sit.md)): "Tool writes the PR body". This puts the reuse rule at the act of opening a PR (L99), instead of in a template agents never see.

Change:
- `lookup.py --pr [base]` (new): prints the PR body with the template's four headings, filled from the branch since its merge base with `base`: the log entries added, every lesson the branch fires (each with a `TODO checked / not relevant because ...` to finish), new LESSONS.md lines, journal and pages touched. Test in `test_lookup.py` (headings match the template).
- AGENTS.md "Before you build" item 2: open every PR with that body. The template gets a one-line pointer for humans.
- `results/workflow/pr_sections.py --after N`: scores merged PRs (section present, filled without TODO left, names a lesson).

Baseline: PRs 283-305: 3/21 had "Lookup and reuse", 10/21 named a lesson. PRs 306-316 (measured now): 2/10 and 8/10. Pooled: 5/31 (16%) section, 18/31 (58%) lesson.

Prediction, judged on the 20 PRs merged after this one (`python results/workflow/pr_sections.py --after <this PR> --n 20`):
- Section present in ≥14/20 (70%) if agents read AGENTS.md at the moment they open a PR. If it stays under 8/20, the rule still sits in prose (agents open PRs without rereading AGENTS.md), and the next step is to wire it into the act itself (a repo-checks report on a PR body without the sections), not to write more prose.
- Filled without TODO left: about half of those with the section. Lesson named: ≥80%.
- What would change my mind about L99: section use rises without the tool being run (then prose was enough once rewritten).
