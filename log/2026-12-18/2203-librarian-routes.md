# Which studies can still be found after losing a question?

Refs #821. At 3c1409c0 the Librarian reached all 207 studies, including
the 197 without an Insight mapping. Of those 207, 145 relied on a single
comparison. Cutting which-touch left each selective reader alone.

## Prediction and reuse

Lookup gave no specific orphan rule. Librarian find pointed to the
nonmatching append in seam-meaning-query and the eye swap in seam-meaning.
Use the paired reach and cut from Pandora's research body case. If the
questions distinguish event type from event count and position from eye
identity, each reader should remain connected after losing which-touch.
The earlier Eraser result counts one versus many, without exact counting.
These are proposed comparisons. Reach only measures navigation.

## Intervention and evidence

At 60c02bee13, ignore-repeat connects seam-meaning-query to eraser-events.
Move-the-address connects seam-select to seam-meaning. Removing which-touch
still reached 207 from seam-select. The isolated fragment tests remove
both new contacts to reproduce the loss and trace each new route both ways.
142 studies now rely on a single comparison. The site built with 424
pages and the bench exercised 30 interventions and resets at both widths.

The [Librarian index](../../librarian/UNMAPPED.md) starts at all 197
unmapped IDs. Distances of one through seven comparisons had 15, 43, 52,
44, 21, 13 and 9 studies respectively. Deterministic tie breaking picks
one path. A path is neither a similarity score nor a binding. The verified
five and manual five stayed distinct. Revisit the one-step cases first
and require a matching source, replay and failed control before transfer.

## Reproduce

Run the following on the branch with the frozen revision available.

```
python -m librarian.routes 60c02bee13
python -m unittest librarian.test_routes librarian.test_relations librarian.test_homeostasis
python -m pandora librarian pulse seam-select --cut which-touch
python -m pandora librarian pulse seam-meaning-query --cut which-touch
python argiope/check_benches.py
```
