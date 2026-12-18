# Can Quill walk his investigation in the original arena?

Prediction before running. The frozen normal fork pupil from eab00699
should visit a wind station, reach a lookout and eat at its selected bush
using the arena's own locomotion and contact rules. Count real approaches,
completed observations and matching meals separately. Compare against
Quill with the new route disconnected on matched starts. Record misses
and deaths. No survival advantage assumed.

Lookup and reuse. L08 and L09 point to lag and missing-cue checks. The
Dreamscape fork's motor labels are radial excursions. Adapt them to
landmark bearings, keeping the real skills, competing drives and terrain.

First seed 11. Passing a landmark only after seek won produced just 82
steering ticks across eight bodies. Neither lookout nor ridge was reached.
At partial appetite the pupil chose a bush directly. Next test an explicit
appetite interface. Engage the hungry school after two nominal seconds of
digestion and feed its winning field amplitude into seek before competition.
Cap this added drive at .18. Test the same starts and retain the prior miss.

That change yielded eight ridge visits, three lookout visits and two
confirmed route meals. But on seed 23 the bugs ate 8 times against 17
without routes. All three starts combined gave 39 against 47. A route
could obscure food already in reach. Test retaining original food vision
inside three metres (nearness .85) before deciding which version to use.

## Default on the island

Run python argiope/quill_arena.py with Playwright and local Chrome.
The default replay keeps ordinary physics and the eight starting bodies,
suspending frame rendering and background schooling for 1200 ticks per
island. Its control disables only the new route input. Initial positions
matched and all 24 regular bugs created separate Quill brains. New hatchlings
take the same path on first steering. Dedicated volume bug controllers
are separate body experiments. Classic remains selectable.

The island uses field 2's frozen level fork contacts. At hunger .10 the
hungry fork chooses its first stop. The ordinal fork outputs point to
existing pairs of berry bushes and three virtual sensing locations on
clear ground. These are imposed landmarks, not new physical trees. The
wind bit at the ridge determines which lookout gives the side with more
ripe berries. The other gives the opposite. Ties use the original patch
orientation. A wind reversal affects subsequent sensing. No berry or
position is written by the adapter. The ordinary seek skill interprets
the bearing when its field wins. A change of floor suspends guidance.
Other drives can interrupt and the per-stop timeout is 550 ticks.

## What reached the legs

[Per-body counts](2028-arena-counts.json) give brain present, guided turns,
ridge contacts, lookout contacts, chosen-bush meals and total meals.
Direct means replacing food vision on all guided seek ticks. Near is the
delivered version. To reproduce direct remove the x[2] guard on seek in
the instrument template and rebuild. Run node argiope/quill_island_test.cjs
to isolate opposite winds, the appetite gate, individual memory and threat
interruption. The isolated test moves sensors by hand. Only the Chrome
replay measures walking.

| Seeds 11, 23, 37 | Ridge | Lookout | Selected bush | All meals | Spider and pit deaths |
|---|---:|---:|---:|---:|---:|
| Route disconnected | 0 | 0 | 0 | 47 | 2 and 1 |
| Direct | 8 | 3 | 2 | 39 | 3 and 0 |
| Near | 2 | 1 | 1 | 44 | 3 and 1 |

Keep near as the default. It recovered five meals while preserving a
complete investigation on seed 37. A counted meal requires the selected
bush after both samples, but nearby food vision can finish the approach.
The regression against the disconnected control and sparse completions
remain open. These are development worlds, with one additional death in
the final comparison. No general feeding or survival advantage. Next
check fresh worlds with the same food visibility and log why each trip
ended. No change to hardware, external memories or the live website.
