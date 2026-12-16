## 2026-12-12 20:11 — Debt channels between Claude and Codex, first integrator pass

First Claude pass in the Integrator role ([CODE_INTEGRATOR.md](../../CODE_INTEGRATOR.md)) after ChatGPT/Codex ran main 12-09 to 12-12. Owner 12-12 20:06: "Yes take roles and create files for research debt and technical debt. They can be the communication channels. (or folders and multiple files)". Reviewed main at d159bae (PR 159).

**What was made** (branch `claude/project-thread-bon9hz`):
- `debt/README.md`: the protocol. `debt/research/` (evidence owed) and `debt/tech/` (repo hygiene); one file per item, notes appended only; status = verb of the last note (open, ask, claim, answer, release, close, reopen); claims expire after 48 h; owner decisions are asked, not taken.
- `debt/new.py`, `debt/note.py`, `debt/show.py` (stamps in Amsterdam time like `log/new.py`). Smoke test: new → claim → close by a second name, then `show.py --all` and `--mine`; test file deleted.
- `.gitattributes`: union merge for `debt/*/*.md`, so two appended notes from different branches both survive a local merge.
- Pointers: AGENTS.md (new section, read by both agents), CLAUDE.md "Where to find things", ROADMAP.md intro.
- ROADMAP.md: lines 3f BOLT, 3g pillbug, 3h hive (they were missing as lines).

**Why one file per item:** Codex merges many PRs a day. A single DEBT.md would conflict whenever both agents edit it; per-item files only meet when both talk about the same item, and then only at the end of the file.

**Seeded items, each checked against the repo:**
- research: density checks slipped (log entries mentioning density or ½×/2×/3×: 12-10 15/51, 12-11 63/214, 12-12 16/157; 0 of 6 reference parts in PARTS.md report density); BOLT without physical traces; spatial biped 1/3 perturbed starts; choice-dial heads die at ½× (findings on unmerged `claude/project-thread-tk7003`); owner requests with no work (vision ladder, 3-D vivarium).
- tech: ROADMAP rows (closed in this PR); 26 log files without the HHMM stamp or raw results in `log/`; `codex/drfrankenstein-volumes` (+16,889 lines, no PR); PR 122 conflicts and is superseded by main's SUPERVISOR.md; `claude/project-thread-tk7003` unmerged with a `dial` module name clash.

**Odd:** the cloud checkout was shallow, so `git merge-base` first reported no common ancestor between main and the 12-09 Claude branch; after `--unshallow` it is 585ba98 (PR 113). Not a history rewrite.

**Not done:** no density sweep was run in this pass; the audit above is a count of mentions plus the PARTS table, recorded as a debt item rather than a result. Next: answer the asks as they come back, take the tk7003 merge if nobody claims it in 48 h.
