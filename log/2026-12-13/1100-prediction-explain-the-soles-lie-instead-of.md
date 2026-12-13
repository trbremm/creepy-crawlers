## 2026-12-13 11:00 — Prediction: explain the soles' lie instead of doubting it

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L12 (you changed biped/explain.py) For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find t
  reflex L43 (you changed biped/trust_eval.py) Doubting the teacher whenever the body moves made the toddler's sense worse than never doubting, even in a seed that never fell; its own surprise helped most. **Do:** doubt what is
  reflex L37 (you changed biped/explain.py) Mirrored sides give identical results, so two sides per world only double the count. **Do:** one side per world in schools, and report per side when misses are one-sided. ([seed 2]
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows LOG 10:33 (trust gates). Person 10:30: cognition, not tuning. Coordinator 10:58: go ahead.

**Question.** The soles mislead in a lawful way. The pressure centre is the weight's place minus (h/g) times the body's horizontal acceleration. Doubting the soles threw away moments that teach (L70). Can a learner that models WHY its teacher errs use every moment, falls included, and end up with a better sense? And does it need the true acceleration, or is a felt one (the head's otoliths) enough?

**Design.** `biped/explain.py` ExplainingSense learns, during practice, CoP offset ~ Wm . joints + B . a.
- Wm is the body sense; B . a is the lie term. Both come from one RLS, and B gets a wide prior. No h/g is given.
- After practice only Wm is kept. The loop runs the plain BodySense, as before.
- a is either the head's horizontal acceleration (felt, low-passed over .05 T) or the true COM acceleration (oracle).
- `trust_eval.py --gate none --explain head|com`, seeds 1-3. Everything else is as in the trust gates: frozen adult gains, 4 sizes, worlds 900000-900007 x 2 sides.
- Lookup: L70 (doubt what is wrong, not what moves) and L32 (felt velocity failed). This needs acceleration only during practice, as a teacher's correction, not in the loop.

**Predictions.**
1. With com: B comes out near -h/L (about -1 on the lateral axes). Recoveries beat none (102/192) and reach at least the hand tilt rule at adult size (41/48). Seed 2's adult recovers at least 9/16.
2. With head: B is smaller and noisier, because the head swings more than the body's centre. Recoveries land between none and com.

**Would change my mind.**
- If com does not beat none, the falls were not the problem: the sense's errors come from elsewhere (for example, map capacity on one foot).
- If B stays near 0 with com, practice holds too little acceleration to learn the law, and the falls are too brief to teach it.

**Results** (`biped/results/explain_s{1,2,3}_{com,head}.json`), recovered /192 over 4 sizes and /48 at adult:
- com (oracle): 102 and 24. Seed adults 16 / 0 / 8.
- head (felt): 90 and 31. Seed adults 16 / 1 / 14.
- For comparison: none 102 and 32; true tilt 101 and 41; surprise 122 and 32.
- The learned lie term B, adult size, lateral and fore-aft rows: seed 1 about -.36 to -.40; seed 3 -.12 to -.26; seed 2 -.02 to -.20. Physics says about -1.
- **Prediction 1 failed.** Even the true acceleration does not beat no correction. B comes out at a third of the law or less.
- **Prediction 2 roughly held**: head lies between none and com overall, but it is better at adult size than com.
- **The falsifier fired.** If explaining the lie does not help, the falls' acceleration was not what biased the map.

**What the tilt rule had that the motion cues lack.**
- The sense's features include the pelvis tilt.
- When the body tips more than about 6 deg, the features leave the range of poses the sense is used in. A linear least-squares fit is pulled hardest by those far-out points (leverage).
- The true-tilt rule and surprise both cut those points. Motion cues cut ordinary moving poses instead, and explaining the acceleration leaves the far poses in.
- **Hypothesis:** doubt belongs to unfamiliar states, not to motion.

**Test.** A gate on the sense's own novelty: f'Pf, how far this felt pose is from the poses it learned on (the RLS leverage; `trust.py` kind `novel`, K = 2). Seeds 1-3, gains frozen, same eval.
- **Prediction:** novel beats none at adult size (> 32/48), comes near the tilt rule (41/48), and its mean trust is high (> .9).
- **Would change my mind:** novel does no better than none. Then pose leverage is not the mechanism either, and the tilt rule helps for a reason not yet named.

**Novel results** (`trust_s*_novel.json`): 88/192 overall, adult 24/48 (seed adults 16 / 0 / 8), mean trust .87.
- **Prediction failed.** It is worse than none.

**A suspicion about the measure.**
- Seed 3's adult flips between 16/16 (none, tilt: identical maps) and 8/16 (EVERY soft gate, even K = 4 at trust .92, and both explain runs).
- Seed 2's adult is 0-9 everywhere.
- These binary flips (one side on or off) suggest the frozen-gain recovery test sits on a knife edge. Small changes in the map may flip a whole side, so the gate comparisons above may be within the noise of practice itself.

**Control (should have come first; cf. the integrator's L50).**
- Same eval, no gate, two other practice seeds (`--pseed 9000, 10000`), seeds 1-3.
- If the totals spread by more than about 20/192, or adult by about 10/48, the gate differences above are not evidence.

**Control results** (`trust_s*_none_p{9000,10000}.json`, no gate, practice seeds changed only):

| practice seeds | all sizes /192 | adult /48 | seed adults |
|---|---|---|---|
| 8000 (used above) | 102 | 32 | 16 / 0 / 16 |
| 9000 | 102 | 28 | 13 / 7 / 8 |
| 10000 | 102 | 32 | 8 / 8 / 16 |

**What survives.**
- Totals over 4 sizes x 3 seeds are steady under practice noise (102 all three times). So they can be compared:
  - surprise 122 (+20) is above the noise;
  - the motion gates (gyro 91, otolith 95, soles 92), novel 88, explain-head 90 and explain-com 102 are at or below no gate.
- Adult totals move 28-32 under practice noise. The true-tilt rule's 41 is above that. The felt gates' 24-26 are a little below.
- **Single-seed adult stories are not evidence.** Seed 1's adult moves 8-16 and seed 2's 0-8 with the practice seed alone. That includes the seed 2 "rescues" of logs 05:25-08:45 (one seed, one practice seed each).
- The recovery test with frozen gains sits on a knife edge: a whole side switches on or off.

**Conclusion of the trust line (3 seeds, 1 practice seed per gate, control as above). A lead.**
- Of every way tried to decide when to learn from the soles, only the learner's own surprise helps across growth.
- Doubting motion (head turn, head acceleration, sole unrest), doubting unfamiliar poses and explaining the acceleration do not.
- The hand rule on the true tilt helps the adult, using information a body does not have.

**Next, if this line continues.**
- Surprise over 3 practice seeds per seed, to make it solid.
- A trained surprise-trust part in the style of BOLT's light trust, replacing the hand form.
