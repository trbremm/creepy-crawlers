# What can one letter do?

[Prediction](../log/2026-12-16/0000-unary-prediction.md) · [Paired results](summary.json) · [Volume](../volumes/unary.py) · [Mendel](../mendel/unary.py)

## Look at the same seven marks twice

In [long 1814](long-1814.json) both offspring inherited `...|....`. The separator is the fixed centre. The endpoints start at springs 48 and 95. Under opposite restraint histories their final folds were

```
A   61 —  4 — 3   |   86 — 94 — 21 — 20
    ╰─────────╯
B   58 — 62 — 4   |   17 — 16 — 15 — 78
                           ╰─────────╯
```

Numbers identify sites in the measured tissue. They never enter the inherited text. The same chain closed a loop on opposite sides in two bodies. Against silencing the chain, A gained 0.430 mm of anticipatory displacement and B lost 0.102 mm. Cutting only the shortcuts cost 0.001 and 0.039 mm respectively. The sign difference cannot be attributed to loops alone.

In [long 1813](long-1813.json), compare parent event channels 0 and 1 with 6 and 7. A added its sixth left mark at tick 3897 only with the seams intact. B added a fifth right mark at tick 4023 only with seams cut. These were the only two of eight long-lived parents whose final text changed with that cut. The material affected its own subsequent writing. This pair was selected after inspection.

## What supplies the result

Pandora runs the existing 107-spring bridge tissue and rolling twin offline. Only the new extension is unary. The founder genome, two geometry-derived sockets, primary tissue, speed discrepancy feedback, exploration and motor coupling are supplied. A tip accumulates signed local strain during rising loss of mobility. At unit magnitude it appends a dot and clears its charge. Neither end is given a function. Reversing the sockets reversed the text and paths with negligible numerical differences in displacement. The letter counts on either side of the centre carry information. A dot carries no address, sign, timing or parameter.

At feedback updates the host lays each arm out again from its socket, following the most bent adjacent unused spring on that arm, breaking ties in bond order. This prescribed folding rule has access to tissue deformation. Each mark is a damped oscillator with displacement and momentum preserved by ordinal. Consecutive marks exchange motion. Nonconsecutive marks on incident or identical springs also couple. Local displacement summed through tanh transiently modulates plasticity. These are small mechanical models, not full recursive copies of Frankenbolt. The genome contains no inherited physical coordinates or state. The first implementation attempt stopped before trials because of a state name collision.

## Tests

12 short pairs experienced 24 wave presentations each. Four longer pairs used 96 presentations, reusing the first four seeds with new schedules. They are separate exploratory runs. Short parents wrote 40 marks total and none formed loops. Long parents wrote 63 and all eight formed loops. All unrestrained controls stayed empty.

Fresh descendants learned for eight presentations with growth frozen. Four paired tests measured displacement over 3.2 seconds under the wave previously associated with restraint minus displacement for the opposite wave. No restraint during testing. The child inherited only the text on a common host. Each control gets the same waves and physical parameters within a pair.

| Descendant condition | Short parent, mm | Long parent, mm |
|---|---:|---:|
| Intact | 3.914 | 4.046 |
| Nonconsecutive coupling cut | 3.914 | 4.021 |
| Transcript silent | 3.891 | 3.997 |
| Transcript spatially permuted | 3.892 | 3.988 |
| Sibling's text | 3.908 | 4.029 |
| Same total split evenly, odd extra right | 3.893 | 4.047 |

Permutation preserves the instantaneous field distribution in its own twin, whose later dynamics may diverge. The long parents themselves averaged 10.007 mm intact and 10.007 mm with seams cut at this precision. There is evidence for context-dependent expression and feedback to growth. The even split essentially tied the inherited split, so useful specialisation of the two ends remains open.

## Repeat from the project root

Use a fresh directory, CPU PyTorch and Node with permission support. Verification rebuilds offspring from text and reruns the first short pair and long 1813. This tests birth from saved text, not mid-life continuation.

```powershell
python -m pandora grow "Let's do that. Let Frankenbolt grow his genome from the middle out with just one letter. Let the meaning emerge from folding, repetition, loops and seams. Run it." --body Frankenbolt --test unary --out unary-repeat
python -m pandora.unary_long unary-repeat
python -m pandora.unary_report unary-repeat
python -m pandora verify unary-repeat
```

