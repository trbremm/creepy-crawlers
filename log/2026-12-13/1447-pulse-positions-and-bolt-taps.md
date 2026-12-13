## 2026-12-13 14:47 — Pulse positions and BOLT taps

#49. Can choosing a fold from the pulse position eliminate #48's timing hold? Can we improve the BOLT tap language? Manager coordinating, separate blind dynamics and project readers. Before testing. Blind objection: with seam fixed on D to A the next state must be negative A. Project alternative: reverse the retained square and put the sign change on B to A. Both require reporting the moved seam. Compare straight and reversed routing and a local rule preferring the occupied neighbour immediately after A, with the same physical cell and sign, no phase arithmetic or waiting. Predict automatic 8→12→8 matches all assisted pushes. Check every signed starting position and mixed intervals, count failures. If the next flash slips despite a positive first neighbour, reject the solution. No claim about arbitrary phases.

On the receiver use origin/main ab2db6f2 sphero/TAP_LANGUAGE.md and the actual local TapEar.listen frozen hard weights (identical hash to main). Test proposed S M L = .25 .60 1.20 seconds with independent 50 ms Gaussian gap jitter, clean, .25, hard, three independent batches. One record per saying, two framed sayings, accept an unambiguous reading, refuse disagreement. Try a provisional four-word code SS here, LL stop, MM again, SL me. Blind reader warns MM loses a middle knock and looks like L, so separate word and letter modes. Project adviser predicts better coverage, likely below 90% on hard. Measure correct, wrong and withheld, including single knocks and disagreement. A rise in wrong commands matters even if recall improves. No hardware. Stop at paired replay and one diagnostic. Treasurer supports three fresh batches, no training.
First result before extension. sphero/results/phase_fold.json. Forward fold scores 8/15 and reverse-enabled 12/15, matching the assisted motion. Four of six align from synchronized starts. Both failures have negative carriers. 8→4 cells with pulse at index 4 blocks every one-piece removal. Preserve these limits. Try also folding the occupied prefix back to A, leaving A fixed, allowing other sites to move. A negative pulse must meet the seam just after A so that its first arriving lap stays negative. Compare both additions separately. No carrier sign edits. Prediction: all six synchronized transitions but not a packet on A itself.
First language run sphero/results/tapwords_phase.json: hardest 63 correct / 4 wrong first, 126 / 6 repeated (288), easy 229 / 0 to 276 / 0. Check fresh batches 5601,6103,7321. Compare complete-only repeats, veto inconsistent partials and unique intersections of two partials. A surviving pair can be either gap or their sum. Predict veto reduces wrong answers, accepting partials alone may cause errors. Score legacy quick and spaced separately using existing rhythm. No unframed or cross-vocabulary inference. Treasurer funds this diagnostic.

### What changed at D

[Play](../../docs/frankenbolt/index.html) · [Runtime](../../docs/frankenbolt/live.js) · [Forks and six transitions](../../sphero/results/phase_orientation.json) · [First comparison](../../sphero/results/phase_fold.json)

At tick 49 the packet stays on +B as the path grows to A B E F C D. At 101 it stays on +D as E and F retire. Forward A B C D puts D third, so A lights at 106. A D C B puts D first. The same D goes on to C at 102 and B at 103 rather than waiting. Crossing B→A makes it negative at 104. At 108 it is positive at A. The surviving cells stayed at their grid coordinates through both edits. All 133 drives and ball positions match #48's assisted run, 12/15 hits and 3 extra pushes. Forward-only had 8 hits and 7 extras. Reversing the wiring and moving the seam mattered. Retiring different empty sites alone did not rescue this schedule.

The rule acts one step after two matching gaps with prior error. Among allowed folds prefer the occupied cell immediately after A, then fewer relocated sites and simpler folds. Preserve carrier identity, sign and A. A prefix bend can reverse the order from the first neighbour to the pulse. If that first neighbour is negative, place the inversion on the outgoing side of A so its first return is still negative. One edge per tick throughout. No timestamp-based correction, blanking, hold or packet write. The selection, permitted shapes, gap measurement, growth decision and polarity rule are supplied algorithms. This is a geometric way to implement a timing choice. It does not discover the rule. Atomic refolding may relocate cells and rewire multiple contacts. No physical swept-motion test.

| Allowed edits | Synchronized changes | Arbitrary signed forks |
|---|---:|---:|
| Forward strip | 3/6 | 9/72 |
| Also reverse | 4/6 | 17/72 |
| Reverse and bend | 4/6 | 30/72 |
| Reverse and orient seam | 5/6 | 34/72 |
| All three | 6/6 | 60/72 |

Six ordered changes among 8, 12 and 16 start aligned and run five new periods. Score all ticks after the edit. Forks separately impose every site and sign one step after a cue, with the next positive arrival due N−1 ticks later and the following one N ticks after that. Impossible single-strip removals counted as failures. All remaining failures with the full rule are on A. A packet already at A cannot return after N−1 unit steps in these cycles. The argument does not generalize to all rhythms. Running programs have n+3 scalar operations per step plus a finite host-side candidate search at edit time. The ring stores route and seam orientation. The old hold mode remains a replay control only.

Run `node sphero/check_phase_fold.mjs`, `node sphero/check_phase_orientation.mjs`, `node sphero/check_frankenbolt.mjs`, `python sphero/check_frankenbolt_page.py`. The latter compared the new page with the 133-tick JSON and exercised desktop and phone-width controls. Fixed the test to read UTF-8 seam labels. A forced contraction initially failed on an occupied strip. Kept blocked cases in the denominator instead of dropping those forks.

### Two chances to understand a knock

[How to try it](../../sphero/TAP_WORDS.md) · [Reader](../../docs/bolt/tapwords.js) · [Exploration](../../sphero/results/tapwords_phase.json) · [Fresh pairs](../../sphero/results/tapwords_fresh.json)

Stationary synthetic accelerometer replay, existing 16-direction frozen hard ear (training seed 11, 5000 steps), no ground truth passed to receiver. Three independent batches of 24 pairs per class per sensor, not three training seeds. Each saying is a separate 4.2 s recording including quiet calibration, fresh draw of sensor and onset noise, minimum gap .13 s. This costs twice the recording time and an explicit frame boundary. No rolling between sayings. A single isolated 1.2 s gap can arise from LL, MM or SL with a missing knock. Reject it as a complete word. No new motor link.

Correct / wrong / withheld on four proposed words, 288 per row. First and repeated use the same first recording. Repetition takes a sole complete answer or agreeing complete answers. Two conflicting complete answers withhold.

| Sensor | First | Repeated | Require compatible fragment | Also accept unique fragment intersection |
|---|---|---|---|---|
| Clean | 238 / 0 / 50 | 274 / 0 / 14 | 274 / 0 / 14 | 280 / 0 / 8 |
| .25 | 124 / 0 / 164 | 196 / 0 / 92 | 193 / 0 / 95 | 210 / 0 / 78 |
| Hard | 83 / 4 / 201 | 147 / 5 / 136 | 141 / 5 / 142 | 157 / 6 / 125 |

Hard batch correct counts went 27→48, 26→49, 30→50. The fragment veto cost six correct without reducing wrong. Fragment intersection confused 17/144 hard legacy quick or spaced pairs with words, versus 5/144 for complete-only. Zero false word answers on 864 separate paired quiet, single, step and hum controls. Hard stop alone was only 20 correct, 2 wrong, 50 withheld out of 72. Do not mix modes. Keep complete-only as an explicit opt-in. Exploratory double letters on hard reached 145/216 correct with four wrong, below the 90 percent bar.

The existing quick/spaced two-knock rule on 144 hard cases went from 95 correct and 8 wrong to 110 and 10 when repeated. Its hard false commands on 288 noncommand pairs rose from 8 to 15. Leave the existing automatic language alone. The repeat experiment improves coverage but cannot be relied on for stopping. One checkpoint, independent twin recordings and no real-ball evidence. Geometry was not used to invent missing knocks.

Run `node sphero/tapwords.cjs --example` for selected rescue 56010034. `node sphero/check_tapwords_fresh.cjs` reads stored scores. For new reproductions run `node sphero/check_tapwords.cjs NEW.json` and `node sphero/check_tapwords_fresh.cjs FRESH.json` with unused names. The first schedule and the diagnostic used disjoint seeds.

Decision. Both advisers agree on the limits of the phase and tap claims. Keep the signed fork and the cross-language check. The latter caught errors that quiet controls missed. Treasurer supported the paired replay and one diagnostic. Roughly twelve minutes elapsed including two advisers, browser checks, several minutes of CPU tap simulation and recording. Token totals unavailable. No evidence batches or credit. Outstanding 2,614,784 cached, 38,057 uncached and 12,612 output tokens, none cleared. Next ask whether word shapes with distinct surviving gaps can disambiguate a missing tap without a third saying.
