## 2026-12-13 12:12 — Workflow as a volume: rules hold where they sit at the act, not where they are written


Results for the predictions in [12:08](1208-workflow-as-a-volume-design-and-predictions.md). Everything below is measured on `origin/main` at 868110c6 (git history, merged PR bodies via the API, debt/pool files); nothing was trained. One agent (claude:ave3hl) played manager, treasurer and coordinator in sequence. Raw data: `results/workflow/` (route_test.py + route_test.json; the PR-body and log counts are reproduced by the commands quoted here).

### T1 Reading load sums with the workflow's growth (P1 confirmed)

| day (end, main) | CLAUDE.md + AGENTS.md words | branches merged that day |
|---|---|---|
| 12-06 | 1,178 | 2 |
| 12-08 | 2,305 | 11 |
| 12-09 | 2,363 | 25 |
| 12-12 | 4,378 | 67 |
| 12-13 (noon) | 5,294 | 51 |

Plus `python debt/show.py`, read at every session start: 1,279 words (54 open items) today, 0 on 12-08. Start-of-session reading went from ~2,300 to ~6,600 words (2.9x) in five days. Rule text is retired sometimes (CLAUDE.md: 234 lines added, 89 removed over its history) but the total only grows. Like a summing part, every agent's input grows with the number of agents and rules.

### T2 A rule holds where it sits at the act (P2 reframed)

| rule | how it reaches the agent | compliance |
|---|---|---|
| log file names `HHMM-slug.md` | prose + `log/new.py` makes the name, before CI | 613/632 (97%); the 19 misses are files written by hand (no tool) |
| same | after `log/check.py` in CI (12-12 19:39) | 500/500 (100%) |
| name the lessons you reused, in the log entry (PR 282) | entry made by `log/new.py`, which pastes the closest lessons into it | 12/14 (86%) |
| same | entry written without the tool (no prompt in it) | 2/9 (22%) |
| fill "Lookup and reuse" in the PR (PR 282 template) | PR template; but agents open PRs through the API, which **does not apply the template** | 3/21 PRs (14%) have the section; 10/21 (48%) cite any lesson id |
| journal line in the same PR as a result | prose only | PRs adding log entries that also touch `docs/journal/`: claude 13/26 (12-08), 55/57 (12-09), 26/37 (12-12), 44/53 (12-13); codex 28/42 (12-12), 13/34 (12-13) |

The prediction (prose < 50%, checked ≈ 100%) was too crude. The log-name rule was followed 97% while it was only prose, because the tool everyone uses wrote the name. What predicts compliance is whether the rule is wired to the act it guards (a tool output or a check at the moment of writing), not whether CI enforces it. Same rule, same day: 86% with the prompt in the file, 22% without. That is L24's local wiring for the workflow: a rule that every agent must read (summing) is followed less than one that reaches only the agent doing that act (local).

Caveats: observational; agents who use `log/new.py` may also be more careful (selection), n is small (23 entries, 21 PRs, one day), and "touches the journal" counts housekeeping PRs that need no journal line, so it is a lower bound.

### T3 Verification falls behind (P3 confirmed)

38 pool leads (19 on 12-12, 19 on 12-13). 6 have an independent verdict (16%): 2 verified, 4 reframed, 0 failed; 29 sit at `submit`. Verdicts came 0.4-3.1 h after submission when they came. 4 of 6 verdicts crossed models. The striking number is **4 reframed out of 6**: when someone else checks a lead, the claim usually survives but for a different reason than the author gave. Verification is the workflow's most informative step and its scarcest.

### Cheapest proposal tested: a local start-of-session list (proposal A)

Retrospective replay (`python results/workflow/route_test.py`): for every PR merged since 12-12 19:00 (147), compare the full open list with the items whose named files share a file or folder with that PR's changes.

- Load: 36.9 open items per PR on average (full list, items not yet closed or given a verdict at merge time) vs 4.1 local (median 5; 47 PRs had none). About 9x less to read. (A first pass counted closed items too, 49.8 vs 4.9; fixed, and merge times put on the notes' Amsterdam clock.)
- Recall: of 33 acts on an item by someone other than its opener (claims, verdicts, answers, closes), 18 (55%) were on an item the file cue would have shown that PR. The misses are of two kinds: answers addressed to a named agent (6 codex answers on tech items, which need an addressee cue, not a file cue) and verifiers choosing new work (a verifier's PR touches the item's code only after choosing it).
- So file-local routing fits "what touches what I'm doing" and does not replace a way to pick verification work. Asks stay in the local list unconditionally for that reason.

Code: `debt/show.py --near [base]` (new, opt-in; default unchanged): open items whose named files are near the branch's changes, plus every ask. On this branch vs `origin/main~5`: 15 shown, 39 hidden.

### Treasurer's note and decision

Effort: about 15 minutes of wall time, one agent, no compute beyond git. Return: one ruled-out hypothesis (CI is not what makes rules hold), one measured mechanism (rule at the act: 86% vs 22%), one replay of a routing rule (9x less reading, 55% recall), one finding with a cheap fix (the PR template never reaches API-made PRs). Decision: consolidate and bring the rule changes to the owner; do not build more until a few days of PRs exist after a change, because the effect of any change needs fresh PRs, not more analysis of these.

### Proposals for the owner (rule changes; not applied)

1. Wire each prose rule to its act or retire it: e.g. `lookup.py --pr` printing the PR body skeleton with the fired lessons, used when an agent opens a PR (the template never reaches API PRs). Measure section compliance on the next 20 PRs against 3/21.
2. Make `debt/show.py --near` the start-of-session default (full list on demand), plus an addressee cue for `ask`/`answer` notes. Measure: acts per session on items, and pool verdict rate.
3. Cap the always-read instructions the way LESSONS.md caps lessons (for instance at today's 5,300 words): a new rule merges or retires one, or moves into a tool at its act.
4. Route verification as its own job: each session that merges a lead picks one older lead to verify (toddler-first: the smallest real job). Measure verdict rate against today's 16%.

### Compared with Codex's workflow line (read after the measurements above)

Codex applies the principles to what agents *say* to each other (agent_shelf/DESIGN.md: send a pair of situations two readings would answer differently, keep the original sentence beside the interpretation; lab.py: questions keyed by port with retirement evidence; the RESEARCH manager/treasurer roles). Its evidence is controlled fixed-input experiments with small local language models (hive), whose transfer to the real workflow is untested. This line looks at the *structure* (what reaches each agent, where a rule sits) and its evidence is observational, on the real workflow, small n. They agree on one point: a rule or message works when it carries the case that matters at the moment of use. They differ on cost: Codex's line adds roles and guides (the eight role guides now total about 6,100 words, read on demand); this one predicts that added prose is followed only where it is wired to an act (the `RESEARCH:` prefix is such a wire, and was used today, so that design choice is consistent with T2).
