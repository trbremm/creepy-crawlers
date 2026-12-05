# Feelings school: feelings as the operators that tie the schools together (design, written 2026-12-05 ~10:00 UTC, before any run)

Owner: "I still want curiosity (and other basic feelings) as one of the main operators in cognitive integration."
Status: **design only, nothing run.** Waiting for the owner's go.

## Idea in one paragraph
Every lobe already produces an error stream (how wrong its predictions are). One small **feelings rule**, the same for every lobe and every school,
turns that stream into five signals, in relative terms (each lobe's error divided by its own "predict nothing" error, so a feeling means the same
thing in every school; the relative lesson that generalised before). The feelings are not add-ons: they are the only thing that decides
**what to practise, when to break a school down, and which lobe to trust**. Remove them (or shuffle them) and the same lobes and schools remain.

## The feelings (per lobe, per school; e = relative error, 1.0 = no better than predicting nothing)
| Feeling | Computed as | Plain meaning |
|---|---|---|
| Curiosity | learning progress (slow average of e minus fast average of e) + a novelty bonus that wears off with visits (1/sqrt(1+visits)) | "I am getting better at this / I haven't seen this" |
| Surprise | how far the newest error jumps above the fast average, in units of its usual spread | "that was not what I expected" |
| Boredom | little progress and low error, for a while | "I already know this" |
| Frustration | little progress and high error (near 1), for a while | "I'm stuck" |
| Comfort | low, steady recent error | "I can trust myself here" |

## What the feelings do (the operators)
1. **Practise (curiosity against boredom and frustration):** each block of 100 training steps goes to a school drawn by softmax(curiosity - boredom - frustration).
2. **Break down (frustration):** when frustration stays high on a school, practice moves to that school's easier rung (steady, then weak gravity, then the full school),
   and the graded "warmer/colder" signal is curiosity on that rung (the clap-game lesson). If the lobe sits at the "predict nothing" loss itself, it is re-started
   from a fresh rule. This is the proposed fix for the push-pull stall (3 of 6 runs).
3. **Trust (comfort and surprise):** at test, the creature's answer is a mix of its lobes weighted by comfort. Surprise in a lobe drops its comfort at once,
   so after a sudden change the mix moves to whichever lobe copes.

## World and schools (the dot world from cog_orient, predict 0.5 s ahead)
- A steady motion; B falls, gravity down 0.5-1.5; C gravity in any direction; D strong gravity 2-3;
- E "noise TV": the target is random, nothing can be learned (the classic trap for curiosity that is plain error);
- F a copy of A (already familiar once A is learned).
- Lobes: the push-pull canal volume (V8, the one that generalised to every gravity direction and the one that stalls) and the relative window MLP.
- Budget: 3,000 training steps in total per creature, batch 128, the cog_orient recipe (lr 3e-3, RULE_INIT 1.0).

## Conditions
| | Practise | Break down | Trust at test |
|---|---|---|---|
| **feelings** | feelings | yes | comfort + surprise |
| no feelings | round robin over schools | no | plain average of lobes |
| shuffled feelings | the same feeling values, randomly re-assigned to schools/lobes at every decision | yes, on shuffled frustration | shuffled comfort |
| plain-error curiosity | curiosity = raw error, no progress term, no wear-off | yes | comfort + surprise |

6 seeds for each condition (the stall rate needs more than 3), about 24 short runs; my estimate is 1-1.5 hours on the cloud CPU.

## Exams
- Each school's held-out error; the cog_orient exams (side, up, diag, g2.5).
- A new **switching exam**: gravity turns on, or changes direction, halfway through a flight. Tests surprise and comfort.

## Predictions (written before any run)
- **P1 Practice:** after step 1,000 the feelings creature spends at most 10% of its practice on the noise TV, in at least 5 of 6 seeds (round robin: 17%).
- **P2 Trap control:** plain-error curiosity spends at least 30% on the noise TV in at least 5 of 6 seeds.
- **P3 Mastery at equal budget:** the feelings creature's mean error over the learnable exams is at least 15% lower than round robin, in at least 4 of 6 seeds.
- **P4 Stall:** the push-pull volume ends at the "predict nothing" loss in at least 2 of 6 no-feelings runs and at most 1 of 6 feelings runs.
- **P5 Trust:** on the switching exam the comfort-and-surprise mix beats both the best single lobe and the plain average by at least 10%, in at least 4 of 6 seeds.
- **P6 Shuffle:** shuffled feelings are within 10% of round robin on P3 and P5: the feelings carry information, not just variety.

## Next, if this works
Carry the same feelings rule to the tentacle: curiosity there already worked as novelty that wears off (time on objects 3-7% to 50-64%).
Frustration then picks the rung of the grab ladder, and comfort picks between the reach and grab cells.

## Pilot (owner chose "1-seed pilot first", 09:53 UTC); added before any main run
Code: `feel.py` (new), `summarize.py`. Seed 0, one creature per condition, 3,000 steps per lobe, ~7 min each.
- First version: curiosity = drop in error over a practised block. The noise TV fooled it: practising the TV teaches "predict no motion", which lowers
  the TV's error from 1.5 to about 1.0, and practising anything else raises it again, so the TV kept showing fake "progress" (13–20% of practice, round robin 17%).
- Change (env `RECORD=1`): progress counts only when the error beats this lobe's own best on that school ("I've never been this good at it").
  A drop that only undoes forgetting earns nothing. Pilot runs of this version: `results/*_rec_s0.json`.
