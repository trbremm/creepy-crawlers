# The joint: hive genome to body card

[Toy](../docs/joint/index.html) · [Predictions](../log/2026-12-14/0315-prediction-the-joint-between-the-hive-s-bud.md) · [Results](../log/2026-12-14/) (entry "Results: the joint")

Two halves of the project go from a description to a living animal and did not meet. The hive reads a sentence inside a frozen language model and writes a six-bit bud genome that grows a forager (`agent_shelf/information/`, Codex). The compiler reads a body card and wires a brain (`autobrain/`, `volumes/`, `bodygen/`). This folder is the translator between the two formats, the count of what each direction loses, and one sentence carried all the way to a fish. Nothing is trained here, and nothing of the hive's was changed.

| File | What it does |
|---|---|
| `translate.py` | `card_from_genome(bits)` and `genome_from_card(card)`, each returning its residue. `python -m joint.translate` writes `results/roundtrip.json`. |
| `board.py` | One compiled fish head per need; a need to avoid is the same head through a sign seam; steers add. `python -m joint.board` runs the avoid clash on seam, straight and muted wiring. |
| `life.py` | The compiled board as the brain of the 12-joint fish in a pond with one pursuer. `python -m joint.life 16` writes `results/life.json`. |
| `build_page.py` | Writes `docs/joint/data.js` and `results/replay.json`. `--check` runs in `repo-checks`. |
| `check.cjs` | The page's organs equal the compiled board's (160 frames); who lives agrees with the Python ponds. Runs in `repo-checks`. |

## What it found (one run per arm, 16 ponds)

- **Two of six genes cross.** The two "toward or away" genes become two needs. The four tissue genes have no field on a card. Back the other way, a card's ports, body and numbers have no gene.
- **Both sides build "away" as a half turn**, and that is enough: the fish that seeks food and flees lives 16 of 16 ponds; wired straight or with the hunter eye cut, 0 of 16.
- **The four wishes order the same way in both worlds.**
- **A lost gene matters or not depending on the body.** In the forager's world tissue moves survival from 1 to 32 of 32 inside the same wish. Both eye gains gave 16/16 pond survival (meals -2%, -8%). A [fixed replay](../log/2026-12-17/1945-tissue-receiver.md) found different bends at 126/288 joint samples with supplied scaling. The rider alone never changes the board.
- **The joint hides the reader's tissue mistakes and passes its wish mistakes.** Of 32 fresh readings 10 are right as genomes and 22 as cards; the other 10 become well-formed cards for the wrong animal.
- `autobrain/design.py` writes nothing for a need to avoid and one steer for any number of needs.

## Scaffolds that remain

The sum of the two steers; the pursuer and its eye; the stock fish card (body, beat, gains); the page's plain cord.
