## 2026-12-17 21:56 — BrownianMotion, twelve random T1 siblings

Pandora request “shake things up and create random brains looking for interesting accidents”.
Lab 243. Lookup and Oppenheimer returned L220 and the [heading study](../2026-12-16/2128-a-newborn-s-heading-is-the-sum-of-its-numbered.md).
Reuse the numbered spring sum without ring contacts on the curious route.
Intervenability prediction before running: initial direction follows cloud,
a +x pulse bends it away and it returns monotonically in quiet. A delayed peak,
reversal or turn without familiarity would challenge this simple story.
Check speed, raw vectors and field activity before calling an angle jump a turn.
Keep every draw without selection or tuning.

### The strongest turn came late

Exploratory lead on fixed inputs. At tick 39 the stock heading differed by
103.55° from its own memory-off control, its largest separation. Two draws
(1705, 1708) also peaked there. The other ten reached maximum absolute
circular separation 1–7 ticks later, already receiving zero velocity.
The delay includes tiny changes (1703 adds only 0.04°). This measure was
chosen after looking at the runs. In particular 1710 looked strongest
*before* motion if measured against the spring sum. That confounds the
field readout with experience. Even without memory, output can differ
from the geometric input by 4.11°. Use the same-tick cut.

Watch 1704. From tick 39 to 45, mean familiarity dropped from .10354
to .09037, yet heading separation grew from 18.15° to 19.63°. Input to
the field moved from (-.06467, -.04482) to (-.06578, -.04317).
Requested speed stayed near .078 m/s. At tick 159 only 2.01° remained.
Minimum requested speed across both arms and all cases exceeded .023 m/s.
The change is visible upstream of the heading and survives angle wrapping.
The supplied local familiarity rule suppresses bends along sensed motion.
Bends relax and diffuse over time before the volume reads them. Lag in
that process could explain the late peak. Cutting familiarity from birth
removes this response, but cannot distinguish recovery from diffusion.
Next, hold 1704 fixed and shorten only elastic recovery. Does its peak move earlier?

### Replay

From this checkout with Python 3.13, NumPy and Node 22.17.0 on Windows:

    python -m pandora.brownian_read brownian-panel
    python -m pandora.brownian fresh-panel
    python -m pandora.brownian_read fresh-panel

Base dd2dbc676bea276a1214c3f8db590bdeeff1dcb9. First sparse checkout lacked
fly_parts.js. The interrupted panel in brownian-01 records six compilation
failures through 1705. Restored stock assets and restarted the same panel.
Mendel curious.grow validates and reads back each full genome before use.
The dedicated Pandora curious worker runs volumes/curious.mjs from zero
bend, familiarity and activity, no prior light or time. No rings, planner,
hive, body feedback or hardware. Light 20, ticks 0–159 at 10 Hz,
velocity (+.05, 0) m/s on 20–39 inclusive and zero elsewhere.
The worker blocks fetch and socket connects and reported zero attempts.
All 13 full reruns matched exactly in fresh processes. Reloading tick 39
in another process reproduced every subsequent row and final state.
The memory cut preserved the first 20 rows and zeroed familiarity throughout.
The gzip JSON files hold inputs, genomes, full rows, endpoint and checkpoint.
Panel offsets reference geometry. The reader computes the paired differences.

This is deterministic short-term adaptation in live tissue on supplied
sensations. No trajectory, lasting skill, new cognitive supplier or
unprompted exploration demonstrated. Three inherited clouds, one history,
no independent verification. Codex assisted design, implementation, retries,
execution and interpretation. No local model. GPT turns unallocated.
Council protocol 6b6b1423 omits BrownianMotion from MEMBERS. Count this
single assignment separately with that name added for validation only.
Pending Oppenheimer review. No matched prior round. A local reader could
next flag delayed peaks without GPT interpretation.
