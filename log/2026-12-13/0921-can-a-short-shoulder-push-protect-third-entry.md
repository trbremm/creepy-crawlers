## 2026-12-13 09:21 — Can a short shoulder push protect third entry across release

Base 33b9e2ff. Fixed stiffness clock, .2 shift pulse and +6 landing. At 8 s 6813 COM is already 11 mm away from the upcoming planted side versus 8.4 in 6811 and 24.5 in 6743. Try one smooth +3 degree outward roll target on the shoulder planted during the second landing (next lifting side). With hand planted, expect a reaction toward the upcoming support. Compare same sin-squared bump lasting 160 ms at 7.84 (during release), 8.00 (after), and none. Equal target area, not necessarily equal torque since gain changes. Predict earlier action helps 6813 more than later, 6743 too far. Falsify if no additional full pass or later works as well. If no gain locate where COM and support change sign before considering other actions.

Compare 6741,6747,6743,6811,6813,6817 with mirrors. All are development. Every tick 2 ms through 14 s with prior entry and recovery, each supported clearance >=160 ms plus supported touchdown. Report uninterrupted separately. Require matched prefixes. Save local lifting minus planted pressure and 80 ms trends at decision time with one physics tick lag. Only actual pass discordance matters. If any rescue, bracket the latest working clock onset for that case on a 20 ms grid after the successful schedule up to 8.16 or first failure (no monotonicity assumed beyond that first bracket). Freeze the best original common clock and both alternatives before fresh development 6851,6853,6857 plus mirrors. No reserved starts.

Localization. Earlier 6813 knee dip lasted only 4 ms and now moves 22 ms later. Repeat 6813 and nearby success 6811 on both sides, same three arms. Count 2 ms losses before 8.48 and compare longest subsequent supported clearance through 9.40 even after the first disqualifying dip, diagnostic only. If 6813 has >=160 ms there the original early dip alone may explain failure. Otherwise a longer interruption or a short lift also limits it. Preserve official score unchanged.

## Result

[36 live runs](../../biped/results/support_entry_dev.jsonl) and [12 diagnostic repeats](../../biped/results/support_entry_detail.jsonl), six development jitters with physical mirrors. Original / 7.840 / 8.000 all pass the very same 8/12 including touchdown. Retrospective bound 8/12. Full uninterrupted metric 0/12. All prefixes, earlier scores, neutral targets and reference scores matched. Clearance ms by clock, or absolute first lost support in seconds for failures, on both sides.

| Start | Original | Before | After |
|---|---:|---:|---:|
| 6741 | 218 | 224 | 222 |
| 6747 | 180 | 188 | 184 |
| 6743 | 8.314 | 8.320 | 8.316 |
| 6811 | 178 | 188 | 184 |
| 6813 | 8.412 | 8.434 | 8.422 |
| 6817 | 220 | 226 | 224 |

6813 at 8.160 was 14.080 mm away from the upcoming planted side versus 11.023 in unchanged 6811. The earlier push cut that to 13.364, the later to 13.820. At 8.400 the earlier push still left 13.521 vs 10.528 mm. It acts in the expected direction but cannot close the incoming gap. This comparison does not isolate COM as the cause. The planted-side rear patch loses load on 8, 3 and 5 ticks before 8.480. Early losses are at 8.434, 8.446, 8.466. Even restarting the clearance counter after dips for diagnosis yields only 142, 158 and 152 ms vs 178, 188, 184 for 6811. Two obstacles remain, entry continuity and clearance duration. Posture recovery alone cannot supply either.

No successful intervention deadline established. At the latest tested decision 8.000, 7.998 touch gave rear/palm differences .04931/.03606 body weight for 6813 and .04563/.03155 for 6811. At 7.840 their latest rear differences were ordered the other way (.02137 vs .02252) but palm and 80 ms rear trends were already higher in 6813. Full table via python -B biped/check_support_entry.py. This is descriptive only. No incompatible choices, fresh trials, policy or new sensing justified. Keep the unmodified stiffness clock.
