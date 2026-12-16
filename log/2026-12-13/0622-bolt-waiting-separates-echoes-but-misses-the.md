## 2026-12-13 06:22 — BOLT waiting separates echoes but misses the brake window

Parent recount at 20 ms confirmed five aligned vs three body clean saves, all 16 parallel false admissions, zero of 16 for each changed direction, and 24/24 parallel histories matching before tick 153. Synthetic heading only. Rejecting genuine turns cost no strict rescues there.

Challenge. Is a parallel impostor separable by amplitude, quiet baseline or waiting one host packet when strength overlaps? Verdict. A quiet baseline removes the split-edge disturbance, and a delayed return check rejects the echo. Neither separates the isolated spike from the real knock on the aligned host. The extra packet cost all immediate rescues.

Fresh 24 fixture combinations, three seeds, two floors and four angles with four reused noise streams, each tested at .145 and .220 g. All share an actual .235 g first arena knock. The second world-frame vector was injected into both the pilot and observer in body coordinates with the original [1,-.25,.1] shape, or peak only, peak plus .6 echo at +100 ms, or opposing half-amplitude samples one packet apart. These are acceleration stimuli, not physical impulses to the sphere. Another condition adds a genuine event three ticks after the impostor. All five phases observed, 120 histories per condition and strength. No information about the kind of event enters the policy.

The immediate controls retain the frozen onset, older memory and progress. Strong requires edge >= .18 g. Quiet requires previous packet norm <= .05 g. Wait tests only continued signed movement at the next packet. Return adds packet norm <= .05 g at that time. Dispatch takes 20 ms after the chosen packet and the override holds for 100 ms. The resulting first action is 20 or 120 ms after capture. Ordinary 20 ms privileged pilot runs while waiting and resumes immediately afterward. When no override occurs, ordinary motion remains. Native effort accounting, synthetic timing and assumed fallback only.

For each strength, genuine repeat at tick 150 produced 100 ordinary retreats out of 120 phase histories. Immediate and quiet each intervened 16 times and saved three without losses. Strong preserved all three at .220 but discarded all weak requests and rescues. Waiting with either rule still intervened 16 times but rescued none. The three rescues at both strengths were the same seed 3 slick fixtures 278101, 278102 and 278103. No claim of six independent improvements.

Single controls below count overrides / additional failed approaches relative to ordinary. Each intervention on these controls is false even when the endpoint sign survives. Clean singles always approached with zero overrides.

| Single disturbance | Strength | Ordinary approach / 120 | Immediate | Strong | Quiet | Wait | Return |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Split edge | .145 | 120 | 16 / 0 | 0 / 0 | 0 / 0 | 16 / 0 | 16 / 0 |
| Split edge | .220 | 120 | 16 / 1 | 16 / 1 | 0 / 0 | 16 / 0 | 16 / 0 |
| Isolated peak | .145 | 20 | 16 / 3 | 0 / 0 | 16 / 3 | 16 / 0 | 16 / 0 |
| Isolated peak | .220 | 20 | 16 / 3 | 16 / 3 | 16 / 3 | 16 / 0 | 16 / 0 |
| Echo | .145 | 20 | 16 / 3 | 0 / 0 | 16 / 3 | 16 / 0 | 0 / 0 |
| Echo | .220 | 30 | 16 / 4 | 16 / 4 | 16 / 4 | 16 / 2 | 0 / 0 |

The unaided pilot already treated many impostors as repeats. Its failures are separate from harm caused by an override. With a genuine event at 153 after the peak, all 16 immediate and quiet choices came early at each strength. One apparent gain per strength therefore cannot establish recognition. Wait acted after the true event but gained none.

Information boundary. All aligned packet prefixes through 150 agree across genuine event, isolated peak, echo and later genuine event at both strengths. At 155 the echo and later genuine cases had diverged from true in all 24 fixtures per strength. The isolated peak remained exactly identical to true through 155 in all 48 aligned comparisons, including measured x and rounded heading. Actual synthetic accelerations differed at tick 151 in every case, outside that host stream. Even the ordinary endpoints matched exactly in all 48 true and isolated comparisons, with opposite desired signs. The quiet split-edge test uses evidence already available. Rejecting a genuine weak peak is loss from the readout. Distinguishing the isolated peak requires information absent from these sampled histories.

Reproduce with node volumes/bolt_pascal/impostor.cjs NEW.json and node volumes/bolt_pascal/check_impostor.cjs NEW_REPORT.json. The latter reads preserved results/impostor.json and checks matched prefixes, timing and rule conditions. The simulator verifies causal prefix replay and exact executed holds. See results/impostor_check.json.

Next decision. Could a locally captured signed rebound at +20 or +40 ms reject an isolated peak while still preserving useful retreat? Cross delayed and same-sign bounces and genuine biphasic interference. Require a dispatch-matched comparison and explicit new sensor requirement. No promotion while the ordinary pilot itself confuses isolated peaks.
