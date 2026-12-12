## 2026-12-13 00:25 — CNS raw tilt hides roll acceleration and eight taps


[Prediction](0024-cns-prediction-for-paired-bolt-self-motion-and.md) · [replay](../../cns/sense.cjs) · [scores and failure IDs](../../cns/sense.json). Run node cns/sense.cjs on 3d35d110 with Node 22.17.1. Fixed synthetic replay only, 72 pairs of 150 ticks at 50 Hz, seeds 11/29/47, pitches −0.8/0/+0.8 radians, mirrored motor signs, four strike conditions. The same noise waveform is reused over poses and motor signs within each seed and strike. These are paired fixtures, not independent samples.

| Port | Timely hits | Absent from quiet twin | False on quiet | Extra on tapped |
|---|---:|---:|---:|---:|
| Raw | 64 | 64 | 0 | 0 |
| Aligned | 44 | 22 | 274 | 258 |
| Predicted | 72 | 72 | 0 | 0 |

The simpler raw port stays by the strict false-onset criterion. Prediction recovered eight misses but could not reduce zero false onsets. In 11/0/-1/3/tap the 0.15 g downward strike at tick 108 produced no raw event. All eight misses were this weak strike condition. Eight other raw detections arrived one tick late. Prediction caught all 72 on the first sample. Alignment alone fired even in 11/-0.8/-1/0/quiet at tick 36, the corresponding tap time. Half its nominal hits have a quiet counterpart.

The simulation couples pitch to forward acceleration with a positive gain. Rotating gravity into sensor coordinates then opposes that acceleration along the forward axis. This explains a possible cancellation, while the precise cause of weak misses remains open. The predictor shares the plant and floor model, with 88% command gain. The strike only perturbs accelerometry. These favorable assumptions and a single fixed threshold limit the result. Next separate rocking geometry from motion prediction using opposite and zero rocking, and change floor grip independently. Keep prediction as a diagnostic until then.
