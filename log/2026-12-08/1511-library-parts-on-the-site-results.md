## 2026-12-08 15:11 — Library parts on the site: results


Follows the design in LOG 15:11 (design). Code: `library/export_libbug.py`, `walk/web/libbug.js`, `libbug_test.js`, `page.html` (the "Library bug" type), `docs/arena/arena.js` + `build.py` + `index.html`, `library/export_twistdemo.py`, `docs/catalog/twist.js`, `twist_check.js`, `index.html` (the bench).

**1. Twisted-leg library bug, JS against Python** (`node walk/web/libbug_test.js`, 7 replays):

| Run | max leg-command diff | closed loop, same food? |
|---|---|---|
| A | 4.9e-6 | yes (12) |
| B | 5.7e-6 | yes (11) |
| C | 1.5e-4 | yes (5); paths part 15 cm after tick 1061 (float32 in the Python, float64 here) |
| A + antenna | 6.3e-6 | brain alone only |
| Cold (seek + old legs) | 3.2e-6 | yes |
| Dlib | 1.5e-5 | yes |
| VDT (seer + library legs + twist) | 2e-4 | yes; 3.5 cm apart at the end |

Prediction held. In the toy (one run each, 4 segments unless said): A 15 a minute, C 20, B at 8 segments 19. Above the predicted 7–15; the toy's food is denser than the Python day, so these are not comparable to LOG 12:41's numbers.

**2. Antennae.** Python's log arena (`library/arena.py` LOGS, 4 segments, 6 worlds; earlier today): stuck share 0.21 → 0.11 (A, antenna s3) and 0.0 (A, s2); 0.20 → 0.03 / 0.015 (C); food 9.7 → 9.8–10.2 (A), 8.7 → 9.8–11.0 (C).
In the toy (bug A, 4 segments; `library/results/toy_antenna_checks.txt`):

| run | food | stuck 5 s windows |
|---|---|---|
| no antenna, 120 s | 29, 11 | 0/24, 1/24 |
| antenna s3, 120 s | 9, 15 | 11/24, 6/24 |
| antenna s3, 60 s trace | 16 in 60 s | never touched wood for long |
| antenna s2, 60 s trace | 7, then jammed | head-on into a pile of fallen wood from 20 s on, both feelers at 0.57/0.45, steer 0.0–0.2 |

**Prediction failed in the toy.** Small numbers (2–3 runs per arm, worlds differ by page load), but the failure has a clear cause in the trace: head-on, both feelers touching nearly equally, the cell's steer stays near 0.1. Its teacher asks for (1−m)s + 2(fr−fl) + 1.5 min(fl, fr) = 0.41 there, a weak turn, and the cell gives less (antenna v3 never passed its 0.10 bar: RMSE 0.11–0.14). Python's logs are thin rows of posts a bug can slide along; the toy's wood piles are wide (40 posts within 2.5 m). So the antenna is on the toy as a switch, honestly labelled, not as a fix.
Next for it: a school with long head-on touches whose teacher turns hard (or backs off) when both feelers touch.

**3. Arena from the whole shelf** (`node docs/arena/run_node.js S 40`, seeds 1–4, `docs/arena/results/shelf_seed*.json`, about 5 min each, 4 in parallel):

| seed | mean food gen 0 | mean gens 35–39 | body gen 0 → 39 | legs at gen 39 (of 24) | sense at gen 39 |
|---|---|---|---|---|---|
| 1 | 6.46 | 8.38 | 5.0 → 3.3 | old 24 | seek 23, seer 1 |
| 2 | 6.29 | 8.40 | 5.9 → 3.2 | old 23, library 1 | seek 21, seer 3 |
| 3 | 5.50 | 8.88 | 6.3 → 3.0 | old 23, library 1 | seek 17, seer 7 |
| 4 | 5.38 | 7.67 | 6.5 → 7.5 | old 21, library 3 | seek 20, seer 4 |

Predictions held: the library legs (about half of gen 0) are nearly gone in all 4 runs; seek beats the eye ring; the mean rises by 2–3.4. Because the library legs lose, the twist join is barely tested by the arena (twist slot is unused with old legs). Seed 4 went to long bodies (7.5 segments) and the lowest mean: the runs still do not agree on one winner. Best single bugs 17–22 in a season (one season each, luck is large).
Odd: the four runs were started before I changed `speciesOf` to ignore the twist slot for old legs, so their species keys still count it; selection does not use the keys, only the page's species chart does.

**4. Multiplier bench** (`node docs/catalog/twist_check.js`): arrows of nangle s1, s2, s4, s5, s6 within 1.1e-6 of Python over 200 ticks; chain a·b·c within 1.2e-7; RMSE of the page's a·b·c against the exact product 0.012 (ticks 12+). In the page (headless, b and c drifting): RMSE 0.015 over 240 ticks. Prediction held.
The page's flat multiplier card shows the failure next to it (0 of 3 seeds, RMSE 0.10–0.38).

**Next.** The antenna school above; a library leg good enough to win in the arena (it is what keeps the twist join out of evolution).
