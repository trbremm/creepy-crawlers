## 2026-12-14 03:11 — Housekeeping: which upkeep actually costs the next worker

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L08 (you changed decide/check_food_attention.cjs) One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks.
  reflex L72 (you changed decide/check_food_attention.cjs) Choosing among near-equal options needs a summary that reaches every option: local inhibition kept several on (≥97% of 28,800 trials); a ring-wide mean picked a 2%-taller bump 1.00
  reflex L102 (you changed added line matches ~induction|in-context|attention) A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 02:44 CET: `RESEARCH: Project house keeping`. Research manager claude:teflns, who also did the coordinator's and Treasurer's parts (one agent, no advisers; said here because the three judgments are not independent). Lookup: L38 and L41 fired and are used below; L33 and L36 for the verdicts.

## Question and prediction
Tidiness is not the question. The question is which upkeep items change what the next worker does or believes. Prediction, written after the branch and duplicate counts but before the rest: the costly items are the ones a worker meets without looking (a full lessons file, a check that never runs, a merge that cannot land); the visible clutter (264 branches, duplicate result files) costs nothing. Rival: the 56 waiting leads are the real cost, because later work builds on them unverified. What would change my mind: a clutter item that broke a run, or a lead that fails on rerun.

## Measured
- **Branches**: 264 remote. 201 have only merged pull requests (their work is on main). 6 have an open PR. 3 hold a closed, unmerged PR (one is PR 366, superseded by 371 and closed today). 54 never had a PR: about 43 are Codex branches from 12-11/12-12 with a history unrelated to today's main, which ancestry cannot check; about 10 are from the last day. Of those, three look left behind and hold work main lacks: `codex/hive-schools-97-101` (46 files, the first genome-writer schools), `codex/hive-raw-reader-111`, `codex/sandbox-blind-assembly`.
- **Tree**: 17,998 files, 1.32 GB checked out; `walk/` 519 MB, `volumes/` 275 MB, `biped/` 118 MB. Byte-identical duplicates over 20 KB: 31 groups, 59 MB (result files saved twice under two time stamps; gifs both in `walk/results` and `docs/media`).
- **Lessons**: 80 of 80. Since it filled, 14 lessons were retired by merging into another line, and at least 6 results of the last day name the cap as the reason their lesson shares a line or was not added (designed pillbug, grown pillbug, whole Frankenbolt, bestiary genomes, grown bodies, the integrator pass); active lines average 397 of the 420 characters allowed. In the logs and debt notes of 12-13/14, 8 active lessons are never cited outside the automatic reflex comments (L16, L18, L21, L30, L31, L37, L48, L153) and 17 once; L34 is cited 31 times.
- **Checks**: after PR 391, the 15 browser page checks and one torch replay still ran nowhere. `agent_shelf/emergence/test_paths.py` differs from its stored endpoints by 3.9e-7 (float32, another torch build). `decide/check_food_attention.cjs` has been broken since the site shell arrived on 12-13: it loads every script of the page into Node and `style/site.js` needs a document.
- **Leads**: 56 without a verdict. 18 have a rerun that is seconds of Node or numpy; run from their recorded commands, 16 reproduce. The two that did not are tooling: the listening-tree check above, and `python -m vernier.grow`, which refuses to overwrite its own result file (correct by the never-overwrite rule, but then it is not a replay).
- **Merge gate**: PR 391 passed all five checks three times and was out of date each time. One round is about 9 minutes (compiler-replay), and main took a merge every 9 to 15 minutes tonight. It landed on the fourth round. GitHub also reports journal and lessons conflicts that a local merge resolves by keeping both sides.
- **Debt**: no claim is older than 48 hours; nothing to take over.

## Result against the prediction
Held: every item that cost work was invisible until met. The lessons cap changed what at least 6 results did with their lesson, the unrun checks hid one broken replay and one non-portable one, and the merge gate cost three rounds. The branches and duplicates broke nothing. The rival is not supported by these 18 leads (none failed on its numbers), but only reruns were checked, not seeds or controls, so it is not refuted either. Not predicted: the only branches that matter are the three with no PR, because they hold the start of the language-to-genome line and nobody can see them from main.

## Done in this PR
- `test_paths` compares endpoints to 1e-5 and runs in `toy-boards`; `check_food_attention.cjs` skips the site shell and runs in `repo-checks`.
- `.github/workflows/page-checks.yml`: the 15 page checks, nightly and on demand, not required (owner's decision of 02:39).
- Verdicts: fringe life (#54) verified (byte-identical; 261, 299, 285); ribbon head verified for its one checkpoint (42/42; controls 4/42 each).
- PR 366 closed; PR 365 brought up to date for merging (owner asked for both at 02:39).

## Treasurer and decision
About 80 minutes elapsed, most of it waiting on CI; compute under 5 CPU minutes; no token meter. Advice taken: stop rerunning leads once two more verdicts were written, because reruns no longer separated the two explanations. Decision: consolidate. Left for the owner because they change a rule or delete things: the lessons cap, deleting the 201 merged branches, the duplicate result files, and whether the three left-behind Codex branches get pull requests.

## Next
A verifier pass on the 14 leads whose reruns reproduced (controls and seeds, not reruns). The first page-checks run will say which toy pages still do what their logs claim.
