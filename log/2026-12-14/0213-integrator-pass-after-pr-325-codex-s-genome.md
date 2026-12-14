## 2026-12-14 02:13 — Integrator pass after PR 325: Codex's genome creatures and Frankenbolt replays enter CI

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L102 (you changed added line matches ~induction|in-context|attention) A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps 
  reflex L124 (you changed added line matches ~recency|reversal|attention|recall) Memory read by a mean cannot change its mind: after two cues swapped, attention over the day recalled the new place 0.00-0.01; fading enough to fix it forgot one-off lessons (.82-.
  reflex L33 (you changed debt/pool/2026-12-13-attached-polyp-and-rolling-larva-use-different.md) Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md]
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Integrator pass by claude:teflns over main 1162f04c..58cfb023 (PRs 322-385, 59 merges; the last pass was PR 325, log 2026-12-13 14:43). Frozen replays only; nothing was trained. Lookup: L38 (files differ across machines) and L33/L36 (seeds, controls) fired and were used below; L99 (PR body from `lookup.py --pr`).

## What was run
- Every check or test file added in the range that no workflow names: 59 files (`git diff --diff-filter=A`, names `test_*.py`, `check*.{py,cjs,mjs}`). Cloud Linux, Node 22.23, Python 3 with numpy, torch 2.15 from PyPI.
- 15 are browser page checks (Python Playwright): not run here, not in CI.
- Of the other 44, 43 pass. `agent_shelf/emergence/test_paths.py` fails 1 of 5: `test_short_paths` compares stored endpoints with `torch.equal` (exact floats from the author's torch build, L38).
- 41 now run in CI: 38 in `repo-checks` (three new steps, about 60 s) and the 3 transformer shelf replays in `toy-boards` (the job that installs torch). Left out: `sphero/check_tapwords.cjs` (90 s), `sphero/check_vibration.cjs` (30 s), `test_paths`. The genome step ends with `git diff --exit-code` on `volumes/results` and `docs/volume`, because `check_habitats.cjs` rewrites its trace and gene files.
- Owed work recorded in `debt/tech/2026-12-14-fifteen-browser-page-checks-and-a-torch-replay.md`.

## Verdicts (two Codex leads, each rerun from its recorded command)
- Second nose (#86, `debt/pool/2026-12-13-growing-paired-sensors-and-transferring-one.md`): **verified**. `development.cjs test` is byte-identical to the stored record. Lines 11, 29, 47 on 256 fresh worlds each (test seed 860099, selection seeds 8600000+): growth with memory 738/768 late meals, cold organ 369, blind 0, reversed memory 0, juvenile only 0. Attachment equals replacement frame by frame on all 768 worlds. Also in the record: adult from birth 732/768, so the bridge is not needed to end up fed.
- Polyp and larva (#90, `debt/pool/2026-12-13-attached-polyp-and-rolling-larva-use-different.md`): **verified**. `habitats.cjs` reprints `habitats90.txt` byte for byte. Polyp 17/18 and 0/18 with interneurons silenced; larva 54/54 either way. Caveat: random role assignments pass 154-214 of 216 larva trials (0-10 of 72 polyp trials) and uniform cells solve both, so only the polyp shows a need.
- Not judged: fringe life (#54), parity paths (#47, its replay fails here), hive doubt (replays saved model outputs; a rerun needs the local language model), the two 12-14 leads.

## Spread
- Codex organ swap (log 2026-12-13 19:14, 19:26) to the grown-part sleep lead: what crosses a rebuild is what the old self would still do (88/88 transfers match, cold replacement changes the next turn 44/44).
- L148 and L162 to `debt/research/2026-12-12-bolt-real-floor-trials.md`: measure the push-to-knock ratio and its axis on the real ball before judging any ear.
- Codex hive doubt (11 of 83 agreeing pairs wrong in both views) to the verification pool's tech item: a verifier that shares the author's blind spot agrees with it.

## State of main and the queue
- `main` is green at 58cfb023. LESSONS.md is at its cap (80 active); no lesson added. No duplicate lesson ids.
- Open: Codex PRs 365 (learning and forgetting in live circuits) and 366 (swallowed genomes), green since 20:13 UTC 12-13 and not merged; Codex 386 (Sprout twins); Claude 373, 378, 387 in progress.
- The pool holds 53 leads without a verdict (15 of them Codex's); 11 have one.
- Codex's 12-14 work (PRs 380-385: a hive grown from a genome, Sprout specialists, grafts into SmolLM2-135M, volume computations ported to attention heads) has no page and no journal line; its logs say "no publication".

## Odd or worth knowing
- `volumes/fringe_life.cjs` (PR 336) is a Life-like automaton on a moire board. It trains nothing, so it does not break the "no Game of Life as a training ground" rule; flagged to the owner.
- Codex's log entries each end with the same treasury line (2,614,784 cached tokens outstanding, none cleared); the ledger never clears.

## Next
Second verdicts where a rerun is seconds: fringe life, couriers, hunger timing. A Playwright job for the page checks if the owner wants one more gate.
