# The Resonant Volume

A portable research collection from Creepy Crawlers · 15 December 2026 · working title

**What minimal conditions let cognition emerge from organised matter?** Start with a contact that remembers a turn. Retrace the movement exactly and the turn disappears. A different trace in the same contact continues to change. Which one would a creature need?

## Reading order

1. [Founding notes](FOUNDING.md) follow the question from imprecise machines to embodied curiosity.
2. [Experiment atlas](ATLAS.md) indexes successes, comparisons, corrections and failures. Read B6 and B7 for the reversed readers and the importance of the ending.
3. [Plastic port](source/volumes/PLASTIC.md) explains the runnable mechanism. [The lab notebook](source/log/2026-12-15/plastic-seams.md) preserves the predictions.
4. [Open agenda](AGENDA.md) proposes the shared-medium experiment. [Astra guide](ASTRA.md) is the short handoff for a new session.
5. [Provenance](PROVENANCE.md) explains the [source manifest](manifest.json), dependencies, licence, edits and exclusions.

## Run the offline check

Copy this whole directory anywhere. Keep file bytes unchanged. Open a shell in the directory containing this README. Use a Python environment with NumPy already installed. The tested versions are CPython 3.13.5 and NumPy 2.5.5. For a fresh offline environment with a matching NumPy wheel in a local wheelhouse, run `python -m pip install --no-index --find-links=wheelhouse numpy==2.5.5` first. The wheel is external.

~~~text
python -I -B verify.py
~~~

The verifier checks all mirrored paths and hashes, parses JSON, compiles Python in memory and checks local Markdown links outside fenced examples. It loads NumPy, narrows the import path to the standard library and this mirror, blocks network sockets and subprocess launches during the example and checks project module origins. No Git, model, robot, parent checkout, training or network connection is needed.

It grows all three Mendel pairs from saved recipes, checks the relay export, sends a synthetic loop through cloud 1 and retraces it. Expect peak absolute turn contact about 0.001059, residual below 1e-12, 11 passing unit tests, four moiré threshold collisions, 64 edited decisions and “Offline checks passed”. It also checks saved information, receiver, insulation, precision, replay and ending scores. Those checks audit records without rerunning the schools.

To change one thing, remove the first aperture while keeping both dial positions fixed.

~~~text
python -B source/volumes/moire_detector.py 0 11/8 0 5 11
python -B source/volumes/moire_detector.py 0 11/8 5 11
~~~

Light goes from 72 of 260 to zero. The detector changes from YES to NO. The aperture locations encode a chosen relation.

## Find the working parts

| Job | Route through the mirror |
|---|---|
| Grow a pair | [Pandora setup](source/pandora/insulation.py) → [recipe selection](source/pandora/receiver_cases.py) → [Mendel pairing](source/mendel/receiver.py) and [material validator](source/mendel/material.py) → [genome](source/volumes/genome.py), [field compiler](source/volumes/field_board.py), [runner](source/volumes/portable.py) |
| Follow a displacement | [Tissue](source/volumes/material.py) → [geometry](source/volumes/deformation.py) → [contact](source/volumes/plastic_port.py) → [receiver](source/volumes/receiver.py) |
| Measure modes and phase | [modes, spectrum and binary info](source/pandora/tuning.py) · [independent complex solve](source/pandora/test_tuning.py) |
| Break a signal | [Mode cuts and mixing](source/pandora/receiver_exam.py) · [reflection and restart](source/pandora/test_plastic_port.py) · [quantisation](source/pandora/precision.py) |
| Inspect historical results | [Tuning](source/volumes/results/tuning_20261214) · [paired readers](source/volumes/results/receiver_01) · [corrected order tests](source/volumes/results/seams_02) |

For the original Python snippets use a shell in `source`. Historical notebook commands refer to the full lab. The portable example is an isolated mechanical school with a supplied return to rest and frozen readers. It demonstrates neither autonomous segmentation nor a living cognitive loop. Private T1 replay cannot be regenerated here. The proposed resonance study has not been run.
