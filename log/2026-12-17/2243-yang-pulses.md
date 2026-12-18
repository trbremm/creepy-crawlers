# What brightened Yang's rear lamp?

Retrospective lead, codex:yang-lamps. Follow-up to 2230-yang-lights.
Lookup found no blink detector. Reuse 2105-real-voice's matched history
control, the paired worker, and the checkpoint immediately before the
physical Atlas + thump run. If a recent message or ear hit triggers a
peak, removing it on the same history should reduce the peak. Compare
with suppressing the motion feedback and with ordinary lamp updates.

Run python -m pandora.yang_lamp_replay PAIR_JSONL START_JSON on the
private 132-sample trace and its checksum-matched Yang checkpoint.
Unchanged replay matched every requested colour, heading and voice
vector. All 33 every-fourth-tick choices matched the sequence of device
acknowledgements. Repeated split replay preserved all lamp settings.
At frame 128 the split roll differed by less than 1e-15. The test
reports such differences. No camera photometry or motor actuation.

Select the two highest acknowledged rear blue levels. Their choice times
were 8.522 and 13.395 s from first sample, frames 32 and 44. First
recorded acknowledgements were 9.537 and 14.501 s. Compare the decision
times with inputs. These are host observations, not exact optical times.

| Intervention on recorded packets | Frame 32 | Frame 44 |
|---|---:|---:|
| Intact | 21 | 24 |
| No incoming voice for last 12 ticks | 21 | 24 |
| No incoming voice from start | 16 | 23 |
| Rotate 97 received codes by one occupied slot from start | 19 | 23 |
| Mute thump from start | 21 | 24 |
| Mute Atlas chart from start | 11 | 18 |
| Suppress Aster strain from start | 10 | 7 |
| Suppress Aster strain on final tick only | 11 | 16 |
| Drop recalled prediction on final tick only | 9 | 21 |
| Keep fast Aster load alone on final tick | 24 | 23 |

volumes/yang.mjs combines requested motion, measured velocity and
prediction error into fast and slow loads. Their effect on the field
feeds the spatial colour readout in volumes/curious.mjs. Holding prior
state fixed, Aster boosted the two peaks by 10 and 8. The other 31
signed changes ranged from -8 to +5, mean -0.06. The ear fired on
frame 44 but muting it on that tick left 24 unchanged. Muting the
last four ticks gave 23. Long-history voice removal changed 22 of
33 values. Recorded applied-light feedback also matters, removing it
throughout gave 15 and 22. These cuts interact and cannot be added.
They retain recorded sensor and actuator feedback even when hypothetical
actions diverge. No direct reply to Yin is established.

At write slots in [2,8), [8,18), [18,48) seconds, mean rear levels
were 10.2, 16.83, 11.47 (5, 6, 19 slots). Mean locator displacement
over the preceding approximately two seconds fell from 26.7 to 6.1
to 2.7 cm. Brightness faded while confinement continued. Windows and
peaks were chosen after observation. Test on new runs comparing entry
into confinement with free turns and continued confinement at matched
drive, scoring independently from video. This run alone cannot support
a stuck detector, an emotional interpretation or learned signalling.
