# Decision volume (action selection): plan

Owner 12-09 09:05: "Can we train an integration volume with handwritten inputs?" Cognition backlog item 7 (action selection), asked for now.

**Goal.** A part that chooses between shelf skills from the creature's drives, trained now on hand-written stand-ins (scaffolds) for the
drive and memory parts that do not exist yet, behind the ports those parts will use, so they can replace the scaffolds with no retraining.

**World:** `meadow.py` (forage, flee a spider, rest; energy and fatigue). **Board:** `choose.py`. **Schools:** `select_school.py`
(gate cells), `es_select.py` (careful ES on the outcome). **Tests:** `evaluate.py` on fresh worlds 9000+, `summary.py`. **Toy:** `docs/decide/`.

| Step | Status |
|---|---|
| 1. Hand selector vs today's blend (does choosing matter here?) | done 12-09: 7.8-9.3 vs 4.6-5.6 points, catches .66 -> .07-.16 |
| 2. Gate cells (flee, rest) on scaffold drives; one cell for both failed | done 12-09: beat the blend at 1x-3x 4/4; 80-97% of the hand rule |
| 3. Careful ES on the outcome | done 12-09: +0.2-0.8 points, does not beat the teacher |
| 4. Memory slot: the ring bit (memory thread) in place of the hand latch | done 12-09: no retraining, no loss |
| 5. Gating by shelf parts (number-to-angle, twists, adders) | done 12-09: needs 8 sub-ticks per tick (lag); equal at 1x in 3/4 |
| 6. Integrator part for hunger and fatigue (owner: "the better integrator will solve a lot of things") | **done** (log 2026-12-09 13:54, 14:40): two-way relay `twoway_s1-3` as an up/down counter (`decide/integrator.py`, `DRIVES=chain`); counted drives = body numbers on the board at 1x-3x (21 boards); ½x a little worse; spike makers still hand |
| 6b. Choice dial (owner: TM head ribbon as inspiration): a head on a two-way ring replaces the gate cells | **done** (log 2026-12-09 15:36): 97% of the hand rule at 1x-3x, above the gate cells; ½x loses heads; two hands worse here |
| 7. Dial with inhibition: inhibitory points (neurons/ chooser, PRs 86/91) in the dial ring, so two equal pulls pick one side instead of summing to a point between (fails the spider's gap pick, integration pass), and so heads stop dying at ½x (energy analysis PR 101: parts run hot and settle slowly at ½x). Bars: gap-pick ties resolved, heads alive at ½x, meadow points kept at 1x-3x | **being built by the neuron-types thread** (neurons/chooser_dial.py: inhibitory ring picks, the dial holds); this thread plugs it into the meadow when it holds |
| 8. Tiredness where the head sits: plastic links (PRs 96/102) on the dial's urge links | **tried 12-09 18:54, ✗ here**: one rule for all three links: hand tiredness halves points, ES keeps it off 3/3. Needs a world that pays for leaving (patches run dry) or a rule per option; effort-fed fatigue (`FEED=drive`, PR 104) still to adopt as default |
| 9. A world that pays for patience, then the two-hand clockwork again (slow act hand, own waves per option) | open |
| 10. Rest gate DAgger; latch set/reset comparators as a cell (the dial may make the latch unnecessary: test) | open |
| 11. The choice in the critters toy (spider sense + rest) | open |

## Next direction (owner 12-09 18:55-18:59): the clown exercise, pain, dopamine

Owner: an actor reaches a goal guided only by the audience's warmer/colder reactions; people choose the GRAIN of each attempt (guess a
whole action vs probe with small acts). "Memories with more complex abstraction levels vs more basic acts." "We might need pain." "And dopamine."
Stacked by level (owner 18:39): each level gets its own tiredness/habituation; the reflex and chooser levels here (step 8, 8b failed
in the meadow: nothing there pays for leaving or for ignoring the spider).

| Step | Status |
|---|---|
| 12. Clown world (`decide/clown.py`, `clown_show.py`): one trick per world does NOT pay for choosing the grain (fixed 1.6 m best, even a hand that knows the true distance loses). A show where tricks come back does: memory's full guess 19 s vs chunked 31 vs no memory 43 when tricks repeat; but a wrong guess is nearly free (39.8 vs 39.2), so 'always guess' beats the trust counter. Log 12-09 20:25 | done (partly) |
| 13. Grain from a confidence counter (two-way counter, PR 92): ticks up on warmer, down on colder; its level sets the chunk length (ticks of commitment on the dial before listening again) | open |
| 14. Dopamine: prediction error = feedback - expected (expected = a slow counter of recent feedback). It gates the plastic writes (learn only on surprise) and the confidence counter (better than expected -> bigger chunks; worse -> probes). Modulatory points with the neuron-types thread | open |
| 15. (paused) Pain (must come before 13-14: it is what makes a wrong full guess cost): a fast, strong body signal (thorn, bite, rim) on its own channel. It aborts the committed chunk (resets the dial's pending ticks), drops the grain to probing, and writes a slow-fading "not here" mark on plastic place links; it must not habituate (lam tiny, no use-dependent depression) | open |
| 16. Chunks from memory: a remembered route or place (memory line / place map, ring bit) is one "big" act; a step is a basic act. Abstraction level = which one the dial commits to. Back in the meadow: return to a remembered food patch vs probe | open |
| 16b. Trace-back (owner 12-09 21:58, 'tree balancing'): when probes reach the goal, fold the wandering path into one net step from the entrance (path integration) and store it as a chunk; reuse refines it by averaging. First try (DOOR=1, scaffold integrator): one repeated trick 16.1 s vs exact memory 13.5, chunk 31.9 -> 23.8, search 35.8; two spots / 60% repeats no gain. Next: integrator from two-way counters, sub-chunks at each warm turn (a tree of shortcuts), chunk choice by cue. Log 12-09 22:00 | PAUSED (owner 21:59: energy first) |
