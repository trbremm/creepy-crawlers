# BOLT body and attention experiments

Open [Listen twice](../docs/bolt/listen-twice.html) locally. Select **Show the wrong turn**. The second line leans the wrong way relative to the first. The real source in that simulation lies on the right. Switch to **Rock** to see why the reader withholds its answer. The diagram uses the saved noisy observations. The purple star is scoring information.

The goal is to learn when movement can clarify an uncertain sensation and which balance corrections need to happen inside the ball. This is an exploratory bench. All scores below are synthetic. The Bluetooth scan found no supported body. No physical motor commands were sent.

## 1. Characterize one body

Use the environment in the [hardware guide](README.md), with NumPy installed. Record one trial per new file. The observe command leaves the existing stabilization state alone. Label it unknown unless independently verified.

```powershell
& $spheroPython sphero/hardware.py scan
& $spheroPython sphero/hardware.py observe --address $bolt --seconds 5 --out still-01.jsonl
python sphero/characterize.py still-01.jsonl
```

Compare a still trace with a gentle release in a contained rig. Record the release time relative to the first notification with an external reference. For a release at 1.1 s use `python sphero/characterize.py release-01.jsonl --release 1.1 --axis pitch`. Also inspect roll. The fit assumes one damped sinusoid with a constant offset. Short, low-amplitude or poorly fitted samples return null. A good fit can still alias at a slow reporting rate. The RMS summary uses the final sample as its rest estimate.

For a separate isolated motor trial after verifying containment and motor-off behavior, use a stationary baseline of at least three samples. The analyzer reports the host interval distribution, receipt to SDK return, SDK call time and a bracket for the first visible tilt change. Software timestamps include scheduling and SDK work. Pair the physical onset with a synchronized external recording to estimate actual end-to-end latency. Do not substitute these times for measured Bluetooth latency.

Repeat releases at the same starting tilt and surface with known stabilization state, raw neutral, and eventually a hardware-calibrated controller. Measure angle RMS, recovery time, drift, command age and failed stops separately. Start with at least three releases per condition. Verify pitch sign, motor gain, saturation, actual reporting cadence and restored rest position before fitting a controller. The direct host disables stabilization. The onboard arm still needs a separately verified enable path and physical measurements. No automatic switch is installed.

## 2. Body

[rocking.py](rocking.py) uses the common motor channel of the planar rolling model, updated every 5 ms. Shell friction limits traction. Equal and opposite motor torque drives the carriage with a gravity restoring term. The shell and carriage share the drive torque, but carriage displacement and acceleration of the shell center do not feed back into the contact equations. This is a single-axis approximation. It does not model a sideways lean, steering or the actual internal assembly. The 1 to 3 Hz range, inertia and 0 to 80 ms actuation delays are assumptions. Replace them with measured ranges and replay recorded timing before making a deployment decision.

## 3. Stabilization school

The frozen [motor neurons](results/balance-reflex-v1.json) read pitch in radians, two prior pitch samples and prior common motor power divided by 30. With zero initial history, apply the weight vector in that order, tanh, multiply by 30 and round. The output drives both simulated motors. A cross-entropy search trained one neuron per seed. No motor rule is mixed into this learned arm. The [first exam](../log/2026-12-12/2354-rocking-twin-frozen-reflex-first-exam.md) measured 18% lower median tilt RMS against passive motion across 240 held-out kicks for each of three seeds. Some kicks worsened. The fast reference had ideal angular rate and reduced median tilt by 38%.

The [timing comparison](results/balance-timing-paired-v1.json) uses an identical handwritten rate rule on 240 other kicks. Median RMS divided by passive RMS was 0.607 at 5 ms, 0.828 at 100 ms and 1.557 at 100 ms with added lag. This isolates timing for that rule. It does not benchmark Sphero firmware. The learned policy is simulation-only.

## 4. Investigative movement

[The paired experiment](../log/2026-12-12/2355-two-listening-positions-and-a-repeated-knock.md) starts with a stationary frozen tap ear, seed 11. A prior supplies polarity ambiguity. An attention request opens a choice of waiting, rocking or moving across the estimated line. Each arm uses a fixed motor program and the same matched second knock. The achieved position determines the new vibration direction. The body starts prealigned, returns to listening after four seconds, and knows its displacement exactly. The source stays fixed. The ear uses a fresh quiet baseline each time. A geometric intersection reads the side, with abstention when the displacement or separation is too small.

Move gave 83 correct sides, 1 error and 60 unresolved out of 144 paired scenarios. Rocking and waiting were unresolved by the geometry rule. This tests two-position sensing under assumed radial transmission. A single bump supplies no second reading. The request logic, motor programs and ambiguity prior are scaffolding. A future learned reaction should choose when to investigate on fresh surfaces, including missing repeats, odometry errors, self-motion and a cost for unnecessary movement.

## Replay

Use Python with NumPy and Node from the repository root. The new directory protects the original results. PowerShell 7 writes UTF-8 for the JSON redirection.

```powershell
python -m unittest sphero.check_hardware sphero.check_rocking
$out = Join-Path $env:TEMP ("bolt-" + [guid]::NewGuid())
python sphero/rocking.py train $out
python sphero/rocking.py exam $out
python sphero/rocking.py timing $out
node sphero/investigate.cjs > "$out/investigate-v1.json"
```

The viewer builder reads the saved v1 files under sphero/results. Rebuild it with `python sphero/build_listen_twice.py`. Its lower plot shows the first balance exam world, separate from the selectable two-knock trials.
