# Can Cajal change his mind while he works?

Owner request "Improve it more", continuing the [original school](0826-cajal-school.md) at a0225685. Prediction before running. L124 suggests favouring recent evidence when a cue changes and L210 suggests matching commands before the first eligible event. Reuse the third tap, paired specimens, same pulse geometry and report rule. Give probe contacts a shorter lifetime and strengthen recent choices in proportion to reward above a fixed baseline. The same trace should weaken a disappointing choice. No wire identity or transition flag enters the pupil.

I expect a cost on stable wiring but over 80% correct on the last 16 blind reports after each change pooled across three births, beating both continued v1 learning and frozen v2. Test the first eight choices separately. If blind performance stays low or a frozen pupil follows the changes, reconsider adaptation. Check a mid-block restart and cut only probe writes. No claim beyond one instrument family.

## Results on the live simulated bench

[Commands and checkpoint guide](../../cajal/README.md). [Totals](../../cajal/reversal/scores.json). V2 retains the v1 volume and report contacts. Each rewarded or penalized probe updates its contact to 0.9 times the old value plus 1.1 times (reward minus 0.55) times the signed choice, face normal and local activation, clipped to +/-2.5. We supplied the learning rule and the pace of grading. This comparison tests the whole rule and does not isolate decay. The same 480 lessons precede each lifetime. V1 reproduced the a0225685 training transcript hash and checkpoint per seed.

Six alternating cable changes at variable intervals per life, first change to left. Fresh paired specimens on channels 4 and 1 or 3. Each block ends with 16 ungraded trials after 32 to 56 graded ones. Fixed controls differ only in socket order. Each birth is a repeated measure. The 288 reports are not independent births.

| Blind correct of 96 | V2 | V1 | V2 probe frozen | V2 all frozen | Fixed V2 | Fixed V1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | 92 | 73 | 74 | 74 | 91 | 91 |
| 29 | 85 | 65 | 64 | 65 | 81 | 87 |
| 47 | 88 | 68 | 69 | 68 | 89 | 89 |

Across all 1,132 attempts including adaptation, V2 diagnosed 1,000 correctly against 818 for V1. Useful socket choices rose from 51/144 in the first eight after each change to 138/144 in the last eight. Freezing only probe contacts left 72 and 74 respectively. First actions matched before intervention. With fixed wiring the entire six-report blind deficit came from seed 29. Each V2 restart 13 trials into block three reproduced the remaining rows and final state in a separate offline process.

This is evidence of reward-guided adaptation within the same apparatus. The live volume chooses one probe per case. The school still provides the problem, reward, reset and timing. No general wiring map, independent inquiry, density sweep or hardware result. Next vary the gap between graded attempts and look for the limit of useful feedback. [Independent verification pending](../../debt/pool/2026-12-17-cajal-can-relearn-a-moving-probe-assignment-in.md).
