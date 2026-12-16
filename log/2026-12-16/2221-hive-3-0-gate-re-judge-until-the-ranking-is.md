## 2026-12-16 22:21 — Hive 3.0 gate: re-judge until the ranking is reliable

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L225 Designer breeding was nearly blind (fitness r 0.03 across seeds, 0.17 across worlds); 16 children per designer on the same worlds won 23/32 lines and closed 85% of the gap to uniform. **Do:** mea
  lesson L227 A judge with noise σ keeps τ/√(τ²+σ²) of its contenders' spread τ, so good search makes choice a coin, in memory too (own-life judge split in time lost 1.91 vs 1.01 mm/s²). **Do:** report found v
  lesson L02 A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse until re-schooled
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 22:21: "keep going". This is the test named at the end of [2206](2206-hive-3-0-menu-test-results-and-a-correction.md). L225 and L227 fired on the title and are reused here; L02 is not relevant.

**Gate rule (Hive 3.0 judge).** All candidates are judged on the same sequence of worlds (paired), so the shared world shift cancels. Start with 4 candidates on world 1. Then, at each spend:
- If the leader and runner-up share at least 2 worlds and their mean paired difference exceeds 2 standard errors (sd of per-world differences / √shared), the ranking is reliable: **propose** a new candidate on world 1.
- Otherwise **re-judge**: evaluate whichever of the two has fewer worlds on its next world.

The noise is measured from the candidates' own repeats; nothing is fitted from the exam.

**Setup.** Motion, fresh worlds. Uniform proposals from the 42-recipe menu. The judge may use at most 6 worlds and the exam is the other 6, with a random split per decision. Budgets of 12 and 24 world-evaluations. 3,000 decisions per policy. Fixed rivals: n × k (12×1, 6×2, 4×3 at B = 12; 24×1, 12×2, 8×3 at B = 24) and two-stage (B − 2 proposed, top 2 re-judged once).

**Predictions.**
1. The gate is within 1% of the best fixed policy at both budgets, without being told which one that is.
2. The gate adapts: it re-judges a larger share of its budget at B = 24 than at B = 12.
3. Would change my mind: gate worse than plain proposing (n × 1) by more than 2% at either budget.

If motion holds, the same gate runs on memory, where an evaluation is one recall sample of the design life and the exam is the other two lives' exam masks.

### Result of the reliability gate: failed (P1 ✗, P2 ✗)

B = 12: gate 11.45 against 12×1 9.96 (15% worse). B = 24: gate 10.05 against 22×1 + top 2 at 9.63 (4% worse). It spent 44% of its budget re-judging at both budgets, so it did not adapt. **Why:** a ranking can be unreliable and still cheap. When the leader and runner-up are near-ties, picking the wrong one costs about their gap, which is small. The gate spent its budget on exactly those comparisons. Reliability is the wrong thing to gate on; the value of the next evaluation is the right one.

### Second attempt, written before running: value-of-information judge (knowledge gradient)

Each candidate gets a normal belief. The prior for an untested recipe is the training-menu mean and sd (32 training worlds: mean 18.48, sd of recipe means 5.40); the noise of one world is σ = 1.867 (training fit, L227). Each spend goes to the action with the largest expected improvement in the final pick (knowledge gradient for minimisation): a new candidate, or one more world for an existing candidate. The pick is the lowest posterior mean. Nothing is fitted on fresh worlds.

Predictions: within 1% of the best fixed policy at both budgets. It re-judges a larger share at B = 24 than at B = 12. Would change my mind: worse than n × 1 by more than 2%.

### Result of the value-of-information judge: failed at B = 12, near-tie at B = 24

| Budget | Best fixed | Plain proposing | Reliability gate | Knowledge gradient (re-judge share) |
|---|---:|---:|---:|---:|
| 12 | 12×1: 9.96 | 9.96 | 11.45 | 10.88 (45%) |
| 24 | 22×1 + top 2: 9.63 | 24×1: 9.64 | 10.05 | 9.74 (30%) |

3,000 decisions per cell, se ≈ 0.03–0.05. KG is 9% worse than plain proposing at B = 12 (✗) and 1.0% worse at B = 24 (just outside my 1% mark). It did adapt in the predicted direction (45% → 30% re-judging), but too slowly. The likely cause is its noise model. It treats each world evaluation as independent, but the shared world shift (the residual sd is 3.5, mostly common to all recipes) makes new candidates on world 1 look comparable while re-judged ones drift with each new world.

**Reading.** With a wide menu and these budgets, the right answer is almost always "propose". The law already said so (P4 in 2122, budget order 6/6). Neither gate learned that faster than the fixed rule. A gate can only pay where proposals concentrate near the top, as in the recursive and designer searches. That is where re-judging measurably helped (7/8 lines). The next gate test belongs inside a concentrating search, not uniform sampling.

### Into Pandora (owner directive 22:20/22:22: use Pandora, bring improvements back to it)

The one improvement that held, fairer breeding (L225), now runs as a Pandora route:
`python -m pandora grow "Do your best to improve the hive" --body Frankenbolt --test designer_fair --out frankenbolt-horizon/designers-fair`, replayed with `python -m pandora verify frankenbolt-horizon/designers-fair`. The numbers are identical to choosing/hive.py (motion: fair .3741 vs published .3917, 23/32 lines; uniform .3708; memory .6820 vs .6879, 21/32). A test (`pandora.test_designer_fair`) runs in repo-checks.

Pandora friction found on the way:
1. A new route must be added to two copies of the same test list in `pandora/__main__.py` and to the anatomy inventory row, or CI fails.
2. A hive experiment has to pretend to be a Frankenbolt body test (`--body Frankenbolt`); there is no route kind for the hive or designers.
3. ~~Motion tables cannot be regrown exactly~~ Wrong: I compared world 9101 against `neighbour-responses.npz`, whose motion worlds are 45801–45812. World 9101 matches `designers/exams.json` to 4.4e-16 (the Pandora sanity-check thread). The route still reads the archived tables to stay fast.
