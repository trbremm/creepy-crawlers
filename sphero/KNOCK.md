# Original BOLT on T1

Open **Original BOLT** in Pandora. The default is the original planar arena.
Click the wood to change the source direction, feed the ball and compare
the projected position 1.6 seconds after the last knock. The two-knock
memory switch belongs to the twin. Play advances one sample per 40 ms
for inspection. The displayed time is the observation time.

**Follow T1** follows the latest local capture. Choose its numbered entry
to replay it. T1 reports raw observations to a host computer. Firmware
is unchanged. There are no arming controls on the site. Session telemetry
without private identifiers is visible on the passwordless home viewer.

## Reference and provenance

The [archived pilot](original/cns/BOLT.md), dependencies, test fixtures and
checks are pinned in [manifest.json](original/manifest.json) at
99e4e9e9d11b1e4472e054f47658c811a1f83b2e. Preserve the byte hashes.
This is the existing reference creature. No Pandora growth claim.
Seed 1 is the hardware default. The other seeds are available offline.

~~~powershell
node sphero/original/cns/verify-echo.cjs --moving --full
python -B -m unittest sphero.check_knock sphero.check_hardware sphero.check_operation pandora.test_bolt
$python = ".\.venv\Scripts\python.exe"
& $python -B -m sphero.knock status
~~~

## Commissioning sequence

Every invocation opens a fresh pilot and a new recording. T1 is resolved
from the local verified recording history. Keep other Bluetooth clients
disconnected. Do not query power during a run. Use the same request interval,
polarity and adapter revision throughout a campaign. The current [timing
report](../log/2026-12-14/0000-knock-t1-result.md) blocks motion.

1. With battery OK and off charge, run `& $python -B -m sphero.knock rate --request-ms 15`
   on a stationary floor. The request configures BLE only. The brain still
   requires one fresh 20 ms packet per tick. No time stretching, repeated
   frames or interpolation. Three consecutive runs must each cover five
   seconds and 250 intervals, mean 19–21 ms, no gap over 30 ms. The SDK
   supplies callback arrival times, no device sequence number. Timing can
   disqualify a run but cannot independently prove zero device-side loss.
   The separate `sphero.knock_cadence` diagnostic never counts toward arming.
2. Keep the same suffix for the following commands. Use stages `quiet`,
   `incidental` (ordinary footstep at cue), then `tap --angle A` five times
   per side at A = 0, 90, 180 and 270 degrees. Mark forward, left, back and
   right at equal radius. Use one floor tap during the second after the cue.
   These stages send no wheel commands. Compare visually marked polarity
   and actual yaw against the provisional body axes. Changing polarity
   starts a separate series. The pilot sees no side label. Each sample
   also runs through fed, tired, disconnected and history-off controls.
   Require quiet controls and 18/20 correct single hits with opposite
   hungry and fed choices. No self-generated tap stimulus enters live runs.
3. Only after these checks and separate operator approval per session,
   use a contained rig, `--arm --contained` and direct stages `neutral`,
   `left`, `right`, `forward`, `reverse` in order. Neutral checks command
   timing. Each named motor probe is a 15-unit, five-tick commissioning
   reference. Stabilization is disabled for direct tests. Verify physical
   stop, signs, balance and odometry manually. Check for self-triggering.
   Stop on any discrepancy. SDK calls can block and a Bluetooth loss
   can prevent motor-off delivery. No onboard watchdog is assumed.
4. Only with confirmed stop behaviour, run one `live --mode hungry` or
   `live --mode fed` at a time in a clear bounded area. Alternate pair
   order HF, FH, HF, FH, HF. Use a fixed start, forward mark and comparable
   tap strength. Record overhead video with a ruler for the signed displacement
   1.6 seconds after the tap. Both measured and reported travel must be
   at least 10 mm in the intended direction, with commands released.
   Four of five complete pairs must pass. Wheel requests share a 30-unit
   ceiling with common scaling, rounding and a drive/turn sign check.
5. After qualification compare `--mode tired`, `--pattern quick` (720 ms),
   `--pattern spaced` (1180 ms) and `--mode forget --pattern quick`.
   Inspect the second event, orientation, coast, signed travel and stop.
   A knock while rolling is experimental. Keep unexpected traces. The
   extended-trial pass flag indicates recording validity only.

Each private JSONL under `sphero/results/knock-t1` contains raw sensor
data, translated input, decisions, requests, delivered command attempts
and the assessment. Stop records are host acknowledgements. Floor marks
and operator confirmation are independent checks.
