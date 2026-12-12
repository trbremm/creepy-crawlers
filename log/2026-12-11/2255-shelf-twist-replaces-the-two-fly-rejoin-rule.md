## 2026-12-11 22:55 — Shelf twist replaces the two-fly rejoin rule

[Prediction and pass conditions](2253-prediction-for-replacing-the-two-fly-rejoin-rule.md). Ran `python fly/pair_assembly/rejoin.py fly/pair_assembly/rejoin_bench_20261211.json docs/fly/rejoin_replay_20261211.json` with the three existing `nangle_avg` checkpoints. No training or checkpoint selection. The original method pilot gained one optional injection port for the positive range spring. The quiet arm writes zero there. The replacement twists and projects the need vector using the frozen angle part's field readout. The private altitude and gap-rate states still run independently in each fly.

| Live controller, same 12 worlds each | All criteria | Distant starts | Safety limits |
|---|---:|---:|---:|
| Handwritten reference | 12/12 | 6/6 | 12/12 |
| Rejoin port quiet | 6/12 | 0/6 | 12/12 |
| Each of three shelf checkpoints, 1× | 12/12 | 6/6 | 12/12 |

The reference and all shelf arms stayed inside the spacing band for the entire final window in each world. The quiet arm spent zero of that window inside the band on all six distant starts. All arms cleared the altitude, tilt and minimum-separation limits. The shelf outcomes repeated across both mirrored orientations. Mirror fixtures checked straight wiring, one reflection, two reflections and swapping which physical side sees the peer. The signed lateral component reversed at one seam, the longitudinal component stayed the same and exchanging the flies reversed the whole bearing. These are port geometry checks, with mirrored-body outcomes judged independently in the live comparison.

On fixed inputs, all 27 checkpoint × density × placement combinations at 1×–3× passed (RMSE .036–.082, full cue at least .881 by 12 ms after arrival, release at most .045 within 12 ms and zero output at zero need). At ½×, 4/9 passed and RMSE was .065–.253. Each placement replayed 96 independent cue/need sequences and four paired holds. The maximum absolute Python-to-JavaScript port error was 0.00000815 across an additional fixed trace read by each browser-runtime export. The live comparison used the first assigned 1× placement, the same 12 worlds per arm and three independently frozen flight checkpoint sets. Need was fixed at 1 in the live shelf and reference runs. The low and intermediate need tests were isolated.

The shelf composition can take over the positive separation-to-urge rule on these fresh worlds and is available in the flight replay. The hand reference remains available. Ideal range and bearing, conversion to excess range, supplied social need, heading/altitude commands, crowd avoidance, range-rate damping and radial drive composition still support the result. The next uncertain link is whether the compound eye can supply a distance cue at these gaps. Replay equal-gap scenes that vary apparent size and visibility before connecting any visual cue to the live port. The other strong scaffold candidates are the antennae's turn commitment (held direction and release) and the spatial biped's simulator-force resistance sense (opposing load with command and motion carried separately).

An independent rerun reproduced both JSON files byte for byte. Replaying the original method pilot on its earlier holdout reproduced its saved results exactly. The replay controls for both datasets passed a Node DOM fixture.

[Isolated metrics and live scores](../../fly/pair_assembly/rejoin_bench_20261211.json) · [Recorded positions](../../docs/fly/rejoin_replay_20261211.json) · [Flight replay](../../docs/fly/index.html#rejoin)
