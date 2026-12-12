# Light and direction

Open the [recording viewer](https://trbremm.github.io/creepy-crawlers/bolt/light.html). It starts with synthetic data. Files are read in the browser. The viewer has no Bluetooth or motor interface.

The [Sphero Edu sensor guide](https://sites.google.com/sphero.com/sphero-edu-javascript-wiki/sensors) distinguishes ambient intensity, attitude and the compass reference. In the pinned Python SDK the original BOLT exposes ambient light and attitude plus a separate calibration notification. SPRK+ supplies relative attitude here. The recorder omits unsupported sensors.

## Rehearse offline

From the repository root with Python, use a new filename each time.

```powershell
python sphero/light_compass.py demo --out shade-demo.jsonl
python sphero/light_compass.py report shade-demo.jsonl
```

Look for median light levels near 300, 48 and 295 lux. The synthetic yaw passes from positive to negative across the signed boundary and continues turning smoothly. Relative turn assumes successive samples are less than half a turn apart. Inspect the reported gaps before interpreting it.

## Stationary recording

Use the [prepared environment](ARRIVAL.md) or install the pinned hardware packages. Wake one robot and disconnect other clients. The recorder requests samples every 100 ms. Its timestamps measure delivery at the host.

```powershell
python sphero/first_listen.py --scan
$address = Read-Host 'Exact address from scan'
python sphero/light_compass.py record --address $address --out first-shade.jsonl
```

Leave BOLT stationary. At the second cue shade it with a card without touching it. At the third cue remove the card. Keep its LEDs and room lighting unchanged. Repeat once without the card. Compare the three medians and yaw in both runs. With SPRK+ the same command records yaw only. No spin or drive command is sent by record.

## Optional BOLT compass trial

**Calibration physically spins the ball.** Use a clear level floor away from edges, large metal objects and magnets. See [Sphero’s movement guide](https://sites.google.com/sphero.com/sphero-edu-javascript-wiki/movement). Only use this separate command when ready for the spin.

```powershell
python sphero/light_compass.py north --address $address --arm-spin --out north-test.jsonl
```

This requests calibration before recording light and yaw. Keep illumination steady throughout if testing compass repeatability. A missing notification ends the trial without claiming north. The SDK value is recorded verbatim as north_yaw_raw. It is a reference event. The continuous yaw trace remains relative. Repeat from marked orientations and check sign and offset against an independent direction before connecting these readings to steering. The simulator’s continuous compass is an idealization.

All hardware paths currently have offline tests only. A light level alone cannot supply a bearing. The first movement experiment should compare two short samples from different places with the lamp fixed, retaining the relative turn between samples.
