## 2026-12-16 21:28 — A newborn's heading is the sum of its numbered springs

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L70 (you changed docs/frankenbolt/heading-check.cjs) Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler
  reflex L161 (you changed docs/frankenbolt/heading-check.cjs) Uncovered is unknown. [Separate targets before pooling eyes][eye162]. A forecast window counted as a knock gave 27% wrong commands. Beat plus words on one floor: ignore the ring's 
  reflex L148 (you changed docs/frankenbolt/heading-check.cjs) Your own act can drown the world: Frankenbolt's push is 7x a knock, the beat never changed (0/20); copy, shutter or copy-schooled ears 0-3/20, three hand fixes 13/20. Taking the ba
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results of [the prediction entry](2122-predicting-a-newborn-s-heading-from-its-genome.md). Thread "Derive a body's built-in heading from its genome" (claude:82vgyl). Write-up: [frankenbolt-heading/README.md](../../frankenbolt-heading/README.md); toy [docs/frankenbolt/heading.html](../../docs/frankenbolt/heading.html).

Run: `python -m mendel.heading run <dir>` (development, 20 bodies × 20 births, seeds 20261216+) and `python -m mendel.heading fresh <dir>` (pre-registered, 15 bodies × 50 births, seeds 31122026+, ε 1e-6 or 1e-3). Live brain: `pandora/rings.mjs` via `sphero.roam.brain()`, network blocked, no LLM. Nothing trained. Wall time ~20 s.

Code: `mendel/heading.py` (law, growth workaround, live checks, page data), `docs/frankenbolt/heading-law.js` (same law for the toy), `docs/frankenbolt/heading-check.cjs` (replays the JS law against Python's numbers: worst 5e-12°).

## Numbers

- Cloud 1: S = Σ a_k = (10.333, 7.701), |S| 12.89, 323.303°; with the ring contact 323.273° (first) / 323.264° (settled); live input 323.27307 / 323.26449. Command through the part 323.38655 / 323.27192 predicted, 323.38660 / 323.27192 live (births birth 0: 323.38660).
- Development: input heading ≤ 4.4e-5° off in 20 of 20 bodies; command ≤ 4.2e-5°; birth noise sd live/predicted 0.61-1.36 (20 births each). Five words that cannot move the direction (recovery ×3.3 and ×0.36, diffusion 0 and 6, drive ×2): input unchanged ≤ 2e-5°; the command moves only through the part (double drive: 323.61°, predicted).
- Experience (rings cut, 3 clouds × 8 directions, 4 s at 5 cm/s then 20 s still): exact matrix form ≤ 1e-11°; quasi-static form ≤ 0.4° while rolling, up to 41° at 1 s of stillness (bend lag when the heading swings). Hold |AᵀKt|/|AᵀK1|: cloud 1 0.45-1.26, cloud 2 0.79-1.67, cloud 3 0.61-1.38.
- Pre-registered, prediction 1 (designed headings exact): held, 12/12 arms (6 mirror pairs), input ≤ 2.4e-6°, command ≤ 3.4e-5°. Prediction 2 (noise shrinks ~3×): held, sd 1.1-1.3e-5° vs 3.7e-5°. Prediction 3 (balanced bodies scatter, sd 3.7-9.5°): **failed**. Clouds 1, 2: 0/100 births moved in 2 s. Cloud 3: 50/50 moved at step 19, all at 193.14-193.19° (sd 0.002°); command law said 193.17°.
- Random readings: cloud 1's |S| is reached by 3.3% of coin-flip readings of its springs (cloud 2: 29%, cloud 3: 12%). Cloud 1's inner cells (points 16-31) are numbered roughly along the body (corr 0.56/0.53/−0.42 with x/y/z); 43 cell-cell springs carry 89% of S.

## What was odd

- The balanced failure is the interesting part: the urge to move is |S| itself. Below about 0.12 the part's output stays below the 0.005 motor threshold. Noise from birth fades (J's spectral radius ρ = 0.79 per step) long before the arrow grows, so it never gets to break the symmetry; the ring port's constant 0.04 contact does.
- On main, Mendel cannot grow the T1 body (registry words missing, `kernel` name clash): debt/tech/2026-12-16-mendel-cannot-grow-the-t1-body-on-main.md. Worked around by repeating the growth steps; checked against frankenbolt-roam/board.json and the births.
- Designed "toward 0" lands at 348.6°: reading every spring along a target only aligns the along-target parts; the sideways parts add up to a 12° miss. The law predicts the miss exactly; a better design would solve for signs.

## Next

- Dents as memory and finding versus choosing are the other two math threads.
- A genome word for the reading order (or a nematic readout that has no direction) would make the inborn heading a declared gene instead of a numbering accident; that is a design choice for the owner.

## Owner, 21:47

The owner calls the locked angle a feature, not a bug (seen earlier as the critters' favourite route around a wall; tamed with mirrored lobes and live tuning). Lesson L220 and the write-up now say inherited polarity to be set on purpose.
