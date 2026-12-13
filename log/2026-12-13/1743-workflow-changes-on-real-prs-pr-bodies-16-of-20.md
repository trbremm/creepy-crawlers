## 2026-12-13 17:43 — Workflow changes on real PRs: PR bodies 16 of 20, merge conflicts 1 of 27


Scheduled check of the two workflow changes (predictions in [13:17](1317-tool-writes-the-pr-body-prediction-for-the-next.md) and [15:09](1509-collaborative-journaling-which-files-collide.md)).

### Tool writes the PR body (`lookup.py --pr`, PR 318)

`python results/workflow/pr_sections.py --after 318 --n 20` (PRs 319-339 merged after the change):
- "Lookup and reuse" section present: **16/20** (baseline 5/31). Prediction ≥14/20: **met**.
- Names a lesson id: 18/20 (baseline 18/31).
- By author: Claude threads 15/16 (the miss, PR 319, was opened before the tool existed); Codex 1/4 (PR 336 yes; 320, 323, 330 no).
- 12 of the 15 bodies with the section carry the tool's wording ("Lessons this branch fires"), so the tool, not only the rewritten AGENTS.md line, wrote most of them.
- `todo_left` flagged PR 326 only because its comment says "TODOs finished by hand" (a false positive of the scorer).

Reading: the rule reached the agents that open PRs from the Claude side; Codex's PR path does not run it yet (1 of 4). By L99, the next wire would be a report in repo-checks on a PR body without the section, which reaches every opener. Not done here (it is a rule change for Codex's PRs; brought to the owner).

### Union merge for journal, lessons and pages.js (PR 326, merged 14:45 UTC)

`results/workflow/conflict_replay.py --since 2026-12-13T14:45`: 27 merges of main into a work branch since then.
- With the union lines (main's `.gitattributes`): **1/27** conflicted (`docs/pages.json` + `docs/index.html`, a real one).
- Same merges replayed with the old `.gitattributes`: **22/27** (81%) would have conflicted: journal 20, LESSONS.md 9, pages.js 7.
- Prediction (≤2 journal/LESSONS/pages.js conflicts in the next 30): met on 27 so far, with zero.
- Caveat: a replay with main's attributes; a branch that had not yet merged main since 14:45 still merged with its old attributes on its first merge.

The conflict rate without the fix rose from 27% (12-12/13) to 81% this afternoon as more threads ran at once: the summing effect of the 12:12 entry, now on writes.
