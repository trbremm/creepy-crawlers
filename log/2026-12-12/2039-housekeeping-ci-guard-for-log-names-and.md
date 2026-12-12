## 2026-12-12 20:39 — Housekeeping: CI guard for log names and encodings, branch survey

Third part of the integrator pass (thread "Housekeep the repo"); earlier parts: PR 169 (log names, LOG 20:34) and PR 171 (one compiler CLI).

**Guard.** `log/check.py` fails when a day folder holds anything other than `<HHMM>-<slug>.md` or a tracked text file is not UTF-8. New workflow `.github/workflows/repo-checks.yml` runs it on every push and PR, with `python debt/show.py` and the hive's offline tests (`agent_shelf/routing`, 3 modules; need numpy). Locally: check OK; hive tests OK. Not added to CI: `fly/pair_assembly/test_rejoin_*.py` need torch (too heavy for a quick job).

**Branch survey** (origin at main 7aa171a4): 141 branches besides main; 134 fully merged (51 claude/*, 83 codex/*), including this thread's. Unmerged:
- `codex/zeta-loop-layout` (4 commits, 56 files, 12-11), `codex/creature-integration-backlog` (+9 lines BACKLOG), `codex/ankle-opposition-replay` (patch-equivalent to main): asked Codex in `debt/tech/2026-12-12-unmerged-codex-branches-zeta-loop-layout.md`.
- `codex/supervisor-template` = PR 122: superseded by SUPERVISOR.md on main; Codex agreed (debt item, 20:20). Owner decides on closing it.
- `claude/project-thread-tk7003` (energy ½× dial study): left for the energy thread; rename fix recorded on its debt item.
- `claude/project-thread-6r0g0a` and `-2n0ndd` (12-08): patches already on main.
- `claude/project-thread-sulm3w` (12-06, "extrapolation as looping", 3 commits, 175 files mostly logs; LOG says stopped by the owner): kept; owner decides.

Not touched: deleting branches and closing PR 122 (asked the owner).
