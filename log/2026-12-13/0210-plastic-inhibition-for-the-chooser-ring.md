## 2026-12-13 02:10 — Plastic inhibition for the chooser ring


Owner 12-13 02:09: "We used plasticity before, it could help with inhibition." Follows LOG 2026-12-13 01:01 (the chooser ring is
supercritical while it picks and keeps its pick once rho < 1; it needs to cool once a winner is up).

Design (neurons/chooser_plastic.py). The chooser part stays FROZEN. Each point's link FROM the inhibitory pool becomes plastic, as the habit
links (neurons/plastic.py Rule, PR 96): gp_i_eff = gp_i (1 + tanh s_i), s_i <- (1 - lam) s_i + eta (a pre post + b pre + c post),
pre = the pool's rate (colsum), post = the listener's rate. Only the rule's 5 constants are schooled (backprop through the episode,
chooser_school loss with SET_TRAIN 4, N 12/16/20, density .5-3 per batch), starting from a = b = c = 0 (= the shelf ring exactly).
Checkpoints: the two lineages (..._s1_..._more, ..._flc_s2_..._more); 3 rule seeds each. Test: school test scenes (777+N) and fresh
scenes (900+N) at N 16, m .5/1/2/3: one, kept, kept_ties, released, settle tick; kit rho over the on-window.
Control: the same school with every constant frozen at 0 (shelf); a = b = c = 0 is the start, so "no change" is a real outcome.
Prediction: the school finds a pool link that STRENGTHENS with use onto active listeners (a > 0 or c > 0: inhibition grows on the points
that keep firing, i.e. the losers that flicker back and the winner's flanks), so rho drops below 1 sooner, settle comes earlier and
kept_ties rises above .45-.51 (shelf); release could suffer if the trace outlives the scene (recovery must be < TOFF 10 ticks... or the
next scene starts inhibited). What would change my mind: rule turned off by the school (as the adapting-points control was), or a gain
only on test scenes and not on fresh ones.

## Results (02:15-02:40)
Runs: RUN=<checkpoint> SEED=1..3 STEPS=300 python neurons/chooser_plastic.py (6 runs), and the hold arm HOLDW=0.05 TAGP=_hold SEED=1..2
(4 runs; the school loss also penalises the arrow turning between ticks 4..30). Results neurons/results/plpool_*.json, rules
neurons/runs/plpool_*.pt. Tests: N 16, 96 episodes x 3 scenes, test scenes 777+N and fresh 900+N, m .5/1/2/3.

Schooled rules (start eta .05, lam .1, a = b = c = 0):
- s1 lineage, 3/3 seeds (and 2/2 hold): a +.07..+.19, b -.20..-.30, c -.14..-.18, eta .019-.028, recovery 5-7 ticks (inhibition onto
  active listeners grows, pool use alone weakens it).
- s2 lineage, 3/3 (and 2/2 hold): all three |a|, |b|, |c| < .15 with mixed signs, eta .015-.024.
- In every run the school LOWERED eta (.05 -> .015-.028): the trace stays within a few % of the shelf link (tanh s ~ .04).
Fresh scenes, kept on ties, shelf -> plastic (m .5 / 1 / 2 / 3): s2 lineage .51/.47/.40/.41 -> within +-.01 in 5/5 runs;
s1 lineage .52/.49/.47/.45 -> .50-.52 / .47-.49 / .41-.43 (hold) / .46-.47. one, settle tick, release unchanged (+-.02, +-1 tick).
Prediction FAILED: no settle gain, and the school turns the plasticity nearly off, as it did for adapting points in the habituation school
(LOG 2026-12-09, plastic links). The hold term at .05 changed nothing.
Reading: a trace on the pool link sees the pool (shared by all points) and its own rate; with the winner and the flickering losers all
active in the supercritical phase, a use-driven change hits the winner as hard as the losers, so the school has nothing to gain. Cooling
must be specific to the winner (e.g. a trace on the recurrent links among the winner's own points: RecTrace, written but untested) or to
the LOSERS' recent flicker. Not tried tonight.
