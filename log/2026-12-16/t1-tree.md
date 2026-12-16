# The flexible tree in T1

“Run it in t1”

Use the acceleration-only noisy rolling twin, the same three seeds, 30 seconds from rest. Every 25 ticks imagine 25 steps starting with T1's own motor request. Send the direction of the last imagined acceleration into the existing frozen curved router. Decode the arriving leaves as a vector weighted by the forecast magnitude. Carry that vector alongside the normal forecast into the next stem input. Compare a disconnected return, elastic hinges and plastic hinges at the earlier medium load. I expect the return to change later motor requests. The alternative is that everything depends on the new wiring and no retained angle matters. Test whether plasticity changes the received signal, simulated path and the next imagined forecast. Preserve lost routes. No external steering or action selection.
## Shoebox preference

"Raise the speed limit and run him in the shoebox until I say stop. See if a preference emerges."

I expect the changing feedback to scatter the headings. Look for three consecutive nonoverlapping 5 s windows from first power, each with at least 15 powered commands, circular resultant length >= .7 and mean headings within 30 degrees of one another. Compare early and late windows, check measured motion independently. A short run is inconclusive. Device-relative headings only. Stop on owner request or the first safety trip.

## Raised cutoff result

[Physical record](../../frankenbolt-tree/preference.jsonl). First two attempts remained unpowered during startup movement and a cold forecast timeout. Allowed settling before the baseline and warm-up time only with motors inhibited. The next trial used the 200 mm/s peak gate, 160 mm/s sustained gate and 12-unit motor cap. Two powered requests at level 1 both pointed to 185 degrees. An undecoded collision notification ended the run 0.311 s from first power. Peak reported speed 130.6 mm/s. Final four speeds below 2 mm/s. No complete comparison window. Neither wall contact nor a stable heading preference can be established.

## Contact logging trial

"He's in a shoebox, collisions are expected. Ignore the collision notifications and run him until I say stop."

[Trace](../../frankenbolt-tree/contacts.jsonl). The first collision notification at frame 36 left motion enabled. Another arrived during settling. Frame 40 tripped the independent velocity check at 301.2 mm/s, 1.406 s after the first powered send. Final four speeds below 1.6 mm/s. Across 12 powered headings the circular resultant length was 0.175. The first three clustered at 187, 187 and 181 degrees before scattering. No complete five-second window. No inference of preference or actual path.

## 220 mm/s trial

"Raise the speed limit again and run him until I say stop. See if a preference emerges."

[Trace](../../frankenbolt-tree/low-drive.jsonl). Raised the peak cutoff to 220 mm/s. Reduced the motor ceiling from 12 to 3 following the previous spike. No duration limit. After 1.389 s from the first powered command, reported speed rose from 40.8 to 287.7 mm/s and ended the trial. No collision notifications during motion. Final four speeds below 4 mm/s.

All four physical starts issued their first powered command on packet 27, at 148, 185, 187 and 198 degrees respectively. Both contact-logging trials reached the speed stop on packet 40. Only one nonzero tree return preceded each stop. The latest 12 powered headings had circular resultant length 0.326. No complete five-second window. A repeatable start relative to device zero is plausible. Reconnects do not establish a common room heading. These data cannot distinguish startup dynamics from adaptation.
