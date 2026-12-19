# Can Insight distinguish a shifted address from an unchanged meaning?

Board #821, queue #383, 4ab0f71b0. Prediction before extraction.
Lookup L164 suggests checking delay and address separately. Librarian
seam-select and seam-meaning-query suggest a cut and a nonmatching
append. Reuse the paired-events admission mechanism and Pandora's
frozen readers. #803 is a benchmark, no independent pool verdict.
Append a change to 00,10,11,11. M should still return the prior no-op
at 11. K should change. The newest address must shift one hop to
recover the no-op. Swapping the learned cues should break the match,
cutting motor output should silence it, and cold replay should retain it.
Keep all previous mappings and inventory remaining gaps by stable ID.

## Outcome

The two approved plans used the existing offline Voice worker and
Mendel validation, with ordinary checkpoints on 11 for discovery and
29 and 47 for replay. Each incorrect alternative exchanged A for B
or swapped K with M. Both failed. The expected prior triples were
101 and 110 for K and M, and 110 and 101 for newest and A. After
appending 5 both ordered answer lists were 111 and 110. M retained
the no-op while A now pointed back to it. Silencing the motor produced
only nulls. The separate-process test on 29 restored contacts before
and after appending and matched uninterrupted execution on both routes.

The original #803 balanced comparison on six founders and two cue
conventions reproduced 1152/1152 hits against 662 for the best fixed
positions, 576/576 intact append and cold cases, zero cut hits.
This is isolated replay, not an independent verification verdict.
The supplied search order, polarity symmetry and pretrained motor
remain. No new relation or live-body transfer was tested.

A fresh run of the homeostasis extractor against the pinned Git
catalog preserved all prior generated proofs, recipes and bindings,
plus all five manual IDs. The [original inventory](../../insight/results/0830-selective-insight.json) lists 7 verified recipe
mappings, 5 manual and 202 unresolved out of 214, grouped by unmatched
part sets. 29 derived recipes include eight new steps. No scheduled
installation was changed. The separate generic observation-array
audit remains unmapped for these object-shaped reports. No evidence
was inferred from indexing. The remaining groups stay open on #821.

Codex supplied the two contracts, independent expected triples and
inventory checks. Pandora's local growth brief suggested checking the
reader after restoration. Its observation-array tool cannot execute
these saved readers. The Librarian and Oppenheimer pointed to the
which-touch comparison and its single-cut gap. No external model or
network in the reader loop. Python 3.13 and Node 22 on Windows.
Seven focused tests and 59 growth tests passed. No failed experimental
runs. The two deliberately wrong alternatives remain in grown.json.

## Replay from the checkout root

    python -B -m insight --grow
    python -B -m insight.selective_benchmark
    python -B -m insight.selective_inventory
    python -B -m unittest insight.test_selective insight.test_harvest
    python -B -m pandora growth check

The grow command independently rebuilds in a second process before
publishing. Compare the inventory output as JSON with the original
inventory. See [integration](1221-insight-promotion.md) for the new shelf digest. The inventory reads Git objects at the pinned base. Re-run the
remaining comparisons before extending these bindings.
