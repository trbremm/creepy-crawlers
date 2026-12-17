# Does Spark II miss a warning at a place boundary?

Prediction before running · codex:card611

Intervenability. Lookup “spark resistance boundary” found L218. Reuse Pandora's public paired Spark II trials and Mendel genome at 42595ea4. Keep curiosity at arrival. Following the f79638e9 address probe and Dreamscape 4136911f sign control, I expect some backward returns to recover a turn at departure but successful exits to risk carrying stale pressure. Replay 12 archived paths, changing only the resistance address on fixed sites. Check the same swap with resistance muted. Separate noisy velocity, true endpoint velocity and actual displacement along delivered roll.

Compare all powered crossings with one-tick departure reads in live twins on seeds 61101–61112 in lower, upper, side and open rooms, 192 ticks each. Match each tick to the original rounded motor schedule, respecting brakes. Pair texture, drag and velocity noise. Count powered steps under 0.4 mm, physical cell re-entries, distance travelled, displacement and escape beyond 45 mm. Keep arrival unless corner stalls consistently fall without costing progress or successful departures. A heading change alone won't qualify.

## Method and replay

From this branch with Node 22.17.1 and Python, run

    python -m pandora verify frankenbolt-spark-ii/paired
    python -m pandora.spark_boundary --check
    python -m pandora.spark_boundary_report

Omit --check to regenerate [the observations](../../frankenbolt-spark-ii/boundary.json).
The [runner](../../pandora/spark_boundary.py) makes temporary copies of the
two modules so the archived source digest and production behaviour stay
intact. It checks Mendel's card against the public fixture and uses Pandora's
offline worker. The original sensor stream comes from the live rolling
twin. Each of the 12 original Spark II trials must match its whole trace
hash and tick-128 restart probe. The study also reloads both new arms at
that tick. There is no private history, hardware or hive call.

The [probe](../../pandora/spark_boundary.mjs) counts packets with nonzero
incoming applied roll. The first packet has none and the last action has
no return in the trial. A crossing changes the rounded 16 mm odometry
address. A second field must track every live output exactly. On crossings
it repeats the same integration with the post-write sites frozen, keeping
incoming recurrent activity, parent and curiosity fixed. Only the drag
vector changes. Both addresses must agree with resistance muted.
Pressure delta is departure minus arrival, averaged over 12 directions
after gain. Max drag gap is the largest absolute difference before gain.
Angles are degrees, velocities m/s and distances metres. Positive projection
means along the previous applied roll. Success here means at least 0.4 mm
forward during that interval and positive true velocity at its end.

The first attempt to replay a fixed original speed schedule failed a
brake assertion. A comparison twin wanted to stop on a powered tick.
Discard that incomplete batch. Re-run every pair in lockstep. Use
the original arm's rounded magnitude unless either brain brakes, then
stop both. Record each extra stop in veto. The shared constraint couples
the twins through effort. Each still chooses its own heading, senses
its own world and receives the actual applied vector. This tests steering
at matched power only. The runner checks paired velocity noise residuals
within 1e-14. The same spatial texture can produce different
readings as paths diverge. Changed counts requested speeds overridden.
Returns count entries into previously occupied physical 16 mm squares
after leaving, excluding dwell, using the baseline's 192 pre-action
positions. Last and peak include the final motion. Escape uses the
baseline's pre-action positions. Seeds repeat across rooms.

## Observations · lead

Pandora verified the 45 original trials. On the 12 Spark II paths the
addresses separated on 344/2,291 powered writes (15.0%). Corners had
246/1,718 and open floor 98/573. No crossing had negative velocity along
the applied roll, whether sensed or true. The smallest projections were
+0.491 and +0.344 mm/s respectively. Three corner crossings moved backward
over the interval (0.214–0.364 mm) yet finished rolling forward. Their
address swaps turned the field by 59.53°, 82.32° and 146.90°. These do
not reproduce the imposed reverse velocity in the isolated probe.

Departure pressure was higher on 326/344 crossings. The mean difference
was +0.276 and the median largest raw fibre difference was 0.0310.
Changing just that address changed 218 rounded, powered headings (182
corner, 36 open). The median absolute turn was 3.71° in corners and
0.047° in the open. Muting resistance eliminated the address difference.
Of 337 successful departures, 212 changed rounded heading, median turn
1.73° across the 337. Four other forward steps fell below the distance
threshold. The strongest effect came on success. At side seed 2953,
tick 7, moving from [0,0] to [0,1], the ball gained 0.714 mm along the
roll. Extra pressure of 1.001 changed 3° to −173° at motor 38.
A large turn alone cannot tell us whether the old warning is useful.

### Matched twins on unused seeds

Means per 19.2 s, except the escape counts. Distances below are mm.

| Room and read | Powered stalls | Re-entries | Path | Peak from start | Final from start | Left 45 mm | Map loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Corner arrival | 6.36 | 5.22 | 377.6 | 126.5 | 111.4 | 36/36 | .16151 |
| Corner departure | 5.47 | 6.03 | 384.7 | 117.9 | 98.7 | 36/36 | .16181 |
| Open arrival | 0.42 | 1.33 | 410.8 | 225.9 | 225.9 | 12/12 | .18339 |
| Open departure | 0.25 | 1.75 | 414.1 | 224.6 | 224.6 | 12/12 | .18605 |

The mean rounded motor was 31.98 in each corner arm and 29.33 in each
open arm. Departure requests differed from delivery on average 161.9
and 108.7 ticks respectively. Only side 61106 tick 175 stopped the
original for its partner. Excluding that pair leaves 227 versus 192
corner stalls and 180 versus 210 re-entries. All pairs stay in the table.

Corner stalls fell in 18 pairs, tied in 3 and rose in 15. Lower, upper
and side totals went from 83 to 76, 102 to 75 and 44 to 46. Upper 61107
alone went from 31 to 5, accounting for 26 of the net 32 fewer stalls.
Removing that one pair descriptively leaves 198 versus 192. Summing
within each seed across corners gives seven improvements and five
regressions. Corner re-entries rose from 188 to 217. More travel did
not carry the ball farther from the start on average. Distance from
start is only one measure of progress in a finite room.

**Keep arrival.** The field often leaves pressure behind, mostly on
productive steps. The extra old pressure has mixed consequences in
these linked twins. There is no evidence here about the benefit of a
warning under true reverse endpoint velocity. If a public room produces
such a crossing, fork that exact pre-step state for a single address
swap and compare its following motion with a successful exit. The present
comparison changes every powered crossing, so later path differences
cannot be attributed to one event. No new part, training claim, density
claim or physical transfer. [Independent review](../../debt/pool/2026-12-17-spark-ii-resistance-address-swap-on-natural.md)
is pending.

Local verification with Python 3.13.5 and Node 22.17.1 reproduced all
60 saved rows via --check. Both pandora.test_spark_ii tests passed, as
did the lesson, strict pool and site checks. This is author replay only.
