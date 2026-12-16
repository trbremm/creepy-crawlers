## 2026-12-16 22:35 — The kraken through Pandora: its own balance organ reads the funnel's sign

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L50 (you changed added line matches ~select|chooser|policy) A chooser only pays if cases need incompatible actions: per-start best choices gave the third palm lift no more than the best fixed clock (8/12); BOLT's brake forecast matched alwa
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L58 (you changed added line matches ~field_) Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for the predictions in [22:17](2217-prediction-the-kraken-eight-arms-and-a-jet-in.md). Owner, 22:20 CET: "you better be using pandora, I want to stress test and improve it as we go".

## Pandora, stress-tested on a body it had never seen

1. `python -m pandora grow "<the owner's words>" --out spawn/local/kraken-1` refused: "No verified body adapter for that goal" (only the toddler and T1 have routes). It filed need #1 with **empty** need, question and test fields: the request was kept but nothing said what was missing. Fixed in `pandora/needs.py`: a refusal for a missing body adapter now writes need "body interface" and the question "Which body card, shape and adapter would let Pandora grow this?".
2. New route `pandora/kraken.py` (A to Z for a new body): keeps the words verbatim, brings back earlier needs and the old octopus/tentacle lines, grounds the body in its card (grown in Node, problems listed), writes a 5-line wants sheet with a wrong reading per line, labels every supplier (learned volume / grown / hand scaffold), Mendel reads the genome (`mendel/kraken.py`: refuses a typed funnel sign, code in a note, an unknown fetch, 500 N; says it back; regrows the pulse ring and finds it identical), runs the creature in a separate Node process with no hive module, judges against the test fixed at 22:17, asks the hive which open link to test next (bounded grammar, answer checked), and files the open lines in Needs. `python -m pandora verify DIR` replays it without new model calls.
3. **The hive could not have answered on any machine.** `pandora/hive.py consult` passes `grammar=` and `timeout=` to `agent_shelf/dish/words.py complete`, whose signature had lost both in a merge (`7ce5a0e0` restored an older copy over `df0e3722`). Every grammar-bound hive call (T1 pipeline, first want, light lab, development, this route) raised TypeError. Restored the keyword arguments. In this cloud session the hive still cannot run (Windows llama binary, AttributeError on `CREATE_NO_WINDOW`); the route records that and falls back to its own rule: the first open line whose test failed, else the first scaffold line, in sheet order. The first version sorted the lines alphabetically while claiming "sheet order"; fixed.
4. Verify failed once on "history": the run itself adds needs to the ledger it read. The saved history now records the ledger bound it read (`ledger_upto`) and verify reads the same bound.
5. Not yet stress-tested: the hive's real answer (needs the owner's machine), and whether Pandora's needs ledger in the cloud persists (it is a local SQLite file).

## The creature (kraken/results/first.json; Pandora's own run reproduced the same summary exactly)

3 eye seeds x 10 fresh lagoons (5000-5009), 60 s days, shrimp eaten per day:

| Arm | Eaten | Eaten/grab | Darts | Energy left | Predicted | Held? |
|---|---|---|---|---|---|---|
| full | 2.17 (1.6 / 2.4 / 2.5 by seed) | .83 | 6.8 | .26 | 2-4 | yes |
| mirrored funnel, felt at birth | 2.13 | .88 | 7.4 | .25 | within 25% | yes; trial + on 30/30, plain - on 30/30 |
| mirrored funnel, sign typed | 0.07 (28/30 days empty) | | 0.4 | .01 | under a quarter | yes |
| balance organ cut | 0.40 (18/30 empty) | | 0.7 | .06 | under half | yes |
| eyes cut | 0 | | 1.5 | .01 | under 0.5 | yes |
| coil (one cord) | 1.23 | .48 | 6.7 | .14 | eaten/grab < .7 | yes |
| elbow | | .83 | | | eaten/grab > .85 | **no** (.83) |
| cord cut | 0 (2.8 grabs) | 0 | | | 0 | yes |
| suckers cut | 0 (0 grabs) | | 11.6 | | 0 grabs | yes |
| clock cut (jet always on) | 2.13 | .80 | 5.6 | .05 | same food, less energy | yes |
| drag-only water | **7.90** | .86 | 12.3 | .85 | more than full | yes (much more) |
| restart from saved sign | 2.73 | .84 | 8.1 | .32 | within 10% | **no**: +26% (15 days more, 9 fewer, 6 equal) |

0 modules from `pandora/` or `agent_shelf/` loaded in the creature process.

## What this says

- **A body can find out its own sign.** The card leaves the funnel's sign blank; the newborn jets 32 ticks with the funnel full one way and 32 the other and keeps what its statocyst felt. On the mirrored build it reads + where the plain build reads -, 30 of 30 each, and eats the same (2.13 vs 2.17). The same sign typed from the plain body starves it (0.07). The trial's size reading is crude (0.15 rad/s per unit at birth, low because the body starts from rest) but the closed loop forgives size, as L163 found. This answers the open debt "the grown fish cannot feel its own turning": here the trial is read by the creature's own organ.
- **Where the grip is decides the fold.** With one cord the whole arm coils and only grips near the root or the tip reach the mouth (3 of 8 pieces statically; .48 eaten per grab). With a second cord starting at the grip, the elbow forms where the two meet, about halfway, as in octopus fetching, and every piece reaches the mouth (8 of 8 statically; .83 eaten per grab). The prediction of > .85 missed by a hair.
- **Momentum costs this body speed.** In the old drag-only water the kraken eats 3.6x more. Drag-only water stops it dead between squeezes and rewards the streamlined jet phase for free; with mass it coasts through the open-fan refill too, paying drag on spread arms. The beat (fan closes on the squeeze) beat fixed postures on development worlds (1.67 vs .67).
- **The rhythm is not needed for food here.** A jet always on eats the same and spends more (energy .05 vs .26).
- **Approach is the weak link.** Shrimp dart 7 times a day; it grips 2.6. The restart arm eats 26% more than a newborn, more than the 1.3 s trial can explain alone; lives diverge chaotically after the first second, so the 10% prediction was too tight for 30 days.

## Scaffolds that remain (plan.json)

Sucker closes where touched; the elbow is latched once found; the trial's arithmetic (mean difference, gain = want_rate / felt); hunger and sight to drive. Learned or grown: eye and steer (shelf Seer), arm cords (relay_avg_s3), mantle rhythm (grown ring).

## Replay

`node kraken/experiment.cjs` (or `sh kraken/run.sh first`), `python -m pandora grow "…kraken…" --out spawn/local/kraken-N`, `python -m pandora verify spawn/local/kraken-N`, `python -B -m unittest pandora.test_kraken`. Toy: docs/kraken/.

Next: the hive's answer on the owner's machine; then the first failed line Pandora names (turn-true via restart, then fetch).

## Final Pandora run (added 23:2x)

`python -m pandora grow "<the owner's 22:02 words>" --out spawn/local/kraken-5` → receipt `52e5941c…`, status "seeking help", verdict eats / turn-true / steer-needed / disconnected pass, fetch and restart fail (as in the table). Next line chosen by Pandora's rule (hive gave no answer here): /kraken/turn-true. `python -m pandora verify spawn/local/kraken-5` → verified, no model calls. Two more replay bugs found on the way and fixed: the ledger the run reads grows with the run itself (history now records `ledger_upto`), and a failed hive call replayed as a different exception type (now recorded as "no answer").
