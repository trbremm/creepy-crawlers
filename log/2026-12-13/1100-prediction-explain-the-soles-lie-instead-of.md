## 2026-12-13 11:00 — Prediction: explain the soles' lie instead of doubting it

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L12 (you changed biped/explain.py) For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find t
  reflex L43 (you changed biped/trust_eval.py) Doubting the teacher whenever the body moves made the toddler's sense worse than never doubting, even in a seed that never fell; its own surprise helped most. **Do:** doubt what is
  reflex L37 (you changed biped/explain.py) Mirrored sides give identical results, so two sides per world only double the count. **Do:** one side per world in schools, and report per side when misses are one-sided. ([seed 2]
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows LOG 10:33 (trust gates). Person 10:30: cognition, not tuning. Coordinator 10:58: go ahead.

**Question.** The soles mislead in a lawful way. The pressure centre is the weight's place minus (h/g) times the body's horizontal acceleration. Doubting the soles threw away moments that teach (L43). Can a learner that models WHY its teacher errs use every moment, falls included, and end up with a better sense? And does it need the true acceleration, or is a felt one (the head's otoliths) enough?

**Design.** `biped/explain.py` ExplainingSense learns, during practice, CoP offset ~ Wm . joints + B . a.
- Wm is the body sense; B . a is the lie term. Both come from one RLS, and B gets a wide prior. No h/g is given.
- After practice only Wm is kept. The loop runs the plain BodySense, as before.
- a is either the head's horizontal acceleration (felt, low-passed over .05 T) or the true COM acceleration (oracle).
- `trust_eval.py --gate none --explain head|com`, seeds 1-3. Everything else is as in the trust gates: frozen adult gains, 4 sizes, worlds 900000-900007 x 2 sides.
- Lookup: L43 (doubt what is wrong, not what moves) and L32 (felt velocity failed). This needs acceleration only during practice, as a teacher's correction, not in the loop.

**Predictions.**
1. With com: B comes out near -h/L (about -1 on the lateral axes). Recoveries beat none (102/192) and reach at least the hand tilt rule at adult size (41/48). Seed 2's adult recovers at least 9/16.
2. With head: B is smaller and noisier, because the head swings more than the body's centre. Recoveries land between none and com.

**Would change my mind.**
- If com does not beat none, the falls were not the problem: the sense's errors come from elsewhere (for example, map capacity on one foot).
- If B stays near 0 with com, practice holds too little acceleration to learn the law, and the falls are too brief to teach it.
