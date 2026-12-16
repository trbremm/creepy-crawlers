## 2026-12-12 00:07 — Unpaired directional routing meets the tree bar through 128 leaves

[Prediction and protocol](0003-prediction-for-unpaired-directional-field.md) · [Raw results](../../ribbon/tree/results/router_field_20261212.json) · [Replay](../../docs/volume/router.html#field-transfer) · [Earlier routed tape trial](https://github.com/trbremm/creepy-crawlers/blob/f4fd87c2/log/2026-12-11/1517-fly-compiler-routed-tape-and-regrasp-results.md#routed-tape)

Ran `python ribbon/tree/router_field.py ribbon/tree/results/router_field_20261212.json --replay docs/volume/router_field_replay.js` with PyTorch 2.6.0 CPU and one thread. All three curved mixed-reach checkpoints were fixed before this test, each with the previously published test radius of 0.8. Each checkpoint saw 12 conditions per size and arm (placements 6121–6123 × ½×, 1×, 2× and 3× points). The protocol advanced past eight leaves when both directional arms passed all 36 conditions. There were no training runs, checkpoint selections or threshold changes.

| Leaves | Arm | Fresh routes | Live changes | Withdrawals | Same-phase rival sets |
|---:|---|---:|---:|---:|---:|
| 8 | Unpaired and paired, each | 288/288 | 2,016/2,016 | 288/288 | 504/504 |
| 8 | Phase-masked radial | 288/288 | 2,016/2,016 | 288/288 | 0/504 |
| 8 | Radial | 0/288 | 0/2,016 | 0/288 | 0/504 |
| 32 | Unpaired and paired, each | 1,152/1,152 | 4,608/4,608 | 1,152/1,152 | 2,232/2,232 |
| 32 | Phase-masked radial | 1,152/1,152 | 4,608/4,608 | 1,152/1,152 | 0/2,232 |
| 32 | Radial | 0/1,152 | 0/4,608 | 0/1,152 | 0/2,232 |
| 128 | Unpaired and paired, each | 4,608/4,608 | 18,432/18,432 | 4,608/4,608 | 9,141/9,144 |
| 128 | Phase-masked radial | 4,608/4,608 | 18,432/18,432 | 4,608/4,608 | 0/9,144 |
| 128 | Radial | 0/4,608 | 0/18,432 | 0/4,608 | 0/9,144 |

Unpaired results at 128 leaves were 11/12 full conditions for each seed. Both directional arms failed at the same socket (zero-based 96) in placement 6123 at ½×. Its +50° nominal rival lay 24.13° from the displaced emitter's tangent, or 24.28° from the paired-marker axis, at distance 0.429. Both cones accepted it. The rival reached activity 0.974–0.983 while the intended receiver also lit. The three misses are repetitions of one geometry with three checkpoints. The other unpaired rivals were below threshold. The unpaired success at eight leaves matched the prediction. The larger probe exposed a limit of the chosen aperture even with a paired marker.

At the tree deadlines and the following two ticks the directional arms produced zero unexpected active nodes, including internal branches. In the 128-leaf unpaired tree the weakest correct leaf was 0.953 and the strongest off leaf was 0.0221 or less. All changes settled by tick 7 and all withdrawals by tick 8 there. A radial socket could keep the field active after the root went low.

Every arm had the same signal points, radial kernel, tick budget and candidate receiver pairs. The phase and cone masks changed which links contributed. The paired arm consumed a passive marker per emitter. The unpaired arm received its orientation from that emitter's local frame and used the same explicit 25° angular filter. Point-copy normalization and the mean of receiver activities followed the project's shelf convention. A sixfold exact-duplicate check preserved the hearing and one-tick output to floating-point tolerance.

This supports using analytic emitter orientation for address-only routing on these layouts. The fork address and local mean-to-gate join still supply gate drive. The emitter frame and aperture still supply direction at the emission port. The source harness still supplies root drive and withdrawal. Retire the analytic orientation scaffold when a local directional response reproduces the isolation bar with fresh placements, including the low-density boundary cases. No timing, write-confirmation or stored-bit behavior was tested here. A write port still needs its own payload/marker skew and retained-state test.

Next compare the closest rival angle and target coverage under matched jitter, starting with the ½× failure. A tighter aperture may exclude this rival and lose intended receivers elsewhere. The 15° paired result already showed that cost. Keep the 128-leaf port off the shelf until target acceptance and rival rejection both pass on fresh placements.
