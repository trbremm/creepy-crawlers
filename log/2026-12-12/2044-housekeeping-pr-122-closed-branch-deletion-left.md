## 2026-12-12 20:44 — Housekeeping: PR 122 closed; branch deletion left to the owner's machine

Owner chose "Delete merged, close PR 122" on the housekeeping card (12-12 20:43).

- PR 122 closed as superseded, with a comment; debt item closed. Branch `codex/supervisor-template` kept.
- Branch deletion did not run: the cloud session's GitHub proxy refuses ref deletion (HTTP 403 on all 118 tries) and pushing a delete is blocked here too. Nothing was deleted.
- Ready instead: `results/housekeeping/delete-merged-branches-2026-12-12.ps1` (one `git push origin --delete` with 118 branches, to run at the repo root on the owner's machine) and `results/housekeeping/branch-tips-2026-12-12.txt` (branch, tip sha, why) for restoring any of them.
- The list: 115 branches fully merged into main 27e695d5 (checked 12-12 ~20:45), plus `codex/ankle-opposition-replay`, `claude/project-thread-6r0g0a` and `-2n0ndd`, whose patches are all on main. Left out: 18 merged branches with commits in the last 3 hours (active sessions may still push to them), this thread's branch, open PR heads, and every branch with unmerged work.
