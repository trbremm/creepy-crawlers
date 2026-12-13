## 2026-12-13 09:43 — Silence needs a covered window


[Prediction and specialist exchange](0941-prediction-for-silence-with-a-blind-tick.md) · [observer](../../cog/missing_event.cjs) · [test](../../cog/check_missing_event.cjs) · [18 rows](../../cog/results/missing_event.json)

At 95 ms of darkness, a fly expecting a short gap is overdue. One expecting a long gap is still waiting. Hide just the short window's final onset sample and that first answer becomes unknown. A hidden pulse and no pulse then give exactly the same observations.

Run node cog/check_missing_event.cjs --show for the boundary traces. Run node cog/check_missing_event.cjs for the full JSON. Node 22.17.1, frozen school seeds 1-3, new repeated pairs 52/119, 69/143 and 79/154 in both orders. These are isolated constructed comparisons, not independent animals or held-out school qualification.

After five real pulses, #12 scores hypothetical onsets at 60 and 140 ms. Exactly one strong and the other quiet selected the correct phase in 18/18 histories. Ambiguous probe controls stay unknown. The handwritten watch supplies the [school bounds](../../fly/rhythm_handoff/API.md), clock and coverage memory. Read one rising-edge bit and its validity per ms. Assume one expected event, reliable history and no competing sources. A blocked retinal frame need not hide a 14 ms light. The experiment supplies validity at the onset port. No changes to the food gate.

| Rule | False alarms across 738 legal arrivals | First alarm relative to first overdue tick on 18 omissions |
|---|---:|---|
| Selected legal window | 0 | exact, 84 or 159 ms |
| Fixed 84 | 414 | exact short, 75 ms early long |
| Fixed 159 | 0 | 75 ms late short, exact long |
| Contiguous strong range around selected probe | 0 | 7-13 ms late short, 12-79 ms late long |

The last comparison scans hypothetical ages 1-320. In 11/18 histories the first overdue score met or exceeded the weakest legal score. For seed 1 after gaps 52,119,52,119 both 83 and 84 scored 0.999741109955545. No threshold on that single score separates them.

The watch records its verdict after processing 83 or 158 and publishes it at the next tick opening. All 738 single holes within the expected window gave unknown, all 1,449 outside gave missed on omission. Results were identical with a pulse hidden under the hole. A pulse on the final tick prevented a miss. All 36 late recoveries (+1 and +17) cleared the alarm on arrival and kept the miss on record. Pending with armed=false is idle. Re-arm separately for another event.

Both specialists reviewed the comparison and attributed the deadline to supplied bounds. Follow-up control suggested by the temporal specialist, after seeing the results: swap only the window assignment, leaving scores fixed. All 18 omission times shifted by 75 ms in the wrong direction for their phase. All 738 legal arrivals triggered alarms because short arrivals precede the swapped opening and long arrivals follow the swapped close. This deliberately wrong mapping shows what the join supplies. It does not show the probes are necessary given raw gap history.

Next uncertainty from the lab specialist: can a live onset detector certify coverage and recover phase after a hidden edge? No inference about agency or a learned deadline.
