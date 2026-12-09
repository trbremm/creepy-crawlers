## 2026-12-09 16:57 — Habituation taught by consequences (design and predictions)


Owner 16:42: "how could we replace the handwritten part?"; 16:55 "yes" to the experiment proposed in the thread.
Replaces the teacher curve of rung 2 (LOG 15:39, 16:10) with the price of mistakes. `neurons/habit_world.py`.

**World.** Two hidden kinds of touch source: twigs (harmless, sit at one place for D ~ Exp(TWIG) ticks, touch now and then) and
predators (a fresh place, one touch, bite unless startled). One touch per slot (3 on + 3-10 gap); predator with PP 0.12 per slot, else a
live twig; 1-2 twigs alive; quiet spells 20-60 ticks. Episodes 400 ticks.
**Cost per touch:** CB danger (1 - r)^2 + CS (1 - danger) r^2 (proper scoring rule: best r = CB p / (CB p + CS (1 - p)), p = chance this
touch is a predator given the past). Only the 5 rule numbers learn, on the frozen startle part (startle_s1..3), density ½x-3x, N 12/16,
600 steps.
**Arms:** TWIG 30 and 300 (3 seeds each), TWIG 30 with CB 4 (3 seeds). Cross test (`python neurons/habit_world.py cross`) in every world
and price: each learned rule, the hand-curve rule from rung 2, the frozen part, always-startle, never-startle; N 16, 1x and ½x.

**Predictions.** (1) A depression rule again (b < 0), no curve given. (2) Recovery time (1/lam) longer in the TWIG 300 world than in
TWIG 30 (guess ~100+ vs ~30 ticks). (3) Each rule is cheapest in its own world; both beat always/never and the frozen part; the hand-curve
rule is in between. (4) CB 4 habituates less deeply (tenth/first higher) than CB 1. Failure would look like: the rule switching plasticity
off (as the adapting points did) or the same recovery in both worlds.
