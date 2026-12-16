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
