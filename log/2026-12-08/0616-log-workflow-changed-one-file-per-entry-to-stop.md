## 2026-12-08 06:16 — Log workflow changed: one file per entry, to stop merge conflicts

**Owner:** "We need to improve our log workflow to minimize conflicts". Threads on Roland, FP-WORKSTN-007, the cloud and the laptop all appended to the end of `LOG.md` and kept colliding on merge; the 12-07 rotation did not help, because parallel branches still appended to the same file.

**New rule: one file per entry.** `python log/new.py "Title"` creates `log/<day>/<HHMM>-<slug>.md` with the usual `## <day> <HH:MM> — <title>` heading (Europe/Amsterdam clock) and prints the path. Two sessions never write the same file, so the log cannot conflict on merge. There is no shared index to keep in step: the day folder sorts by time, and `python log/show.py [<day>]` prints the index or one day in order.

**Code changes:**
- `log/new.py` (new): starts an entry file.
- `log/show.py` (new): reads the log in order across all three places (`log/<day>.md`, `log/<day>/`, legacy `LOG.md`). Prints only; nothing generated is committed.
- `log/rotate.py`: no longer appends to daily files or rebuilds an index in `LOG.md`. It splits legacy `LOG.md` entries of finished days into `log/<day added>/` entry files and writes a fixed header, so the same rotation on two branches makes identical changes. Checked on a copy: moving today's 8 entries as if it were 12-09 gave 8 files, "check: no line lost".
- `LOG.md`: header replaced by a fixed pointer to the new layout. Today's 8 entries stay where they are; tomorrow's rotation moves them into `log/2026-12-08/`.
- `.gitattributes` (new): `LOG.md merge=union`, so legacy appends from threads that started before this change merge without conflict in a local `git merge`. GitHub's merge button ignores this, but the PRs there only conflict if two branches append to `LOG.md`, which the new rule stops.
- `CLAUDE.md`, `ROADMAP.md`, `PARTS.md`: the lab-notebook rules and pointers now describe the new layout.

**History is untouched:** `log/2026-11-30.md` … `log/2026-12-07.md`, `LOG_arena.md`, `LOG_tentacle.md`, `REVIEW.md`, `review/`.

**Backward-compatible:** a thread still appending to `LOG.md` keeps working; its entries show up in `log/show.py` and are moved by the next rotation.

**Known wrinkle:** entry times were mixed before (some cloud entries in UTC, most in Amsterdam time). `log/new.py` always stamps Amsterdam time from now on.
