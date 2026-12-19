# Do the last night's effects survive a different roll response?

Use the [priority genome](0137-selective-sleep.md) and its pressure waves.
Lookup L01 and L237 suggest a matched fork before free movement and
returning to the original environment. The Dreamscape growth lead did
not supply this transfer assay. Test the prediction that replay duration
affects exploration consistently across changes in response. A lost
advantage at one multiplier challenges that interpretation.

The simulator scales the measured motion kernel before wall recoil and
generation of locator, accelerometer and velocity samples. Keep packet
timing, sensor noise and turning model fixed. This is a sensitivity
analysis. It does not measure a particular carpet or floor. Bodies move
in separate simulated enclosures and exchange light packets.

## Synthetic calibration

Use founder(True) and worker from pandora.cord_life. Run day(w,1063,260)
once. Save dusk with w(save=True). For each multiplier open a new worker
from that same dusk, call w(night='dream') and day(w,2063,260,response=factor).
Distinct 5 cm bins and travel in metres follow.

| Response | Yin bins | Yin travel | Yang bins | Yang travel |
|---|---:|---:|---:|---:|
| 0.7 | 4 | 0.8095 | 8 | 1.0082 |
| 1.0 | 5 | 1.1345 | 8 | 1.4707 |
| 1.3 | 5 | 1.4009 | 16 | 1.7443 |

Coverage responds differently from travel. One illustrative seed only.
The initial private paired check also lost the apparent long-sleep
coverage advantage at 0.7. No private checkpoints or paths are published.

## Continuing study

Run python -m unittest pandora.test_cord_morning. Three checks passed.
For a synthetic replay choose a fresh external directory, a future
offset-aware stop time and optionally a day count. Example arguments
for python -m pandora.cord_morning follow.

    ../surface-study --until 2026-12-19T12:00:00+01:00 --days 9

Each day uses 32 seconds of waking exposure then branches at dusk.
Long sleep runs for 18000 ticks. Short sleep runs for eight. Rest carries
memory without replay. The long sleep arm also changes plasticity and
pressure retention. No duration-only claim. Morning tests use identical
seeds across arms. First-return error compares all three forecasts on
the same outcomes from the long arm. Unseen addresses abstain. Training
never sees test scores, states or the surface coefficient. Only the
pre-test long-sleep checkpoint continues. Every nine days include all
training and test multiplier pairs. Days share learning history.

The local process checks the deadline between simulation segments.
A STOP file in the output directory also ends the run. Only complete
paired days count. Use the same command and founders to resume after
interruption. Private day files and checkpoints stay outside Git.
No hardware changes. Codex assisted design and implementation.
