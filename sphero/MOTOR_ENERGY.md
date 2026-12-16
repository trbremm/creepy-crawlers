# BOLT motor electricity

The pillbug spends a modeled reserve. For BOLT, use signed electrical energy in joules from a measured channel. The existing brain's effort signal relates commanded motion to observed progress. A blocked drive can draw electrical power while the shell does no external mechanical work, so that signal needs a separate electrical reference before it can estimate motor energy.

## Read the available channels

The [Sphero Power API](https://sdk.sphero.com/documentation/sdk-documents) describes calibrated battery voltage and per-motor amplifier current. The pinned SpheroV2 0.12.1 BOLT class exposes battery voltage state. Its RVR class binds the calibrated voltage and amplifier-current APIs. BOLT firmware support can be checked using its supported-command response. The probe only reads channels that the firmware advertises and records each read separately with host timestamps. It sends no drive commands.

```powershell
python sphero/hardware.py scan
python sphero/bolt_energy.py probe --address ADDRESS
```

Battery-side energy is the integral of battery voltage times battery current. It includes the electronics and drivers. Subtracting a matched awake idle baseline estimates incremental drive-system energy. To measure electrical energy at the motor terminals, use synchronized terminal voltage and current for each motor, or a separately calibrated equivalent. Treat amplifier current multiplied by battery voltage as a proxy until the amplifier topology and PWM averaging are established.

## Integrate a supply trace

The integrator accepts JSON Lines records with `t` in seconds, `battery_v` in volts and signed `battery_a` in amperes. Use timestamps from the same clock. Supply-side current comes from the battery or drive supply path. Amplifier readings from the capability probe have separate fields.

```powershell
python sphero/bolt_energy.py integrate supply.jsonl --max-gap 0.2 --idle-watts 0.4
```

Use the measured idle wattage from the same LED and radio configuration. Omit `--idle-watts` for total supply energy. `--max-gap` sets the longest interval trusted for integration. Missing current or voltage and longer gaps show up as unmeasured time. The example values are illustrative.

## First physical comparison

Record awake idle, repeated short starts, one continuous roll over the same distance and a short matched roll on a higher-load surface. Use the existing bounded drive host separately from the capability probe. Align the applied commands, motion and electrical trace. Compare start energy, steady joules per metre and held-out predictions of total energy. A learned energy sense can then give the brain recent spend and expected cost alongside its existing progress signal. The first behavioral comparison is whether it prefers one continuous roll over repeated starts for the same progress.

The estimator passed fixed-input arithmetic and missing-data checks. The command-selection path passed an isolated fake transport test. Passive Bluetooth discovery found no original BOLT for this run, so there are no measured motor joules yet.


## Simulated comparison

The [Motor energy bench](../docs/bolt/index.html#motor-energy) uses the same rolling body as the live toy. It compares awake idle, one continuous roll and three shorter rolls across a 7.64 s window. Both moving arms cover 1.2 m, use the same peak raw motor duty and settle between strokes. At each 20 ms tick, the model uses battery voltage, signed motor duty, assumed winding resistance and back EMF from rim speed. The modeled supply adds a constant electronics load. Braking does not return modeled energy to the supply.

| Trial | Drive energy | Total supply energy |
|---|---:|---:|
| Awake idle | 0.00 J | 2.90 J |
| One continuous roll | 1.28 J | 4.18 J |
| Three starts | 2.26 J | 5.16 J |

The live arena shows modeled drive joules for each pilot since reset. The meter reads the commands delivered by the twin and its rim state. The Arena can feed the preceding electrical reading into the pacing port described below. The motor and battery constants are illustrative. These are simulated electrical readings and require the physical comparison above before they can train a hardware energy estimator.

Run `node sphero/check-bolt-energy.mjs` to reproduce the experiment, including the distance, idle load, stall current, and motor-swap checks. [Saved totals](results/bolt-motor-energy-20261212.json)


## Arena drive budgets

Choose one starting budget for both pilots and place a target. Optimization is on by default and can be turned off for both pilots before starting a run. The meter charges modeled drive energy from the delivered motor commands. The awake electronics load stays in the supply total. The budget limits the two motors together, preserving their ratio in the final affordable command. An exhausted pilot coasts to a stop. Reset restores both budgets.

The memory pilot has a frozen pace readout trained on live rollouts with its pursuit, recall and calibration fixed. It receives recent modeled motor watts and the target's distance from the already available delayed pose. It modulates the common and differential motor channels. The handwritten ghost eases its propulsion under electrical load and preserves its differential steering. Both responses taper close to the target.

On nine fresh courses at 12 J per pilot, the memory pilot reached 15 of 15 targets in both arms. With pacing, drive energy fell from 40.36 to 14.44 J over the suite, and total elapsed time rose from 35.72 to 46.12 s. The ghost reached 13 of 15 in both arms. Its drive energy fell from 52.25 to 49.63 J. Quieting the electrical input while keeping the memory pilot's frozen pace changed its drive total to 15.86 J. The calibrated hardware measurement is still a separate experiment.

Run `node sphero/school-energy-pace.mjs` to reproduce the three checkpoints and `node sphero/check-energy-pace.mjs` to run the holdouts and budget checks. [Run data](results/bolt-arena-energy-pace-20261212.json)
