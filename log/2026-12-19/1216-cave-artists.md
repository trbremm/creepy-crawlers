## 2026-12-19 12:16 — DaVinci and Escher paint the journey

[The twenty dates](0918-cave-journey.md) keep their stories and controls.
Oppenheimer led to [the artists](../2026-12-18/1406-pandora-artists.md)
and [fixed-camera comparisons](../2026-12-17/2125-escher-davinci.md).
Lookup L33 suggested examining separate marks. The Librarian's Escher
mosaic was a learned pen comparison. Here the local procedural adapters
supply the artwork. Expect a spider layout change to leave all other
pictures alone.

[The briefs](../../escher/cave.py) specify subjects, relationships and
optional orbit counts or bearings. DaVinci sets positions and scales.
Escher uses the shared SVG pens and some new cave-specific marks.
The cave requests transparent ink. Cards retain their original paper.
The wall texture, handprints, border, light and moth remain in the page.

Run from the root with the usual project dependencies.

~~~sh
python -B -S -m escher.cave --check
python -B -S -m unittest escher.test_cave
python -B -m unittest argiope.test_ship
python -B -S -m pandora ship check
python docs/tools/check_cave.py
~~~

Changing only the spider relation changed one SVG. All twenty were
distinct and transparent. The catalog diff was limited to the timeline.
At 390 and 1280 pixels Edge showed all paintings and the old links still
worked. Checked search, fast switches, arrow keys and lamp steering.
A detached preview exposed a zero-size redraw. Skip it until the wall
has dimensions. The first shipping test used -S, hiding NumPy. Use the
normal interpreter for that suite. The site check passed 438 pages.
Codex supplied briefs, additional pens, integration and tests. This is
illustration work with no changes to creature behaviour.
