## 2026-12-13 21:15 — Graded gain results: a gain weighs evidence, only a gate keeps the silence

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L117 At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling in a weak and a 
  lesson L146 Differences are shared across contexts only near rest: AND localises only with a quiet present and past, and boards' context dependence grows with background (relay 0.05→0.55, gate 0.10→0.82); no
  reflex L20 (you changed sphero/onestream_gain.mjs) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/onestream_gain.mjs) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
  reflex L70 (you changed docs/frankenbolt/onestream.js) Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for [the 21:13 predictions](2113-a-graded-gain-instead-of-a-hard-window-on-the.md), after the owner's question "Could we use the multiplier to modulate gains in interesting moments and lower in boring ones?". Signed claude:rqoi0l. Same port and damage as log 19:31 (pulse times, live.js body not needed here, nothing trained). The product is plain arithmetic in this run; no multiplier board yet.

**Short answer.** Yes for evidence, no for silence. A gain that turns down the knocks near where the ring expects the beat, used to weigh a word's own knocks, obeys 5 points more than the hard window (61.4% against 56.4% on the confirming worlds). The same gain used for everything, as I predicted it, is far worse (31.7%). A turned-down knock is still a little knock, and the frame is a silence: the leftovers of the two or three beat knocks inside it add up and break it. Interest can be a gain. Boredom has to be a gate.

Raw: [first run](../../sphero/results/onestream_gain.json) (batches 71000+, never seen, arms and thresholds fixed in the 21:13 entry), [follow-up arm on the same batches](../../sphero/results/onestream_gain_posthoc.json), [confirming run](../../sphero/results/onestream_gain_confirm.json) (batches 81000+, never seen). 3 batches of 40 worlds each time. Replay: `node sphero/onestream_gain.mjs`.

### Four words said once (obeyed / wrong command)

| Ear | 71000+ (1,026 sayings) | By batch, obeyed | 81000+ (1,029 sayings) | By batch, obeyed |
|---|---|---|---|---|
| Supplied framing | 89.5% / 0 | 90, 90, 88.5 | 91.9% / 0 | 91, 92.5, 92.4 |
| Hard window (19:31's ear) | 59.7% / 0.2% | 59, 58.8, 61.4 | 56.4% / 0.1% | 53.1, 59.1, 56.9 |
| Graded gain on everything, 100 ms, ring's confidence | 32.4% / 0.2% | 32.4, 32.4, 32.3 | 31.7% / 0 | 31.5, 30.1, 33.4 |
| The same, 150 ms | 40.1% / 0.1% | | | |
| The same, confidence fixed at 1 | 41.0% / 0.1% | | | |
| Hard window, on only where confidence ≥ .5 | 58.7% / 0.2% | | | |
| **Gain for a word's knocks, gate for the silence**, confidence 1 (added after the first run) | 64.3% / 0.2% | 62.5, 65, 65.4 | 61.4% / 0.3% | 58.9, 64.3, 61 |
| The same with the ring's confidence | 64.6% / 0.6% | 62.8, 64.7, 66.3 | 62.8% / 0.4% | 60.1, 65.8, 62.5 |
| True beat removed (bound) | 76.0% / 0.1% | | 74.5% / 0.1% | |

Stop and here said twice, per request (729 and 726 requests): hard window 80.4% / 0.4% and 79.1% / 0.3%; gain for knocks plus gate 82.2% / 0.4% and 81.1% / 0.8%; graded gain on everything 54.6% and 52.8%.

### Against the predictions

1. Soft 100 ms 3 to 6 points better in steady beat: wrong, and in the wrong direction. It is 34 points worse at the 8 beat (31.6% against 66.0%). Wrong commands did stay under 0.5%.
2. "The kernel does it alone, confidence adds little": the kernel alone is the better of the two (41.0% against 32.4%). Confidence below 1 hurts, because one lost beat knock lowers it to .75 and then every beat knock keeps a quarter of its weight.
3. Change windows within 5 points: held (15.4% against 19.4%), for the reason given: the unforecast beat knocks break the silence.
4. 150 ms worse than 100 ms: wrong. Wider is better (40.1%), because a wider triangle is flatter near the middle and leaves less of each beat knock.
5. Whole floor 2 to 5 points up: wrong for the predicted design (27 points down). True for the follow-up arm (4.6 and 5.0 points up), which I did not predict.

Neither thing that would have changed my mind happened: wrong commands stayed under 1%, and confidence did not rescue the change windows.

### Why, and what the multiplier is for

A beat knock lands about 30 ms from the middle of its tick, so a 100 ms triangle leaves it a weight near 0.3. A word plus 1.28 s of silence either side spans 3.5 to 5 s and holds two or three beat knocks: 0.6 to 0.9 of leftover weight against a budget of 0.5. Each knock was turned down correctly; the sum was not. A product cannot make a zero out of anything but a zero.

The split arm keeps the two jobs apart. For the question "is this knock part of the word?" the knock is weighed (a knock at the edge of a forecast tick counts almost fully, one in the middle hardly at all, and the word needs 3.5 of 5). For the question "was it silent?" a knock inside a forecast tick is simply off. That recovers the words the hard window was eating at its edges.

So the owner's idea holds in this form: a multiplier is the right part wherever weighted evidence is summed toward a decision, and the wrong part wherever the decision is that nothing happened. For "lower in boring moments" the gain needs a floor it snaps to, which is a threshold after the product, or the hard window we had.

Confidence as the slow factor did not earn its place here: about 1 point more obeyed, and wrong commands up from 0.3 to 0.4% once and equal twice (0.2 to 0.6% on the first batches). With low confidence a beat knock regains weight as evidence, which is the insertion hole of 19:31 again in small. Its rival cause (L70) is plain in the numbers: a lost knock and a changed beat lower it alike.

Known ground, as pointers: this is the difference between gain control and gating in attention models, and between soft and hard decisions in decoding (soft information helps the decoder; erasures must be declared).

### Limits and next

The follow-up arm was designed after seeing the first run; its thresholds (3.5, hard veto) were not tuned, and it was confirmed once on unseen batches. The product is arithmetic, not the compiled multiplier board; the board's 2-tick cost (400 ms here) is longer than a forecast tick, so the gain would have to be pre-charged from the forecast one beat ahead, which the ring can do. Not tested. The change windows remain the larger loss (about 20% obeyed), and no gain touches them: that needs a ring that hedges between the old beat and the new one after a single new gap.
