## 2026-12-14 15:14 — Consolidating Pandora search evidence

SPAWN: Consolidate. The notebook recommends steampunk-001 even though
[the original timing](../../pandora/results/steampunk_001.json) exists.
Resolve that gap before tracing child processes or combining unrelated
branches. For repeated searches I expect preparing the catalog to save
time while preserving the ordered choices Einstein supplies to show 8.
Ranking may dominate, or a stale index could change a selection.
Replay one fly search and 16 cycles of six topics, five alternating pairs
including setup. Check all pages and compare indexed and ordinary chat
through a numbered selection. Keep the option for long sessions only
if replies agree and the sustained median falls. Stop there. No meter.

[Fresh timing pairs](../../pandora/results/steampunk_1514.json) from
`python -B -S -m pandora.steampunk_study` on 3,526 entries at 518229e2
with local changes. Ordinary and indexed medians in ms were 1.4924 and
1.6700 for one query, 218.8384 and 65.1224 for 96. The index won all
five sustained pairs. The older 3,477-entry run also favored indexing
over 96 questions (264.02 to 93.87 ms). These are repeated timings on
six topics, with catalog discovery and warmup outside the timer.
Indexed average power at 3.36 times ordinary would erase the estimated
energy advantage at these medians. Neither run measured energy.

`python -B -S -m unittest pandora.test_einstein pandora.test_steampunk`
passed all five tests before and after extending the
[page check](../../pandora/test_steampunk.py) to verify the eighth preview
against the ordered hit on every full page. Fly, tree, router, volume,
check and arm yielded 105, 23, 9, 376, 157 and 7 matches (82 full pages).
For a terminal replay start `python -B -S -m pandora chat` with and
without `--steampunk`. Enter find tree scripts, show 8, find fly scripts
page 2, show 8, quit on separate lines. The two transcripts matched
byte for byte. The first selection opened ribbon/tree/analysis/pair_plain.py.

Keep the existing opt-in and [document it](../../pandora/README.md#repeated-searches-with-steampunk).
Reopen if the catalog changes during a session or measured power changes
the decision. This replay says nothing about search relevance.
