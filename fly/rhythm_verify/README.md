# Independent check of the rhythm reader and the crossed seam (PR 202)

Verifier's scripts, not the author's. Log: [2026-12-13 01:04](../../log/2026-12-13/0104-verifying-the-rhythm-reader-and-the-crossed-seam.md). Pool lead: [fly-trained gap responses](../../debt/pool/2026-12-12-fly-trained-gap-responses-transfer-to-nominal.md).

Run from the repository root (Python with PyTorch and NumPy, Node):

    python fly/rhythm_verify/make_packet.py          # flight packet + 36 fresh sealed worlds (seeds 40417, 55021, 91283)
    for s in 4 5 6 7 8 9 10 11 12; do python fly/rhythm_verify/fresh_seeds.py $s; done   # writes weights/
    cd fly/rhythm_verify
    node probe.cjs packet results/fresh_worlds.json weights v_main.json c_full.json out_main.json live   # also v_seam0..3, v_ctl
    node probe.cjs packet results/fresh_worlds.json weights v_sweep.json c_sweep.json out_sweep.json     # replay only
    python analyze.py 'out_seam*.json' results/res_seam.json
    python seam_density.py

`probe.cjs` changes nothing in the arena: it supplies its own flash schedule (any word, random phase, tempo scale, per-gap jitter, flash length, a switch to a second word at a set time) through the arena's `brightness` port and swaps the cadence part. Variants: `hand` (worker-01 rule), `orig` (frozen reader), `seam` (docs/volume/seam.js at retention r, crossed or not), `scalar` (−r·m + inj·gap, for the dial and mirror controls). The raw outputs (several MB) are not kept; `results/res_*.json` hold the counts.
