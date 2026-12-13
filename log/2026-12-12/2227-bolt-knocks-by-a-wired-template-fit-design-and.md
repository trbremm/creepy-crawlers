## 2026-12-12 22:27 — BOLT knocks by a wired template fit: design and predictions


Thread "Harden BOLT with the toddler principle". Owner 12-12 22:27: "Maybe signal processing should impose a fitting from a memory pattern. I guess that simple creatures do that by wiring." Follows the tap-ear result (log 21:35): the toddler-schooled ear fails at d = 0.25, where sharp knocks fall between 40 ms readings.

**Design** (`sphero/tapear_template.py`, no gradient training). Template = mean own-noise magnitude against time since the knock (0–0.4 s, 10 ms bins) over 20 single knocks of the twin, like recording a ball's own knocks on arrival day. The ear fits the template at candidate knock times on a 10 ms grid (sub-sample offsets of the readings): a matched filter, i.e. a delay line whose taps carry the template. Knock = local maximum of the fit (±0.12 s) above k × the fit's spread over the quiet second; k ∈ {2…10} chosen once per variant on development worlds (seed 5000, 10 per class and level), exam on the same fresh worlds as the learned ears (seed 9000). Same rhythm stage R. Variants: **own** (template from the same level), **hard** (template from d = 1, the toddler), **clean** (from d = 0). 3 template seeds each.

**Predictions.** (1) own-template beats every learned ear at d = 0.25 (> 86 % pairs) because the sub-sample fit catches knocks between readings. (2) own-template ≥ 85 % pairs at every level except d = 1, where it is within 5 points of the toddler ear (72 %). (3) A wrong template costs: hard-template on the clean sensor and clean-template on the toddler sensor each lose ≥ 10 points against own. (4) False commands stay ≥ 95 %. If (1) fails, the 40 ms knocks are missing from the readings rather than mis-heard, and no listener can recover them.

### Change after a first partial run (22:35)
The first version scored only the template-weighted energy. It fired all along a nudged ball's new rest (9 pulses in one step recording) and on dev worlds picked the largest k offered: overall accuracy 55–76 %, below the 67 % floor of an ear that hears nothing. A fit must also say how much of the window the knock explains, so the ear now fits the knock's strength by least squares over the template plus a 0.3 s quiet tail and requires the explained fraction R² ≥ ρ (ρ ∈ {0, .3, .5, .7}, chosen on dev worlds with k ∈ {3, 5, 8, 12, 20, 30}). Example at d = 0: single knock fit 25, R² 0.96; nudge fit 32, R² 0.10; hum fit 4, R² 0.17. That first run's numbers are not used below.

### v1 result and v2 (22:50)
v1 (one knock fitted at a time, R² gate; `sphero/results/tapear/exam-template-v1.json`), pairs right d = 0 / .25 / .5 / .75 / 1, 3 template seeds: own template 55 / 52 / 45 / 48 / 35; toddler template 0 / 36 / 36 / 40 / 31; clean template 61 / 52 / 41 / 47 / 34. No false commands at the easy end (100 %), 86–95 % at the hard end. Far below the learned ears. Dev picked the strictest R² gate (0.5–0.7), and that gate rejects both knocks of a quick pair because each lies in the other's window. So v2 fits knocks one after another: fit the strongest, subtract its fitted template, fit again (matching pursuit, up to 4 knocks), with k ∈ {5, 8, 12, 20} and ρ ∈ {0, .3, .5} chosen on dev worlds as before. Prediction 1 (beat the learned ears at d = 0.25) already failed for v1.

## v2 results (23:10)
`python sphero/tapear_template.py sphero/results/tapear/exam-template.json` (k and ρ chosen on dev worlds: k = 8–12, ρ = 0.3–0.5 for every variant). Same exam worlds as the learned ears (seed 9000, 240 per level). Pairs right, d = 0 / .25 / .5 / .75 / 1, mean of 3 template seeds (range), and no false command:

| ear | pairs | no false command |
|---|---|---|
| template, own level | 88 (86–89) / 83 (82–84) / 78 (70–88) / 69 (62–78) / 53 (49–57) | 100 / 98 / 82 / 66 / 67 |
| template from the toddler sensor | 21 (9–32) / 64 / 69 / 65 / 51 | 100 / 90 / 80 / 71 / 69 |
| template from the clean sensor | 88 (86–90) / 60 / 48 / 47 / 44 | 100 / 99 / 97 / 91 / 84 |
| learned, range-schooled (log 21:35) | 92 / 86 / 88 / 81 / 67 | 100 / 99 / 100 / 98 / 97 |
| learned, toddler-schooled | 82 / 58 / 76 / 76 / 72 | 100 / 99 / 98 / 98 / 97 |

Own-template false pulses: 0–0.1 per minute on the clean sensor, 19–24 per minute on the toddler sensor.

**Against the predictions.** (1) Beat every learned ear at d = 0.25: **failed narrowly** (83 % against the range ear's 86 %), but it rescues the case that broke the toddler ear (58 %). (2) ≥ 85 % at every level but d = 1: **failed** from d = 0.5 on. (3) A wrong template costs ≥ 10 points: **held**, dramatically for the toddler template on the clean sensor (21 % against 88 %; it looks for a slow rock that sharp knocks do not have). (4) False commands ≥ 95 %: **failed** at d ≥ 0.5 (66–82 %): drift, sway and the slow rock of the noisy sensor fit a slow knock shape too often.

**What it means.** A remembered knock shape fitted by wiring, with no learning beyond averaging 20 knocks and one threshold, is nearly as good as the learned ears where knocks are clear, and the knock it remembers must come from the same sensor (the ball's own knocks on arrival day). It breaks where the knock shape is slow and drift looks like a knock; there the learned listener wins (97 % no false command against 67 %). The two should stack (owner 22:28): learned ear for the evidence, template for the fit. Next arm: the template fitted to the learned ear's per-tick output instead of the raw magnitude.

### Stacked arm: design and predictions (23:20)
`sphero/tapear_stack.py`: the frozen learned ear (range- or toddler-schooled, 5000 steps, seeds 11/29/47) gathers the evidence; a template of its own output around 20 twin knocks (same level) is fitted by the same matching pursuit; k and ρ chosen on dev worlds. Prediction: the stack beats the learned ear alone on pairs at every level by ≥ 3 points (the fit removes the extra pulses that break pairs, 5–7 per minute at d = 1) and keeps ≥ 95 % no false command. If it does not, the learned ear's single-threshold readout was not what limited it.
First stacked run stopped after 2 of 6 ears: the threshold in units of the quiet-second spread breaks on the learned ear's output, which is flat near zero in quiet, so any bump passed (overall 28–78 %, below the floor). The stack now accepts a knock when its fitted strength is ≥ a_min (in units of the mean knock in the template; a_min ∈ {0.2, 0.35, 0.5, 0.7}, with ρ, chosen on dev worlds). Those partial numbers are not used.

## Stacked results (13 Dec 01:20)
The first rerun was cut off by a session restart after 5 of 6 ears; rerun in full, same seeds, identical numbers for those 5. `sphero/results/tapear/exam-stack.json`. Pairs right d = 0 / .25 / .5 / .75 / 1 (3 ears each; a_min 0.5–0.7, ρ = 0 chosen on dev):

| | pairs | no false command at d = 1 |
|---|---|---|
| range ear + template | 90 / 85 / 87 / 72 / 61 | 95 |
| range ear alone | 92 / 86 / 88 / 81 / 67 | 97 |
| toddler ear + template | 82 / 58 / 80 / 66 / 63 | 97 |
| toddler ear alone | 82 / 58 / 76 / 76 / 72 | 97 |

**Prediction failed.** The stack does not beat the learned ear anywhere by 3 points (+4 once, toddler ear at d = 0.5) and loses 6–10 points at the noisy end. The learned ear's output is already a clean knock-shaped pulse, so fitting a template to it adds nothing, and the strength gate (chosen on pooled dev worlds) drops weak knocks on the toddler sensor. The 0.5 threshold of the learned readout was not what limited it. The stacking that might still pay is the other way round: the template as a teacher or an extra input during schooling, not as a second readout.
