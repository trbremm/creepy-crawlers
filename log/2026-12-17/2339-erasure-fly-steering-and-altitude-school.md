## 2026-12-17 23:39 — Erasure fly steering and altitude school

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L06 A relay-warm-started cell cannot flip a sign; a straight join failed 3/3 where a half-turn input join worked. **Do:** supply sign changes by geometry (`port.turn 'half'`, a seam), and make every s
  lesson L08 One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks. ([SCHOOLS failu
  lesson L18 Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Prediction at bbbec236, queue 263. L18 suggests keeping the strong hand gains
as an offline teacher. L08 suggests evaluating a whole volume within one
flight tick. Reuse pursuit's frozen seed 11 and trace a second copy for the
three motor commands and two memory writes. I expect enough signal after
the sensory tick to retain the API gates. Cut steering to lose captures,
and cut climb to lose correction after a vertical displacement. If the
climb cut also returns to reference, nominal flight is insufficient evidence.
Compare mirrored flow and the previous pilot on the same fresh packet.

The [school](../../fly/rhythm_handoff/flight_school/README.md) refits the
old unclipped motor equations on 2,048 synthetic examples. Pilot 42cac66d
uses the original learned urge plus a second live copy with five trained
readouts after the sensory tick. Memory is supplied as two bounded
integrators, now read before writing. One tick of compensation delay
and approximation error remain. The teacher supplied the desired height,
damping and gains during training. No online learning is claimed.

From the root run `python fly/rhythm_handoff/flight_school/run.py` and
`python fly/rhythm_handoff/flight_school/verify.py`. Twelve fixed mirrored
probes at three heights tracked all three old commands to within .01 on
the first call and after dropping flow. The ±4 cm displaced starts ended
within 0.33 mm of 20 cm after 2.8 s. Zeroing climb left 43.2 and 36.8 mm
errors. **Both cuts passed the safety envelope.** Measure final distance
from the target to distinguish recovery from staying inside a wide band.

Fresh live packet 263777 passed both isolated sets (12/12 each), all
three visual sets (12/12 each) and safety (36/36). Forcing the rhythm
port open lost 12 rejections. Fresh Node restart matched the first visual
triplet exactly. Cutting the motor colony's inter-group links on that
triplet broke food (9.94 cm maximum height error) and sated flight
(14.8 cm drift), while reject still passed.

The prior pilot matched all pass counts. Food capture timing differed by
at most 2 ms. Zeroing both horizontal commands lost all 12 captures.
This is one topology and one fresh packet. The next check is transfer to
other colonies and stronger vertical disturbances. The earlier pilot
remains an explicit comparison.
