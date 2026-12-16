# A seam grows a seam

[Initial study](../frankenbolt-aster-turtles/README.md) · [Prediction](../log/2026-12-16/2003-aster-port.md) · [Mendel](../mendel/aster_turtles_port.py) · [Volume](../volumes/aster_turtles.mjs) · [Pandora](../pandora/aster_turtles_port.py) · [Controls](results.json) · [Commands](trials.json)

## Follow bond 47

Search [world 1551](life1551.json) for `"bond": 47`. Each history row is [command, forecast loss, reader activity]. The empty path split at frame 34 when the returning trace's first harmonic hurt the forecast and its second helped. Child 0 split at frame 41 when its cosine component hurt and its sine helped. Child 1 split at frame 47 with the opposite signs. Each child inherits the parent's fast and slow displacements and starts with zero accumulated strain.

At frame 139 allowing a second level anywhere in this brain changed speed 18 to 19 at 42°. In world 1554 at frame 168 it changed heading 311° to 310° at speed 20. Both comparisons use the same sensory inputs as the fully nested life. They test the entire second level. Attribution to bond 47 alone is open.

## What grows

Aster's 107 bonds each receive one four-site reader with distance-weighted diffusion and fast and slow displacement. On a returning trace, compare the actual projection error with error after omitting a part of that trace. The first three sites receive normalized improvement from the whole local contribution and its two halves. Only internal propagation reaches the fourth, which reads the slow displacement. This response weights returning contributions and bends the original seam after the current action for subsequent steps. Siblings inherit identical deformation, so splitting alone preserves the immediate linear readout. Subsequent inputs can separate them.

When halves answer with opposite signs above .001, add one to local strain after retaining 96% per return. At 2.5 grow two child readers. The same rule acts at both levels. The genome supplies the split order, limit, material law and coupling. Branch location and onset depend on experience. This bounded prototype does not invent new questions, add physical body sensors or run another complete brain inside each seam. The tetrahedron is regular, so its links are equally weighted. Cutting links tests transport, not the necessity of 3D geometry.

## Scope of the result

Four fresh 18-second shoebox worlds, seeds 1551–1554. 339/428 initial readers split. Of their 678 children, 670 split. Two worlds reached full depth everywhere. Near-saturation limits claims about selective specialization. Compared with the first study, this trial changed threshold, outlet, coupling and worlds together. Use only within-trial comparisons to interpret the interventions.

| Control | Changed commands out of 720 on nested packets | Mean longest stall, seconds in own twin |
|---|---:|---:|
| Nested | 0 | .90 |
| First split only | 2 | .90 |
| Growth blocked | 10 | .90 |
| Fully formed at birth | 24 | .85 |
| Exchange sibling read addresses | 3 | .90 |
| Cut internal propagation | 31 | .90 |

Cutting propagation left 670 second-level splits and zero output pressure. Seeing new structures alone would have been misleading. All matched forecast RMSEs are within .00000002. The reader affects bending directly, with no direct forecast readout. A reliable behavioural advantage is unproven.

## Replay

~~~powershell
python -m pandora grow "Do it" --body Frankenbolt --test aster_turtles_port --out fresh-turtles
python -m pandora verify frankenbolt-aster-turtles-port
python -m unittest pandora.test_aster_turtles pandora.test_aster_survival
~~~

The main replay checks the midpoint of world 1551 in a fresh offline worker. No hardware run or change to the live catalogue.
