## 2026-12-17 01:39 — Prediction: the local hive retrofits old creatures through an experiment genome

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L28 (you changed added line matches ~dial) Heads on a closed two-way ring die at ½x, and it is not a gain problem. **Do:** read the debt item before another gain sweep on ring heads. ([dial heads])
  reflex L140 (you changed genome/experiments.py) A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the bo
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner, 01:33-01:35 CET: "I want to improve retrofitting still" / "The hive doing that locally would be amazing" / "That probably requires formalizing old experiments and toys with a new current descriptor format that the whole project uses" / "A project genome? An experiment genome?" / "Turtles all the way!" Session claude:uskdu8.

## What was built (before any hive answer)

- **Experiment genome**, a new closed dialect of the genome language (`genome/words.json`, 14 trial words, judged by `genome/check.py` C1/C2). One file per old experiment in `genome/experiments/`: body card, hand brain as want lines, cause chain, supplier per line (learned / geometry / hand / gap), whether the line grows back, replay, claim, Pandora route, LLM-off. `parent` makes a tree: lab → bestiary → causal-chain → six animals (turtles).
- **Reader and ladder**, `python genome/experiments.py`: 8 rungs (described, body in core words, lines, causes, regrows, replays, pandora, llm_off) and a survey of the site's creature pages.
- **Pandora route `retrofit`**, `python -m pandora grow "<words>" --body Lab --test retrofit --out DIR`; `verify DIR` replays from saved answers with no model. The hive is the translator: per sense "which one of these most directly makes it change?" (+ "anything else?"), per need "approach, avoid or keep?". Answers fenced by a grammar of the card's own names. The hive never sees the hand brain.

## Survey (today, `python genome/experiments.py`)

- 9 of 36 creature pages have an experiment genome (the 8 bestiary animals with a hand brain, plus the kraken). 27 creature pages (all Frankenbolt pages, critters' siblings like antennae/reverse/bend, tentacle skin, water, chatter, ...) have none.
- 104 hand lines across 8 animals: 47 supplied by learned parts, 7 by geometry, 50 by hand rules. 26 grow back from a card (5 libbug, 4 pillbug, 17 the six with causes).
- No animal holds the body rung except libbug and pillbug (6 of 8 cards are outside the core words); none holds replays, pandora or llm_off except the kraken (route + LLM off, but no hand brain, so no lines rung).
- Rot found on the way: `bestiary/grow.py` "as written" now fails on 5 of 9 cards (KeyError `wave_amp`, TypeError) because the designer moved on and nothing replays it in CI. Its output files were restored, not committed.

## Arms on the six animals with blind overlays (89 hand lines), no model (rule fallback)

| arm | lines grown back exactly | grown lines matching nothing |
| --- | --- | --- |
| before (designer, no chain) | 5 | |
| Pandora's word-overlap rule | 9 | 12 (all 8 animals) |
| chance: legal answers at random, 200 draws | 10.6 mean | 40.6 mean (all 8) |
| blind Claude overlays (PR 393) | 17 | 37 |
| blind overlays squeezed into these questions (ceiling of a perfect translator) | 12 | |

So the questions themselves cost 5 of 17 lines (no `part`/`through`, no keep targets), and random legal answers already match as many lines as the squeezed ceiling on some animals (fly: chance max 6, ceiling 4). Matches alone are a weak score; phantoms (lines no hand brain has) separate the arms better.

## Prediction for the real hive (Qwen3-1.7B Q8, local, temperature 0) on Roland

1. It answers every question inside the grammar (150 of 150).
2. Six animals: 10 ± 2 lines grown back, i.e. no better than chance (10.6) and below the ceiling (12). A 1.7B model reading prose does not find nearest causes.
3. Its links agree with the blind writer's on under a third (the word rule: 16 of 61).
4. Phantoms: fewer than chance (it answers "none" more than 1 in N), more than the word rule.

What would change my mind: 12 or more lines with fewer phantoms than the blind writer's 37. Then the hive is a usable retrofit translator and the next step is asking it `part`/`through` and keep targets too.

Lookup: L190 (a translator drops errors by kind; count what each direction drops): reused as the `blind_asked` arm, which measures what the question format drops before the hive is blamed.
