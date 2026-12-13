## 2026-12-13 09:51 — Does graded easing help with the stronger recovery clock

Base 03543684. No matching sweep. Earlier amplitude study predates +6 roll and early stiffness, later comparisons held .2 or changed gains. Keep 3 second bias, +6 returning roll, 8.88 stiffness ramp, no entry push. Compare 0, .2, .5 ease on identical 8.160-8.580 envelope, flat until 8.360 then linear taper, live 2 ms through 14 s. Same six development starts and physical mirrors. Require 160 ms supported clearance, intact entry, recovery, supported return each time and final loading. Also report original and continuous metrics.

Prior 20 ms local readings at 8.158 minus 8.078, lifting minus planted knee difference grew .013-.014 in 6817/6741, .021 in 6747/6811, .025 in 6813, .044 in 6743. Predict first pair need no easing, middle pair benefit from .2 vs zero, 6813 might need .5, 6743 too far. Strong easing could instead disrupt clearance. Test full outcomes against best common clock (.2 wins ties then zero). Only incompatible wins justify a selector. No learning or fresh trials.

If no additional recovery, diagnose 6811/6813/6743 on the .2 baseline from second touchdown through 5.800. Compare palm collider, loaded contact centre, and instantaneous body point velocity at loaded contacts, distinguishing migration of pressure from sliding relative to the stationary floor. Expect movement of the loaded location may outstrip integrated tangential motion. Use diagnostic geometry only, record unloaded gaps and avoid conflating collider motion with sliding.

## Result

[36 live runs](../../biped/results/support_grade_dev.jsonl). Six development jitters with physical mirrors. Original and through-touchdown scores 4/12, 8/12, 4/12. Full uninterrupted 0/12. All 12 baseline target hashes and scores reproduced. Frames and local pressure match through 8.160. Successful entries show third supported clearance ms followed by first support break in absolute seconds, after touchdown. Failures show the first disqualifying loss. Both sides match.

| Start | 0 | .2 | .5 |
|---|---|---|---|
| 6741 | 230 / 8.958 | 218 / 8.958 | 198 / 8.964 |
| 6817 | 232 / 8.960 | 220 / 8.960 | 202 / 8.966 |
| 6747 | loss 8.372 | 180 / 8.932 | loss 8.458 |
| 6811 | loss 8.370 | 178 / 8.930 | loss 8.458 |
| 6813 | loss 8.350 | loss 8.412 | loss 8.440 |
| 6743 | loss 8.296 | loss 8.314 | loss 8.370 |

The low and intermediate pressure predictions held. Higher easing failed to save 6813 and removed four successes relative to .2. Zero lost the same four. Neither gained any. Even retrospective selection gives 8/12. No evidence that this port needs a graded learned readout on this menu.

## Second landing diagnostic

[Six live repeats](../../biped/results/support_grade_contact.jsonl) of the .2 arm on three starts and their mirrors exactly reproduce the pulse rows. This observer uses simulation contacts only offline. One force-bearing contact per loaded returning hand tick. Compare world horizontal collider centre displacement, displacement between loaded contact locations, and the 2 ms left sum of instantaneous palm material velocity at each loaded contact relative to stationary floor. Jacobian times pre-step velocity matched rigid-body spatial velocity at every contact. A changing contact point need not track one piece of skin. Finite-step sums are not exact slip distances.

From 5.000 to 5.400 in 6811 the collider moved forward 16.989 mm but the contact location only 5.481 and integrated point velocity 4.120 mm. During the same window 6813 gave 17.311, 5.354 and 4.001. Large collider travel overstates tangential movement here.

From 5.400 to 5.800, lateral mm toward the returning side:

| Start | Collider | Loaded endpoints | Integrated loaded point velocity |
|---|---:|---:|---:|
| 6811 | -.446 | -.844 | -1.312 |
| 6813 | -1.592 | -1.720 | -2.066 |
| 6743 | -14.311 | -13.246 | -12.454 |

6743 fell to or below .01 body weight on the returning palm at 5.618, 5.620 and 5.634 (two episodes). No location or velocity was imputed there. Endpoint differences span gaps, velocity sums omit them. Others stayed loaded. The larger lateral migration in 6743 includes substantial tangential motion. The prediction that contact migration would exceed integrated motion does not hold for the two closer starts. This cannot establish that sliding caused a later failure.

Next compare advancing just the second stiffness ramp by 520 ms against unchanged while keeping every target and third schedule fixed. Ask whether the earlier catch already useful on lift three reduces the 5.4-5.8 lateral motion and adds actual supported third lifts. Count losses against .2 and reject the change if it only alters contact motion.
