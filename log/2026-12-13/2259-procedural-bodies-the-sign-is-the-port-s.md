## 2026-12-13 22:59 — Procedural bodies: the sign is the port's meaning, the size is forgiven (results)

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L06 A relay-warm-started cell cannot flip a sign; a straight join failed 3/3 where a half-turn input join worked. **Do:** supply sign changes by geometry (`port.turn 'half'`, a seam), and make every s
  reflex L38 (you changed .github/workflows/repo-checks.yml) Generated files differ across machines: float32 exports move ~1e-6 between torch builds (broke the fly replay); CRLF made five boards look stale (retired L39). **Do:** pin exports 
  reflex L41 (you changed .github/workflows/repo-checks.yml) `main` moves fast; most conflicts on merging it are appends (65/70: journal, LESSONS.md, generated files). **Do:** merge `main` in, keep both sides, take ids from `lookup.py -next
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for the prediction entry LOG 2026-12-13 22:19. Signed claude:ntibv3 (one agent: manager, coordinator and treasurer).

**What was built.** `docs/bodygen/grow.js` grows a body plan from a body card plus a shape block (`bodygen/shapes/fish.shape.json`, `pillbug.shape.json`): pieces, joints, legs, and every element of every port placed on the body (fish 24 mounts, pillbug 41 mounts over 8 senses and 3 actions). Adapters give the water body and the walker; `draw.js` draws any plan with the pyrography kit; `brain.js` builds the shelf fish brain as long as the spine and holds the birth probe. `match()` compares body ports with brain ports (code, size, range).

**Commands.** `node bodygen/check.cjs` (11 checks, about 10 s). `sh bodygen/run.sh` (4 shards, about 25 minutes on 4 cores) writes `bodygen/results/effect.json` and `effect.log`. `python bodygen/build_page.py` writes the page's runtime. 25 bodies (hand fish + 24 seeded draws: 6 to 24 pieces, piece 0.15 to 0.36 m, fin 1.1 to 5, head 0.35 to 0.89 m), 3 part mixes, 8 fresh worlds 5000-5007 per body and mix (600 days per arm); tuning on worlds 7000-7003, mix 1, 8 gains. Nothing trained; the mixes are frozen shelf parts, not training seeds.

**Check 0.** Grown fish = `water.fish(12)` piece for piece (difference 0) and eats the same on 3 mixes x 2 worlds (41/41 40/40 38/38 33/33 40/40 41/41). Grown pillbug hips = `new Crawler(14, 0.95)` (difference 0), same walk on 200 ticks. A 12-joint brain is refused on all 22 bodies with another joint count; a card whose `bends` size disagrees with its segments is caught at growth.

**Food per 60 s day, mean over 25 bodies x 3 mixes x 8 worlds** (difference to typed, mean over bodies ± standard error):

| steer gain set by | food | vs typed | by mix | bodies >= typed |
|---|---|---|---|---|
| typed on the card (0.12) | 34.0 | | 33.4 34.5 34.2 | |
| rule 0.12 x 12 / pieces | 30.8 | -3.3 ± 1.7 | 30.2 30.9 31.2 | 12 |
| probe, same turn per second | 36.9 | +2.9 ± 0.7 | 36.0 37.0 37.7 | 21 |
| probe, same bend per metre | 35.7 | +1.7 ± 0.7 | 35.6 35.8 35.8 | 14 |
| another body's probe gain (control) | 33.3 | -0.8 ± 0.9 | 32.6 33.4 33.8 | 10 |
| best of 8 gains on separate worlds | 36.1 | +2.1 ± 0.7 | 35.5 36.3 36.4 | 23 |
| mirrored joints, typed | 0.26 | | 0.27 0.28 0.23 | 0 |
| mirrored joints, probe (bend per metre) | 35.8 | +1.7 ± 0.7 | 35.5 35.5 36.3 | 15 |

By size: bodies of 6 to 10 pieces (9): typed 26.3, rule 30.6, turn-rate probe 31.2. 12 to 14 pieces (7): 41.3, 38.9, 41.7. 16 to 24 pieces (9): 36.0, 24.6, 38.8.

**Against the predictions.**
0. Held (exact).
1. Wrong. Typed loses 6% of the tuned arm, not 20% or more. Six of 25 bodies lose over 10% (pieces 6, 6, 10, 20, 20, 24). And the direction was wrong for long bodies: they need a larger gain (turn-rate probe 0.14 to 0.16 at 20 to 24 pieces), they do not coil.
2. Wrong. The shape rule is worse than typed overall. It helps short bodies (+4.3) and costs long ones 11.4 a day, because it lowers the gain exactly where the body is hardest to turn.
3. Half right. The bend-per-metre probe is within 10% of the tuned arm (35.7 vs 36.1), but the turn-per-second probe beats it (36.9), as the rival said. The loop is in time.
4. Held. Another body's probe gain is no better than typed.
5. Held. A mirrored body with the typed gain eats 0.26 a day (0.8% of normal). The probe read the sign on 25 of 25 bodies and the fish eats as on the plain body (35.8 vs 35.7).
6. Held (22 of 22 refused).
Five of eight (counting 3 as two halves: one held, one failed).

**Reading.** For this loop the two rival answers split by which part of the type is meant. The size of the steer effect is forgiven by the closed, saturating loop: a number tuned around one body carries to bodies from half to twice its length at a cost of about 6%, and a birth trial wins back that and a little more. The sign is not forgiven at all, and nothing in the card's words ("radians per joint relative to the piece before") can tell a builder's mirror from the plain body; one trial of the body's own act does. So the effect a typed port must carry is first its sign, measured on the grown body; its size is a refinement. A shape rule written from intuition got the direction wrong, which is the pillbug card's typed costs again (L144): body numbers derived at a desk mislead, measured ones do not.

The sign fix here is a negative gain in the hand glue. On the shelf the same thing is a half-turn join at the joint port (L06: supply sign changes by geometry), so "the probe chooses the seam" is the form a compiled board would take.

**Odd or weak.** The "tuned" arm is no ceiling: a probe arm beat it (tuned on 4 worlds, one mix, a grid of 8). The best fixed gain per body sits at 0.09 to 0.24, so the whole family lives within a factor of two of the card. The turn-rate probe asks short stubby bodies for very large gains (0.43, 0.48 at 6 to 8 pieces with a long head) and still did well or badly unpredictably there (14.3 vs 17.1 typed on body 10; 31.4 vs 17.9 on body 21). The cord's steer at the tail is 0.86 to 0.93 of the head's on every body, so the relay chain is not the limit at 24 joints (L07 checked). The fish swims about 10 m/s in this water, as the hand fish always did. One pond type; drag-only water; the muscle glue is one handwritten line; the probe is read by an outside observer because the card gives the fish no sense of its own turning.

**Scaffolds that remain.** Joint glue `bend = amp*y - gain*s` (hand). Outside observer for the probe (replace by a turning sense on the card: flow across the eye ring, or a lateral line). The reference effect (3.54 rad/s per unit of steer) is the hand fish's, inherited. The shape block's numbers are typed. The brain is `water.js`'s assembly of shelf parts, not the compiled board (PR 357's board has no browser kernel yet).

**Effort (treasurer).** About 45 minutes elapsed, about 100 CPU-minutes (25 minutes on 4 cores), one agent, no subagents; token totals unavailable. Within the one-pass budget. Expected value was "does a port need its effect"; actual value is the split between sign and size plus a wrong design rule caught, which is more than expected for the same cost. Stop here as budgeted.

**Next open questions.** (1) Give the fish a sense of its own turning so the birth trial is its own (the owner's "information only exists in causality": the port's meaning is what the act causes in a sense). (2) Run the compiled fish board on the grown body's ports once the compiler thread's browser kernel exists; `match()` is the handshake. (3) Pillbug variants: 5 to 9 segments with the leg ring regrown, and whether leg-pair sign and phase can be read by the same trial. (4) Put the shape block into `#Body` in `schema.cue` so one file is the genome.
