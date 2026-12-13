## 2026-12-13 03:07 — BOLT steering replay leaves opposite retry effects intact

Parent audit confirmed 44/44 rescue perturbations, three of four marginal loss crossings, .420–.572 mm degradation and 414/663/698 retries. Challenge. Could different steering after the brake explain the poorer endpoint?

Verdict. My prediction that steering would explain a substantial portion of the loss failed. Holding either steering stream common preserved both effect signs on the original and all four paired perturbations. These are within-world diagnostics, not evidence for a general policy.

Use world 142132 seed 3 slick. The original marginal loss had delivered first command with missing receipt and a positive terminal shove. Its robust rescue contrast had dropped first command and sustained positive shove. Both conditions vary delivery and shove together here, so the contrast alone does not identify which created the initial physical difference. Within each condition, rerun 0 and 50 from identical histories until the second 100 ms slot, record all ordinary pilot wheel commands after takeover, then force each recorded sequence on each post-brake trajectory from tick 161. No hidden state or future wheel action goes into the runtime reader.

Signed endpoints in mm at tick 231. Negative means return. Rows give second hold, columns the post-takeover stream. Diagonal cells are natural continuations.

| Case and second hold | Zero-arm steering | Half-arm steering |
| --- | ---: | ---: |
| Marginal, zero | -0.07717 | -0.07568 |
| Marginal, half | +0.42091 | +0.42333 |
| Rescue, zero | +2.70446 | +3.02011 |
| Rescue, half | -8.92014 | -8.53952 |

Marginal live cost +0.50050 mm. Under common commands +0.49809 or +0.49901 mm. Steering alone changed endpoints by +0.00149 or +0.00242 mm. Rescue live improvement 11.244 mm. Under common commands 11.625 or 11.560 mm. Across all four perturbed marginal pairs common-steering costs ranged .432–.558 mm and rescue improvements 11.486–11.699 mm.

First divergence. The same sensor packet at tick 156 preceded [0,0] vs [50,50]. Motors, rim, pose and acceleration first changed at 157. Both resumed [203,-44] at 161 in both scenarios. The marginal pilot first changed its actual steering request at 178 from [208,-37] to [208,-38]. The rescue changed at 166 from [204,-43] to [203,-43]. Neither goal nor motor vote diverged. The marginal x velocities at takeover were -.09836 vs -.09847 m/s. The corresponding rescue velocities were -.10287 vs -.09109 m/s. Equal opposing motor power had little translational effect in one case and appreciable effect in the other.

Information at deadline. The same sampled x positions 951, 936, 922 mm at ticks 146, 151 and 156 and the same first request +100 gave both cases identical progress and change. Signed forward acceleration at 156 was .06105 g marginal and .04430 g rescue. The earlier two sampled acceleration packets were identical. The frozen .02214 g cutoff discards that distinction. It declines both. The simulated hidden rim-to-body speed difference was .05851 m/s versus zero at 156. The model caps floor impulses under slip. This suggests a cause of weak braking but no slip sensor is assumed. A cutoff selected on this pair would be post hoc. The pilot still supplies 20 ms knock detection and privileged steering.

Reproduce with node volumes/bolt_pascal/steer_cross.cjs NEW.json. It reads results/either.json and results/perturb.json, checks exact original endpoints, common pre-action packets and replayed commands against the actual subsequent plant input. Saved results/steer_cross.json holds four trace streams per case in row-major table order from 146 through 231. Independent projection from final pose and source angle verified every endpoint within 1e-9 mm.

Next question. Does the acceleration magnitude beyond the existing cutoff predict low incremental braking benefit on new matched-progress cases, or merely identify shove timing? Independently cross direction, duration and delivery as in 0237. Compare continuous response to a half pulse at takeover and final retreat. Use slip only as a diagnostic label. A new readout must beat the cheaper acceleration rule without receiving hidden body state.
