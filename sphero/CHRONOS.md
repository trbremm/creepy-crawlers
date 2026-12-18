# A five-second BOLT question

Can a small roll teach the reader whether to spend another roll? This
is a commissioning experiment for the question, memory and wait ports.
The BOLT host exposes velocity, with no independent measurement of
delivered impulse. Do not interpret velocity as proof of who moved it.

## Try it

Use the repository root in PowerShell, with Node and the existing BOLT
environment. The launcher prefers the local CreepyCrawlers bolt-venv.
The first command stays offline. The second runs the same controls,
scans for BOLT only, then asks you to identify your ball with GO.

    .\Chronos-BOLT.cmd
    .\Chronos-BOLT.cmd --arm

Release the ball from other Bluetooth controllers first. Use one awake
BOLT off its cradle on a clear level floor with room to roll. Supervise
the whole test. Start a fixed overhead recording before GO if you want
to verify displacement independently. Keep the camera and a reference
mark still. Let the ball settle and avoid touching it during the trial.
Ctrl+C interrupts the run. The existing host checks power and telemetry
and requests a stop on exit. If multiple balls appear, rerun with
`--arm --address ADDRESS` for the one you identified. That form starts
directly after selection.

The reader can request zero to three short forward pulses. Each request
uses 20 roll units for a nominal two 100 ms samples. Timing is subject
to Bluetooth and firmware latency. The host ends after five seconds.
A new file is saved under
`%LOCALAPPDATA%\CreepyCrawlers\chronos-trials`. Keep recordings local.

## What to look for

`asks` lists command frame numbers. `observed` lists whether reported
planar speed reached .035 m/s within about .6 seconds of each request.
`reuse` and `wait` count quiet decision frames. The default synthetic
practice favors persistence of positive responses. A clear first roll
may be the only roll. If nothing registers, expect up to two retries.
A response after the last sample may be incomplete. No asks, a timeout
or missing stop evidence is inconclusive.

    .\Chronos-BOLT.cmd --review "PATH-TO-RECORDING.jsonl"

For an optional independent first-pulse check, save the ball center
coordinates in pixels from a fixed overhead video. Use at least five
frames just before the first pulse and three during its response window.
Use a JSON object with `idle` and `response`, each an array of [x,y]
pairs. Pass that file with `--centers "PATH-TO-POINTS.json"` after
the review command. The reader reports movement above the greater of
two pixels and three times the maximum pairwise idle displacement.
This is a supplied screen for camera jitter. Check that the mark stayed
fixed and that the observed response agrees with the video and changes
the next action. One run cannot establish causal transfer. Keep the
physical result open until independent motion and matched controls agree.

The controls in [the research entry](../log/2026-12-18/1810-chronos-value.md)
include a reversal of the practice distribution. There is no server
restart, connection to Yang or permanent change to the control page.

## Local page

Run `.\Chronos-Page.cmd` from the checkout and open http://127.0.0.1:8735/
on this computer. Keep the launcher running. Rolling and Stationary
simulate feedback without Bluetooth. For a physical trial choose Scan for
BOLT, select the device, confirm placement and start. Stop or Esc requests
a stop through the host. Closing the tab does not send Stop.
