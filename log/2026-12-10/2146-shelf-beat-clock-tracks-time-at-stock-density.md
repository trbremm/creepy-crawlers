## 2026-12-10 21:46 — Shelf beat clock tracks time at stock density

[Fixed protocol](2144-pre-run-beat-clock-from-two-seamed-shelf-rings.md). Cloud command: `/workspace/work/motor-venv/bin/python memory/beat_clock_probe.py`. The two-component readout uses both rings' current spatial projections. Time indices appear in fitting, evaluation, and trace labels; the online beat decoder is a dot/cross readout.

| Density | Full timing pass | Unequal beat separates eligible aliases | Equal pair separates eligible aliases |
|---|---:|---:|---:|
| ½× | 0/18 | 2256/2548 | 1937/2714 |
| 1× | 18/18 | 5760/5760 | 0/5760 |
| 2× | 0/18 | 3326/3388 | 50/3791 |
| 3× | 8/18 | 3426/3457 | 51/4070 |

At 1× three frozen relays produced measured beat periods of 82.07–90.99 ticks, while exact periodic phasors gave 84. On nominal stock geometry the layout-seed repetitions use identical point geometry. With aligned starts, median modulo elapsed error was 2.25 ticks; with a two-tick offset it grew to 11.97 ticks. Both groups still passed the fixed π/3 timing bar. A simple phase calculation predicts approximately 2 × (84/14) = 12 ticks of apparent beat-time shift. This is a startup sensitivity, not a phase-locked clock. The 1× single ring separated 114 of 5760 eligible aliases using the matched phase-distance threshold.

At altered densities, alias separation alone is misleading: layout drift also separates the same-period controls, particularly at half density. Some beat-frequency fits are far from nominal (including periods of 2.84 and 292.41 ticks); these are failed clock fits, not useful longer clocks. Only 26/72 shelf cases passed overall. Start mismatch lowered precision even though a few altered-density cases happened to pass when shifted.

[Raw results](../../memory/results/beat_clock_20261210T204506120274Z.json), SHA-256 `f8f10f883c791c57fec75125b4aa836ba1eddc22bd02e69f84e1b9b9af313686`. Checked 72 unique configurations, analytic ideal and equal controls, and three exact independent shelf replays. The memory toy reads back one stored stock-density case with each offset.

**Next structural question.** A concentration-like leaky variable could gate the strength of the join or transient synchronization, with a bounded Hill response as one candidate. Test it separately from the free-running baseline. Persistent coupling that synchronizes the frequencies would erase the beat; a transient alignment gate has a different predicted effect.
