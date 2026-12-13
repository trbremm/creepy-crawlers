## 2026-12-13 09:37 — Where does the second hold leave the third support

Base f8637de8. Main 9d1bee9a and local logs checked. 06:50 compared 3/4 second offsets on the old schedule. 06:22 varied the first. No matching second sweep with early stiffness found. Keep first bias 3 and third .2 ease, +6 roll, early stiffness, no entry push. Compare only second planted shoulder pitch/roll (+b,-b) for b=2.5/3/3.5 degrees. Live 6741,6747,6743,6811,6813,6817 with mirrors through 14 s at 2 ms. Require prior entry, 160 ms supported clearance on every lift, recovery and additionally supported touchdown. Report uninterrupted separately. Predict lower bias helps 6813, may cost an earlier success. Reject selector rationale unless individual choices require incompatible actions by actual passes versus best fixed bias. Tie preference 3 then 2.5 then 3.5. No fresh or reserved trials.

At second touchdown compare returning palm collider centre and COM relative to knee midpoint, then COM relative to that hand through 5.4, 5.8, 7.6, 8 and 8.16. Track both horizontal axes and the other palm. Predict increasing relative drift after the hand is down. If the lateral hand placement gap at touchdown accounts for most of the later relative COM gap with little subsequent growth, prefer placement. Compare 6811/6813 and check 6743. These are geometry diagnostics, no floor lookup in the controller. Check common prefixes and first command divergence. Only local pressure at 5.398 or earlier (20 ms reader deciding at 5.400), including 80 ms trends, is eligible as evidence.

## Result

[36 runs](../../biped/results/support_bias_dev.jsonl), six development starts and physical mirrors. Original and through-touchdown scores agree. Uninterrupted 0/12 for each bias. All 12 unchanged rows reproduce the earlier stiffness targets and scores. The first target difference was a floating-point residual of about 8e-33 radians at 5.400, not 5.402 as initially expected. Prefix frames, positions, velocities, previous controls and sensor history were identical through the decision. An initial prefix assertion stopped before export. Six timing-check rows on 6811 were byte-identical to their final repeats, counted once.

| Start | 2.5 | 3 | 3.5 |
|---|---:|---:|---:|
| 6741 | 230 | 218 | 204 |
| 6747 | 196 | 180 | loss 8.418 |
| 6743 | loss 8.324 | loss 8.314 | loss 8.306 |
| 6811 | 196 | 178 | loss 8.416 |
| 6813 | loss 8.458 | loss 8.412 | loss 8.392 |
| 6817 | 230 | 220 | 206 |

Successful third clearance ms or first lost support s. Both sides match. Retain 3 by tie rule. 2.5 gained and lost none, 3.5 lost 6747 and 6811 both ways with no gains. Best clock and retrospective bound 8/12. At 5.398, rear and palm differences (third lifting minus planted, body weight) for 6811 were .155369 and .123992 vs .195517 and .131972 for 6813, .350572 and .160791 for 6743. No available action needs that distinction. See python -B biped/check_support_bias.py for all levels and 80 ms changes.

### Where the paths split

At 3 degrees, lateral differences in mm from 6811, positive toward the hand that returned on lift two. The knee midpoint moves with the body. Hand is collider centre, not centre of pressure. Touchdown aligned separately at 4.920/4.922/4.926 for 6811/6813/6743. Other rows match absolute time.

| Start and time | COM minus knees | Returning hand minus knees | COM minus hand |
|---|---:|---:|---:|
| 6813 touchdown | -.820 | -.887 | .067 |
| 6813 5.400 | -2.597 | -.885 | -1.711 |
| 6813 5.800 | -4.824 | -2.449 | -2.376 |
| 6813 8.000 | -2.500 | -3.651 | 1.151 |
| 6743 touchdown | -3.378 | -3.117 | -.261 |
| 6743 5.400 | -10.668 | -2.567 | -8.100 |
| 6743 5.800 | -25.238 | -18.382 | -6.855 |
| 6743 8.000 | -15.028 | -21.053 | 6.025 |

6813 already differed by -.166 mm relative to the hand at 4 s. The gap grows after landing before bias onset, bottoms at -2.493 mm at 5.860 and turns positive by 6.720 on the 20 ms grid. 6743 shows the same reversal by 6.200. Fore-aft COM relative to hand also differed at touchdown (+1.892 and +4.606 mm). Neither a fixed lateral touchdown error nor continued drift in one direction explains the whole trace.

In 6813 lowering bias from 3 to 2.5 at 8 s moved COM +.962 and hand +1.000 mm relative to the knees. COM relative to hand changed only -.038 mm. This is a joint translation across the knee frame. It does not show why the hand moved or prove slip. Next separate early body motion from changing arm geometry before the hold by tracking the returning palm contact patch relative to its collider. No new selector, training or reserve evaluation.
