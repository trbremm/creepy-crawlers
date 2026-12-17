## 2026-12-17 22:58 — Erasure fatigue latch without hidden reset writes


Prediction before trials. Base 6f78a480, queue #248. Lookup L13 and
Oppenheimer's 2134 lead to compare_g4_avg_s1..3 and the ring bit. No
trained window checkpoint in git, 0/9 earlier schools succeeded.
Expect the pair to lag at 3x. Try instead a frozen comparator with positive
feedback to its reference input, two internal steps per tick to cover its
port delay. The previous arrow shifts the reference linearly from .75 to
.15. Birth held=0. Expect sharp writes, but a rounded sign could erase
hysteresis. Reject if a sustained middle cue changes a settled state,
if below .97 tick agreement on recorded or synthetic lines at 1-3x
(old three-tick grace), or systematic live loss over 1 point or 1 s
exhaustion in fresh paired hand or dial worlds. Include 0.5x and cut.

Development. The original reflected feedback with comparator memory
and clip(.5 + 2.5*difference) drifted at exact equality. Clear comparator
activity per decision, retain only the held output as recurrent state and
use clip(previous + gain*difference). Gain 512 passed the isolated bar,
but one of 16 fresh paired worlds at .5x hand made the exhaustion mean
4.4125 seconds higher (SEM 4.4125). Closest hand input to the upper
boundary in that batch was .7499997125585107. Before new confirmation,
fix gain at 2**20 for float32 precision. Test seeds 29200 to 29207,
both boards, 120s each at .5/1/2/3x. Keep prior bars. Seed 2 chosen
after observing synthetic development traces.

Results. The new Python Brain.reset default is feedback:compare_g4_avg_s2.
Two lanes of one frozen comparator receive (fatigue,reference) and the
reverse. The reference linearly interpolates from .75 to .15 using the
previous returned held value. Clear internal cell activity for each
stateless comparison. Hold both inputs for two substeps, then clip
previous + 2**20 times the arrow difference to [0,1]. Birth held=0.
The thresholds, gain, timing, zero initialization and recurrence are
supplied, including memory in the readout. The comparator supplies
direction. This does not claim that training discovered hysteresis or
that only a trained comparator could supply it. No three-tick power-on
write, hand predicate or fallback. Existing hand and bit modes are
explicit comparisons. The hand selector and the other drives are unchanged.

Reproduce from repository root with Python, PyTorch and NumPy.

- Run python -m erasure.fatigue.live hand --pilot and repeat for dial
  (28600-28631, legacy activity, hand.json and dial.json). Repeat both
  without --pilot (29100-29115, gain 512, final-hand/dial.json).
  This regenerates ignored hand-lane traces for the fixed probes.
- Run python -m erasure.fatigue.probe for the same 1x mixed lanes.
  With three ticks grace the pilot achieved .96894, earlier comparator
  pair + bit .95548, new circuit 1.0 including the long plateaus.
  Run python -m erasure.fatigue.check with and without --development
  for gain 512 and the selected gain. Each of three frozen seeds at
  .5,1,2,3x gave exact binary agreement for all 300 ticks, 64 synthetic
  lines, 64 hand-lane recorded traces and eight 292-tick plateaus after
  eight initial ticks. Inputs and draws reused across densities.
- Run python -m erasure.fatigue.confirm hand then repeat for dial.
  Three lanes per fresh world in order hand, selected, cut (held=0).
  One selected seed, one jitter draw per density. All 76,800 held samples
  equal (includes ticks after death). All 64 paired point scores and
  exhausted times equal. Cut increased mean exhaustion on the hand
  board from 6.375 to 27.278 s and dial from 6.203 to 26.619 s.
  Points changed from 8.031 to 8.656 and 7.406 to 6.188 respectively.
  The latch matters but does not uniformly improve points.
- python -m unittest erasure.fatigue.test_default checks actual defaults,
  restart, missing supplier, zero comparator output, and a known limit.
  One float64 step above .75 rounds to .75 in the float32 field so this
  is not exact arithmetic equivalence. No density or model qualification
  beyond those runs. Achieved the requested default replacement on these
  two consumers. Further test around representable boundaries and on
  other drive sources before extending that claim.
