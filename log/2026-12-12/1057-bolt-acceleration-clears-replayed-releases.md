# Fresh acceleration clears slick release on the archived BOLT replay

The [pre-run gate](1055-prediction-for-bolt-acceleration-after-release.md) passed on the 24 matched straight-roll histories. The baseline trace matched the archived directional replay at every tick. Both arms read the same packets and issued commands. The additional arm suppressed the shortfall on a fresh aligned sample when the mean of three consecutive forward accelerometer packets was at least 0.10 m/s². Any absence of that confirmation left the reference decision in place. The command could be treated as drive direction because these replays drove straight with positive common motor activation.

| Matched cases passing their window gate | Directional shortfall | With fresh acceleration confirmation |
| --- | ---: | ---: |
| Sustained opposition detected and held | 6/6 | 6/6 |
| Free rolls stayed quiet | 6/6 | 6/6 |
| Brief shoves stayed quiet | 3/6 | 6/6 |
| Nominal-floor release cleared | 3/3 | 3/3 |
| Slick-floor release cleared | 0/3 | 3/3 |

The sustained arm still crossed after 180–220 ms and stayed high for every late query. Every scored slick release query was quiet with confirmation. The baseline had been high in 9–13 of 13 queries per release. The candidate also removed all 30 scored brief-shove highs across the three slick worlds, where the body had previously slowed. That change says the candidate can distinguish regained acceleration in these tapes. It does not show that brief contact is always distinguishable from harmless free movement or that a useful alternate action is available.

The isolated inputs verified that mirroring the lateral component once or twice preserved the cue, reversing acceleration and issued direction together preserved the cue, and repeated observations held the output. The comparison used archived sensor packets with the same simulated 60 ms acquisition-to-delivery delay as the baseline. Integrated position, wall state, floor and intervention times did not enter the gate. The fixture supplied a level, straight heading, a synchronized clock, and a constant unit need for interpreting the output as an urge. Body position remained available to the reviewer in the source archive. The handwritten confirmation and suppression still occupy the standard shortfall port. Neither arm moved the body; these are fixed-input replays on the same histories that motivated the added cue.

A perpetual slow roll and a true stall can share near-zero acceleration. Likewise, a gravity projection along the roll can mimic recovery while stopped. Before letting this cue affect action, test new matched starts with changed attitude, telemetry age and traction. Compare raw body-forward acceleration against leveled acceleration at sample time, with an independent, age-stamped body-velocity observation as the scoring reference. A successful replacement must also retain high evidence on an opposing contact whose accelerometer briefly points forward.

Run `node sphero/check-bolt-release-confirmation.mjs` to reproduce the scores, or pass a fresh path to write the [replay traces](../../sphero/results/bolt-release-confirmation-2026-12-12.json.gz). [Previous directional-shortfall comparison](1048-bolt-directed-shortfall-misses-slick-recovery.md)
