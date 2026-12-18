# A bird read back from pixels

![Two nested requests, their drawings and the answers from the pixels](run/proof.png)

Both pictures were held out of the picture school. The earlier language
reader already knew the bird and its markings. The small pictures are
80 by 80 pixels. The wing markings are hard to distinguish at this scale.

For sharper markings and separated backup contacts, add `--folded` to either command. [Compare drawings and interruptions](fold/README.md).

## Try it offline

From the repository root with Node 22 and Python, choose a fresh filename.

```powershell
python -m pandora.escher_field --draw "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that are circular." --out bird.png
python -m pandora.escher_field --describe bird.png
python -m pandora.escher_field --describe escher/bird/field/reference/100.png
```

Exchange circular and sparkling. Try [seed 11's first drawing](run/a.png)
and [second drawing](run/b.png). Both commands also take --seed 29 or
--seed 47. The reader accepts the study's own unfiltered 80 by 80 RGB PNGs.
It knows a fixed panel of bird attributes. The caption always supplies
the noun. It cannot identify an arbitrary species or recover the original
sentence from the picture.

## Check the memory experiment

| Missing ring markings | Protected | Unprotected | Random survival 151 |
|---|---|---|---|
| ![Reference](reference/010.png) | ![Protected](run/rare-adaptive.png) | ![Unprotected](run/rare-unprotected.png) | ![Same count](run/rare-151.png) |

[Study and rerun](../../../log/2026-12-18/1125-escher-clauses-meet-the-shared-picture-field.md) · [Exact requests](run/requests.json) · [Independent audit](run/audit.json) · [Growth record](run/report-11.json)

## Raise your own pupil

Use fresh folder names. Each interval is 24 pictures. Open the PNGs in
the folders to inspect the same bird after each interval. For a comparison
try clear clear clear after the first lesson in a third folder.

```powershell
python -m pandora.escher_raise --out first clear
python -m pandora.escher_raise --resume first --out later blur blur clear
python -m pandora.escher_field --folder later --describe later/96.png
```
