## 2026-12-11 08:07 — Paired field ports compare and sort while exposing the limit of exact equality

Ran the [comparison-first protocol](0729-pre-run-greater-than-and-equality-schools-from.md) and [band refinement](0803-pre-run-finite-equality-band-versus-exact.md) with `/workspace/work/motor-venv/bin/python volumes/comparison_school.py` and `--margin-refinement`. The two signed operands enter through a half-turn seam and the frozen field adder; only the score gain and equality band were fitted. The strict arm uses a mathematical zero boundary and a fresh state. All three original shelf seeds were reported. Independent held-out resampling covered ½×, 1×, 2× and 3× with 0.05 jitter. The initial result was saved before choosing the band refinement. An incorrectly unpacked field matrix in the display export was fixed before successful collection.

The exact descriptor passed an independent comparison and payload check on 1,764 rational pairs. In the first learned-readout experiment the paired strict arm passed 8,976/8,976 reset comparisons across 24 clouds. The refined evaluation with additional cloud seeds (48 clouds including the initial 24) gave these relation counts.

| Fixture | Paired strict | Paired, fitted band | Split, fitted band |
| --- | ---: | ---: | ---: |
| Ordinary reset pairs | 13,872/13,872 | 13,872/13,872 | 13,660/13,872 |
| Fine reset pairs, smallest gap 1/128 | 4,080/4,080 | 816/4,080 | 830/4,080 |
| Wider common value reset pairs | 960/960 | 960/960 | 686/960 |
| Ties after an earlier positive pair | 0/816 | 816/816 | 806/816 |
| Fine pairs with independent output read noise bounded by ±0.002 | 3,264/4,080 | 816/4,080 | 831/4,080 |

The refined paired bands are 0.07585–0.07744 in calibrated difference units, large enough to classify all tested fine gaps as ties. Strict zero classified zero of 816 noisy exact ties as equal, while retaining all 3,264 genuinely unequal fine pairs. The two fresh refinement clouds show the same coarse/fine tradeoff. This distinguishes a reliable reset contract from a streaming equality port, which is still open. In a Chromium check a late tie reported a negative residual in the illustrated seed. The test was corrected to check false equality behavior independently of residual sign.

The strict paired rule sorted all 2,880 matched lists and kept the payload order within ties. No swaps satisfied 252/2,880. Lengths 2, 8, 16, 32 and 64 were measured at 576 lists each across the three seeds, four densities and two cloud draws. Longest effective swap times were 1, 8, 16, 32 and 64 phases. Each swap moves exact payload IDs and a fresh comparison gives the frozen field path 12 ticks. The phase scheduler is explicit. Repeated original chain fixtures in the refinement are the same evidence, not extra independent lists.

[Initial raw comparisons](../../volumes/results/comparison_school_20261211T064920532794Z.json) · [Refined raw comparisons and chain results](../../volumes/results/comparison_school_20261211T070415104171Z.json). `node volumes/export_comparison.mjs volumes/results/comparison_school_20261211T070415104171Z.json` reproduced 3,699 relations and 360 complete chains, with maximum arrow-score difference 2.71e-7. The existing engine checks pass. The [toy](../../docs/volume/comparison.html) shows live comparisons and sorting steps. It includes actual sampled cloud images and the socket diagram. The [reflex toy](../../docs/memory/index.html#trained-reflex) links the diagram of its discrete sites and learned local state components.

The paired rule is useful as a reset comparison part and the raw parts are still the same frozen shelf adders. An independent streaming equality port requires additional evidence, for example which residuals distinguish a stale charge from a very small input difference.
