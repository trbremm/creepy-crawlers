## 2026-12-08 15:27 — Drum touch skin in the tentacle page's feeding game


Owner's yes (via the coordinator) to putting the drum touch skin (PR 44, LOG 15:13) into the tentacle page's feeding game (arms from holes), in place of the old per-segment touch cells. Design and predictions were not written before the runs (a port, not a new experiment); the checks below are the ones every port gets.

**Code.**
- `walk/tentacle_toy/feel_ref/export_drum.py` (new): the 3 drum local cells into `feel.json` under `drum`; a reference of skin seed 1 at 2.5 and 1.25 cm on the 300 board touches of `tskindrum_boards.json` (n = 16).
- `feel.js` (and the same `makeFeel` in the page): `drumCells`, `drumKernel`, `drumLocal`, `drumField`, `drumSkinOf`.
  - The heat kernel is written in closed form: the path Laplacian with reflecting ends has cosine eigenvectors. Python takes it from `eigh`.
  - `bendStep` now goes through `bendIn`, so a `{field}` touch reaches the field bend cell (`tfield_bend_1_es_2_best`, the page's).
- `web/index.html` → `docs/tentacle/index.html`:
  - The holes game gets a Touch switch: drum skin with cells every 2.5 cm (default), 1.25 or 5 cm, or the old touch cells.
  - `feelIt` reads the drum skin once at first contact. The field per segment goes to the field bend cell. The peak segment and its sign go to the bracket and suckers.
  - Rust dots beside the arm show the skin's field.
- `drumparity.mjs`, `squishdrum.mjs` (new checks).

**JS against Python** (`node walk/tentacle_toy/drumparity.mjs /tmp/drumref`, `feel_ref/drumparity_out.txt`):
- Kernel, closed form against `eigh`: within 9e-9.
- Field per skin cell within 6.3e-7, per segment within 4.9e-7 (300 touches, at both spacings).
- The page's own skin geometry on a hanging arm against Python's skin readings: segment field within 0.054 (Python adds 0.2 mm noise to pressed points). Same peak segment in 300/300 at 2.5 cm and 297/300 at 1.25 cm.
- Grab, field bend cell 1 on skin 1 at 2.5 cm, 300 touches: held **88.0% in JS and 88.0% in Python, the same verdict on 300 of 300**.
- `fieldparity.mjs` still passes after the `bendStep` change (6 of 6).

**Squishy arms** (`squishdrum.mjs`, page geometry, 300 touches):

| Spacing | Hard contacts | Soft contacts |
|---|---|---|
| 2.5 cm | 88.0% held | 79.3% held |
| 1.25 cm | 86.0% held | 78.7% held |
| 5 cm | 86.7% held | not run (MuJoCo wasm ran out of memory after about 1,500 worlds) |

As before, the grab was trained on hard contacts, so soft contacts cost it about 8 points.

**In the game** (4 arms, squishy, games of about 2 minutes at Fast ×8, headless; `feel_ref/holes_drum_games.txt`). Eaten per minute of simulated time:

| Touch sense | Games | Eaten per minute | Range |
|---|---|---|---|
| Old touch cells | 4 | 18.5 | 16.0–22.2 |
| Drum skin, 2.5 cm | 8 | 19.4 | 9.4–22.6 |
| Drum skin, 1.25 cm | 4 | 19.4 | 14.9–23.2 |
| Drum skin, 5 cm | 4 | 22.1 | 21.3–24.0 |

The skin's side is right on 93–99% of first touches, and its segment is within one of the true one on 93–100%. The old cells score the same.

Reading:
- The drum skin replaces the old touch cells with no loss. Single games vary too much to call the 5 cm lead real.
- The 4 games meant for 5 cm in the first batch ran at 2.5 cm (a button-match slip in my script). They are counted under 2.5 cm.

**Next.** The feel-then-grab game still uses the old touch school with the ring head (its Join switch); the drum skin could be one more sender there.
