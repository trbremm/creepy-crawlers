# A drawing with two paths

![Seed 11 before and after the cuts](proof.png)

Use Python and Node with permission support from the root. Give the
drawing a new filename. Leave out --folded to use the adaptive pupil.

```
python -m pandora.escher_field --folded --draw "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that are circular." --out bird.png
python -m pandora.escher_field --folded --describe bird.png
```

To train and replay, use a fresh directory. Only the comparison plate
needs Playwright and Edge. The tests use the recorded checkpoints.

```
python -m pandora.escher_fold --out run
python -m escher.fold_proof --folder run
python -m unittest pandora.test_escher_fold pandora.test_escher_field pandora.test_escher_track
```

In each report, live counts exact matches after interrupting rows 14–25,
54–65, the top half, both strips, then none. Try changing the row lists
in pandora/escher_fold.py. The checkpoints store physical contacts. Two
separate eight-value banks represent each color sample. One is 40 rows
away, wrapping around. A local read uses the other bank if one is silent.
There is no inpainting. The paper and the bird are learned together.

[Study and boundaries](../../../../log/2026-12-18/1251-escher-folded-picture.md) · [Requests and plans](requests.json)
