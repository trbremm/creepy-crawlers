## 2026-12-12 00:19 — BOLT effort does not flag stale anticipation on matched approaches

The two parts should stay separate. Across six matched simulator worlds, neither the raw 100 mm comparator nor the exact counter passed the replay bar in any world. The learned field passed in 0/6 worlds for each of its nine checkpoint/placement combinations. The independent forecast bar also passed in 0/6. See the [pre-run prediction](0017-prediction-for-matched-bolt-effort-and-velocity.md).

### What the sensor evidence saw

| Arm | Nominal sustained, first high after shove | Slick free and brief, fraction of late queries high | Released cases quiet in the recovery window | Worlds meeting all conditions |
|---|---:|---:|---:|---:|
| Raw gap ≥100 mm | 1,100–1,220 ms | 100% in every world | 2/6 | 0/6 |
| Exact consecutive count = 3 | 1,180–1,300 ms | 100% in every world | 2/6 | 0/6 |
| Learned field ≥.08 | 1,180–1,340 ms | 100% in every world and setting | 2/6 per setting | 0/6 per setting |
| Effort muted, same freshness mask | No crossing | 0% | 6/6 per setting | 0/6 per setting |

The 240 ms detection deadline passed before nominal-floor evidence accumulated. At that deadline the rounded displacement gap was only 22–35 mm under sustained opposition. On slick floors every variant was already slipping enough to cross the raw comparator within three ticks of onset, with the highest-drive world already above threshold at onset. All learned and exact arms also stayed high during slick recovery, where forward motion had resumed. The muted field ranged from −.0142 to .0118. No quiet sample cleared the comparator in the scored slick windows, so the field's ability to bridge a quiet sample supplied no extra discrimination here.

### What the velocity sockets forecast

The table gives the reduction in mean 280 ms displacement error versus a zero-displacement forecast, in mm across the three worlds per floor. Positive numbers favor the socket forecast.

| Floor | Free approach | Brief shove | Sustained opposition | Recovery after release |
|---|---:|---:|---:|---:|
| Nominal | +134.6 to +190.1 | +86.1 to +126.9 | −2.1 to −1.8 | +76.5 to +108.0 |
| Slick | +45.1 to +45.6 | +34.3 to +36.5 | +24.6 to +27.7 | +21.6 to +23.5 |

Sustained opposition held forward travel at zero. On nominal ground the stock forecast averaged about 2 mm more error than zero across the approach queries. On slick ground it still predicted lateral drift, reducing 31–33 mm of mean error to 5–6 mm. That is a useful motion prediction during an axial stall. At identical 120 mm current range, the late socket also changed the motor proposal on 30/30 approach queries in every shove and sustained replay. This confirms a directional write and a downstream response on those inputs. The proposal commands never moved the body.

### Reproduction and limits

```powershell
node sphero/replay-bolt-effort-velocity.mjs bolt-histories.json
python volumes/bolt_effort_velocity.py bolt-histories.json bolt-replay.json.gz
```

[Recorded histories and results](../../volumes/results/bolt-effort-velocity-2026-12-12.json.gz). These are 24 fixed simulator histories with no new training. The effort checkpoints are `effort_lp94_s1` through `s3` at 1× and jittered placements 11, 29 and 47. The three drive/noise/heading settings repeat across floors. The stock motor uses frozen seed 11, with the late socket policy from `LiveRecall`. The bench hands it delayed tracker pose and velocity, fixed target bearing and range, and a forced late-approach start. The toy's recall offset is outside this probe. The evidence inlet receives a handwritten comparator on integer-mm-rounded coordinates and a same-sample encoder/IMU freshness mask. The rig samples the encoder every 40 ms, with the aligned pair delivered 60 ms from acquisition. Repeated aligned samples hold both memories; the acceleration socket still gets its own fresh 20 ms stream and stock periodic tracking refresh. Opposition is a prescribed constraint on body translation and velocity along the initial drive axis, with the lateral kick and shell dynamics left in the replay. The 280 ms forecast uses a displacement centroid only for scoring, with plant truth withheld from both parts. The approach score starts 160 ms after the shove, so it leaves the first 160 ms open. This test covers prescribed open-loop drives and a planar axial stall with potentially useful sideways motion.

The motor's socket inlet takes an arrow field and a range. The effort part presents a scalar, and this experiment found no standard scalar connection that would make it a confidence input there. The cue and forecast each independently failed the stop criterion, so there was no closed-loop or hardware run. A follow-up cue test could compare recent motion shortfall projected onto the intended direction, while retaining the lateral forecast for steering.
