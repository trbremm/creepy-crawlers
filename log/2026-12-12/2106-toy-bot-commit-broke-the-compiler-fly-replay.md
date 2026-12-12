## 2026-12-12 21:06 — Toy bot commit broke the compiler fly replay; exports pinned


Follows [the fly toy pipeline](2057-fly-toy-runs-its-compiled-board-18-of-18.md) (PR 179). Reported by the threads "Direct the volume compiler" and "Direct the IR improvements".

**What broke.** After PR 179 merged, `toys.yml` on main re-ran `fly/export_field.py` on a GitHub runner and the bot commit 351d659 rewrote `docs/fly/fly_field.js` (and the bundle): float32 weights moved by up to 1e-6 (seed 1, 1×). The compiler reads the fly adder from that file, so its pinned fly replay failed (test_artifacts: lean off by ~2.5e-9 at tol 1e-10; quickstart: weight identity ce4c04cf… vs bd62c326…). The PR's own run of the same check had reproduced the bytes, so the export depends on the runner's CPU, not only on torch. Bot pushes trigger no workflows, so the compiler CI stayed green on main. The compiler thread found the same 3e-7 drift re-exporting the relay on another torch build.

My earlier claim "the export is byte-reproducible" rested on two machines (Windows, this container); a third disagreed. Wrong generalisation from n = 2.

**Fix (this PR).** Restored `docs/fly/fly_field.js` and `docs/fly/compiled/flight.js` to 351d659^. `volumes/toys.py` re-runs an exporter only when a source's SHA-256 differs from what the committed bundle records (checked: appending a line to export_field.py triggers it; unchanged sources compile from the committed export). `toys.yml` no longer commits (contents: read); a stale bundle is a red check fixed in a PR, where the compiler CI also runs. `python -m volumes.toys check` unchanged; `python -S -m unittest volumes.test_artifacts volumes.test_mixed` OK.

**Still open.** When a checkpoint really changes, the new export will differ by machine; the compiler's fly replay reference must be regenerated in the same PR (debt item on the compiler reading toy exports).
