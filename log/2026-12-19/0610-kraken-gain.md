# Can a weaker bilateral input preserve the correct reach and finish sooner?

Supplemental check #847 on 3e2778892. L231 points to the [reserved
challenge](0510-kraken-challenge.md). Use every one of its 192
live decisions. Primary panel is the 52 double purchases. Also
report singles and all decisions. Freeze pressure, mask, voltage,
pose, pupil and listening fees. At the supplied bilateral terminals
multiply voltage by 1, 1/8, 0 and -1. Require exact original replay
including work and trajectory hashes. Test each seed separately.
To pass, 1/8 must improve on-time correct holds and retain every
originally correct full hold in every body. Count lost and gained
cases separately. Predict some earlier contacts but failure of
that strict gate because even 1/8 can saturate the supplied tanh.
Preserve 80 and 104 tick work and sign errors. No tuning or training.

## Method

Lookup L02 warns that gains can depend on the receiving body.
No Pandora growth case matched. Reuse the frozen order-four Voice
fringe and MuJoCo forks. The supplied routeLight function applies
tanh to eight times the voltage times the sine of the eye angle.
Scale voltage after learning and sensing, immediately before that
function. Never provide a target or preferred movement. The live
mantle supplies commands. The comparison uses the same centered
body poses and exposure streams from #835, with no hive.

From the repository root with Node 22 and Python 3, offline.

    foreach ($i in 0..2) { node kraken/k19_gain.mjs kraken/results/moire-v1 $i kraken/results/k19 }
    python -B -S -m kraken.k19_gain
    python -B -S -m unittest kraken.k19_gain_test

One physical run per gain and encounter. Each starts at the same
saved state after 124 dark steps and lasts 104 ticks. A full hold
needs 25 consecutive contacts beginning by index 79. Early means
completed by that index. Work is integrated actuator effort. The
direction column scores the upstream pressure side before gain.
Wrong counts downstream wrong first contacts. Gained and lost
are relative to the original under matched targets.

## Results

768 physical forks, 192 live decisions at each gain. All original
rows matched #835 on restart, including the full pose and control
digests. Zero matched all 52 prior paid silence digests. Identical
delivered voltages produced identical endpoints and traces within
a body. All first contacts held for 25 ticks, with no simultaneous
hits or misses. Each gain cost 18.30 in listening fees overall,
including 7.80 for the 52 double purchases.

|Panel|Gain|By 80|Full|Wrong|Work 80|Work 104|
|---|---:|---:|---:|---:|---:|---:|
|Double|1|19|39|13|4836|6662|
|Double|1/8|19|39|13|6342|9160|
|Double|0|26|26|26|3787|5185|
|Double|-1|13|13|39|4836|6662|
|Single|1|44|118|22|16417|24996|
|Single|1/8|65|118|22|25934|37156|
|Single|0|70|70|70|10331|14049|
|Single|-1|8|22|118|16417|24996|
|All|1|63|157|35|21254|31659|
|All|1/8|84|157|35|32277|46316|
|All|0|96|96|96|14118|19233|
|All|-1|21|35|157|21254|31659|

**The primary gate failed.** No double reached earlier at 1/8.
Across all trials the weaker gain preserved every correct full
hold and did not correct a wrong first contact. The pressure
reader still picked 157 correct sides upstream in every condition.
Inverting gain lost 144 full holds and gained 22. Silence lost 72
and gained 11. The body can still reach on a cancelled signal.

|Seed|Full at both positive gains|Early 1 to 1/8|Earlier contacts|Wrong 1 / 1/8 / 0 / -1|
|---|---:|---:|---:|---|
|101|54|29 to 50|48|10 / 10 / 32 / 54|
|211|51|7 to 7|0|13 / 13 / 32 / 51|
|307|52|27 to 27|28|12 / 12 / 32 / 52|

All 21 extra timely holds came from one body on single openings.
For seed 101 the negative unit return moved first contact from
index 56 to 55. The 25th tick then fit exactly. Its positive unit
return moved from 50 to 49, already on time. For 307 the negative
unit moved from 51 to 50. These are repeated responses to the same
effective stimulus, not 21 independent discoveries. The 104-tick
work total rose about 46 percent. Input magnitude cannot substitute
for measuring physical effort. The current record does not separate
work before and after the first touch.

## Overnight handoff

Proceed to #848. Keep motor gain separate from candidate timing.
Before using this aggregate as an improvement, test deadline
sensitivity and work by contact phase under the earlier rotations.
No tuning, deployment or new movement policy. Sixteen prior tests,
three gain tests and 43 growth tests passed. Verification pool open.

Supplemental intake 0610 contains one local completed check, with
Codex assistance and zero GPT-free passes. Other help and turns
unknown. Eleven other Council members unmeasured. Preserve the
0540 bank check and original 0141 slate separately. Reserve #836
for the first pass from 07:30 Amsterdam.
