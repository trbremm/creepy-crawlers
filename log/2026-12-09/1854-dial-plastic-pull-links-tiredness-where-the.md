## 2026-12-09 18:54 — Dial: plastic pull links (tiredness where the head sits)


Re-plan step 8 (decide/PLAN.md): tiredness where the head sits. Plastic links (neurons/plastic.py Rule, PR 96/102) put on the dial's
three urge links: u_eff = u (1 + tanh s), s <- (1 - lam) s + eta (a u post + b u + c post), post = clip(cos(head - option place)).
One rule (5 numbers) for all three links. `PLAST=eta,lam,a,b,c` or part['plast']; `WHAT=plast python decide/dial_es.py` (urges fixed at
each seed's ES best). Nothing else changes.

**Hand tries (training worlds 20000-20127, 1x, seed 1 urges):** off 7.48; anti-Hebbian a -2 (tiredness), lam .05: 3.11, lam .02: 2.61
(life 60 s: the flee link tires and the spider catches the bug); Hebbian a +2 (stickiness): 5.24. Both kinds hurt with one rule for all
three links.
**Prediction for the ES (12 gens, start off: eta .1, lam .05, a=b=c=0, sigma .15):** the rule stays near off (|a|,|b|,|c| < 0.5) and
check-world points do not rise beyond noise: in this meadow nothing pays for tiring of an option, and flee must never tire. A rule per
option (flee exempt) or a progress signal (food eaten, fatigue falling) would be the next thing to try.

## Results (19:00-19:40)
**ES on the rule (decide/dial_es.py WHAT=plast, 12 gens x 4 pairs x 64 worlds, sigma .15, 3 seeds; results/dial_es_plast_s*.json):**
check worlds (30000-30127, 1x and 2x) at the start (rule off): 9.30 / 8.44 / 8.06 (s1 / s2 / s3). No later centre beat it
(best later checks 8.88 / 8.27 / 8.06), so keep-best returned the rule switched off in 3 of 3 seeds. The centres drifted to small
values at gen 12 (s1 a -.03 b .03 c .02; s2 a .10 b .34 c -.11; s3 a .23 b .10 c -.04; lam .38-.47: forgets in 2-3 ticks) = nearly off.
Prediction ✓: in this meadow nothing pays for tiring of an option, and one rule for all three links cannot spare flee. ✗ for the idea here.
No fresh-world test (nothing to test: the best is "off"). Next for this idea: a world that pays for leaving (patches that run dry, a
spot that stays empty), a rule per option class, or a progress term (pre = urge, post = the option's success); the reverse thread's
tiredness switch already works where the bug really fails (walls, wedges).
