## 2026-12-17 11:16 — Does moving backwards leave a steering signal?

Prediction before running. Intervenability and composability. Lookup
"effort resistance velocity direction" found no shelf match. Reuse
[Dreamscape's probe](https://github.com/trbremm/creepy-crawlers/blob/4136911f/log/2026-12-17/0909-dreamscape-sleep.md)
and [Spark II's actual place field](https://github.com/trbremm/creepy-crawlers/blob/42595ea4/volumes/spark_ii.mjs).
The older effort write reads scalar speed. I expect the directional
field to distinguish equally fast reversed motion on all 24 bearings
and deflect an oblique parent heading, even at the same scalar speed.
The field writes at departure and reads at arrival. If the step crosses
a cell edge, I expect the trace to survive with no immediate effect.
Move just the read address back to test this. Reject the account if
the trace is gone, changing the address fails to recover it, or cutting
resistance preserves the turn. No controller changes or private states.

### What survived the crossing

The eight [archived Dreamscape probes](https://github.com/trbremm/creepy-crawlers/blob/4136911f/pandora/dreamscape_effort.json)
all recorded zero dose and zero deficit at both signs of full speed,
and positive values at rest. These are checkpoints from one life.
The Spark branch lacks Dreamscape's noEffortWrite switch, but its
scalar deficit formula agrees. I did not rerun private checkpoints.

I replayed that three-way contrast on the isolated Spark II field,
with a fresh zero state, 12 direction sites, no curiosity, a parent
heading 45° from the delivered roll and one 100 ms sample. Speed
was .02 m/s, zero or .02 m/s reversed. Trapezoidal integration from
rest moves the address 1 mm in the moving arms. Headings below are
absolute changes to the field output, before motor rounding.

| Input | Peak written resistance | Turn inside original cell | Turn from edge start |
|---|---:|---:|---:|
| Along effort | 0 | 0° | 0° |
| Stationary | .064–.074 | 50.27–50.31° | 50.27–50.31° |
| Against effort | .174–.190 | 111.04–111.16° | 0° |

At all 24 bearings the reverse step deliberately crossed a 16 mm
cell boundary when starting .5 mm from its edge. The write remained
at departure. Replaying only the stored sites with identical zero
activity at the two read addresses recovered the full turn at departure
and none at arrival. Muting resistance removed it at both. Numerical
zero below 1e-9°. This is a local sign distinction and a location
dependence. The imposed starting points cannot estimate crossing
frequency, navigation benefit or whether an old cell should affect a
new one. Neither the Dreamscape sleeper nor Spark II was modified.

Run `python -B pandora/direction_probe.py` with Node 22.17 and both
Git objects available. Fetch the branches named below if needed.
[Probe](../../pandora/direction_probe.mjs) · [all rows](../../pandora/direction_probe.json).

    git fetch origin codex/dreamscape-1217 codex/yin-spark-ii-20261217
