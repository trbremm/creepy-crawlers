## 2026-12-13 15:10 — Felt pressure carries the palm toddler's drift if it acts slowly; a 3-D forward step with perfect knowledge

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L12 (you changed biped/felt_palm.py) For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find t
  reflex L80 (you changed biped/felt_palm.py) Perfect knowledge separates body from mind: given its true sideways drift during the hold, the kneeling toddler's third lift passed 19/20 fresh starts (clocks 6/20); upright toddle
  reflex L37 (you changed biped/felt_palm.py) Mirrored sides give identical results, so two sides per world only double the count. **Do:** one side per world in schools, and report per side when misses are one-sided. ([seed 2]
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 14:58 RESEARCH brief, [prediction](1459-prediction-can-the-kneeling-toddler-feel-the.md). Follows [the oracle ablations](1217-biped-mechanics-or-cognition-perfect-knowledge.md). Manager, Treasurer and Specialist Coordinator roles were all done by this one agent, in sequence; no separate advisers (disclosed per RESEARCH_MANAGER.md). MuJoCo 3.3.7, OMP_NUM_THREADS=1, about 2 h 15 min wall, no learning anywhere.

## Part 1: can the kneeling toddler feel the drift? Yes, if it acts slowly

Code: `biped/felt_palm.py` (signals, fast feedback, probe push, internal-model try), `biped/felt_palm_slow.py` (the slow loop that works). Felt cues come from Codex's touch zones (toddler_touch.py: palms and knee zones); no simulator COM in any felt arm.

1. **The cue is there.** Deviation from start 6741 during 6.5-9 s, 10 starts ([track.json](../../biped/results/felt/track.json)): load share tracks the true sideways drift with R^2 .85 (per start r .86-.92, one start .43), felt pressure centre .83, knee zones alone .55. Same sign as the drift.
2. **Fast feedback on it fails at every gain and filter.** Same law as the oracle (proportional, onset 6.5 s), 3 cues x 3-6 gains x 4 low-pass settings (0, 50, 150, 400 ms) on 6741/6743/6747 + mirrors ([screen_dev.jsonl](../../biped/results/felt/screen_dev.jsonl), [screen_dev_lp.jsonl](../../biped/results/felt/screen_dev_lp.jsonl), [screen_dev_lp_hi.jsonl](../../biped/results/felt/screen_dev_lp_hi.jsonl)): best 4/6 (= clock, 6743 never saved); at gains near the oracle-equivalent the loop shakes (|u| .3-1.2) and even 6741's mirror falls. Unfiltered touch chatter breaks the mirror symmetry at any gain.
3. **Why: the toddler's own push first feels backwards.** Open-loop probe on 6741, a push of u = .1 along the shift direction (which moves the weight 5 mm away from the planted side, the right way): the load share first jumps the WRONG way (+.19 BW at 20 ms, +.32 at 50 ms), then settles to the right sign (-.04 to -.09) after ~100 ms. Pushing the hips away presses the planted contacts harder before the weight moves. A cue whose first answer to your own action is backwards defeats any fast loop (the control-theory name is non-minimum-phase).
4. **An internal model of its own push did not fix it** (the felt step response from that one probe, subtracted by convolution; [screen_dev_model.jsonl](../../biped/results/felt/screen_dev_model.jsonl)): best 2/6. One probe from one start is a poor model; not pursued further.
5. **Acting slowly works.** Integral action on the 400 ms low-passed cue, so the correction builds over seconds, slower than the push's own backwards transient ([screen_dev_integral.jsonl](../../biped/results/felt/screen_dev_integral.jsonl)): share Ki 2 and cop Ki 40 pass 6/6 dev (neighbouring gains 4/6, so the choice is narrow). Frozen and tested ([test_integral.jsonl](../../biped/results/felt/test_integral.jsonl)), independent starts (mirrors agreed in every case):

| Starts | Clock alone | Felt share, slow | Felt pressure centre, slow | Oracle (true COM) |
|---|---:|---:|---:|---:|
| Held-out 6811, 6813, 6817 | 2/3 | **3/3** | **3/3** | 3/3 |
| Fresh 6901-6920 | 6/20 | **19/20** | **19/20** | 19/20 |

No start the clock passed was lost. Sensitivity read on the test starts, not used for selection ([test_integral_gains.jsonl](../../biped/results/felt/test_integral_gains.jsonl), fresh): share Ki 1 / 1.5 / 2 / 3 / 4 -> 12 / 18 / 19 / 14 / 12 of 20, held-out 3/3 at every gain. Every gain beats the clock; the best window is narrow (1.5-2).

Against the prediction: the pressure centre did NOT track best (share .85 vs .83), and neither passed with the oracle's fast law; both pass once slowed. I predicted a tracking problem; it was a timing (sign-of-first-response) problem.

**What it says about cognition.** The toddler can feel where its weight drifts, from touch alone, as well as the simulator's COM serves the task. The hard part is not the sense but the policy's tempo: it must not trust the first 100 ms of pressure after its own push. The same family as L32/L70 (pressure runs ahead of the weight, doubt the soles while moving): here, doubting the soles just after acting, and acting slowly, is enough. Unlike the upright toddler, the palm task needs no velocity (the oracle passed at Kd 0).

## Part 2: a first forward step in 3-D with perfect knowledge (bounded probe)

`biped/oracle_step.py`: the upright support scaffold with ideal COM and frozen toddler-schooled gains s1-s3 (schooled for standing lifts, not steps) shifts, lifts, then swings the hip forward by 0, .15, .3, .45 rad and puts the foot down with the sole level; then the weight goes back to both feet. 8 starts per cell (900000-900007, right foot, kick x3), toddler g 0 and adult g 1 ([step_v1.json](../../biped/results/oracle/step_v1.json), [step_want_mid.json](../../biped/results/oracle/step_want_mid.json)). 'Stepped' = both soles down at the end and the foot moved forward >= .1 hip heights (L); 'moved onto' = also the COM moved forward >= 40% of the step.

| Body, gains | Hip .3: stepped / moved onto | Hip .45: stepped / moved onto | ... same, wanting the weight between the feet |
|---|---|---|---|
| Toddler s1 | 8 / 0 | 8 / 0 | hip .3: 4/4, hip .45: 7/6 |
| Toddler s2 | 8 / 0 | 8 / 0 | 8/0, 8/0 |
| Toddler s3 | 0 / 0 (2 fall) | 0 / 0 (5 fall) | 8/8, 8/8 |
| Adult s1, s2 | 0 (falls backward) | 0 | 0 |
| Adult s3 | 8 / 0 | 8 / 0 | 8/2, 3/3 |

Step lengths .13-.24 L. Hip 0 and .15 never step.
- **Placing a foot forward is mechanically possible** with perfect knowledge for the toddler (all three gain sets at some hip angle) and for the adult with one gain set; the adult with gains s1/s2 falls backward as soon as the leg swings forward (hip >= .15-.3), unresolved whether body or gains (these gains were schooled for standing lifts).
- **Perfect knowledge does not carry the body onto the new foot**: 0 of 192 moved onto it. The scaffold's sagittal law keeps the COM over the LOAD-weighted mid-foot, and the load stays on the old foot, so the target never moves: circular. One changed WANT (aim the weight between the feet after touchdown, still perfect knowledge) moves the toddler onto it 16/16 with s3 and 10/16 with s1; s2 0/16; adult 5/16 (s3).
- So for walking, knowing is not enough; the body also needs to want the weight forward. That is a goal (decision) link, the creatures' "want" port, not a sense.

Effort, Treasurer's view: part 1 cost ~1 h 30 min and returned a mechanism (wrong-sign first response) and a working felt loop; part 2 ~35 min, bounded as planned, returned a split (placement feasible; transfer needs a want). Skipped: gain schooling for the step, the adult's backward fall, a second step.

Next questions (cognition): (a) can the toddler LEARN the slow tempo (when to trust pressure after its own push), e.g. from surprise as in L70, instead of a hand-picked integral gain? (b) replace the palm line's clock with this felt loop and test the fourth and fifth palm lifts; (c) for stepping, school the want (where the weight should go next) at the standard port with the scaffold's perfect knowledge, then swap in the felt body sense.
