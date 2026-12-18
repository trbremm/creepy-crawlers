# Project priority 362 ? Can a connection learn when an action matters?

Owner direction, 2026-12-18. Put relative timing at the front of the
project research agenda. This is a decision about what to test next.
The experimental finding remains a lead.

## What to preserve

The [probe-timing experiment](2208-einstein-probe.md) at
f8c02cd8798f4daef2a4e7e81fde2263233a0d21 followed the
[clock](2116-kraken-clock.md) and [arrival](2143-kraken-arrivals.md)
controls. In matched training, delaying each motor copy by one tick
reduced helpful corrections from 1,002 to 30 of 1,008. In a separate
mixed-delay test, the tissue selected the expected relative offset in
48 of 48 channels. Of 336 corrections, 334 helped relative to withholding
the action and 258 ended in the desired direction. The swimmer alone
finished in the desired direction in 96 of 168 cases.

The experiments supplied exploratory movements, two ticks of sensory
memory, three competing timing choices and a reciprocal motor readout.
The two simulated bodies shared components. Paired trials reuse states.
Longer swimmer forecasts still struggled. No general timing law or
qualified shelf part follows from these runs.

## Deciding test

Use the shared queue item motor-relative-time (#362). An independent
worker should first check the [verification lead](../../debt/pool/2026-12-18-a-learned-delay-per-motor-allows-indirect.md)
and replay the records from the repository root.

    python kraken/check_probe.py timing block exam v1 v2

In fresh bodies, hold movement histories and test goals matched where
possible. Change only the internal copy delay, then only the physical
response delay. Finally shift both by the same amount. Compare the
offsets at matched response times and stay within the memory window
for the initial comparison. Report out-of-window cases separately.

If the connection learned relative timing, equal shifts should preserve
its choice and separate shifts should move it in opposite directions.
A change under equal shifts calls that account into question. A slower
motor can also move the strongest response away from its onset. Measure
both before calling an offset a transit time.

Keep severed copies, one shared timing setting and blocked direct torque
as controls. Report paired change, actual goal attainment and failures
per body. Keep timing labels and paired evaluation outside the live
volume. Lookup L100 motivates matching physical deadlines across builds.
Prioritize this test before recommending the mechanism for other tasks.
