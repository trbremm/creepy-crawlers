# First listen with a stationary BOLT

For a separate shade trial or compass reference, use [Light and direction](LIGHT.md).

## Before the robot arrives

Run these commands from the repository root with Node. The checkout uses the [same tap detector](../docs/bolt/taps.js) and [same five-pin receiver](../docs/bolt/thumper.js) as the browser toy.

```powershell
node sphero/arrival.cjs --demo
node sphero/check-arrival-ear.cjs
python -B -m unittest sphero.check_hardware
```

The demo contains one second of quiet, a quick pair, a spaced pair and a sustained synthetic signal. Expect `follow`, `stop` and a candidate near 10.05 Hz. These are labels in an offline report. The CLI has no Bluetooth or motor interface.

## When BOLT arrives

### Guided checkout

Use the prepared Windows environment at `%LOCALAPPDATA%\CreepyCrawlers\bolt-venv` or activate your own environment with the pinned packages below. From the repository root, run the demo first. Only the last two commands use Bluetooth. Wake BOLT, leave it stationary on a level surface and disconnect other clients.

```powershell
python sphero/first_listen.py
python sphero/first_listen.py --scan
python sphero/first_listen.py --address (Read-Host 'BOLT address from scan')
```

The guided run prompts before each recording and saves both under `~/BOLT-recordings` in a new timestamped folder. It only uses scan and listen. Watch for the stream to start before making sounds. Compare quiet and tapped traces before interpreting any rhythm labels.

### Manual checkout

Use the [hardware setup](README.md) with a Python environment containing the pinned packages. Place BOLT still on a level surface, wake it, disconnect other clients and use the exact BOLT address from the scan. Use distinct filenames on each run.

```powershell
python -m venv .venv
$spheroPython = '.\.venv\Scripts\python.exe'
& $spheroPython -m pip install -r sphero/requirements-hardware.txt
& $spheroPython sphero/hardware.py scan
$bolt = Read-Host 'BOLT address from scan'
& $spheroPython sphero/hardware.py listen --address $bolt --interval-ms 20 --seconds 10 --out quiet.jsonl
node sphero/arrival.cjs quiet.jsonl
& $spheroPython sphero/hardware.py listen --address $bolt --interval-ms 20 --seconds 30 --out table.jsonl
node sphero/arrival.cjs table.jsonl
```

Leave the first trial quiet. On the second trial allow several quiet seconds, then try one isolated table knock, two about 0.3 seconds apart and two about 0.8 seconds apart. Leave several seconds of silence between groups and at the end. Write down what you tapped independently. Compare `peakTimes` and `candidateEvents` with that record. The event is emitted after the pulse settles. Open the JSONL under **Call the worm with phone taps** on the [listening bench](https://trbremm.github.io/creepy-crawlers/bolt/taps.html) to see the trace.

Repeat with different distances, surfaces and forces, keeping BOLT still throughout each recording. A 100 ms interval makes a useful slower control for tap detection. The hardware command requests accelerometer data only. It wakes BOLT and sends no drive commands.

## First surface experiment

The [habit replay](https://trbremm.github.io/creepy-crawlers/bolt/habit.html) changes simulated grip. On arrival day, check a simpler question first. Does a familiar tap pattern come back when you restore the original surface?

1. Mark a resting spot and a tapping spot on a stable table. Record a quiet run and the tap sequence above with BOLT stationary. Repeat three times to see how much your taps vary.
2. Put a thin fabric pad under the stationary ball. Keep the table, tap location, order and spacing the same. Repeat three times.
3. Remove the pad and repeat at the original marks. Keep the raw recordings in order, including missed taps and unexpected labels.

Compare timing, missed pairs and quiet false alarms across all three blocks. If ordinary repeats vary as much as the pad trials, try a more repeatable tapping source. The pad can alter vibration transmission independently of traction. These stationary trials cannot establish grip, travel direction, motor energy or learned driving. The simulated power meter and phase-to-distance conversion still need separate physical checks.

## Reading the carrier result

Ordinary tap trials should usually say `withheld`. If a known, sustained vibration near 10 Hz is available, make a separate recording with a quiet first second and steady vibration for the final three seconds. Compare with a quiet run at the same spot. The checkout uses the last 100 signed samples independently on each axis, subtracting its quiet median. It selects the strongest qualifying axis by median amplitude.

The following conservative, handwritten checks are specific to this experiment. Host delivery must average 49.5–50.5 Hz, gaps must stay within 10–30 ms, and the 95th percentile absolute error from 20 ms must be at most 4 ms. Every five-sample amplitude must exceed the tap detector's quiet threshold, and consecutive phase changes must stay within ±0.5 Hz of the reference. No missing samples are filled. A poor timing result leaves the raw tap candidates available for inspection.

Host callback times include delivery jitter. A candidate can be an alias or interference. This cannot establish the true source frequency, direction, range, pose, or whether the ball can hear while rolling. The next comparison needs actual repeated recordings before connecting physical movement.

## Prediction before the replay

Base d25cb615. A quick or spaced pair should reach the rhythm detector even when the signal cannot sustain a phase. A clean signed tone close to 10 Hz at 50 samples/s should reach the same helical receiver as the sandworm. Reject that interpretation if an isolated impulse, silence, irregular delivery, a missing packet or a low-rate trace also produces a pitch estimate. This is a fixed-input software check. No real range, hearing or navigation claim follows.

On synthetic replay all nine combinations of three axes and 9.95, 10 and 10.05 Hz yielded errors under 0.005 Hz. Eight negative controls withheld a frequency estimate, including a 12 Hz tone, one missing packet and callbacks alternating between 13 and 27 ms. Two invalid inputs were rejected. No physical samples were used.
