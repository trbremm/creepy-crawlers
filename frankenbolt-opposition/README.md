# Frankenbolt grows contacts and inherits a two-ended genome

16 December 2026. Simulation only. Start with [the four descendants](middle-out.json) or [a pair of large twins](bridge-1048600-1501.json).

## Writing from the middle

    cloud 2 ← -5 … -2 -1 [0 format] +1 +2 … +5 → plasticity .07

Mendel's [editor](../mendel/middle_out.py) gives each arm its own distance from the origin. A new copy of a word on the same arm overrides its older copy. The previous address remains available. The two arms can grow independently. The assignment of words to arms is arbitrary. No arm controls a side of the brain. The interpreter receives a complete ordinary v1 card and validates it through development and readback. The source preserves ancestry that the flat card alone cannot reconstruct.

On seed 1501, both edit orders gave the identical strand. Removing both additions recovered the parent. Reversing flat key order preserved development. Parent and right extension reproduced their earlier flat-card trials exactly.

| Extension | Cloud | Plasticity | Extra displacement in mm |
|---|---:|---:|---:|
| Parent | 1 | .70 | 10.15 |
| Left | 2 | .70 | 11.71 |
| Right | 1 | .07 | 0.40 |
| Both | 2 | .07 | 0.95 |

These are four paired childhoods on one seed. Changing cloud changes anatomy and the placement of inputs. Address stability is guaranteed by construction. The experiment does not show a behavioural advantage for this writing order. The genome editor supplies the mutations externally.

## What moved the twins

In 32 exposures the twin physics restrained one animal during aligned waves and its sibling during opposite waves, 16 times each. The two input surfaces received waves without phase labels. A rise in the discrepancy between expected and measured speed allowed local fast versus slow energy traces to deform the tissue. Each potential contact started neutral with its own gap. Either sign of deformation could close it. The geometry, gap law, time scales, exploratory drive and mismatch mechanism are supplied. The volume determines the distribution of signed contacts. No fitted observer, LLM or evaluation score controls movement.

In the bridge variant the new contacts feed nearby nodes. Pressure must propagate to a fixed central tap with no direct injection. The tap feeds the recurrent motor field. There are no new nodes. Motion affects feedback during learning. Test waves are prescribed independently of movement. Six fresh paired waveforms per seed vary frequency, phase, amplitude and noise. We measure displacement from start after 3.2 seconds without restraint, subtracting travel under the other phase from travel under the previously restrained phase for each animal. This tests anticipation, not successful escape.

| Mechanism | 16 small pairs, mean mm | Positive comparisons of 192 | One large pair, mean mm |
|---|---:|---:|---:|
| Plastic motor contacts | 25.43 | 192 | 25.84 |
| Plastic wave retention only | 1.67 | 96 | 1.57 |
| New internal contacts with fixed tap | 9.76 | 192 | 10.41 |

Repeated comparisons share animals. The retention-only pair at large scale preferred the same phase despite opposite histories. The bridge twins reversed their preferences. At 1,048,600 mechanical sites the first had 300,539 positive and 443,467 negative contacts, the other 564,294 and 206,358. Scale here repeats the 107-spring geometry in 100 by 98 coupled patches with local variation and common input. The motor field stays at 48 nodes. No reliable scale advantage established.

## What breaks the effect

Across 16 small bridge pairs, keeping only positive contacts gave 4.91 mm and only negative gave 4.82 mm. Both alone retained the direction in all comparisons. Spatially shuffling deformation gave −0.96 mm. Zeroing deformation or removing interference by summing separately propagated energies gave zero. Cutting pressure propagation gave zero on the seed 1501 small check. Shuffling restraint schedules during learning gave 1.29 mm and 119/192 positive comparisons. Individual shuffled schedules can retain accidental correlations. The association depends on placement and interference, with no evidence that both signs are essential.

[Physical tips](ends-0.7.json) averaged 17.8% occupied over the first eight updates against 16.0% for the core. Final figures were 85.6% and 95.5%. Removing five terminal sites left 9.59 mm versus 8.93 mm after removing five core sites averaged over six draws. [Lower inherited plasticity](ends-0.07.json) left 0.32 mm across the same 16 seeds. Fewer contacts alone do not demonstrate greater selectivity.

## Reproduce from repository root

Use a fresh output directory, Node with permissions support and CUDA PyTorch. The final command also checks the two saved bridge pairs in fresh bodies. The main verifier checks all primary summaries and reloads eight seed 1501 pairs. Pilot files are excluded.

```powershell
python -m pandora grow "Let's see if Frankenbolt can grow those opposing pathways himself through deformation, without us imposing the symmetry, and use the interference without an external reader. Run it." --body Frankenbolt --test opponent --out opposition-repeat
python -m pandora verify opposition-repeat
python -m pandora.bridge_trial opposition-repeat
python -m pandora.ends opposition-repeat
python -m pandora.middle_out opposition-repeat
```

