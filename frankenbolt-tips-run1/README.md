# Two growing ends in Frankenbolt

16 December 2026. A simulated experiment with 12 paired starting anatomies and wave histories (one common founder geometry, varied masses, anchors and waves). [Prediction](../log/2026-12-16/0000-two-tips-prediction.md) · [Paired evidence](audit.json) · [Shorter alphabets](letters.json)

## The surprising write

In [1712](1712.json), child of the founder with parent index 1, the right arm copied 89 at tick 327 and the left copied 90 at 369. At tick 957 the left copied 89. At tick 961 the right copied 90 with load 1.000417 against a yield magnitude of 1. With folded coupling cut (index 11), the last copy never occurred. The load margin is tiny. Only one of 24 strands changed in this cut. Three changed with transcription silenced. None of this establishes useful specialisation.

## Mechanism

[Pandora](../pandora/tips.py) grew the previous asymmetric 107-spring bridge tissue and ran the rolling twin offline. [Mendel](../mendel/tips.py) checks an experimental extension of the v1 founder. Each arm stores a random undriven anchor followed by successive adjacent sites, with no repeats on the same arm. Each extension duplicates the founder plasticity word locally. Anchors are supplied, not chosen. The old centre and addresses ±1 through ±4 are preserved. Growth begins at ±5. This is an experimental sidecar, outside the flat v1 dialect.

[The volume](../volumes/tips.py) integrates signed local strain at free neighbours of each tip during rising mobility mismatch. A tip yields at unit magnitude, taking its strongest loaded neighbour and clearing that tip's load. Both may yield together. The same rule is supplied to both. The transcript is a decaying response to local activity which increases local plasticity. Nonconsecutive copies at touching or identical sites exchange transcript through a junction. These are computational analogies. The experiment supplies the write rule and the vocabulary. Tissue activity supplies timing and location. The rule itself was never learned. The prior exploration drive and mismatch law remain scaffolds. No model or hardware participates.

Twins received identical waves with opposite restraint contingencies for 24 exposures. No phase label enters the tissue. Across 24 animals, 57 copies went left and 53 right. First growth occurred at ticks 159–705. Five went left first, eight right and eleven grew both together. All 12 pairs diverged. The 24 unrestrained controls made zero copies. Swapping the two anchors exactly swapped the addresses with identical deformation, timing and travel. Simultaneous events are compared as sets within their tick. The two initial receipts document aborted transport and event-order checks, excluded from results.

## What was useful?

Mean extra displacement over 3.2 seconds under the formerly restrained phase versus the other phase, four fresh paired probes per animal, mm. Probes freeze learning. Parents averaged 9.393 with growth and 9.395 blocked. Descendants inherited only the card, began with fresh tissue and learned over eight new exposures with further writing disabled. These scores compare siblings within each stage.

| Descendant condition | mm |
|---|---:|
| Full inherited strand | 4.202 |
| Same strand, transcription silent | 4.019 |
| Folded coupling cut | 4.2025 |
| Permuted expression sites | 4.106 |
| Twin's strand substituted | 4.253 |
| Length only | 4.113 |
| One near/far bit per extension | 4.137 |
| Same bits inverted | 4.217 |

Transcription helped in all 12 pair means. Full addresses beat permutation in 10/12, but beat exchanging strands in only 4/12. The post-hoc [short code](../mendel/short_arms.py) keeps anchors, arm lengths and geometry. One repeated mark takes the nearest available neighbour. Two symbols choose nearest or farthest based on the original step's distance rank within its neighbours. Both backtrack for dead ends. Only 1, 5 and 0 of 48 complete arms respectively matched the full path for length, binary and inverted codes. Even inverted codes preserved movement on average. This test compresses inheritance after growth. It does not show the parent can write directly with fewer symbols. Extra plasticity is a plausible explanation. A future test should hold total plasticity constant while making the locations matter.

## Replay

From the repository root with PyTorch and Node, use a fresh folder. Verification restarted all 12 descendant pairs from the cards and reproduced the complete first parent trial. This checks inheritance and fresh learning, not mid-lifetime resumption.

```powershell
python -m pandora grow "Let's do that. Let Frankenbolt discover for himself when and where to grow his genome from the middle out, without us telling either end what its role should be. Run it." --body Frankenbolt --test tips --out tips-repeat
python -m pandora verify tips-repeat
python -m pandora.tips_audit tips-repeat
python -m pandora.short_arms tips-repeat
```

Events in each seed file give tick, animal index, signed address, tissue site and load. Body rows record dose, requested speed, permitted speed, delivered speed and position.

