## 2026-12-13 10:16 — Lessons index and one lookup so agents reuse what the project learned

Owner 2026-12-13 10:10: "house keep how knowledge is collected and reused ... agents frequently ignoring learned lessons and reuse opportunities". Housekeeping, no experiment. Session claude:01k17o, branch claude/project-thread-01k17o.

**Audit: where knowledge lived.** Lessons were spread over 885 log entries (6 MB), SCHOOLS.md (64 KB: worked examples, a "Failures that teach" table, "When the question changes"), CLAUDE.md key findings, PARTS.md datasheets (59 KB), the shelf index (`python -m volumes.shelves`, 374 part records), debt/ and the pool, and private chat memory notes that Codex cannot read. A capability search existed (`volumes.shelves --find`) but covered parts only, and nothing put a lesson in front of an agent at the moment of decision; every role doc said "check PARTS.md and prior logs", which nobody can do across 6 MB.

Recent cases where a lesson was relearned or missed:
- Biped shelf adders: diagnosed as failing on cancellation (12-12 22:04), then jitter schools, an opposition adder and gain schools were built on that diagnosis; the cause was inputs 5-25x below the schooled range (LOG 2026-12-13 03:39). The range was on the datasheet. Four PRs (243, 255, 272, 275) followed.
- Vision: local medulla tests loaded lamina glam_s2 while training used glam_bp (LOG 2026-12-13 04:50); the "medullas are schooled on glam_s2 only" gotcha was known.
- Pool: a lead ticked "3 seeds" and "fresh worlds" on a one-start result (debt/pool/2026-12-13-a-second-lamp-can-take-over-pursuit-by.md).
- Exports regenerated in CI broke the fly replay (LOG 2026-12-12 21:06) after a two-machine "byte-reproducible" claim.
- Hardest-first carried for the toddler but not the tap ear; the refinement ("each kind of difficulty") lived only in a chat memory note.

**Change.**
- `LESSONS.md` (new): 41 lessons, one line each with **Do:** and an evidence link, grouped by topic (reuse and assembly, schools, density, senses, evidence, compiler/CI). Capped at 80 active; wrong or superseded lessons move to Retired with `wrong:`/`→ Lnn`, never deleted. Seeded from SCHOOLS.md failures, CLAUDE.md findings, logs 12-09 to 12-13 and the project's memory notes (every lesson points at a repo file, so Codex sees the same).
- `lookup.py` (new, standard library only): `python lookup.py <words>` searches lessons, shelf jobs (via volumes.shelves), PARTS.md, SCHOOLS.md, pool and debt items, and log titles in one go (0.2 s). `--lessons`, `--check` (CI: format, unique ids, evidence links exist, 420-character lines, cap), `--harvest` (recent log sentences that sound like lessons and are not cited yet).
- Decision-time hooks: `log/new.py` writes the closest lessons and shelf jobs for the title as an HTML comment at the top of the new entry (and prints them); `debt/pool.py submit` prints them. The pool template now says "Tick only what the Claim's own numbers show (L34)".
- Wiring: AGENTS.md "Before you build: look up, then say what you reused" (three steps: look up, say what it suggested, leave a lesson); pointers in CLAUDE.md, DIRECTOR, SUPERVISOR (brief + handoff field), RESEARCHER, REVIEWER, CODE_INTEGRATOR (harvest at close), DEVELOP_VOLUMES, SCHOOLS checklist and "When the question changes"; new `.github/pull_request_template.md` with "Lookup and reuse" and "Lesson for the next worker".
- CI: repo-checks runs `python lookup.py --check` and `python -m unittest test_lookup` (5 tests).
- Site: journal line, a paragraph on docs/method (#lessons).

**Checks.** `python lookup.py --check`: 41 active, 0 errors. `test_lookup` 5/5. `log/check.py`, `debt/pool.py check --strict`, `docs/tools/site.py check` pass. Example: `python lookup.py half density leg` returns L26 (loss inside the leg's slices), L22 (DAgger never helped), L25, L27, L28, the leg shelf job (1 ready of 34), the open leg pool leads and debt item, and the 12-13 leg entries.

**Not done / open.** Whether agents actually follow it can only be seen in later PRs; the PR template and the prediction-entry line make it checkable by the reviewer. The harvest is manual (integrator closeout), not automatic. LAB.md/lab.py (Codex's local queue) was left as is.

**Addition 10:25 (owner 10:18: "Take inspiration of the project itself! How we are routing cognition").** Lessons became reflexes, the way the creatures route cognition: a cue at a port produces a reaction, wired locally to what it guards, rather than a document someone must remember to read.
- Each lesson carries a cue, `· fires on:` path globs or `~regex` over added code lines (part names, settings); 40 of 41 have one. `python lookup.py --diff [base]` fires the lessons whose cue matches a branch's changes; `log/new.py` and `pool submit` fire them on the files being edited (shown as "reflex Lnn (you changed …)"); repo-checks prints them on every PR (report only). Text cues ignore prose (*.md, docs/, *.html) so a journal line cannot fire a lesson.
- Lookup routes a question by job, the same vocabulary as the shelf catalog. Surprise reopens learning (BOLT's rule): a failed prediction is the moment to run `--harvest`.
- Tests: test_lookup 7/7 (cue parsing, firing on paths and added lines, bad regex refused). Example: a new log entry titled "Retrain field adder fsum input range" gets L03, L04, L02; editing `library/fieldpart.py` fires L04, L25, L40.
