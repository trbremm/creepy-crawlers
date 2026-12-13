# Third palm support director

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
