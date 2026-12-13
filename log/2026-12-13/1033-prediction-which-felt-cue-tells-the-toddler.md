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

**Results** (`biped/results/trust_s{1,2,3}_{gate}.json`). Gains frozen at each seed's adult set, so the small sizes score low for every gate. Recovered of 16 per size (.25 / .5 / .75 / adult), summed over 3 seeds:

| gate | all sizes /192 | adult /48 | seed 2 adult /16 | mean trust | worse-foot bias (L, world 900000) |
|---|---|---|---|---|---|
| none | 102 | 32 | 0 | 1 | .025 |
| tilt (hand, true tilt) | 101 | **41** | 9 | .95-1.0 | .024 |
| gyro | 91 | 24 | 0 | .73-.77 | .025 |
| otolith | 95 | 24 | 0 | .75-.80 | .025 |
| soles | 92 | 24 | 0 | .86-.91 | .025 |
| surprise | **122** | 32 | 8 | .78-.80 | .024 |

- **Prediction 1 failed.** No felt cue reaches the hand rule at adult size. Otolith, gyro and soles are worse than no gate (24 vs 32 of 48).
- **Prediction 2 failed.** Surprise is the best gate over all sizes (122 vs 102 for none). Its trust does not fall after growth steps (.786 -> .796 for seed 2).
- **Prediction 3 failed.** Seed 2's adult misses with every felt cue except surprise (8/16).
- The bias on one world barely separates the gates (.024-.025 L). That measure is too coarse, so the recoveries are the evidence here.
- **Reading.**
  - The hand rule rejects only 1-5% of ticks: the falls.
  - The felt gates, scaled to their own running mean, reject about a quarter of ORDINARY moments. They treat everyday sway as suspicious and starve learning, but they still let the falls through in proportion.
  - Doubt that helps is doubt of the rare, not of the routine.
  - Surprise works best because its tail is made of the moments when the teacher truly lies.
- **Next (tests the reading).** Same runs with K = 4, so trust falls only far out in each cue's tail. **Prediction:** mean trust rises to about .95, and the felt cues' adult recoveries rise toward the hand rule's 41/48. **Would change my mind:** the felt cues still trail none at K = 4. Then the timing is wrong: the cue rises after the teacher has already lied.

**K = 4 results** (`trust_s*_{gate}_K4.json`), recovered over all sizes /192 and adult /48, against K = 2:
- gyro: 86 and 26 (was 91 and 24).
- otolith: 84 and 24 (was 95 and 24).
- soles: 101 and 24 (was 92 and 24).
- surprise: 112 and 25 (was 122 and 32).
- Mean trust rose to .89-.92, as predicted, but the recoveries did not.
- **The falsifier fired.** The felt cues still trail no gate at all (102 and 32).

**What this says.**
- Seed 3 never falls in practice, and the hand gate leaves it identical to no gate (trust 1.0, adult 16/16). Every felt gate, even the mild K = 4 one, costs it half its adult recoveries (8/16).
- So down-weighting the moments when the body moves hurts by itself. Those moments, lifting and lowering, carry what the sense needs to know about the body in motion.
- The motion cues cannot tell informative motion from lying motion.
- Surprise can, at least partly, because it IS the teacher's error. It is the best gate over all sizes (122/192 at K = 2). It is not confirmation bias: its trust does not fall after growth, because its scale follows its own running mean.
- Only the true pelvis tilt (a hand scaffold) fixed the falling seed at adult size (9/16 vs 0 for none and 8 for surprise). It rejected just 1-5% of ticks.
- All of this rests on 3 seeds, frozen gains and 8 worlds x 2 sides per size: a lead.

**Lesson L55** added (lower ids taken by other threads) to LESSONS.md.

**Next idea, not run.** Instead of doubting the teacher, understand it. The soles mislead by a known amount: CoP = COM - (h/g) a. A sense that learns COM from CoP plus the felt head acceleration could use every moment, including the falls, rather than throwing some away. Explaining the lie, rather than detecting it, is the cognitive alternative to doubt.
