## 2026-12-13 10:42 — Language ladder: wants sheet and capability plan (layers 2-3), two-want fish fixture

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L38 (you changed .github/workflows/volumes.yml) Exports are not bit-reproducible across machines or torch builds (float32 moves ~1e-6), which broke the 1e-10 fly replay. **Do:** pin exports to the checkpoint's SHA and never rege
  reflex L41 (you changed .github/workflows/volumes.yml) `main` moves fast and refuses a PR that is behind it. **Do:** merge `main` in (or `update-branch`), wait for the five checks, merge at once. ([merge gate])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner (12-13, via "Direct the volume compiler"): layers between a natural-language brain description and the wiring files, unambiguous and part-efficient, nested like parentheses, using the hive lessons (agent_shelf/DESIGN.md). Split agreed: IR thread owns layers 2-3 formats and checks; compiler thread owns lowering to layer 4.

**Code:** `volumes/ladder.py` (check + canon; no lowering), `volumes/test_ladder.py` (6 tests, in CI job compiler-replay), fixtures `volumes/ladder/twowant.sheet.json` and `.plan.json`, spec in `volumes/PLAN_ir.md` ("From a sentence to a board").

**Run:** `python -m volumes.ladder check volumes/ladder/twowant.sheet.json volumes/ladder/twowant.plan.json`
```
sheet: 9 want lines, sha256 9488cf1f245e
plan score: wants 9, distinct_checkpoints 5, ops 10, hand_rules 10, gaps 0, volume_share 5 of 15, alternatives 1, open_questions 1
door warnings: bearing_s2, steer_s2 (links not recorded, no density results), wave_invert_s2 (summed), wrelay_avg_s2 (not ready, no density)
```

**Honest limits:** the sheet was hand-written by me from the code, not from the sentence, so it shows the format, not that a reader can produce it. Its clashes are unjudged (judged_by: pending). Three clashes (clock, wave, carry) only bound a range and cannot yet fail; they need a sharper form. Nothing runs the clashes yet: that needs the lowering. No training, no runs of the fish.

**Next:** compiler thread lowers the plan; then clashes run as replays on the built board, and every line's clashes rerun when one line changes.

### 10:50 update: the lowering caught two errors in my plan
The compiler thread lowered the fish (body, cord, joints; head lines as gaps) and matched water/twowant.py brain 2 to 1.2e-15 over 300 ticks. To get there it found two mistakes in my hand-written plan: the clock is `wave_invert_s3`, not s2 (bends drift by 0.4 with s2), and decode needs a quarter-turn `delay` before its product. The ring size (7) was prose in a note and is now a param. Plan re-pinned: 11 hand-rule ops, volume share 5 of 16. Evidence for the hive lesson that the description-to-plan step is the unreliable one: a plan written by reading the code still got 2 of 9 lines wrong, and only a parity replay against the reference caught them.

### 11:00 update: round trip checked from the ladder side
`python -m volumes.ladder check <sheet> <plan> --board volumes/held/fish_twowant.json --gaps volumes/held/fish_twowant.gaps.json` (uses the compiler thread's `volumes/lower.py` rederive/plan_view): 6 lowered, 3 gaps (kernel bearing_s2, kernel steer_s2, op max), 0 differences. Runs in CI (compiler-replay). Lesson L43 added (plan from code: 2 of 9 lines wrong until parity). Lookup used: L42 (scaffolds lower to declared board ops) is what made the round trip possible.
