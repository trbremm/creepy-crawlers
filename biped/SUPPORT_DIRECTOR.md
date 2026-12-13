# Third palm support director

## Graded ease review 56083e2e41405e1dc65557e7787ddb5490d094a7

Keep .2. [Pressure predictions, all outcomes and matched palm diagnostic](../log/2026-12-13/0951-does-graded-easing-help-with-the-stronger.md). First 0/.2/.5 screen with 3 degree second bias, +6 roll and early third stiffness. All clocks pass 6741 and 6817, only .2 passes 6747 and 6811, none pass 6813 or 6743. Mirrors match. Best clock and retrospective selection 8/12 including touchdown. Uninterrupted 0/12. The larger pre-action knee trend on 6813 did not justify stronger easing. Six development starts only. No training or private tests. Queue open.

The loaded contact moves differently from the collider. During 5.4-5.8 s the lateral integral of point velocity against the floor was -1.31, -2.07 and -12.45 mm in 6811, 6813 and 6743 respectively. The last had two brief unloading episodes. Next compare advancing second stiffness alone by 520 ms with unchanged, preserving all targets and the third clock. Measure tangential motion and gains/losses in full passes. No inference of causality from contact traces alone.

    python -B biped/check_support_grade.py
    python -B biped/toddler_support_grade.py --seeds 6813 6743 6811 6747 6741 6817 --out grade_repeat.jsonl
    python -B biped/toddler_support_contact.py --out contact_repeat.jsonl

Pressure keys are sample ms, lifting minus planted knee and palm loads. Contact records every 2 ms from second touchdown give body weight fraction, contact count, collider xy in mm, then when loaded contact xy, point velocity xy and speed in mm/s. Positive axes forward and toward returning hand. Observer has no control input.

## Second hold review 64d5f4929c88ad7d38d97bdd267c0f8017725327

Keep 3 degrees. [Bias screen, individual passes and geometry](../log/2026-12-13/0937-where-does-the-second-hold-leave-the-third.md). Fixed early stiffness, .2 ease and +6 roll, no entry push. 2.5 and 3 passed the same 8/12 including touchdown. 3.5 lost 6747 and 6811 on both sides without gains. No choice rescued 6813 or 6743. Uninterrupted 0/12. Best retrospective choice 8/12. Local pressure through 5.398 s differed before the 5.400 decision, but no incompatible successful choices were found.

At 3 degrees, 6813 minus 6811 lateral COM relative to returning hand was +.067 mm at second touchdown, -1.711 by bias onset, -2.493 at 5.860 and +1.151 by 8 s. 6743 also reversed. In 6813 lowering bias moved hand and COM about 1 mm together relative to the knee midpoint at 8 s. Next distinguish collider motion from contact patch motion during 4.92-5.8 before inferring slip. No learning or private starts. Queue open.

    python -B biped/check_support_bias.py
    python -B biped/toddler_support_bias.py --seeds 6811 6813 6743 6741 6747 6817 --out bias_repeat.jsonl

Geometry in mm uses forward and toward-third-planted axes. Pairs are world knee midpoint, then COM, returning hand and opposite hand relative to that midpoint. Pressure columns are third lifting and planted knees then palms in body weights, keyed by sample ms. Only the pre-command pressure is eligible for a later selector.

## Entry review 19bc188028c1a1802309bbd98894d73b5398fb9e

Keep the stiffness clock unchanged. [Entry comparison and all starts](../log/2026-12-13/0921-can-a-short-shoulder-push-protect-third-entry.md). A +3 degree outward roll on the upcoming lifting shoulder for 160 ms starting 7.840 or 8.000 changed no pass/fail outcome. Same target budget, different background gains. Both and no change passed 6741, 6747, 6811, 6817 and their mirrors. 6743 and 6813 still failed. Best clock and retrospective bound 8/12 including touchdown. Uninterrupted 0/12. All development, no fresh trials triggered, reserve sealed.

In 6813 the early push removed only .716 mm of a 3.057 mm lateral COM difference from unchanged 6811 at shift onset. Three isolated knee losses remained before 8.480. Even allowing a diagnostic restart, clearance was 158 ms. The latest tested decision at 8.000 has pressure through 7.998 and 80 ms history. No effective deadline or incompatible choices established. Next locate when the 6811/6813 separation first grows during the second hold, before increasing the command. No sensory selector justified yet.

    python -B biped/check_support_entry.py
    python -B biped/toddler_support_entry.py --seeds 6813 6743 6741 6747 6811 6817 --out entry_repeat.jsonl

The later runner also exports entry losses and diagnostic clearance. Raw pressure keys are decision ms with one tick lag, lifting minus planted side rear and palm loads in body weights. The trace is time, lateral and backward COM offsets, tilt and minimum support. Sensor data never chooses the action.

## Release review, frozen 4c85ba8f996e5b649beb6577a4172227b2305a1c

**Use the earlier stiffness clock as the new comparison.** Fixed .2 pulse and +6 roll. Third stiffness alone moves 520 ms earlier to 8.88-9.28 s. The same smooth ramp, peak, caps and targets apply. Neither touchdown nor pressure triggers it. Damping alone at the same time failed to add a recovery. [Prediction, drift trace and results](../log/2026-12-13/0905-does-earlier-stiffness-catch-drift-during-the.md).

| Batch | All clocks pass | Only early stiffness passes | No clock passes |
|---|---|---|---|
| Selection | 6741 (218 ms) | 6747 (180 ms) | 6743 (loss 8.314) |
| Fresh development after freeze | 6817 (220 ms) | 6811 (178 ms) | 6813 (loss 8.412) |

Each row includes physical mirrors with the same results. In each batch unchanged / earlier stiffness / earlier damping score 2/6, 4/6, 2/6, including supported touchdown. Uninterrupted 0/6. Best retrospective choice 4/6. The same clock wins both batches. Only three independent jitters per batch. Reserve sealed. No learned readout or live tuning. Queue open.

The COM paths already differ by 15 mm laterally at 8.88 in 6741 and 6747. Earlier stiffness reverses 6747 lateral drift before the old ramp starts. All four stay loaded from 9.584 s on 6747 and 9.580 on 6811. Next isolate incoming state versus early shift in 6743 and 6813 while keeping this recovery clock. Demand incompatible successful actions before schooling a selector.

    python -B biped/check_support_release.py
    python -B biped/toddler_support_release.py --seeds 6741 6747 6743 --out release_repeat.jsonl
    python -B biped/toddler_support_release.py --seeds 6811 6813 6817 --out release_fresh_repeat.jsonl

The runner checks identical frames and position, velocity and previous control hashes through 8.880, plus identical target hashes throughout. Trace columns every 20 ms from 8 to 10 s are time, COM toward planted side and back (m), tilt (rad), drop (m), minimum support (body weight). Diagnostic only. Scores use every 2 ms.

## Landing review 84e14d1d649d9e8ac20802fd2e3108cab0fc84d5

[Prediction, failures and raw runs](../log/2026-12-13/0851-can-the-returning-shoulder-save-the-eased-third.md). No rescue. Crossed off/.2 transfer pulse with neutral and +/-6 degrees of third returning shoulder pitch or roll on both landing waves. The timed movement remains the only driver. First two lifts untouched. All 12 neutral scores reproduced and every offset matched its neutral frames through 8.740 s. Original assess_sequence and additional supported touchdown both give best clock 2/6 and retrospective ceiling 2/6. Only 6741 and mirror recover, with every choice except -6 roll. Full-window uninterrupted 0/6. No incompatible winners, no fresh or private starts, no training.

6743 fails before landing can act. In 6747 the pulse permits supported touchdown with every offset. +6 roll delays violation longest. Its 8.934 knee dip reverses at 8.944. Persistent absence starts at 9.638, after the landing waves end at 9.390. Recovery becomes mathematically impossible at 10.760, before drop at 10.932. The first export recorded only end-window recovery. Use the corrected window repeat for first exclusion. Physical irreversibility remains unknown. Compare the same +6 command in 6741, continuously loaded from 9.046. Next inspect drift through release in these two traces before changing another command.

    python -B biped/check_support_landing.py
    python -B biped/toddler_support_landing.py --seeds 6747 6741 6743 --out landing_repeat.jsonl
    python -B biped/toddler_support_landing.py --seeds 6747 6741 --pulse-only --candidate 0 6 --out contacts_repeat.jsonl

The later runner includes contact intervals and the corrected exclusion time. Trends are [ms from 8 s, rear difference change, palm difference change] sampled every 20 ms relative to 8.158, lifting side minus planted side in body weights. Before/after first lost support are separate offline groups. No tilt filter or floor diagnostic enters control. Lab #8 open.

## Initial action review

Local review checkpoint fc8ad4bf18672daa231acdd92006248f7e7a6ccf on 87569fdfa3c4cb676836028a329ab94f06599348. Lab #8 remains claimed. [Predictions and amendments](../log/2026-12-13/0834-can-easing-the-third-transfer-preserve-knee.md). Development only. No private runs, trained weights or candidate for qualification.

## Decision

Stop schooling at the action gate. Even knowing the outcome of every available choice gives 2/6, tied with doing nothing. This rules out a gain from selecting once among these 15 schedules on these starts. It leaves continuous feedback, earlier preparation and independent landing control open.

MuJoCo 3.3.7, 2 ms live physics and scoring to 14 s without resets. Mirrors exchange physical sides and reflect initial velocity. Each row gives the same results on both sides. Times below are seconds from trial start except clearance in ms.

| Jitter | Pair clearance | Third script | .06 sustained ease from 8.16 | Outcome across common choices |
|---|---|---|---|---|
| 6741 | 242, 252 | 232, returns | 220, violation 11.218 | Script, .02/.04 sustained and .1/.2/.5 pulses recover |
| 6743 | 236, 264 | knee loss 8.296 | loss 8.300 | None recover |
| 6747 | 240, 256 | knee loss 8.372 | 184, violation 9.248 | None recover |

Original assess_sequence requires 160 ms supported clearance before first loss on every lift, intact entry softening, recovery windows and whole-run posture/contact limits. Pair 6/6, script 2/6. The same successes hold through touchdown. Stronger uninterrupted support through each 3 s window gives **0/6 even for the pair**. In 6741 the first palm returns at .922 and knee load disappears at 1.172. No third-only action can prevent that. Keep both scores.

A .06 switch at 8.360 still gave 186 ms on 6747, at 8.380 zero. This brackets clearance only. A fixed .2 pulse also gives 184 ms here while retaining 6741. Recovery still fails. On 6743 even cancelling the entire shift from 8.16 until 8.36 then tapering cancellation to zero at 8.58 loses support at 8.412.

## What the body could feel

The 07:20 standing lateral row swap motivated separate loaded-side readings. The standing estimator has different contacts. Borrowed the supervisor's local touch zones with package import support. At 8.160, lifting minus planted side rear pressure in body weights was .0643 / .1723 / .0856 in table order, palms .0331 / .0949 / .0453. At 8.160 and 8.240 both levels and 80 ms changes order the two early losses above the success at every 2 ms phase of a 20 ms sampler. The last reading is already one physics tick old. Outgoing shift is identical within each phase, so its independent predictive value is unknown. All six stream permutations average .5 pairwise concordance, as do disconnected and clock ties. Fixed replay only, two distinct comparisons, no live sensory advantage claimed.

## Reproduce from root in PowerShell

    python -B biped/toddler_support_replay.py
    $env:OMP_NUM_THREADS=1
    New-Item -ItemType Directory support_repeat
    foreach ($m in 'shift','pulse','fine') {
        python -B biped/toddler_support.py --mode $m --seeds 6741 6743 6747 --out "support_repeat/support_${m}_dev.jsonl"
    }
    python -B biped/toddler_support_replay.py --directory support_repeat
    python -B biped/toddler_support.py --mode deadline --seeds 6747 --out support_repeat/deadline.jsonl

Raw [shift](results/support_shift_dev.jsonl), [pulse](results/support_pulse_dev.jsonl), [fine](results/support_fine_dev.jsonl) and [deadline](results/support_deadline_dev.jsonl) include failures. 132 runs including repeated controls and 12 separate timing probes. Shift predates touchdown fields. Pulse initially logged 11 s as touchdown in some zero-clearance cases. Ignore touchdown without an interval, corrected in runner. The audit compares repeated reference scores with and without touch.

Timed servo, preload, gains, lift, landing and shift envelope remain scaffolds. The ease port scales the third shift vector only. No floor data drives it. Next compare the same .2 pulse with a separate landing correction versus changing the incoming state during second shoulder release. Require a recovered failure and matched starts needing incompatible actions before training a 20 ms graded reaction. If the uninterrupted criterion governs all lifts, start at the first return instead. Freeze before any independent test.
