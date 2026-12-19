# The painted cave

Historian owns the public journey. Read the dated research and its control
before writing a stop. The [Journal](../journal/index.html) holds the longer
account. The cave tells a reader what someone tried, what changed and where
the explanation still breaks. Include an illuminating failure. Label a
simulation, fixed replay or library test for what it was. Keep private
material and blind work out.

At each promotion review new Journal dates and additions to existing days.
For a new date add a row in chronological order to [cave.js](cave.js).
Keep one row per line with a double-quoted ISO date. Give it a new,
stable painting number independent of the calendar day, a short heading,
a story, local destination, invitation, consequence and Journal ID suffix.
A suffix of -example points to dYYYY-MM-DD-example. The empty suffix
uses the day itself. Link other turning points under related by painting
number. For a reversal preserve the old observation and add what
overturned it. Do not silently rewrite history.

Add the matching scene number to [the artist briefs](../../escher/cave.py).
DaVinci composes each pair and Escher draws it on a transparent ground.
The browser layers that ink over the stone in [paint.js](paint.js).
Edit the brief or pen, then regenerate art.js. Keep each description
accurate for readers using the canvas label. The original December links still accept their old numeric fragments.
Share new links by ISO date, such as [the first day](index.html#2026-11-30).
Keep the index usable by keyboard and the text legible on the paper shell.

Edit the timeline and Journal templates under argiope/instruments.
The landing card lives in experiments/site/site-timeline.json. Run

~~~sh
python -B -S -m escher.cave
python -B -S -m pandora ship build
python -B -S -m pandora ship check
python docs/tools/check_cave.py
~~~

The site check reports unpainted Journal dates. This warning cannot
identify a missing story on an existing date. The browser test needs
Playwright with Edge on Windows or Chromium elsewhere. Inspect both
widths, move the lamp and follow the evidence before handing off.
