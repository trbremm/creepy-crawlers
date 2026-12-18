# Which marks survive?

[Painting by trbremm](../tree_school/original.jpg) · [Earlier school](../tree_school/README.md) · [Research record](../../log/2026-12-18/0938-escher-narrow-marks-without-object-names.md)

| Earlier memory, full view | Smaller regions, full view |
|---|---|
| ![Seed 11 before dividing memory](full-spot-ordinary.png) | ![Seed 11 after dividing memory](quarters-ordinary.png) |

Each pupil saw the whole painting during practice. Each picture comes from
a new process given only a saved genome, plastic contacts, a scan geometry
and a 13-colour paint box. The scan visits 64 by 48 locations. A motor
selects a pigment at each site. No tree anatomy, labels or hand-drawn lines
enter the scan. Empty blocks are a separate [test](mask-1.json).

## Three things to try

1. Compare [wide](full-spot-ordinary.png) and [narrow](full-spot-half-ordinary.png)
   position signals while keeping the memory size fixed.
2. Compare [ordinary](full-spot-half-ordinary.png), [random](full-spot-half-random.png)
   and [eye-guided](full-spot-half-eye.png) practice with the narrow signal.
   How many dark lines can you see? Does the eye also introduce marks?
3. Compare [four smaller regions](quarters-ordinary.png) and [the same regions
   with extra practice](quarters-eye.png). Here the difference disappeared.

The strongest result came from dividing each 8 by 8 territory into four
4 by 4 territories. Each keeps a validated Escher contrast pupil and its
own contacts. The new scan spreads 16 positions across 25 receptors.
This costs **four times the memory**. The address and receptor spacing
change together. We cannot assign the gain to either in isolation.

## Checks

A separate detector practised only on synthetic 5 by 5 windows. It had
to report a stroke direction on an intact line and abstain when its
centre disappeared. [Paired practice with exposure correction](exposure/eyes.json)
worked on straight strokes. It missed many [bends](curved.json). Training
against uneven backgrounds recovered more bends and also made more false
bridges. The eye suggests extra lessons, never final ink.

The [retention exam](quarters-score.json) taught independent memory pupils
both an intact and a broken version of a six-site stroke, then restarted
them. The two central marks must be absent in the broken twin and the four
outer marks present. Each trial tests both versions. The larger territories
passed 0 of 144 [paired trials](retention.json). Smaller territories passed
142. These trials include repeated positions, different teaching orders and
reversed pigments. They measure recall after practice on each example.

On the painting the saved seed 11 pupil reproduced the entire 13-colour
target. The frozen detector earned no additional credit at this capacity.
The target itself loses detail when the photograph is reduced in size and
colour. Its 73 of 94 local contrast sites and 75 extra sites show that
limitation. These are point measurements, not counts of objects.

## Repeat offline

Use the repository root, Node 22, Python and Playwright with Edge.
The first command trains the eyes before opening the painting. The next
two compare memory capacities. The final command checks the recorded
checkpoints and previous school. Use a fresh output directory for a new run.

~~~powershell
python -m pandora.escher_fine --out fine-run
python -m pandora.escher_retention --out fine-run
python -m pandora.escher_retention --out fine-run --quarters
python -m unittest pandora.test_escher_fine pandora.test_escher_tree
~~~

For a short replay from the saved pupil alone, run

~~~powershell
python -c "from pandora.escher_retention import *; s=json.loads(Path('escher/fine/quarters.json').read_bytes()); tree.print_actions(Path('recall.png'),tree.assemble([r['tests'] for r in read_quarters(s)]),s['box'])"
~~~

The painting is excluded from that command. The new memory is a costly
way to store an image. Evidence for completing hidden connections or
drawing the same subject in a different pose remains open.

[Next experiment: when should Escher look again?](../seam/README.md)
