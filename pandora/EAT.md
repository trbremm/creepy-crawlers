# Feed Pandora a small dictionary

Try this in the repository root with Python and a permission-capable Node.

~~~powershell
python -B -m pandora eat wordnet
python -B -m pandora eat shelf
python -B -m pandora eat pandora/meal.txt --inspect
~~~

The first meal renders the [WordNet slice](../genesis/slice.json) as statements.
The second reads [a small laboratory vocabulary](meal.txt). Both have the same
shape. Try your own local UTF-8 note with one assertion per line.

~~~text
A microphone is a kind of sensor.
An accelerometer is a kind of sensor.
A stall count is a kind of measurement.
~~~

Use `python -B -m pandora eat my-note.txt --inspect` on a partial note.
The bounded English reader recognizes “A … is a kind of ….” and “An … is a
kind of ….” with a final period. Names use up to twelve words, with letters,
digits or hyphens. Case, spaces and underscores are normalized. The reader
indexes duplicates and skipped lines. It refuses to grow ambiguous or nested
families. It cannot verify truth or read ordinary conversation. Review
assertions yourself before using them. Imported text is data only.

For development use four disjoint families with exactly six members each.
Remove `--inspect` to run a controlled transfer test. A fresh `--out PATH`
stores the parsed words and line numbers locally, plus the genome, sensory
addresses and experiment if developed. Keep private notes and outputs outside
the checkout. No model or network is required. No shared vocabulary changes.

## What gets inherited?

Mendel validates membership edges. A separate local adapter assigns each
word an opaque input address. Voice tissue propagates the cue. Four practice
examples teach one arbitrary binary convention in a fixed scene. Its twin
experiences the inverse. The other twenty cues are present in the inherited
structure but have never received outcome feedback. A new Node process reads
only the mesh, numeric cues and saved weights to repeat the exam.

The lab also exchanges two held-out categories with opposite expected
outcomes while keeping physical addresses and practice fixed. See
[the trials](../genesis/digest-shelf.json) and [the controls](../log/2026-12-18/0853-digestion.md).
The [distinction check](DISTINCTION.md) asks what a compressed representation
still lets a receiver recover. A correct answer here establishes category
transfer in one scene. It says nothing about knowing how to use a microphone.
