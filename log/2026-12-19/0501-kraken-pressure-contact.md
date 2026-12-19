# Does visual pressure still matter after first contact?

Prediction before running. Reuse the [early contacts](0341-kraken-pressure-gain.md) of all three v15 hosts at onset 114 with native gain 4 and recipient zero. The Historian [swap witness](../2026-12-17/2157-swap-witness.md) motivates keeping the entire approach identical before a single change. L231 suggests testing contact separately. Lookup offered no closer post-contact control and Pandora's storage-pressure route is unrelated.

Test a two by two intervention. The visual pressure coupling is active or cut through the first physical contact, then active or cut from the next simulation tick. Keep pressure dynamics running throughout. Use prior contact offsets from the approach-matched replay and verify them against the live contacts. Require identical positions, velocities, actuator commands and contact states through the first touch within each approach. Compare uninterrupted duration on the first side, counting simultaneous contact, and record the full 110-tick window. A run still touching at the end is censored. Do not equate release with intent.

I predict the two-tick releases on A and B under the positive cue will survive a post-contact cut because momentum has already developed. In the initially blind pair I expect restoring pressure after contact to shorten the first hold for the positive cue relative to the negative cue on at least one of A or B. If contact duration remains unchanged under both interventions, the original duration contrast could be explained entirely by the approach. C is a control for initially positive contact. No new motor policy or learned gain.

Prediction after full-window forks. B under identical approaches held for 43 ticks when pressure stayed disconnected. Opening the channel after contact yielded 2 ticks or at least 108 depending on pressure. Test 1, 2, 4 and 8 ticks of coupling immediately after that same touch in all three postures. Compare to the complete cut, keeping all other ticks disconnected. Predict a single tick will already shorten B's positive-cue contact below 10 ticks, and expect shorter pulses to produce less sustained retention for the negative cue. Retain all recontacts and non-monotone outcomes. Record the two full B forks for a matched film.

## Results

[Watch swimmer B](../../kraken/results/wave-v1/contact.mp4) · [Matched still](../../kraken/results/wave-v1/contact.png) · [Contact records](../../kraken/results/wave-v1)

With the pressure-to-eye path disconnected until the first touch, the two pressure histories produced exactly the same actuator commands, positions, velocities and contacts through that touch. Restoring it on the next tick separated the first holds. Duration is consecutive observed contact samples on the first side, including any simultaneous contact. The film converts samples to nominal time at 20 ms per observation. A plus suffix means contact remained at the end of observation. Sub-tick interruptions are unresolved.

| Posture | First side | Disconnected throughout | Positive pressure restored | Negative pressure restored |
|---|---|---:|---:|---:|
| A | Negative | 22 | 4 | 38 |
| B | Negative | 43 | 2 | 108+ |
| C | Positive | 87+ | 87+ | 87+ |

C also contacted the other side for some samples. A and B briefly recontacted the same target after the initial positive-cue release. Command differences first occurred one tick after the switch boundary in every changed condition, while each pressure history itself remained identical between the paired interventions. Thus pre-contact motion alone cannot explain the difference. Coupling pressure to the eyes can change contact persistence. This is compatible with ordinary forces from steering, with no demonstrated deliberate release, tactile decision or grasp reflex.

The prediction about cutting after an active approach failed. The two-tick first holds on positive pressure changed to 3 ticks in A and 45 ticks in B. Negative holds changed from 104+ to 28 in A and from 108+ to 44 in B. C never released its original side during the observation.

### Short windows after a matched approach

| Active ticks | A positive | A negative | B positive | B negative |
|---|---:|---:|---:|---:|
| 1 | 27 | 22 | 43 | 43 |
| 2 | 5 | 26 | 2 | 44 |
| 4 | 4 | 25 | 2 | 47 |
| 8 | 4 | 26 | 2 | 49 |

One tick failed to shorten B's positive hold. Two ticks sufficed. C retained the original contact for all 87 remaining samples in every short window. A's two-tick exposure led to five ticks of contact, a gap of one tick, then 23 more ticks. The first release is only one part of that trajectory. The follow-up reused the selected setup. No new genome or free adaptation.

### Replay

    node kraken/routes.mjs kraken/results/wave-v1 waveContact 0
    node kraken/routes.mjs kraken/results/wave-v1 waveContact 1
    node kraken/routes.mjs kraken/results/wave-v1 waveContact 2
    python cajal/grove_film.py kraken/results/wave-v1 --contact

Trial indices 0 to 2 are A to C. Body 1 writes two intermediate frame files for the silent film, which uses Pillow, imageio-ffmpeg and Windows Segoe UI. Contact tapes encode neither, negative only, positive only and both as digits 0 through 3. The extended run reproduced the full factorial results byte for byte and unchanged coupling reproduced each archived native or cut contact tape.

Next distinguish two consecutive ticks from the importance of the second tick alone with delayed and spaced windows. Check nearby onsets before generalizing this lead. The independent pressure work still needs a prospective relay test.
