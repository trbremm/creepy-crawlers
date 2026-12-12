## 2026-12-12 20:57 — Fly toy runs its compiled board: 18 of 18 flights identical


Protocol: [design and predictions](2047-toys-fed-by-compiled-boards-design-and.md). Linux, Python 3.13, torch 2.15 (CPU use), Node 22.23.

**Runs.**
- `python fly/export_field.py` then `cmp` with the committed file: identical (prediction 1 held).
- `python -m volumes.toys check` (first run writes the bundle, second run "unchanged"): per variant (seeds 1–3 × density 1, 2) one cell vs the Python shelf trace max |d| 1.25e-5 to 2.14e-5 (60 ticks), board vs `volumes/field_runner.cjs` identical on 4,000 components (400 ticks, reset at 200).
- `node fly/toy_board_parity.mjs <HEAD page> docs/fly/index.html fly/results/toy_board_parity_20261212.json 20`: 18 of 18 runs (3 seeds × 1×/2× × worlds 751, 787, 1009 × 40,000 physics ticks) max state difference 0 at every tick; fruit / soft / crashes equal (e.g. seed 1 1× 10/10/0, 14/10/0, 11/11/0; seed 2 2× 12/12/0, 16/12/0, 14/13/0). Prediction 2 held. 2m08 for 36 flights.
- Control: one bias of seed 1 1× (base[16], −0.00269 → −0.00268) in the bundle: flights differ from tick 0 (max state diff 0.0016, 1.9, 0.11 on the three worlds; fruit counts happened to stay equal in 20 s). Prediction 3 held. The single-cell Python check passed that change (1.23e-5 < 1e-4): only the byte comparison in `check` catches changes that small. A first control changed weight W[0][1], which feeds a field-input point the input overwrites every tick: no effect at all, as it should be.
- Browser (Playwright, local server on docs/): fly page loads with no errors or failed requests, eats fruit in 6 s, switching to seed 2 / 2× works, provenance line shows the six source digests. `docs/toys/` and the landing card render.

**Changes.** `docs/style/volumes.js` (runtime), `volumes/toys.json`, `volumes/toys.py`, `volumes/toys_verify.cjs`, `volumes/TOYS.md`, `docs/fly/compiled/flight.js` (generated, 373 KB; the page no longer loads `fly_field.js`, 367 KB), `docs/fly/index.html` (board from bundle, provenance note), `fly/toy_board_parity.mjs`, `.github/workflows/toys.yml`, `docs/toys/` + landing card, journal line.

**Not checked here.** The live Pages route (github.io is blocked from cloud sessions; check the "pages build and deployment" run). Whether the GitHub Actions CPU torch wheel reproduces `fly_field.js` byte for byte (Linux and Windows did); if not, the first main run will commit a rebuilt export with differences at the 6th decimal, which the check will show. Whether a bot push from the workflow triggers the Pages deploy.

**What is still not compiled in the fly.** Eye rings, normalizer, loom brake, 16-point adders, and the wiring gains (hand-written in the page). Other toys stay on their exporters; listed in `docs/toys/` and debt/tech.

**Next.** Ask the IR director for: kernels by shelf part id, weights from checkpoints instead of toy exports, glue ops (gain, rotate by arrow, clip) so the fly's gains move into the wiring, mixed kernels. Then move the brake board, then the biped's adder boards.
