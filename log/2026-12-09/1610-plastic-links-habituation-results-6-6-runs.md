## 2026-12-09 16:10 — Plastic links: habituation results (6/6 runs), control, toy


Follows LOG 2026-12-09 15:39 (design and predictions). Cloud container, 4 cores, CPU torch 2.15.

**Runs.**
- `SEED=s STEPS=1500 python neurons/habit_school.py` (startle, s = 1, 2, 3; ~6 min each).
- `SEED=s STAGE=rule ARM=links BASE=startle_s<s> STEPS=600 LR=0.03` and the same with `ARM=adapt` (s = 1, 2, 3); `ARM=adapt ONEKIND=1 TAG=_onekind` (s1).
- `SEED=s STAGE=joint ARM=links STEPS=1500` (s = 1, 2, 3); `STAGE=joint ARM=adapt` (s1).
- `python neurons/habit_adapt_hand.py`: hand-set adaptation (eta .05/.1/.2, g 2/4/8, lam .02) on the three startle parts.
- Summary `python neurons/habit_summary.py` -> `neurons/results/habit_summary.json`. Per-run JSONs and logs in `neurons/results/`.

**Probe** (fixed protocol, fresh angles, 24 runs per setting; 8 settings: N 12/16/24 at ½x and 1x, N 16 at 2x and 3x).

| arm (runs) | 10th / 1st | other kind | other place | after rest | passed |
|---|---|---|---|---|---|
| frozen startle part, no plasticity (3) | 0.99-1.01 | 0.99-1.00 | 0.98-1.03 | 1.00 | 0/24 |
| startle frozen + plastic input links (3) | 0.16-0.19 | 0.90-0.94 | 0.89-0.97 | 0.71-0.75 | 24/24 |
| startle frozen + adapting points (3) | 0.96-0.99 | 0.97-1.00 | 0.96-1.02 | 0.97-1.00 | 0/24 |
| ... adapting, taught one kind only (1) | 0.96-0.97 | 0.97 | 0.96-1.01 | 0.97-0.98 | 0/8 |
| part + links trained together (3) | 0.16-0.21 | 0.92-0.96 | 0.92-0.96 | 0.70-0.77 | 24/24 |
| part + adapting trained together (1) | 0.94-0.95 | 0.94-0.96 | 0.91-1.08 | 0.96-0.97 | 0/8 |
| hand-set adapting, eta .05 g 2 (startle s1, s3; s2 goes negative) | 0.20-0.26 | 0.25-0.32 | 0.39-0.50 | 0.38-0.50 | 0/2 |

First startle: stacked 0.78-0.89, joint 0.73-0.83. RMSE vs teacher over the probe: stacked 0.097-0.15, joint 0.116-0.168.

**Learned rules** (eta, lam, a, b, c; recovery 1/lam):
- stacked: (.078, .018, -1.64, -0.80, -0.07; 56) (.078, .016, -0.28, -1.30, -0.05; 61) (.076, .019, -1.07, -1.05, -0.08; 52)
- joint: (.098, .016, -0.61, -0.88, -0.05; 61) (.101, .016, -0.22, -0.97, -0.05; 63) (.080, .017, -1.29, -0.79, -0.03; 61)
- adapting points schooled: g .27-.56, recovery 10-18 ticks (turned nearly off).

**Against the predictions.** Links: as predicted (all bars, every density, depression b < 0, recovery ~50). Not predicted: a strong
anti-Hebbian term too, and all six runs landing on nearly the same rule. Adapting points: predicted "habituates but fails other kind";
in fact the school turns fatigue nearly off (no decrement), and hand-set fatigue fails other kind AND other place and rest, because
points resting above silence tire too (post = (h+1)/2 > 0 at rest). Joint: as good as stacked (predicted maybe worse at ½x; it is not).

**Odd / caveats.** The teacher curve is hand-written (exp(-n/2), n fading over 50 ticks). Input links are the easy place for the rule;
nothing here tests links between points. Probe timing (gap 6, rest 80) is inside the training distribution (gaps 3-10, rests 40-80 + mixtures).

**Toy.** `docs/habit/` (new page + landing button + journal line): the stacked seed-3 part rebuilt in JS (`neurons/export_habit_js.py` ->
`docs/habit/ring.js`; `node docs/habit/check.js`: worst |JS - Python| 1.4e-6 at 1x and 1.2e-6 at 2x over 222 ticks). Shelf:
`library/parts/habit_startle_s1..3`, `habit_links_s1..3`; PARTS.md row.

**Next.** The rule on links between points (`plastic.RecTrace`): association (cue then food, rung 5); the "tired of this action" switch
(reverse thread, library/twoway.py); a head that marks where it has been. Sensitisation (harmful touch: a modulatory point flips the sign).
A bug that stops flinching at a twig brushing its antenna.
