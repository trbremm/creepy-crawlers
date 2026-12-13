## 2026-12-13 10:33 — Prediction: which felt cue tells the toddler when its soles lie

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L02 (you changed biped/growth_sense.py) A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse u
  reflex L11 (you changed biped/growth_sense.py) Hardest-first carries when the hard case scales the same dynamics (body), not across a sampling threshold (tap ear). **Do:** school the hardest of each kind of difficulty. ([toddle
  reflex L12 (you changed biped/growth_sense.py) For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Person 10:30: "Don't get stuck in tuning only, remember that this is a cognition research, not an engineering project."

**Question.** The body sense learns where the toddler's weight is from its soles. The soles teach well only while the body is still. While it moves, the pressure centre runs ahead of the weight by the body's acceleration (COM - CoP = -(h/g) a). So while the toddler tips or falls, the teacher lies. Learning from those moments gave seed 2 a one-sided bias of about 5% of a leg (logs 05:25, 06:56). A hand rule removed most of it (PR 283): learn only while the TRUE pelvis tilt is under 5.7 deg. How can a learner know, from what it feels, when to trust its teacher? Which cue does a body need for that?

**Design.**
- `biped/trust.py`: a Gate turns one felt cue into a trust weight w in [0, 1] for each tick (weighted RLS).
  - Each cue is scaled by its own running mean: w = exp(-(c / 2 mean)^2). No cue has a hand-set size.
  - Cues:
    - none: the old rule.
    - tilt: the hand reference.
    - gyro: how fast the head rotates (the canals).
    - otolith: the head's horizontal acceleration.
    - soles: how fast the pressure centre moves (the soles' own unrest).
    - surprise: how far the soles disagree with the sense's own prediction (self-trust).
- `biped/trust_eval.py`: grow the sense from the toddler map through .25, .5, .75 and 1.
  - 240 T of practice at each size; the body gets up after falls.
  - Gains stay FROZEN per seed (the adult gains of growth_live_tilt), so only the sense differs.
  - Measures: the signed bias over the standing foot during the lift, and recoveries on worlds 900000-900007 x 2 sides.
  - Seeds 1, 2, 3.
- **Lookup.**
  - L32 (a body feels where its weight is, not how fast) and L10 (a surprise means look for the smaller job).
  - L02 (gains tuned around a part's quirks) is why the gains are frozen and the same for every gate.
  - The shelf has a trained trust part for BOLT's light (PARTS.md "BOLT light trust", trained on fixed histories). This gate is a hand form. If a cue wins, the next step is a trained trust part in BOLT's style.

**Predictions.** The principle: a teacher is valid when the body is not accelerating, so the best cue is the one closest to acceleration.
1. For the bias on the standing foot: otolith ~ tilt > gyro > soles > none. The otoliths feel acceleration, which is exactly the teacher's error.
2. Surprise does worst after growth. A learner that distrusts disagreement keeps its old map when the body grows: confirmation bias.
   - Its error at a new size stays near the previous size's error.
   - It is the only gate whose mean trust FALLS after each growth step.
3. With any felt gate that works, seed 2's left-foot bias stays under .02 L and its right lift recovers at adult size.

**Would change my mind.**
- If soles (a cue the teacher already has) works as well as otolith, the toddler needs no extra organ to know when to doubt its soles. The teacher's own steadiness is enough.
- If no felt cue beats none, the hand tilt rule was using information a body does not have (the true tilt).
