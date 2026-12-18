# Can Insight find the first missing description or supplier?

Owner goal. Use state of the art lessons from genesis to improve our standardization. Create local tool Insight, it will crawl through experiment definitions and ask if they are described enough and if they can be built with recursive reuse of Pandora's knowledge

Prediction before testing on aaab0144. Lookup L10 suggests asking for
the missing operation at the join. Oppenheimer returned [the recursive
lab](0832-recursion.md). Reuse Mendel's experiment validator, Pandora's
registry and the actual collision test. [Genesis](0904-address.md)
found that distinct wave counts can hide unusable addresses. Predict
Insight will identify conflicting receiver results at equal counts,
without treating every unique row as evidence. Expect some valid Argiope
records to lack explicit reuse links. Removing a nested supplier should
block its dependants while unrelated records remain unchanged. Preserve
drafts. No executing procedures, promoting components or site changes.

## Result

[Insight](../../insight/README.md) scanned 20 existing definitions and
one new Genesis draft. All 21 had complete fields. This measures field
coverage only. Five had explicit build plans with matching supplier
outputs. Eight recipes occurred in more than one plan. Sixteen studies
still need bindings, and four mapped studies lack a reader comparison.
The [audit](../../insight/insight-audit.json) omits import hints, shared source counts
and candidate lists. Run python -B -m insight --details for those leads.
Missing bindings leave feasibility open. Static plans cannot certify execution.

The Genesis draft checks the recorded downstream result. At tick 5 both
meshes had 24 distinct waves. The lexical mesh gave the reader zero
unique single addresses and the ordinary mesh gave it 24. Across the
record, tick and distinct count grouped 9 conflicting pairs among 21
comparisons. Adding mesh name left 0 among 12. This distinguishes the
observations without establishing why the meshes differ. Giving every
row a unique label cannot pass. Next ask whether a measured contact
property can replace the name on fresh meshes.

Removing a nested supplier from a temporary shelf exposed its dependency
path while preserving the reader comparison. Restoring it restored the
report. Script citations remain hints. No experimental procedures ran
during the crawl.

## Reproduce

Run from a full checkout.

    python -B -m insight --json
    python -B -m pandora insight --check --json
    python -B -m insight experiments/genesis-address.json --check
    python -B -m unittest insight.test_insight pandora.test_recursive_lab argiope.test_ship
    python -B -m pandora ship check

The two full reports agreed. The check returned 1 for the open reviews
and 0 for Genesis alone. All 28 tests passed and the site check found
no errors across 202 pages.
