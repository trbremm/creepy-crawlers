# Does one reading help choose the next probe?

Review from 1522d5a6, main a822c0ab. Lookup Cajal probe returned L162 on active probing and external calibration. Reuse that boundary. The school sets timing, receptor gain and the number of questions. Prediction for a future transfer test is that an informative first sample improves the second choice even with new sensor gains. Withdraw that claim if a blind second choice ties it. This review rechecks existing branch evidence only.

Run with Python after fetching origin.

~~~python
import json
import subprocess
from statistics import mean

def read(path):
    return json.loads(subprocess.check_output(["git", "show", path]))

v2 = read("3274e831:cajal/reversal/scores.json")
for arm in v2:
    print(arm, v2[arm]["blind"], v2[arm]["first8"], v2[arm]["last8"])
v3 = read("732817cf:cajal/inquiry/scores.json")
for seed, row in v3.items():
    assert row == read(f"732817cf:cajal/inquiry/{seed}.json")["scores"]
    print(seed, row["live"], row["blind_choice"], row["erase"])
for arm in ("live", "blind_choice", "erase"):
    print(arm, sum(r[arm] for r in v3.values()))
data = read("d16cdc20:chorus-arrow/outer.json")
assert sorted((d["seed"], d["fast_port"]) for d in data) == [
    (s, p) for s in (91, 92, 93) for p in (0, 1)]
for arm in data[0]["rows"]:
    print(arm, *(mean(d["rows"][arm][k] for d in data)
                 for k in ("fast", "lag16")))
~~~

[Reversal](https://github.com/trbremm/creepy-crawlers/blob/3274e831/log/2026-12-17/0844-cajal-reversal.md) answers the prior socket-switch question. Useful choices rose from 51/144 to 138/144 between first and last eight graded probes after changes. Blind reports were 265/288 versus 206 for V1. Stable wiring cost six reports (261 versus 267). The entire update rule changed.

[Two probes](https://github.com/trbremm/creepy-crawlers/blob/732817cf/log/2026-12-17/0849-cajal-investigation.md) tests a separate pupil and task. Each birth saw 30 fresh networks with four matched single cuts each. A fixed pair separates at most three positions given the supplied wavefront measurement and balanced cases. Live scores 117, 82 and 116 of 120 exceed 90 in only two births. Hiding the first sample during choice two cost 72 correct reports pooled. Erasing it later cost 29. The second action can itself retain information.

[Chorus](https://github.com/trbremm/creepy-crawlers/blob/d16cdc20/log/2026-12-17/0849-outer-seams.md) calibrated independent inlet gains before fitting readers. Three seeds with two assignments each. Absolute load improved fast capacity and pulse recall over fixed gain. Common gain recovered some of the pulse gain. Manual attenuation retained better pulse recall. No learned task priority.

[Overnight report](https://github.com/trbremm/creepy-crawlers/blob/3c3351bb/log/2026-12-17/0847-dreamscape-morning.md) flags 334 entirely stalled rounds for Yin out of 480. The timed histories were outside the commit. This motivates retaining a blocked-path check without attributing the stalls to Spark or to memory growth. All leads remain provisional. See [design](../../BRAIN_DESIGN.md).
