## 2026-12-14 11:02 — When should Librarian doubt a cue

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L70 Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler], [ear])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

### Prediction before running

Continue 069cd756 on local/librarian-late. Can the price school child use only its own return and its own action to notice a reversal? The earlier child scored 4760 then 3760 per 640. Lesson L70 warns that surprise has other causes. Compare a change in the address binding with ordinary unlucky draws. Reuse the delayed latch in late.py and original consumer from value.py.

Use both previous transfer shelves. Independent uniform cues and prices, requests drawn with replacement from value_child.MIX and fair 5/15 prizes. First 16 encounters stable, then 16 more stable or reversed with equal prior weight, no change signal. Test the negative control first. Both-route misses should be equally likely across worlds since only the unreachable role loses. If rates differ, reject this assumption. Count runs of 1–4 consecutive nonpositive returns, either all actions or commitments alone (pause on both). Flip both cue bits once, effective on the following encounter. Compare exact expected net points with never switching. Predict one miss switches too early, and two or three commitment misses beat never switching in the equal mixture. Reject if false switches outweigh recovery. Record early alarms, late alarms, utility and a replayable example. No tuning. Stop at this one comparison.

### Result

Keeping both routes made mistakes uninformative about this reversal. Of 160 weighted encounters buying both, 12 missed in either world. Among the 480 commitments the count rose from 120 to 220. In this experiment a positive return always means success because even the smaller prize exceeds rent. The alarm only reads the return sign and whether both routes were bought.

| Switch after | Stable points | Halfway reversal points | Equal mix | False switch by 32 on stable |
|---|---:|---:|---:|---:|
| Never | 238.00 | 213.00 | 225.50 | 0% |
| Two commitment misses | 218.03 | 226.11 | 222.07 | 70.86% |
| Three misses counting every action | 233.41 | 218.83 | 226.12 | 19.41% |
| Three commitment misses | 232.42 | 220.35 | 226.38 | 23.80% |
| Four commitment misses | 236.67 | 216.01 | 226.34 | 6.13% |

Three narrowly leads the eight tested alarms under the stipulated equal mixture. Four gives up 0.04 expected points and avoids about three quarters of those false switches. Two failed the prediction. It gains the most on reversal alone, partly because 44.80% switched before the midpoint. Three switched early in 11.77% of lifetimes and during the second half in 45.55% of changing lifetimes. An alarm on the last encounter earns nothing. Against never switching, three needs a reversal probability above about 43.2%, four about 30.6%. These thresholds assume the same 32 encounters and change time.

For a concrete path take shelf 1, cue 00, high price and D requested four times. The default protects B and A. After three misses, flipping 00 to 11 makes the fourth commitment protect D and A. The same run can happen under stable demand. A commitment success resets the streak, buying both pauses it.

Run `python librarian/replay.py`. [Compiled alarm and exact integration](../../librarian/doubt.py) · [All scores](../../librarian/doubt.json). Integer path weights over 640 outcomes per tick include the cost of each actual choice. A separate probability recursion checked all 16 alarm scores and terminal probabilities. Both prior shelves agree because role weights agree. This is a finite closed-loop simulation, with the frozen inherited policy and actual consumer paths. The alarm, threshold choices and sole candidate repair are external experimental designs. No autonomous discovery of a new mapping, no cost for alarm memory and no claim of learning the switch. Reopen if reversal must compete with a different cause of misses.
