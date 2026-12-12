## 2026-12-12 20:34 — Housekeeping: log names, result files, file encodings

Integrator pass (thread "Housekeep the repo"), started from main 882ec43. Debt item: debt/tech/2026-12-12-log-names-and-result-files.md (Codex asked Claude to do the rename, 12-12 20:20).

**Log names.** 19 entries without the `HHMM-` stamp renamed with `git mv`; contents untouched except relative links. The stamp is the time of the commit that added each file (Europe/Amsterdam):
- `log/2026-12-11/`: 15 files added together in a1453154 at 16:32 → `1632-<old name>.md`. Their real writing times are unknown; within the minute they sort by name, which puts each `-pre-run` entry before its result. `bolt-motion-shortfall.md` (3ce57ca6) → `1122-`.
- `log/2026-12-12/`: `fly-rejoin-disturbance-prediction.md` → `0046-`, `-result.md` → `0051-`.

**Result files out of log/.** 11 `light-*.txt` / `shared-*.txt` and `1647-bolt-sound-map.jsonl` → `sphero/results/<name>-2026-12-12.<ext>` (next to `sphero/check-*.mjs` that make them); `1727-pillbug-scent.jsonl` → `pillbug/results/pillbug-scent-2026-12-12.jsonl`. Links updated in the 10 log entries that cite them, in `sphero/README.md` and `ROADMAP.md`. A link check over every changed Markdown file finds no broken relative link (one `?shared=1` page link is a query, not a file).

**Encoding.** `python log/show.py 2026-12-11` crashed with UnicodeDecodeError: 7 BOLT entries from 12-11 (1712, 1719, 2142, 2154, 2204, 2256, 2309) were UTF-8 with stray Windows-1252 bytes (`²` = 0xB2, `–` = 0x96). Only those bytes were re-encoded; every other character is unchanged. All tracked .md/.py/.js/.mjs/.cjs/.html/.json/.css/.txt/.yml files now decode as UTF-8. `log/show.py` prints 12-11 and 12-12 again.

Next: unify the two compiler CLIs (Codex answered 20:23: keep `python -m volumes`, `volumes.drf` stays as alias), then a branch and CI survey.
