## 2026-12-13 18:24 — Pillbug third go: memory of how far a roll lasts, newest-first stone memory, predictions


Owner, 18:21: "Use newest findings in genome, sensors and geometry and have another go at it". Follows LOG 2026-12-13 18:03 (accelerometer). Signed claude:in2zza.

**Lookup, and what each newest finding offers the pillbug.**
- L124 (hybrid brain, 15:02): a memory read by a mean cannot change its mind; order it by place and read the newest match. My stone strip was read as a mean and "neither helps nor hurts" (LOG 17:32, finding 5). Reuse: read it newest first.
- Rotating receiver and grown ring (LOG 17:34, 17:23): a mirror pair of contacts cancels what is symmetric about it; "the symmetry that protects one reading can erase the distinction another question needs"; turning the pair reads the blind direction. The pillbug's keep-off IS a mirror pair of whiskers, and the head-on stone sits on its blind axis (both press alike). The stall sense of 18:03 is the reading of that blind axis, and its quarter turn is the receiver turning. Named, not rebuilt.
- Same entries: a rank over the last three samples instead of an absolute threshold. Looked for a place: the stall uses "under half the usual speed". Not changed in this go (one thing at a time); noted.
- L142/L141 (vernier gene, noisy taps): a beat is two ring sizes and a re-entry. The leg clock could be such a pair so the stride can change in life. No pillbug question needs a changing stride yet. Not used; say so.
- L147 (mine): a cost is learned right only with its cause sensed.

**Looked first: why the last failures starve (trace, world 1811, 16 points, grown and designed).** Not bumps. Near stones the ground is rough and the feeler tips read it. Both bugs curl up on a clear stretch, pay for getting going (0.04 curl + about 0.09), and 0.02 to 0.4 m later the tips meet the next rough patch and the rule opens the shell again. The rule assumes a roll lasts all the way to the shelter (`distance left`); among stones it lasts as far as the next patch, which the feelers cannot see. One such wasted roll costs 0.12-0.16 of the reserve; the failing trips end 0.1-0.7 m short. Also seen: an aborted roll is booked as a cheap "getting going" (switch cost 0.094 -> 0.079), a false lesson.

**Design.**
1. Memory of how far a roll lasts: when a roll ends, its length goes on a strip (newest first). Deciding to curl, the bug counts on min(distance left, what its newest roll lasted + how far it has walked since). Age is distance: every metre walked since buys a metre of hope again. No new typed number. Controls: `runs: 'mean'` (mean of the strip), `runs: false` (the 18:03 bug).
2. An aborted roll teaches nothing about the cost of getting going.
3. Stone strip read newest first: the newest remembered touch side, fading with its place on the strip. Control: mean read.

**Predictions (stones 72 trips; 18:03 bug: naive 60, lived 62; designed 70).**
- B1. Stones arrivals rise to 66 or more for naive; gait switches per trip fall from 2.3 to under 2.
- B2. The other five arenas stay 72/72; mixed may lose a little energy if the second roll after the gravel is refused (would change my mind about "age is distance").
- B3. Newest beats mean for the roll memory (a mean of one long first roll and one aborted roll still says "half a metre", enough to try again).
- B4. Newest-first stone strip lowers bumps below 11 per trip; I am least sure of this one (the stall sense already does that work).

## Results (same day, 19:05)

**Evidence kind:** live body, frozen boards (seeds 1-3), nothing trained by gradient. 72 trips per arm and arena (4 densities x 6 worlds x 3 boards). `ARMS=hand,designed,go2,lived_go2,naive,lived,runmean,newest node pillbug/grown-probe.mjs stones` -> `pillbug/results/grown-go3-stones-20261213.txt`; other arenas `grown-go3-other-arenas-20261213.txt`.

| arrived of 72 | hand | designed | grown 18:03 naive / lived | **grown now** naive / lived |
| --- | --- | --- | --- | --- |
| smooth, mixed, gravel, ramp | 72 each | 72 each | 72 / 72 each | 72 / 72 each |
| hills | 72 | 72 | 72 / 72 | **68** / 72 |
| stones | 45 | 70 | 60 / 62 | **66 / 71** |
| **of 432** | **405** | **430** | 420 / 422 | **422 / 431** |

Energies on the five other arenas are unchanged to three digits except naive hills (.620, was .634). Stones: gait switches per trip 2.3 -> 1.8 (naive), 1.3 -> 1.2 (lived); bumps 12.0 and 14.5 per trip; walked 1.88 and 2.08 m (designed 1.36).

- **B1 held** (66; switches under 2). The lived bug arrives on 71 of 72, one more than the designed bug, for the first time ahead of it in total (431 against 430).
- **B2 failed on hills for the newborn**: 68/72, all four losses in world 1709. A newborn opens its shell on its first hill (LOG 17:32 finding 3); now its memory says "rolls here are short", it does not curl again and walks out of energy. Two of the four come from change 2 alone (`norun` 70/72: without the cheap aborted lessons its learned cost of getting going stays higher). After a childhood: 72/72. Mixed did not lose anything: "age is distance" let it roll again after the gravel.
- **B3 failed**: newest and mean of the roll strip are the same within one trip (66 against 65). Within a trip there are rarely more than two rolls to average.
- **B4 failed**: the stone strip read newest first is worse (61/72 against 66) with the same bumps (11.5). Kept the mean read. L124's result is about recalling which place a cue points to; here the strip only prolongs a turn, and prolonging the newest turn steers the bug off its scent line for longer.

**What it says.** The designer's rule asked "is the way left long enough to repay curling?" and took the way left from the scent. The grown bug now answers from its own past: how far did my last roll get? That is a second thing the body had to find out for itself after the costs: not what a metre costs, but how many metres a decision is good for. The feelers see a hand's width; the memory of the last roll is the only look further ahead it has. And the same memory hurts exactly where its first lesson was wrong (the newborn on its first hill).

**Which cases selected the rule:** the two changes were designed from one trace (world 1811, 16 points) and first run at 16 points on the test worlds; the roll memory has no typed number, so nothing was fitted, but the worlds are not fresh. Choosing mean over newest for the stone read was made on these 72 trips.

**Grown versus written, now.** Learned in life: running costs per gait, ground and slope; cost of getting going; usual walking speed; how far a roll lasts; length of the stone strip. Grown from the genome: the leg clock (also the stride window of the stall sense). Written: the want lines and G8 arithmetic (inherited), 17 typed numbers (10 cost and stone memory, 7 accelerometer), and the rules for what counts as evidence (entering is a one-off, known other cause teaches nothing, a stall needs touch, an aborted roll teaches nothing).

**Not used from the newest findings, and why:** the vernier gene (no pillbug question needs a stride that changes in life yet); the rank-of-three rule in place of the stall's threshold (not tried); the turning receiver as a new sensor (the stall's quarter turn is that idea already; a spinning shell reading the scent would only give the forward gradient).

**Next.** The newborn's first hill: the roll memory should not count a roll the bug chose to end for a cost it had only believed, not felt. The stall's threshold as a rank over the last three strides.
