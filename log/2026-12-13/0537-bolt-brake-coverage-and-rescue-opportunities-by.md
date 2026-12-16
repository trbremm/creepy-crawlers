## 2026-12-13 05:37 — BOLT brake coverage and rescue opportunities by seed and floor

Parent audit verified 24/32 ordinary, 28 delivered, 21 silent and 24 fallback, no second-hold differences in endpoint signs. Four gains were seed 3 slick and three losses seed 1 slick. All 192 effort-copy outcomes matched. Challenge. Was the gain exclusive to one seed or were there simply more opportunities?

Verdict. Seed 1 also benefited with failures to rescue. Most opportunities were seed 3 slick. There were no nominal-floor failures, so that comparison cannot establish whether a failed nominal return is recoverable. Continuous retreat improved on both floors at 40 ms. The grid supports an opportunity explanation for part of the concentration, not equal effectiveness across seeds and floors.

Integrated moving simulation. New 108 seed/floor/bearing/strength combinations. Six matched noise worlds were reused across pilot seeds, floors and strengths. Run no shove and +/- x .035 g equivalent impulse at tick 154 independently for 324 trajectories. The host samples every fifth tick, aligned with the supplied knocks. Frozen edge and memory, two consecutive rounded positions, 8 mm eligibility. A single opposing 100-unit request lasts 100 ms. The underlying privileged 20 ms pilot continues its own effort copy and resumes immediately after. Lost override means its native wheel request continues unchanged at the actuator. This is assumed wiring, not a sensed report or established hardware feature. On no command the ordinary trajectory is the exact fallback. No online seed, floor, channel or intervention selection.

At 40 ms dispatch, 260/324 ordinary origin returns became 280/324. Of 64 failures only 35 were eligible and came from 15 distinct starts. 20 rescues span 12 starts. Repeated push branches are paired sensitivity tests.

| Pilot / floor | Eligible of 54 | All ordinary failures | Eligible failures | Rescued | Mean extra retreat mm | Mean path change mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 nominal | 33 | 0 | 0 | 0 | 6.44 | -1.60 |
| 1 slick | 36 | 12 | 4 | 4 | 8.64 | +3.67 |
| 2 nominal | 0 | 0 | 0 | 0 | — | — |
| 2 slick | 0 | 0 | 0 | 0 | — | — |
| 3 nominal | 30 | 0 | 0 | 0 | 5.07 | -2.82 |
| 3 slick | 33 | 52 | 31 | 16 | 11.25 | +3.97 |

Both means are over eligible branches. Retreat uses the source projection relative to the original start, with negative position at tick 230 counting as success. Path is total Euclidean travel from 150 to 230. More retreat does not always mean shorter travel. No 40 ms branch regressed even on continuous projection. With exact pilot and host events at 105 and 150, the two slick groups rescued 3/3 and 12/25, so the seed 1 result is not solely from mismatched cue timing.

| Dispatch ms | Eligible rescues / 35 | Starts with rescue | Strict losses | Continuous regressions / 132 | Extra retreat mm | Path change mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 28 | 14 | 0 | 0 | 11.31 | +.63 |
| 40 | 20 | 12 | 0 | 0 | 7.93 | +.95 |
| 80 | 3 | 3 | 0 | 24 | 2.19 | +1.82 |

No sampled wrong-direction brake ticks. At 40 ms no push rescued 8/11, negative push 4/12 and positive push 8/12 among eligible failures.

Coverage is a larger limitation near threshold. Per strength out of 108 branches the host captured both exact taps 18, 60 and 108 times at .125, .135 and .235 g. The pilot did so 0, 54 and 108 times. Eligibility was 12, 48 and 72. Of 132 eligible, 108 had both exact histories. Another 12 had host 105/150 versus pilot 106/151 and 12 host 110/150 versus pilot 106/150. The rule can act on timing differences. Omitting either knock packet removed all 132 requests. Omitting tick 155 after the plan was formed changed none of them. One held override needs no renewal packet. A truly lost override yields ordinary results by construction.

Run node volumes/bolt_pascal/opportunity.cjs NEW.json and node volumes/bolt_pascal/check_opportunity.cjs NEW_REPORT.json. Preserved results/opportunity.json and results/opportunity_check.json include unmodified host packets for the first-plan counterfactual, per-slot actions, omissions and breakdowns. Missing-packet replays sharing a first plan reuse its actual trajectory. This relies on the one-shot hold and no subsequent controller access to the host stream.

Next question. Does the earlier 20 ms advantage survive an asynchronous packet clock and weak non-knock interference? Count false first overrides, missed genuine opportunities and endpoint losses relative to leaving the pilot alone. Current benefits are conditional on aligned knocks, simulated actuator fallback and ideal 20 ms steering.
