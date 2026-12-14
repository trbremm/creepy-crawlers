# Day one with the real balls

Everything BOLT has done so far happened in a simulator whose body numbers are typed guesses. Day one replaces the guesses that the first loop rests on with numbers the ball measures itself, in about 15 minutes per ball. Rehearse tonight; no robot is needed:

```powershell
python sphero/day_one.py --demo
```

It plays the whole day on a hidden fake ball and ends with a body card and one roll to a mark. Open [Meet a new ball](https://trbremm.github.io/creepy-crawlers/bolt/bodycard.html) for the same thing as a toy.

## Before

- Charge both balls. If Sphero Edu offers a firmware update, take it, then **close Sphero Edu** (one Bluetooth client at a time).
- Set up the environment once ([README](README.md#run-on-a-sprk-or-bolt)): `pip install -r sphero/requirements-hardware.txt`, Node installed.
- A level, hard floor with 60 cm clear ahead and to the left of a start mark (tape on the floor). A tape measure. A pencil for knocking.
- Aim the ball before every push: tail light toward you, so "ahead" is away from you.

## The run

```powershell
python sphero/day_one.py --scan
python sphero/day_one.py --address <address from scan> --name bolt
```

It asks before each step (Enter to go, `s` to skip, `q` to stop) and saves everything in a new folder under `~/BOLT-recordings`.

| Step | What happens | What it measures | You do |
|---|---|---|---|
| 1 quiet | 10 s listening, 20 ms stream | resting noise, real sample timing, dropouts | nothing; touch nothing |
| 2 knocks | 12 s listening | how big a knock is in the same sensor | 5 firm knocks, 1.5 s apart, 20 cm away |
| 3 stream | 3 s, position + speed + accelerometer | that the loop's stream opens | nothing |
| 4.1 to 4.5 | pushes ahead at 8, 12, 16, 20, 30 units, 0.8 s | motor floor, speed per unit, lag, reading age, stopping, own push in the accelerometer | put it back on the mark, aim; read the tape after each |
| 4.6 | a push to the left at 30 units | that "left" is left | say whether it went to your left |
| card | fit | prints the card beside the simulator's guesses | read it |
| 5 roll | rolls to a mark 30 cm ahead and stops, using the card | whether the card is enough | mark 30 cm; read where it stopped |

The SPRK+ cannot run steps 1 and 2 (the listening stream is BOLT only); they fail, the run goes on, and the card is fitted from the pushes.

Every motor act goes through `hardware.py`: armed explicitly, at most 30 motor units, at most 5 s, a stop on exit. A lost Bluetooth link can delay the stop, so keep the floor clear and a hand near.

## Reading the card, in order of what matters

The order comes from the twin run of [log 2026-12-13 21:59](../log/2026-12-13/2159-bolt-body-card-results-on-80-hidden-bodies-and.md) (80 hidden bodies).

1. **Its ruler** (odometry cm per tape cm). The ball cannot find this alone, and it was the largest error in the twin: 162 of 240 stops on the mark without the tape, 239 with it. Only your tape readings give it.
2. **Time to lose speed and how old a reading is.** These decide when to let go. If the stop looks like a hard brake and not a glide, write that down: the card assumes a glide.
3. **Weakest push that moved it.** Commands under it do nothing; any rule that shrinks its command near the goal must not go below it.
4. **Motor units per m/s.** The host assumed 200. A rule that reads its own speed barely cares; a rule that turns distance into a command does.
5. **Itself in its own ear:** own push over resting noise, the direction along which a push shakes the sensor and how well pushes agree on it (the rolling ear of PR 374 assumes one fixed direction; an agreement well under 1, or a left push that points elsewhere, breaks that), how long until it is quiet again after a stop, and own push over a knock. Frankenbolt's "own push is about 7x a knock" ([L148](../LESSONS.md)) is the product of two guesses; this is the first measurement.
6. **Sample timing** (time between readings, p95, dropouts). If the 20 ms stream does not deliver 20 ms, say so first: the tap ears were schooled on it.

Things only you can see, worth a line in the folder's `notes.json` or a `NOTES.md`: did it veer; did it wobble after stopping; did the knocks feel firm; the surface.

## What a surprise would mean

- **No push moves it:** the floor is above 30 units. Stop; the cap in `hardware.py` (`MAX_MOTOR`) is a deliberate limit, raise it only on purpose.
- **A weaker push moved and a stronger did not, or r2 warnings:** the one-lag model is wrong in kind (stiction, a brake, a bump). That is the most valuable result; keep the recordings.
- **Left is not left:** the host's axis mapping (`planar()` in `hardware.py`) is wrong for this ball. Do not run a controller until it is fixed.
- **The roll with the card misses by a fixed share of the distance:** ruler. **By a fixed distance:** stopping (brake against glide).

## After

1. Run it again on carpet or a mat if you like (`--name bolt-carpet`): a second card says which numbers belong to the ball and which to the floor.
2. Put the folder under `sphero/recordings/<day>-<ball>/` in a PR, or just tell Claude where it is. Add a note to [the debt item](../debt/research/2026-12-12-bolt-real-floor-trials.md).
3. The tap-ear protocol ([FLOOR_TRIALS.md](FLOOR_TRIALS.md)) is the next 15 minutes, with the ball still. `quiet.jsonl` and `taps.jsonl` from this run already work with `python sphero/tapear.py place`.

## Where the guesses live today

| Guess | Where | Replaced by |
|---|---|---|
| 200 motor units per m/s | `hardware.py` `pulse`, `roll-to-mark` default | card `units_per_mps`, `units_offset` |
| motors answer any command | everywhere | card `floor_units` |
| motor lag 0.21 s, drag 0.24 | `docs/sphero/twin.mjs` | card `lag_s`, `stop_lag_s` (`twin_parameters` in the card feeds `run.mjs --parameters`) |
| readings 60 ms old, commands 80 ms late | BOLT twin run | card `loop_delay_s` (their sum; the host cannot split them) |
| own push 2x its acceleration in the accelerometer, pushes of 0.72 m/s | `docs/frankenbolt/whole.js` | card `self_gain`, `push_peak_g`, `push_over_knock` |
| sensor ladder ends | `sphero/tapear.py` `EASY`, `HARD` | `tapear.py place` on `quiet.jsonl`, `taps.jsonl` |

## What this does not cover

Hearing while rolling, words and beats (two other lines own those), the raw motor port (`deploy`, stabilization off: do [BODY.md](BODY.md) in a contained rig first), motor energy ([MOTOR_ENERGY.md](MOTOR_ENERGY.md): `python sphero/bolt_energy.py probe --address ADDR` is passive and worth one minute), light.

By hand in all of this: the fit, the pushes and both rolling rules. They are scaffolding for bring-up, at the roll port a trained part would inherit.
