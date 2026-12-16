## 2026-12-10 22:14 — Meshless strain reads local deformation and insulation preserves contrast

Protocols: [meshless strain and local insulation](2213-pre-run-meshless-strain-and-local-insulation.md) and [separate mode gain](2213-pre-run-insulation-and-the-gain-of-separate.md). Cloud commands `python volumes/meshless_probe.py` and `python volumes/insulation_gain_probe.py`.

| Neighborhood | Clean rank and strain passes | Worst clean strain error | Median across noisy cases |
|---|---:|---:|---:|
| Line | 45/45 | 3.05e−15 | 0.000626 |
| Sheet | 45/45 | 1.64e−15 | 0.000776 |
| Volume | 45/45 | 5.31e−15 | 0.000996 |
| Near-planar | 45/45 | 9.90e−6 | 0.000776 |

All 180 clean cases passed, including the sampled edges. Clean volume stress error under the specified second Piola constitutive map was at most 1.18e−14. The noise column is the median of per-case median strain errors. One noisy line-point error reached 0.01244. This affine reproduction test does not establish accuracy on large, nonlinear deformations.

All nine two-patch geometries recovered the prescribed states. Free motion translated both patches −0.2 with zero strain. Holding the distal end produced axial Green–Lagrange strains 0.14222 and 0.06889 with equal spring traction 0.13333. Blocking the proximal motion gave zero displacement and zero strain in both patches, under the explicit assumption that an external stop takes the load. Strain distinguishes deformation; a displacement reference distinguishes free motion from blocked motion in this fixture.

In nine paired close-sheet clouds, ambient neighborhoods yielded rank three at all 1,344 sites, 10,558 cross-sheet neighbor references, and median mean false strain 8.48528, despite each sheet undergoing only translation. Sheet-restricted neighborhoods recovered rank two at every site, zero cross references and at most 1.41e−15 false strain. The labels here encode known connectivity.

The exact gain probe confirmed that leakage into a sink makes a 9/8 return critical at 1/9 lost per step. Symmetric mutual leakage preserves 9/8 for the common mode but erodes the contrast mode, which reaches criticality at 1/18 exchange per step. Between these leak fractions a local difference can decay while the shared activity grows. This is a separate linear signal benchmark; mechanical strain was not fed into a recurrent loop.

[Meshless raw](../../volumes/results/meshless_20261210T211309644975Z.json), SHA-256 `96827d290c024e6c4e1871390b0c456668c393e3bd8c3ebaae3a7c9d2b5a6c5f`. [Exact leakage sequences](../../volumes/results/insulation_gain_20261210T211347246421Z.json). Replayed four affine batches, one two-patch batch and one insulation pair exactly. Checked all 72 transition ratios in the leakage benchmark. The memory toy displays the three recorded patch outcomes.
