# Self-growing brains: what the latest findings say, and one test

Owner's question (2026-12-13 14:14, `RESEARCH:`): how can the project's latest findings on information propagation and the fundamentals of cognition be applied to **self-growing brains**, for live skill learning and memory management?

Read here as: a brain that adds or removes points, slices and parts while the creature lives, and adapts its links as it goes, instead of being designed and frozen. The questions are when to grow, where, what triggers learning a new skill rather than reusing a shelf skill, and how memories are stored, kept and forgotten.

Logs: [2026-12-13 14:18](../log/2026-12-13/1418-growing-brains-what-a-part-keeps-when-it-grows.md) (isolated parts), [14:54](../log/2026-12-13/1454-grow-the-leg-inside-the-bug-does-sleep-on-the.md) (live bug). Code: [`grow_survey.py`](grow_survey.py), [`grow_summary.py`](grow_summary.py), [`grow_bug.py`](grow_bug.py). Page: [docs/volume/growing.html](../docs/volume/growing.html).

## The answer in six lines

1. **Growing a part is free; keeping what it learned is not.** A density-averaged field part runs at any density above its sampling floor (finding 12, L24, L57), so adding points needs no new rule. What it learned while small does not come along by itself.
2. **On isolated parts, behaviour survives growth better than weights; in the live bug they tie** (both measured today). On isolated parts, copying each point's learned gain kept 58-74% of a new skill, and keeping only the smooth field of gains kept 41-52%. Settling the grown part toward its own past behaviour on replayed input ("sleep") kept 84-93%, and pruning the same way kept 98-99% (5 shelf parts with 6 lineages each, no teacher). In the critters bug, a leg that learned to drive weak muscles at ½x and grew to 1x kept about two thirds of the skill either way (2 bugs × 10 worlds).
3. **Copy the past self only when it learned something, then practise** (measured, isolated and live). If the small self had learned nothing beyond making up for being small, its gains made the grown part worse than its genome (0 of 30 lineages above half at 2x). The brain can tell the difference from the inside: does its learned behaviour sit farther from its grown genome than its small genome does? With that check plus 15 practice steps, 120 of 120 isolated growth cases kept more than half (median 83-98%). In the live bug, the same check plus 15 practice steps reached the learned-at-1x ceiling in both a weak body (10.1 / 9.2 food vs 10.1 / 10.0) and a normal body (13.0 / 12.8 vs 13.5 / 13.2). Every fixed policy lost in one of the two.
4. **Learn when surprised, from your own error, and keep self-predictions small.** A learner's own surprise is the best doubt signal (L70). An efference copy must err small, and its size is the next thing to learn live (L101).
5. **Memory is a place, and its length is a resource.** A travelling wave turns age into distance, and a content-weighted mean reads it like attention (L102). Memory grows by lengthening the strip and forgets by letting the past fall off the end. Recall needs links wider than the gaps between points, so sparse growth stages must widen links or sleep.
6. **Add a part last.** Refit the reader first (L46), then add storage (L62), and only then a learned part. A chooser only pays when cases need incompatible actions (L50). Slow "learn now" or "sleep now" signals can share one cord; fast commands keep their own lines (L97).

## Which findings become rules

Each row: the finding, the rule it suggests for a growing brain, and whether that rule is **measured** for growth or only **inferred** from a frozen-part result.

| Finding (evidence) | Rule for a growing brain | Status |
|---|---|---|
| Parts as fields, density-averaged links (finding 12, L24, L25) | Grow by resampling the same field: insert points between old ones; the rule needs no change | measured for frozen parts at ½x-3x |
| Below 1x a part is its sample (L44, L57) | Do not grow through the sampling floor without a repair step. A brain born below 1x is a different brain in every draw | measured (frozen) |
| A sparse sample settling toward its 1x self rescues 10/12 losing parts; shuffled targets break it; what it replays matters (L58, L59, log 1126) | **After any resample, sleep:** settle one gain per point toward the past self's behaviour on replayed own experience | **measured today for growth and pruning, with no teacher** (table below) |
| Learned per-point gains are a third to half "fine" (beyond harmonics 0-2) | Do not store skills as smooth fields only; carry them as behaviour | measured today |
| Toddler first: grow the body in stages, re-learn body sense at each size; previous-size sense fails on the next size (biped-growth, PRs 248, 255) | Body and brain grow in steps (molts). Each step is followed by sleep and practice before the next | measured for the biped's sense map; inferred for volumes |
| Hardest-first carries when the hard case scales the same dynamics (L11, L12) | School the smallest brain on the hardest body first, then grow | measured (body); inferred (brain) |
| The learner's own surprise is the best doubt signal (L70) | Trigger live learning by surprise (prediction residual), not by movement or a clock | measured (toddler sense) |
| An efference copy must err small (L101) | Live calibration may shrink a self-copy freely but grow it cautiously | measured (fly); live learning of its size untested |
| Perfect knowledge first (L80) | Before learning a new skill, test the body with an oracle sense: if the oracle passes, learn a sense; if not, the body must change | measured (biped) |
| Memory as place (L102, PR 319); ring bit (memory-rings); a relay ring is a delay line | Working memory = strip length (age as distance); long memory = a bit ring or a settled gain; forgetting = falling off the strip, or not being replayed in sleep | recall measured (hand-built); growth of the strip inferred |
| Plastic links: memory in the link is specific, in the neuron is not; recovery time follows the world (plastic-links, PR 96/102) | Store specific memories in links (a decaying factor per link), not in point fatigue; let the decay rate be schooled by how fast the world changes | measured (habituation) |
| Refit the reader before declaring a loss (L46); storage before a new relay (L62, `agent_shelf/GROWTH.md`) | Growth order: refit, then store, then grow a part | measured (hive information study) |
| A chooser pays only when cases need incompatible actions (L50); choosing needs a ring-wide mean (L72) | A new skill is warranted only when the best fixed rule loses to the per-case best; reuse a shelf skill otherwise | measured |
| One cord carries several slow wants (L97) | "Learn now / sleep now" are slow broadcast signals, like moods: one shared cord, few readers | inferred |
| Only a volume has a rule for making more of itself (L72, L98, tensorvol) | Growth is the volume's own advantage over a fixed tensor: the field is the genome | argued, plus today's test |

## The test: what a part keeps when it grows

`library/grow_survey.py`. Five shelf field parts (relay, wave invert, seek, number angle, angle), each in the first strip of its own test. A **lineage** is one 2x cloud with even rings and jitter. ½x and 1x are every 4th and every 2nd point, so growth inserts points between old ones and nothing old moves. Plasticity is one gain per receiving point on its incoming links (synaptic scaling).

The **new skill** is a body change: every part slice's arrow must come out squashed along one axis (to 0.5, axis at a random angle per slice), as if a sensor had become weak in one direction. The control has **nothing new** (κ = 1): the part only makes up for being sparse. Learning and sleep are offline fits on slow random inputs. The score is arrow error on fresh inputs.

Skill kept = (genome error − arm error) / (genome error − error after learning at the new size): 1 is as good as learning there, 0 is the genome alone, and below 0 is worse than the genome. Medians over 15 lineages, with lineages 0-2 / fresh lineages 3-5:

| after growing ½x → 1x (2x) | new skill | nothing new |
|---|---|---|
| keep each point's gain, interpolate new points | .65 / .74 (.60 / .58) | −.41 / .20 (−.78 / −.52) |
| keep only the smooth field of gains | .47 / .52 (.41 / .46) | −.45 / .21 (−.82 / −.81) |
| sleep toward own small self | **.88 / .93** (.84 / .90) | .39 / .67 (.28 / .26) |
| genome + 15 practice steps | .75 / .79 (.72 / .78) | **.87 / .88** (.85 / .83) |
| sleep + 15 practice steps | **.97 / .98** (.95 / .97) | .79 / .87 (.78 / .71) |
| **gated sleep** + 15 practice | **.97 / .98** (.95 / .97) | **.87 / .88** (.85 / .83) |

| after pruning 1x → ½x | new skill | nothing new |
|---|---|---|
| survivors keep their gains | .71 / .72 | .01 / .16 |
| sleep toward own 1x past self | **.99 / .98** | **.98 / .98** |

**The gate** needs no teacher. Sleep on the past self only if its learned behaviour sits farther from the grown genome than its small genome does. Otherwise, start from the genome. It chose sleep in 57 of 60 new-skill cases and 10 of 60 nothing-new cases.

**In the live bug** ([log 14:54](../log/2026-12-13/1454-grow-the-leg-inside-the-bug-does-sleep-on-the.md), `grow_bug.py`). Every leg of critters bugs A and C is the field leg. The body change is weak swing muscles (the body multiplies the swing by 0.6). The leg learns at ½x and grows to 1x; food per day is over 10 fresh worlds per bug, A · C:

| | weak muscles | normal body |
|---|---|---|
| grown genome | 5.6 · 6.1 | 10.6 · 11.7 |
| copied gains / sleep on small self | 8.4 · 8.8 / 8.4 · 8.5 | 10.0 · 10.4 / 10.1 · 11.2 |
| genome + 15 practice | 8.7 · 8.2 | 12.7 · 13.2 |
| copied gains + practice / sleep + practice | 9.2 · 9.2 / 10.1 · 9.7 (30 worlds: 8.8 · 8.9 / 9.5 · 9.2, not resolved) | 11.9 · 11.1 / 11.3 · 11.8 |
| **gated + practice** (gate: sleep in 9/10 weak, 3/10 normal) | **10.1 · 9.2** | **13.0 · 12.8** |
| learned at 1x (ceiling) | 10.1 · 10.0 | 13.5 · 13.2 |

**Limits.** The survey uses isolated parts on replayed inputs; the live test has one leg, one body change and 10-30 worlds. Each part has one checkpoint. There is one hand-chosen skill and one plasticity site (gain per point). Learning and sleep are offline fits, and growth only bisects even rings between ½x and 2x. The gate arm was added after lineages 0-2; fresh lineages 3-5 confirmed it.

## A minimal self-growing brain

This sketch is built only from shelf operations and today's rules. Each piece names its evidence; the unmeasured joins are listed under "What is missing".

1. **Genome = fields.** Every part is a field part (place, drive and links as smooth functions of angle), so any density is a sample of it. The genome never changes during life.
2. **Plastic layer = one gain per point (and per link where needed).** Learned during life, it changes how loudly each point hears its neighbours. Per-point gains rescue most parts (L58, L59). Cells may need one factor per link (settle ladder).
3. **Learn when surprised.** Each part's port carries a prediction (forward cell or efference copy). The residual between sensed and predicted is the surprise. It gates learning (L70) and drives the gains toward the task.
4. **Sleep after every change of size, and on a slow clock.** Replay recorded own experience (inputs the creature actually met, log 1126). Where the gate says the past self learned something, carry it: settle toward its behaviour, or copy its gains (the two tied in the live bug). Elsewhere, return to the genome. Then practise.
5. **Grow in molts.** When a part's surprise stays high after practice (capacity, not knowledge, is short), and an oracle test says a better sense would pass (L80), add points by bisecting its rings. Then sleep and practise. Grow body and brain together, toddler first (L11, L12).
6. **Prune by the same rule in reverse.** When energy is short, drop points and sleep toward the past self (.98-.99 kept today).
7. **Memory.** Short memory is a strip where age is distance; it is lengthened by growth and forgets by falling off the end (L102). Held states are bit rings (memory-rings). Learned associations are link factors that decay at a schooled rate (plastic links). Long memory is whatever sleep keeps replaying. What is not replayed is forgotten.
8. **New skill or shelf skill.** First refit the reader (L46), then add storage (L62), then reuse a shelf skill whose port matches. Grow a new learned part only when the per-case best action beats the best fixed rule (L50).
9. **Broadcast.** "Learn now", "sleep now" and growth signals share one slow cord (L97).

## What is missing

- **Why sleep beat copied gains on isolated parts but not in the bug.** Candidates: the leg's recorded inputs come from a teacher-driven walk, not the bug's own day; the leg's task is smoother than the squash; 10-30 worlds cannot resolve a 0.3-0.7 food difference.
- **Live learning itself.** The "learning" here is an offline fit with a known target. In a creature, the target must come from the surprise at a port, and no part learns from its own residual during life yet. The efference copy's size (L101) is the cleanest first case.
- **When to grow.** The trigger proposed above (surprise that practice cannot remove, plus an oracle pass) is untested.
- **Growing strips and rings in length.** Today only density grew. Lengthening a memory strip or a relay chain was not tested.
- **Sleep on own recorded experience vs random input.** Today's sleep replayed slow random fields. The settle ladder showed that recorded own movement can matter more (leg: per point .24 on random, 9.6 / 10.2 food on recorded).
- **Forgetting rate.** Nothing yet measures how often sleep must replay a memory to keep it while the brain keeps learning other things (interference).
- **Codex's Pascal degree elevation** (grow a part's fields without changing its outputs, log 2026-12-12 20:50) is the designed alternative to sleep and has not been compared with it.

## Ranked next experiments

1. ~~Grow the leg inside the bug~~ (done 14:54). The gate plus practice reaches the ceiling in both bodies, and sleep ties copied gains.
2. **Sleep on the bug's own recorded day, through repeated molts** (½x → ¾x → 1x → 2x with the gate at each step, debt item molting bugs). This tells whether carried behaviour or carried weights drift apart over several growth steps.
3. **Learn the efference copy's size from the residual** (the vision ladder's open step, L101). This is live learning from own surprise. It needs a rule that shrinks fast and grows slowly. Coordinate with the vision ladder line.
4. **Sleep on recorded vs random replay, under interference.** Learn two skills one after the other, with and without sleep replaying the first. Measure what is forgotten. This is memory management proper.
5. **When to grow.** Grow a part only when its surprise stays above a floor after practice. Compare that rule with growing on a clock and with never growing, in a body that molts (debt item: molting bugs).
6. **Sleep versus Pascal elevation** for growing fields exactly. Use the same parts and the same skill.
