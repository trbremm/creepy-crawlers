## 2026-12-13 05:22 — BOLT native steering fallback during missed overrides

Parent audit correction. In 0507 ordinary reached 48/64 vs repeated 46 with three gains and five losses. All 64 repeated wheel pairs differed from ideal despite identical endpoint signs. Local timing misses 45 to zero after preallocation. The earlier conclusion concerns endpoint signs only.

Challenge. Did imposing zero on an undelivered override cause the losses? Verdict. Yes on this 40 ms subset. Preserving ordinary steering recovered all three fresh zero-command losses, and a successfully delivered first brake added four returns. This supports a single hold as a local simulation candidate only if the actuator continues ordinary driving on an absent override. No delivery acknowledgement enters the brain and no such transport guarantee has been established on BOLT.

Method. The original pilot continues generating a command every 20 ms. The host at aligned 100 ms phases detects the late pulse and requires at least 8 mm sampled progress. At 40 ms dispatch (20 transport, 5 computation, 15 motor) request a 100 ms equal-wheel brake. A separate simulated actuator either honors it, outputs zero on a drop, or leaves the local wheel stream in charge when the override is absent. These are imposed transport outcomes, not a sensor. The second experimental choice is either immediate local steering or an independently delivered 100 ms hold from the preallocated three-update arrived-packet reader with the handwritten retreat goal. Both use a 20 ms privileged pilot for all surrounding behavior. No external shove or receiver indication. The first request is identical across channel outcomes. A delivery-dependent later observation is allowed only through actual motion.

Old 16 starts reproduced 0454/0507-era comparison endpoints recorded in settle.json for the delivered and zeroed first command with second hold. Ordinary 12, delivered 15, dropped to zero 11, dropped to ordinary 12. New 48 starts, 32 eligible with seeds 1 and 3 and both floors. No seed 2 eligibility. Common signed endpoint relative to origin at second cue +80 ticks. Mean distance and summed squared per-wheel command changes are relative to ordinary over those 80 ticks. Scenarios are paired, not estimates of channel frequency.

| Fresh condition | Returns | Gained | Lost | Mean retreat change mm | Mean effort change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary | 24 | 0 | 0 | 0 | 0 |
| Delivered, one hold | 28 | 4 | 0 | +7.330 | +27401 |
| Delivered, two holds | 28 | 4 | 0 | +7.630 | +43850 |
| Dropped to zero, one | 21 | 0 | 3 | -3.649 | -23641 |
| Dropped to zero, two | 21 | 0 | 3 | -3.324 | -6872 |
| Dropped to ordinary, one | 24 | 0 | 0 | 0 | 0 |
| Dropped to ordinary, two | 24 | 0 | 0 | +.287 | +15103 |

Native fallback alone reproduced every ordinary wheel sequence. Its second hold changed wheels on all 32 without gaining a return. A second independent native effort copy used the ordinary pilot's request for internal bookkeeping irrespective of transport, while the other copy used external requested effort. All 192 paired final projections matched exactly. An intact local pilot with no applied override recovering ordinary behavior is a wiring check, not a new inference by the brain.

All four delivered rescues were seed 3 slick, worlds 216042, 216043, 216046 and 216047. All three losses on zero were seed 1 slick, 216008, 216012 and 216013. In 216008 ordinary ended -2.27 mm, delivery -11.06 and absent brake forced to zero +1.99. The two-hold prediction of possible additional losses was not borne out on the native fallback group. The one-hold advantage is lower effort and fewer assumptions about extra command delivery, not extra strict successes.

Run node volumes/bolt_pascal/fallback.cjs NEW.json and node volumes/bolt_pascal/check_fallback.cjs NEW_REPORT.json. Checker reads preserved results/fallback.json and verifies requested versus applied actions, duration, causal second choice and paired base outcomes. See results/fallback_check.json.

Next decision. Does the four-start benefit survive independent disturbances, especially in the other pilot and on nominal floor? Test the single override with ordinary fallback across near-threshold strength, shorter and longer delivery delay and a missed packet during the hold. Require an actual local arbiter before transferring the fallback assumption. Do not select by seed, floor or receipt.
