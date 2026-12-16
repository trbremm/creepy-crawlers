## 2026-12-16 22:17 — Prediction: the kraken, eight arms and a jet in simple water

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L140 (you changed autobrain/bodies/kraken.body.json) A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the bo
  reflex L165 (you changed autobrain/bodies/kraken.body.json) A brain that holds a state is its body's causes read backwards: from a blind "what moves what" card the fly regrew (7+3 of 13 lines, the hand board, 251 fruit = hand). The chain ad
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner, 22:02 CET: "let's try approaching the tentacle again with the state of the art of the project? let's call it the kraken. It will have a full body and 8 tentacles and live in simple water simulation." Thread "Grow the Kraken in simple water", session claude:mosg3f.

## What was built before this entry (development, worlds 101-106)

- Body card `autobrain/bodies/kraken.body.json` (written before the brain): mantle, funnel, eye ring, statocyst, skin 8x8, held, energy; jet, funnel, arm bends 8x8, suckers 8x8. The funnel's sign is left `null` on purpose (`cannot_say`, L163).
- Shape `kraken/kraken.shape.json`, genome `kraken/genome.json`, grown clock `kraken/grown/clock16` (`python -m volumes grow "Flash every 16 ticks"`, the same 8-cell ring as the grown pillbug; exact replay).
- Water `docs/kraken/kraken.js`: the resistive drag of `water/web/water.js` on every piece, plus mass (4 kg, turn 1.2) and a jet force at the funnel. `inertia: false` is the old drag-only water.
- Brain: grown ring -> squeeze 8 ticks on, 8 off; shelf Seer (bearing_s<i>, steer_s<i>) -> steer; birth trial: funnel +1 for 32 ticks, -1 for 32, the statocyst's mean difference sets the funnel gain's sign and size (`want_rate` 1.2 rad/s per steer unit); hunger and sight raise the jet drive; suckers close where the skin is touched; relay_avg_s3 cords carry "this arm holds" along the arm.
- Fetching (octopus, Sumbre et al. 2005/2006): a second cord runs from the gripping piece toward the root; the joint where both cords first stand high is latched as the elbow and folds 1 rad on it and its two neighbours. Statically every grip piece 0-7 then comes within 0.35 m of the mouth in 3-6 ticks; a single cord that curls every joint brings 3 of 8.
- Chosen on development worlds and fixed now: jet 25 N (0.88 m/s cruise, turn 0.63 rad/s at full funnel), funnel 1 rad, fan closes with the squeeze ("beat" beat "open", "shut" and "pounce" on 18 days: 1.67 vs .67/.67/1.67), shrimp wary 0.4 m, rest 3 s, dart 2.5 m/s.

Lookup: L163 (sign is the meaning, size is forgiven; birth trial read the sign 25/25) is the lesson reused, and debt `2026-12-14-the-grown-fish-cannot-feel-its-own-turning` is the gap this answers (the trial here is read by the creature's own statocyst, not an outside observer). L140/L165 fired on the card: form is not meaning; the card says what it cannot say.

## Test (fresh worlds 5000-5009, mixes 1-3 = 30 days of 60 s per arm), predictions

| Arm | Prediction (shrimp eaten per day, mean of 30) |
|---|---|
| full (trial, elbow, momentum) | 2-4 |
| mirrored funnel, trial | within 25% of full; trial reads + on 30/30 (plain reads - on 30/30) |
| mirrored funnel, sign typed from the plain body | under a quarter of full (steers away from prey) |
| statocyst cut (trial feels nothing, gain 0) | about the eye-cut level, under half of full |
| eye cut | under 0.5 |
| coil fetch (one cord) | fewer eaten per grab than elbow (elbow eaten/grab > .85, coil < .7) |
| cord cut | grabs but eats 0 |
| sucker reflex cut | 0 grabs, 0 eaten |
| clock cut (jet on all the time, fan fixed half closed) | eats about as much as full, spends more energy (lower end energy) |
| drag-only water (no momentum) | faster, eats more than full (the old water rewards streamlining for free) |
| restart with the saved belief (no trial) | within 10% of full; 0 model calls in both |

What would change my mind: a mirrored body with the trial doing much worse than plain (the trial misreads under feedback from arms), or the statocyst-cut arm eating as much as full (steering not needed in this lagoon).

No language model is anywhere in this loop; the run checks that no `pandora/` or `agent_shelf/` module is loaded.
