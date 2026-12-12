# Floor trials: place the real balls on the twin's ladder

The tap ear (`sphero/tapear.py`, log 2026-12-12 21:35) was schooled in a **twin**: a stationary accelerometer whose report interval, noise, jitter, dropouts, drift, tilt, tap strength and the rocking of the ball after a knock are guesses. Every one of those guesses is a number the real ball can replace. This protocol measures them, says where each ball sits on the ladder from the easy end (d = 0) to the hard end the ear was schooled on (d = 1), and runs the frozen ear on the same recordings. Nothing here drives a motor.

Until these traces exist, every tap-ear result is a twin result.

## What you need

- The SPRK+ and the BOLT, charged, and Sphero Edu closed.
- The hardware environment from [ARRIVAL.md](ARRIVAL.md) (`$spheroPython`, `sphero/hardware.py scan`).
- A table, a soft surface (couch or folded towel), a pencil for knocking, a phone timer. Write down every knock you make as you make it.

Use a new folder per session, for example `sphero/recordings/2026-12-20-bolt/`, and a new file name per recording. Run each recording once per ball (`$ball` = the address of the SPRK+, then of the BOLT).

## The recordings (about 15 minutes per ball)

| # | File | Surface | Interval | Seconds | What to do |
|---|------|---------|----------|---------|------------|
| 1 | `quiet-table-20.jsonl` | table | 20 ms | 20 | Nothing. Do not touch the table. |
| 2 | `quiet-table-100.jsonl` | table | 100 ms | 20 | Nothing. |
| 3 | `single-table-20.jsonl` | table | 20 ms | 30 | After 3 s, one firm knock 20 cm from the ball, then every 5 s: 4 more single knocks. |
| 4 | `pairs-table-20.jsonl` | table | 20 ms | 30 | After 3 s: a quick pair (about 0.3 s apart), wait 5 s, a spaced pair (about 0.8 s), wait 5 s, repeat both. |
| 5 | `pairs-table-100.jsonl` | table | 100 ms | 30 | The same as 4. |
| 6 | `pairs-far-20.jsonl` | table | 20 ms | 30 | The same as 4, knocking 60 cm away and softer. |
| 7 | `quiet-couch-20.jsonl` | couch | 20 ms | 20 | Nothing. |
| 8 | `pairs-couch-20.jsonl` | couch | 20 ms | 30 | The same as 4, knocking the couch 20 cm away. |
| 9 | `nudge-table-20.jsonl` | table | 20 ms | 20 | After 5 s, push the ball gently by hand so it rolls a few cm and settles. No knocks. |

```powershell
& $spheroPython sphero/hardware.py listen --address $ball --interval-ms 20 --seconds 30 --out sphero/recordings/<day>-<ball>/pairs-table-20.jsonl
```

Keep the first second of every recording quiet: the ear measures the ball's own noise there and hears everything else in those units.

## Place each ball on the ladder

```powershell
python sphero/tapear.py place quiet-table-20.jsonl single-table-20.jsonl
python sphero/tapear.py place quiet-table-100.jsonl pairs-table-100.jsonl
python sphero/tapear.py place quiet-couch-20.jsonl pairs-couch-20.jsonl
```

Each prints the measured value and its place `d` on the ladder for: delivered interval, jitter, dropouts, noise floor, drift, tilt, the median tap peak in own-noise units, and how long a knock stays loud (`loud_s_median`: the twin's sharp taps stay loud about 0.07 s, its rocking hard-end taps about 0.25 s). Read it like this:

- **every d between 0 and 1**: the ball is inside what the ear was schooled on;
- **a d above 1**: the real ball is harder than the toddler world on that measure. Widen the ladder there and re-school (the ear has not seen it);
- **a measure that is wrong in kind** (for example knocks that ring for seconds, a noise floor that jumps, an interval that drifts): the twin's model is wrong, not just its numbers. Write it down; that is the most valuable result.

## Run the frozen ears

```powershell
python sphero/tapear.py hear sphero/results/tapear/long/hard_s11.pt pairs-table-20.jsonl
node sphero/arrival.cjs pairs-table-20.jsonl
```

`hear` prints the pulse times and final goal of a frozen hard-schooled ear and, for comparison, the pulse stage of the current detector (`docs/bolt/taps.js`). Compare both with your written knock times. Repeat with `long/hard_s29.pt`, `long/hard_s47.pt`, the range-schooled ears (`long/mix_s*.pt`, best on the twin overall) and a clean-schooled ear (`long/easy_s11.pt`). The real ball's place on the ladder predicts which should win: near d = 0 the clean and range ears, near d = 1 the toddler ear.

Score per recording: knocks heard (a pulse within 0.15 s, or two intervals at 100 ms), pulses with no knock, and whether each pair was called `follow` (quick) or `stop` (spaced).

## Feed the traces back

1. Put the folder under `sphero/recordings/<day>-<ball>/` with a `NOTES.md`: ball, surface, distances, your knock times, anything odd.
2. Open a PR with the recordings and the `place` and `hear` outputs (as `.json` files beside them), and add a note to `debt/research/2026-12-12-bolt-real-floor-trials.md`.
3. The next school uses them two ways: the measured values set the ladder's ends (`EASY`, `HARD` in `sphero/tapear.py`), and the real recordings become a held-out exam that no ear is trained on.

## What this cannot show

Stationary recordings say nothing about hearing while rolling, the motors, grip or direction. The twin's rock, ring and filter shapes are guesses; `place` measures their effect (peak and loud time), not their cause.
