## 2026-12-09 19:42 — Reflex-level habituation in the meadow: plastic eye-to-fear link


Owner 18:39: tiredness/habituation "will need to be stacked at different levels of the movements and behaviors, not just at the
central controller". Split agreed with the links thread: the meadow's reflex (eye -> fear) and chooser levels here; the rule itself,
a wrapper for any strip, gait/legs and steering there (and the reversing thread for turns).

**Design.** The danger eye's arrow length (strength, 0..1.5) feeds the shelf hold cell (fear). That input link gets a plastic trace:
strength_eff = strength (1 + tanh s), s <- (1 - lam) s + eta (a pre post + b pre + c post), pre = strength, post = clip(fear, 0, 1).
`FPLAST=<shelf rule name>` or `eta,lam,a,b,c`; `WHAT=fplast python decide/dial_es.py` (dial board, each seed's ES urges).
Hope: stop fleeing a spider that only wanders past; keep fleeing one that chases.

**Shelf rules as they are (training worlds 20000-20127, 1x, dial seed 1 / hand):** off 7.48 / 6.73; habit_world_t30 1.48 / 1.27;
habit_world_t300 1.64 / 1.66; habit_links_s1 4.59 / 4.23 (caught .80-.93 a day). ✗ as the links thread warned: the rules were schooled
on 3-tick pulses, the spider stays in view for many ticks, so the link depresses to nothing and the bug stops fleeing a chasing spider.

**ES on the rule (start off, 12 gens, sigma .15, 3 seeds). Prediction:** stays near off or finds a tiny gain within noise; a plain
use-dependent rule cannot tell a wandering spider from a chasing one (it needs an approach/looming term, i.e. a different pre), and
a catch costs 5 foods.

## Results (19:45-20:20)
ES on the fear-link rule (WHAT=fplast, results/dial_es_fplast_s*.json): check worlds at start (off) 9.30 / 8.44 / 8.06; keep-best
returned "off" for s1 and s2; s3 kept a rule with b = +0.37 (FACILITATION, not habituation; a .08, c .13, lam .40) at 8.21 (+0.15, noise).
Prediction ✓: no habituation of fear pays in this meadow. A use-dependent rule cannot tell a wandering spider from a chasing one, and a
catch costs 5 foods. The reflex level needs a different pre (approach/looming), or a world where false alarms are many and cheap
(habit_world: bites must cost ~6x a false alarm before habituating pays). Logged as a failure; nothing swapped.
