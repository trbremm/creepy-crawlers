## 2026-12-12 20:40 — Density audit: prediction for shelf rerun and field schools


Thread "Close the density testing gaps" (debt item `debt/research/2026-12-12-density-transfer-checks-slipped.md`, claimed). Role: Researcher for density transfer across the shelf.

**What ran first (before this entry, so not a prediction).** `library/avg_eval.py` gained `SEEDBASE`/`OUT` (fresh clouds) and field-part support. It reran every part it knows (81: relay, body wave, invert, seek, angle, number-to-angle, leg, antenna, mult) on three fresh cloud draws (`SEEDBASE=7100,7200,7300`, folders `library/results/avg_eval_1212_c*`), with the even field rings that have been the default since log 2026-12-09 10:39. Summary: `python library/density_sweep_summary.py` → `library/results/density_sweep_1212.json`. The headline: even rings did not rescue the 16-point averaged parts at ½×. Relay_avg_s2/s3 follow 12 slices .58–.92 at ½× (1.00 at 1×–3×), wave_body_avg .33–.92, angle_avg .12–.41 gain RMSE (≈.08 at 1×), nangle_avg3x_s2 .26–.29 (.04 at 1×). At 2×–3× every averaged ready part holds its 1× number. Summed (pre-rule) ready parts fail at 2×–3× as well as ½× (relay_s* .08–.83, wave_body_s* .42–1.00, seek_v3 .12–.19 vs .08). `wave_invert_avg_s3` is the surprise: 1.00 at every density in all 3 clouds.

**Design of the fix test (known fix, nothing new).** The ½× loss of a 16-point part is the "lost neurons" cause (log 2026-12-09, `library/lowdens.py`): thinning deletes unique points. The field part (`library/fieldpart.py`) fixed it for the adder, body wave and most relays. The parts on the shelf with no field version are number-to-angle, angle and wave invert. School each as a field part: `FIELD=1 JOB=<nangle|angle|wave_invert> SEED=1..3 python library/school.py` (default steps: 2,000 / 2,000 / 4,000; densities ½×–3× per batch, jitter 0.05). Test with the same `avg_eval.py` settings and three fresh clouds as the shelf parts above.

**Predictions.**
1. nangle and angle field parts: ½× within 1.5× of their own 1× error in at least 2 of 3 seeds, and 1× within 1.5× of the shelf part's 1× (field parts lost some precision on cells before: seek .18–.20 vs .14).
2. wave invert field part: like the body wave, ≥ .9 followed at ½× in at least 2 of 3 seeds.
3. What would change my mind: if the field cells match the shelf at 1× but still fail ½×, the ½× loss is not lost neurons for cells, and the next suspect is the field slice read-out (port aliasing) or link reach.
