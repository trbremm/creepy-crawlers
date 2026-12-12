## 2026-12-12 18:42 — Can fixed light patterns bring a drifting ball home

Base 21b9bea2. Fixed fixtures can make a place distinctive as a sequence of light levels. Single readings can alias. Start at a local origin. Survey once with biased step lengths and heading. Save only measured lux and dead-reckoned poses. Match a short window on later passes without exposing the lamp positions, true pose, lap length or expected match index to the localizer. Use repeated agreement and reject close competitors. Test a shifted path and a lamp going dark. A correction can fix drift relative to the old trace while inheriting its errors.

Prediction: smaller median third-pass position error than dead reckoning under stable lights, with fewer distant matches than single samples. Check measurements against the same physical path, including switches and uniform light. This is a prescribed sensor replay, no driving. Nominal lamp and drift parameters are illustrative. Start with seeds 11-18, then fresh routes and noise.

Eight pilot rooms. Median third-pass error with the window fell from 85 to 28 cm, 1/164 accepted matches over .4 m from the actual place. During the second pass there were 81 corrections with steady lamps and zero with one lamp off. The detour produced 16/75 distant matches. Keep the 12-sample window, RMS gate 10 lux, runner-up margin 4 lux beyond five indices, three compatible nominations, eight-sample cooldown, 1.2 m and .7 rad motion gates. Add a strict one-sample control with the same gates and a speed change of up to 32%. Test 24 unseen perturbations of the same room family. Treat distant corrections as failures even if aggregate error improves.

### Fixed-input replay

Run `node sphero/check-light-loop.mjs` for the pilot and append `--fresh` for 24 held-out room variations (251 + 97i, i from 0 to 23). Same scripted route family, three passes, roughly +5.5% distance bias and ±12° heading drift per 10 m. These are assumptions. Each row pools 2,400 third-pass position errors for the median. Count distant matches on both returns by comparing true locations at the matched survey sample and the current sample. The threshold is 40 cm.

| Scene and matcher | Third pass median cm, drift → corrected | Distant / accepted | Rooms improved |
| --- | --- | --- | --- |
| Fixed, nearest reading | 85 → 28 | 96 / 522 | 24 |
| Fixed, strict reading | 85 → 69 | 0 / 43 | 22 |
| Fixed, sequence | 85 → 30 | 0 / 447 | 24 |
| Middle pass outage, sequence | 85 → 36 | 2 / 212 | 24 |
| Detour, sequence | 88 → 46 | 34 / 212 | 23 |
| Changed pace, sequence | 83 → 32 | 0 / 400 | 24 |
| Uniform, sequence | 85 → 85 | 0 / 0 | 0 |
| Uniform, nearest reading | 85 → 61 | 217 / 374 | 18 |

Nearest can improve even with useless light. The pose gate and recurring route offer another source of information. Strict checks alone reject most matches. Sequences recover many more under steady lighting. In the outage both accepted matches during darkness were distant. Median error stayed at 53 cm on that pass. All 210 subsequent matches occurred after relighting.

Open [A room remembered](../../docs/bolt/light-loop.html) and choose **See a false match**. Seed 1609, sample 124 pulls toward survey sample 17. Error rises from 32 to 47 cm. Change the room to fixed lights while paused.

This handwritten matcher supplies a candidate survey index and a pose correction. The frozen survey carries its own drift. No joint map update or learned correction yet. Next try repeated physical traces along one marked route and a parallel one. Compare within-route repeatability with between-route confusion, including shadows and changed lamps, before trusting a correction.
