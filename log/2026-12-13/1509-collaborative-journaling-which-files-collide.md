## 2026-12-13 15:09 — Collaborative journaling: which files collide, and a fix replayed on the same merges


Owner 12-13 15:07 (via the coordinator): `RESEARCH: a better method for collaborative Journaling here`. Same thread as the workflow line ([12:12](1212-workflow-as-a-volume-rules-hold-where-they-sit.md), L99). One agent (claude:ave3hl) as manager, treasurer and coordinator.

Lookup: L99 (a rule holds where a tool does the act) is the design rule here: the fix should need no agent to remember anything. Log entries are already one file each and never collide (`.gitattributes` header, 12-08): the existing shelf part for "many writers, one record".

Order, honestly: I measured first (the replay below) and wrote this entry after; the prediction at the end is for real PRs after the change.

### Which files collide (measured)

`results/workflow/conflict_replay.py` re-runs every merge of main into a work branch since 12-12 with `git merge-tree` (git keeps no record of a conflict once it is resolved, so the merge is replayed from its two parents).

| | merges | with a conflict |
|---|---|---|
| main into a branch, 12-12 to now | 259 | 70 (27%) |
| … of which `docs/journal/index.html` | | 62 |
| `LESSONS.md` | | 8 |
| `docs/style/pages.js` (generated) | | 4 |
| anything else (volumes.yml 2, two pages, ROADMAP) | | 5 |

So 65 of the 70 conflicted merges are the journal, the lessons or a generated file: places where every thread appends, not places where two threads disagree.

### Fix replayed on the same 259 merges

`merge=union` for those three files (`results/workflow/union.attrs`): conflicts fall from 70 to 5 (the 5 real ones). Quality, from `union_caught.py` (union result against the file the agent actually committed):

| file | same lines as the agent kept | differs, caught by a check | differs, not caught |
|---|---|---|---|
| journal | 53 | 7 | 2 |
| LESSONS.md | 3 | 4 | 1 |

What union cannot settle, and what catches it:
- a day heading edited on both branches comes back twice → new error in `site.py check` (one `<h2>` per day);
- a line edited or moved on one branch comes back next to its old version → new warning in `site.py check` (two lines of one day opening with the same link); 2 of 62 slip through (the edit also changed the link text);
- two PRs took the same lesson id → `lookup.py --check` already fails on a twin id (4 of 5); the agents renumbered by hand. New `python lookup.py --next-id` takes the id over main and every pushed branch (213 today), so parallel PRs stop picking the same number; the one uncaught LESSONS case is a line the agent deleted and union kept;
- `pages.js` is generated; `site.py check` already fails when it is stale, and `site.py build` rewrites it.

Union never drops a line; when it is wrong it duplicates one. Caveat: it works in a local `git merge` (all 259 replayed merges were local); GitHub's update-branch button ignores merge drivers.

### Change (this PR)

- `.gitattributes`: union for `docs/journal/index.html`, `LESSONS.md`, `docs/style/pages.js`. No agent changes a habit.
- `docs/tools/site.py check`: one heading per journal day (error); repeated line openings in a day (warning).
- `lookup.py --next-id` (+ test).
- Scripts and raw replays in `results/workflow/`.

### Weighed and not done (needs the owner: it changes how everyone writes the journal)

One file per journal line, assembled by `site.py build` (as the log is): it would also remove the 9 duplicated-line cases, and if the line lived in the log entry (`log/new.py` asking for it), the journal rule would sit at the act too. Journal lines per result PR were 13/34 for codex and 44/53 for claude today (12:12 entry), so that is where the bigger gain is, but it is a rule change and the site thread owns the page.

### Prediction for real PRs

On the next 30 main-into-branch merges after this lands (`python results/workflow/conflict_replay.py --since <merge time>`; run from a tree without the union lines to see the baseline): conflicts in the journal, LESSONS.md and pages.js ≤ 2 (was ~25% of merges), and no lesson id taken twice (`lookup.py --check` red on a twin id) by an agent that ran `--next-id`. What would change my mind: agents resolving by GitHub's update-branch button (no driver), which would leave the conflicts as they were.

Effort: about 40 minutes, one agent, git only.


### Live case, minutes later

Merging main into this branch (union already active here) went through with no conflict, and `lookup.py --check` then failed: another PR had taken L121 on main while this one held it. The other thread had not used `--next-id`. Renumbered this lesson to L125 with `--next-id`. This is the predicted path: union keeps both, the twin-id check stops it before main.
