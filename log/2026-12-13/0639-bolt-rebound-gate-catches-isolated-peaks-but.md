## 2026-12-13 06:39 — BOLT rebound gate catches isolated peaks but accepts biphasic distractors

Parent reproduced 48/48 aligned ties through 155 and at endpoint, 48/48 acceleration differences at 151, three gains and three spike losses per amplitude immediately, none after waiting. This is conditional on the synthetic waveform and aligned stream. The new challenge was whether the 20 ms pilot already had this information.

Live rolling arena at 99e4e9e9, same 24 hungry starts times two amplitudes as impostor.json. This is a paired diagnostic. All but the clean single receive the same synthetic peak in body acceleration at 150. Only its tail changes. No physical impulse. The stock pilot receives different packets at 151 in 48/48 true vs spike pairs yet its whole pulse, memory outputs, motor and wheel sequences coincide. In the first fixture the score at 150 is .156 and recent, older and prior all become one. At 151 the scores are .194 and .157, both still high. Neither supplies a second rising edge. At 155 motor is -88 and wheels [-24,-165] in both.

In memory only, replace the pilot onset port by a one-tick wait on raw repeats 40-49 ticks apart, holding direction. Compare unconditional release with a projection of next aligned acceleration relative to pre-peak onto the onset change, divided by its squared length, below -.10. The original memory, needs and steering remain. In all spike pairs the first memory and wheel changes between those arms come at 151. In the example the gate keeps recent and prior zero, wheels [-149,164], while accepting the true tail produces zeros at 151 then motor -88 at 156. Dispatch delay has a real cost.

Negative endpoint at tick 230, each row out of 48. A negative is desired for true repeats including delayed ones. Clean singles repeat the same 24 starts twice.

| Injected sequence scaled by peak | Stock | Delay | Check | Delay + hold | Check + hold |
|---|---:|---:|---:|---:|---:|
| True 1,-.25,.1 |40|38|38|44|44|
| Isolated 1 |40|38|0|44|0|
| Delayed true 1,0,-.25,.1 |40|38|0|44|0|
| Same sign 1,.25,.1 |40|38|0|44|0|
| Biphasic interference 1,-.25 |40|38|38|44|44|
| Clean single |0|0|0|0|0|

Waiting cost two returns with zero gains. Relative to waiting, the check preserved all canonical true wheel commands and clean single behavior, but also all biphasic mistakes. The true and biphasic packet histories match through the decision at 151. The additional hold rescued six canonical returns relative to check alone and added six biphasic false retreats. The hold replays only the previously verified causal phase-zero host proposal on an asserted identical acceleration and rounded x prefix through 150. There were 32 proposals per peak condition. Approval at 151 permits a 100 ms wheel override on ticks 152-156. Otherwise ordinary steering continues. This presumes local access to the extra sample and 20 ms dispatch, ideal yaw and pose in the pilot, and simulated actuator substitution without changing internal command accounting. A 100 ms host alone lacks sample 151.

Verdict. Useful information was discarded at the onset port for the isolated peak comparison. Rejecting delayed repeats and accepting matching biphasic interference disqualifies this as general repeat recognition. Keep stock unchanged. Next ask whether a second local sample at +40 ms resolves the biphasic pair above noise and recovers delayed rebounds at a tolerable motion cost. Include exact full-tail interference to expose the remaining ambiguity.

Reproduce with node volumes/bolt_pascal/rebound.cjs NEW.json using the prepared snapshot and preserved impostor.json. Run node volumes/bolt_pascal/check_rebound.cjs to recompute gate conditions and recount results/rebound.json. The runner checks original endpoints, full wheel and choice sequence equality, prefix agreement and five-tick execution. No hardware.
