## 2026-12-12 23:52 — An arm can soften its grip before timeout

[First prediction](2342-arm-yield-prediction.md) · [Second prediction](2346-sucker-prediction.md) · [Toy](../../docs/tentacle/index.html) · [Coupling](../../docs/tentacle/self-sense.mjs)

In Feeding choose Self-sense → Watch → Try long hold, then Ease grip. The same one-arm scene restarts when switching modes. Watch holds to 6.04 s. With Ease grip the ball last touches at 0.82 s (start of tick 41). At 1.36 s the existing controller reports a slip after 26 missing contact samples. This is a selected development example, segment 8 zero-based, 90 degrees, far mouth. Back to feeding restores the ordinary scene. Off remains the default. No claim about long-run nutrition.

### Live evidence

One 16-section arm in the page engine, contact reflex buffered, twist active, spatial shear on. Same placed ball in each pair. Three starting segments × eight bearings at 45 degree intervals for development. Six of those cases were pilot cases. Interleaved test angles 22.5, 112.5, 202.5 and 292.5 degrees, 12 additional pairs per distance. One frozen checkpoint and deterministic geometry. A trial ends on the first slip, delivery or timeout. It cannot assess reacquisition. Load measure is the time integral of summed squared outer-section shear, up to 30 ticks or earlier termination. It is not mechanical energy. Compare far trials where every run lasts at least 30 ticks.

| Mouth and cases | Off → Ease grip deliveries | Early slips | Timeouts | Mean end time s | Summed early shear integral |
|---|---|---|---|---|---|
| Near development | 24 → 24 | 0 → 0 | 0 → 0 | .108 → .101 | .1003 → .0895 |
| Near new | 12 → 12 | 0 → 0 | 0 → 0 | .220 → .140 | .0970 → .0769 |
| Far development | 0 → 0 | 0 → 9 | 24 → 15 | 6.04 → 4.39 | .7681 → .6178 |
| Far new | 0 → 0 | 2 → 6 | 10 → 6 | 5.20 → 3.71 | .3803 → .3007 |

All 12 new far pairs showed lower early integral, down 20.9% in aggregate. The existing [fixed contact reach bound](../2026-12-11/2203-far-mouth-carry-has-a-fixed-contact-reach-limit.md) explains why it matters where the animal holds. Near trials include instant deliveries. Test slower, reachable holds before treating relief as useful for feeding. Yield bend remains a comparison because the first prediction failed. Near total down 11.2%, contact ticks 129 → 121, far total up 3.4%. Both modes have identical delivery counts to Off on development cases. Watch matched the unmodified early strain and contact traces, ending tick and deliveries at zero degrees on each segment and distance.

### Which parts do the work?

Each outer segment reads the previous requested planar and depth muscle differences, joint speed projected along that request and simulated shear magnitude. The [export](../../cog/export_change_pair.py) compiles the actual twoway_s2 forward strips, 3 and 11 slices at 1×. Mean interior x gives short and long memory. Watch leaves muscles alone. Yield bend reduces the differential command on rising strain. Ease grip takes the strongest local product of sustained shear and short drive minus positive travel, rectified. Every fifth tick a slower pair samples that product. Its long output scales the arm's suction. The sensor scales, projection, pooling, five-tick sampling, gain and motor coupling are hand scaffolds. The relay supplies memory. No distance, timeout or food flag is fed into it. The simulator supplies strain. This is not a learned struggle sense. An equally weak fixed grip has yet to be tested.

### Retrofit candidates

1. At the sucker control port compare Ease grip with a matched constant reduction and a replay with movement disconnected. Preserve reachable long carries. Use the existing short/long part as a frozen input to a reaction school only if movement adds selectivity.
2. At the grip location port compare the original fixed touch estimate with a moving peak on the existing drum skin. Track whether the ball actually travels toward the tip before changing the hook. The far bound motivates transferring the hold.
3. Keep the depth contact reflex separate. It already reads relief and travel. Compare its input capacitor with the two strip outputs on the matched intermittent-touch and dropout traces before replacing it. Check timing and false triggers in free movement.

### Reproduction

From root run python cog/export_change_pair.py and python walk/tentacle_toy/multi/self_sense_browser.py. The page verifies 124 Python samples at startup and on a fresh pair to 1e-5. The Chrome test checks live scene replay, both end times, ordinary feeding and the planar toggle. Add --serve to the browser script to preview the local docs on port 8873.

Run node walk/tentacle_toy/multi/yield_probe.mjs --loosen with neither, either or both of --far and --fresh. Omit --loosen for the earlier bend comparison. Raw [near](../../walk/results/tentacle_loosen.json), [far](../../walk/results/tentacle_loosen_far.json), [new near](../../walk/results/tentacle_loosen_fresh.json), [new far](../../walk/results/tentacle_loosen_far_fresh.json). History rows store zero-based tick, grip relief, squared shear sum and ball contact.
