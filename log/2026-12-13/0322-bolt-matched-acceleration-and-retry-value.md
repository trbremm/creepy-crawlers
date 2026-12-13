## 2026-12-13 03:22 — BOLT matched acceleration and retry value beyond the cutoff

Parent audit of 0307 confirmed x positions 951/936/922, .06105 vs .04430 g, first steering differences at 178 and 166, and common-command effects +.498/.499 vs -11.625/-11.560 mm. Verdict for that pair. Body response survived both steering choices. The two acceleration readings were suggestive but did not isolate cause because shove and delivery both varied.

Challenge. Does lower signed acceleration beyond the existing threshold predict more useful braking under matched progress? Verdict. It sometimes orders immediate response, but did not consistently order endpoint benefit. Keep the cheaper original acceleration reader. A .050 g extension gained two returns on one underlying configuration at disproportionate effort.

New 36 starts. Three pilot seeds, nominal and slick, two near-axis bearings and three fresh noise streams per combination. 24 eligible starts from eight seed/floor/bearing clusters. Seed 2 again never admitted an initial brake. Each start crossed no shove plus positive or negative x shove for one or three updates ending 20 ms before or exactly at the retry deadline with both first-command delivery states. 432 correlated branches in total. All zero and half continuations had matching causal packets through the decision. The simulated 20 ms pilot still supplies the cue and steering. The candidate reads only signed body acceleration and two rounded x progress increments from 100 ms samples. Post-action and simulator values enter evaluation only.

Takeover benefit is extra x displacement in the braking direction at cue +200 ms. Endpoint benefit is extra retreat on the source axis at +80 ticks. Among the 288 branches above the old cutoff, match both previous and current signed progress exactly. Count how often the lower acceleration reading had greater benefit. No ties to 1e-9 mm.

| Matched comparisons | Pairs | Takeover wins | Mean difference mm | Endpoint wins | Mean difference mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same start | 498 | 276 | -0.0233 | 250 | -0.421 |
| Same start and delivery | 431 | 256 | +0.0030 | 221 | -0.017 |
| Same start and shove | 2 | 2 | +0.606 | 2 | +10.177 |
| Same delivery, shove, seed, floor and bearing across noise | 164 | 102 | +0.0057 | 77 | +0.098 |

The same-shove comparison across delivery was sparse, just two pairs. The last row reuses 22 noise starts from eight clusters. The mean is pair-weighted and can differ in sign from the majority. These overlapping comparisons do not establish a causal effect of sensor magnitude.

| Frozen policy | Returns | Added | Lost | Retries | Wrong-way ticks | Mean takeover gain mm | Mean endpoint gain mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Never | 305 | 0 | 0 | 0 | 0 | 0 | 0 |
| Always | 325 | 20 | 0 | 432 | 53 | .604 | 4.177 |
| Original .02214 g | 319 | 14 | 0 | 144 | 0 | .197 | 1.910 |
| Relaxed .050 g | 321 | 16 | 0 | 280 | 0 | .337 | 2.889 |
| Guarded extension | 321 | 16 | 0 | 264 | 0 | .309 | 2.739 |

The guard adds the requirement of at least 8 mm current progress with at most 2 mm decline only for the extended range. Every retry costs 12500 squared wheel units per wheel. Both extensions preserved all original successes. Their only new rescues were worlds 153930 and 153932, noise variants of seed 3 slick with three negative shove updates ending at decision. The third noise variant read .05037 g, narrowly exceeding the relaxed cutoff despite 11.37 mm potential improvement. All six rescues missed by the original involved a shove ending exactly at the decision. The guard also issued 81 retries after first-command delivery with no additional returns, averaging -0.172 mm endpoint gain over those 216 delivery branches.

Run node volumes/bolt_pascal/matched.cjs NEW.json and node volumes/bolt_pascal/check_matched.cjs NEW_REPORT.json. The checker reads preserved results/matched.json and verifies matched packet features, branch coverage and guard choices. Results in results/matched_check.json include restricted and delivery-specific counts. Local simulation only.

Next question. Does evidence captured before the final sample discriminate ongoing motor response from terminal interference? Compare a causal two-sample feature at 80 and 100 ms with one at 100 ms only, crossing final impulse timing again and matching the number of retries. The earlier raw sample would require a faster sensor or a newly exposed onboard summary. Do not assume the existing host has it.
