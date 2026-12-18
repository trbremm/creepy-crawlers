# Escher's drawing school

[![Original painting by trbremm](tree_school/original.jpg)](tree_school/README.md)

*Original painting by trbremm, the creator of Creepy Crawlers.* The artist
supplied this photograph for [Escher's first tree lesson](tree_school/README.md).
Follow the painting from the first camera failure to the pupil's own pigment
choices. The study keeps the artist's work and the learner's attempts separate.

## The beekeeper and the swarm

[![A figure made of bees reaches toward a beekeeper’s veil](swarm/original.jpg)](swarm/README.md)

*Original drawing by trbremm, creator of Creepy Crawlers.* [See how much
of the encounter Escher could draw from words](swarm/README.md).

## A creature from parts

[Six pixel creatures](parts_lab/gallery.png) · [Move the wings](parts_lab/move.png) · [Watch the pigment spread](parts_lab/comet/growth.png) · [Results](../log/2026-12-17/2107-escher-parts.md)

From the repository root with Python 3.13 and Node 22.17, run offline.

```powershell
python -m pandora.escher_parts "A long sage body with five segments, two legs per segment, two wings on segment 2, a rust head, two eyes and two antennae." --out my-bug
```

Open `my-bug/creature/preview.png`. Try changing **segment 2** to **segment 4** and use another output folder. Segment 1 is nearest the head. You can also try `A round honey body, six arms, two small wings, three eyes and a forked tail`.

Each run saves the parsed description, mounts and per-part visible pixel counts in `anatomy.json`, fitted drawing DNA in `drawing.json`, and hashes in `receipt.json`. The transparent `sprite.png` is 120 × 60. The card is a 240 × 120 SVG. The animated PNG shows recorded pigment generations on a fixed outline. To replay a fitted drawing after editing, run

```powershell
python -m pandora.escher_parts --dna my-bug/creature/drawing.json --out my-replay
```

### What you can describe

Use a list separated by commas, “with” or “and”. Write digits or number words up to sixteen. Use “a pair of” or “three pairs of” for paired parts. Each kind appears once. Use a single body. Omit parts you do not want.

| Part | Options |
|---|---|
| body | round, oval or long. Optional colour |
| segments | 1–10, evenly spaced from the head end |
| head | optional small or large, optional colour |
| legs, fins, wings | even counts up to 20, 8, 6 respectively. Attach “on segment 2” or “per segment” |
| eyes, antennae, horns | up to 6, 4, 4 respectively |
| tail | one, optionally forked |
| arms or tentacles | up to 16, arranged around the body |
| spots | up to 12, optional colour |

Colours are honey, rust, sage, ash and paper. Other than body, head, segments and spots, parts accept short, long, small or large. Some combinations crowd each other. A completely obscured part fails the visibility check. A few surviving pixels can still be hard to recognize. Unsupported language is rejected.

### What supplied the picture

Pandora runs a [Chomsky parser](parts.py) trained on a small grammar. The vocabulary and meanings are supplied. [Mendel's layout](../mendel/illustration.py) places reusable forms according to explicit anatomical conventions. The [pen](../volumes/escher_marks.mjs) performs the strokes from rest. A [pigment pupil](../pandora/escher_school.mjs) learns the 16 local wet-neighbour patterns, then updates the interior of each closed loop synchronously. The graphics code sets the seed, ink walls, palette, rim shading and layer order. This is a static illustration pipeline with no language model in the loop. It does not simulate locomotion.

To reproduce the six examples, paired checks and tests, run

```powershell
python -m pandora.escher_parts --school --out escher/parts_lab
python -m pandora.check_escher_parts
python -m unittest pandora.test_escher_parts
```

## Drawing DNA

[Four creatures](dna/panel.svg) · [One change, eight arms](dna/variation.svg) · [Practice with and without feedback](dna/practice.svg) · [Notebook](../log/2026-12-17/2045-escher-dna.md)

Try the frozen pen offline from the repository root with Python 3.13 and Node 22.17.

```powershell
Copy-Item escher/dna/bestiary.json my-drawing.json
python -m pandora.escher_marks --dna my-drawing.json --file my-drawing.svg
```

Open [the drawing genome](dna/bestiary.json). In your copy change the 5
in the wave under `arm` to 12, then rerun the second command. Look at
all eight arms. Change the 7 in the walker's segment repeat to 5 to see
what happens when the head stays anchored but the segments stop short.

Each row names a mark or another form, followed by x, y, horizontal scale,
vertical scale and rotation in degrees. Optional fields are a repeat block
(count, x step, y step, angle step), pen width and fill colour. Negative
scale reflects a form. Each new coordinate frame is relative to the enclosing
form. The canvas is 480 by 240. Only loops take a fill. Acyclic definitions
may share children. The [interpreter](../mendel/drawing.py) bounds expansion.

The drawing genome describes how marks relate. I supplied its compositions.
A separate [pen organ](../volumes/escher_marks.mjs) learned to make the
marks. Its worker receives a cue and drive, no poses or images. Every
performance starts at rest. Each new velocity changes the pen position
and the sensation for the next movement. A fixed affine transform places
the 33 resulting vertices. The PNGs are browser captures of the SVGs.

Reproduce the school and the illustrated comparisons with
`python -m pandora.escher_marks`. Run
`python -m unittest pandora.test_escher_marks`. Keep edits in a copy
because the regression test expects the original bestiary. This route
does not invoke either earlier school below.

## Earlier school · drawing by sight

[First pencils](drawings/panel.svg) · [Contrast school](drawings/contrast/panel.svg) · [Findings and controls](../log/2026-12-17/2020-escher-strokes.md)

Watch the upper right leg of the pillbug between the first two rows.
Escher sees five pixels by five at a time. Every two pixels he decides
whether to lift the pen or lay a short line horizontally, vertically
or along one of two diagonals. The arm is a fixed scanner. The eye
never sees a species label, skeleton, SVG instruction or complete pose.

Try the saved pupil from the repository root with Python 3.13 and Node 22.17.

```
python -m pandora.escher_vision --pupil separate --camera escher/retinas/pillbug0.pgm --file before.svg
python -m pandora.escher_vision --pupil separate --camera escher/retinas/pillbug1.pgm --file after.svg
```

Substitute any grayscale 240 by 120 PGM with exact header
`P5\n240 120\n255\n` followed by 28,800 bytes. White is 255.
Use `--pupil shared` to see what happens if a light edge and dark
edge must activate the same motor. Use `--pupil 11` for line training alone.
The earlier word school below is separate. A description cannot yet drive
these elementary pens without a visual reference.

### Reproduce offline

```
python -m pandora.escher_vision
python -m pandora.escher_polarity
python -m pandora.escher_contrast
python -m unittest pandora.test_escher_vision pandora.test_escher_scenes pandora.test_escher_school
```

The six frozen camera views come from BodyGen. To regenerate them separately
use `python -m escher.observe` with Playwright and Edge installed. Rasterization
may vary by machine. The tests use the recorded bytes. PNGs are browser
captures of the two SVG panels. The two eyes use the same local materials.
See [contacts](../volumes/escher.mjs), [camera and pen sweep](../pandora/escher_vision.mjs),
[measurements](strokes.py), [base report](drawings/report.json),
[polarity](drawings/polarity.json) and [matched comparison](drawings/contrast.json).

## Earlier scene school

[Twenty cards](scenes/panel.svg) · [Change a word](scenes/changes.svg) · [Experiment log](../log/2026-12-17/2008-escher-scenes.md)

Try the saved pupil from the repository root with Python and Node 22.17.

```
python -m pandora.escher_scenes --text "A fly follows fruit" --file fly.svg
python -m pandora.escher_scenes --text "A fly follows a lamp" --file lamp.svg
python -m pandora.escher_scenes --text "A bug walks backwards" --file bug.svg
```

Rebuild all 20 illustrations, eight comparison drawings and the three checkpoints
with `python -m pandora.escher_scenes`. Run `python -m unittest pandora.test_escher_scenes`.
The two PNGs are browser captures. SVG files 01–20 follow the order of the
[card rubric](../pandora/escher_scenes.py), followed by four pairs in 21–28.

The [school](words.py) shows individual words, including words to ignore.
Each word has three addresses. The pupil picks a pen for the subject,
setting and action, including a pen that leaves the slot open. A fixed
first-nonzero latch in the organ holds each selection for one description.
The worker receives numerical addresses only. The teacher grades trials
on isolated words. Unknown words disappear and an unsupported subject
stops the single-card command. No model or website artwork is needed.

[Ink](ink.py) supplies hand-drawn shapes, hatching and stipple.
[Composition](pictures.py) supplies poses, placement, motion cues and
scale from the selected pens. A pond includes an octopus and crab by
construction. The pupil learned which pens to use. It did not invent the
strokes. A dictionary ties it on this vocabulary. Selection of the most
important action in a sentence and recognition by readers remain open.
The earlier trace lesson below is retained as a comparison.

## Earlier measurement lesson

[Open the local panel](results/panel.svg) or [one card](results/bearing_s1.svg).
Read left to right. Brown follows the original pulse trial. Dashed blue
follows the same strip after removing the first input pulse. Try tracing
the long separation in effort lp94 and then the short separation in relay.
Heights use a new scale on each card. Overlap can hide a difference.

From the repository root with Python 3.13 and Node 22.17, run offline.

```
python -m pandora.escher_school --out escher/results
python -m unittest pandora.test_escher_school pandora.test_chomsky_school
```

The dedicated Pandora school preserves the two requests in scores.json.
There is no general grow body for this instrument. Mendel validates a bounded
escher-v1 genome with two four-level receptors and 16 motor ports. The live
Chomsky organ sends each reading through a spring lattice, retains the first
displacement and combines both through overlapping contacts. A second lattice
selects a motor by peak load. Each practice choice gets +1 or -1 from the
school. Only that choice's contacts adapt. Pulses start at rest and trained
contacts persist. A restricted Node worker reads only three modules plus
stdin, blocks fetch and socket connects and receives no hive replies or art.

School covers every pair in shuffled order 24 times. Motor n sets the
brown pen to n div 4 and blue to n mod 4. This is a learned finite
association. There is no evidence for unseen symbols or free composition.
The supplied instrument chooses the intervention, first output and component,
joint min/max scale, rounding, time axis, line connections, colours, labels
and wood drawing. The pupil sees only paired levels during the exam.
No model chose the genome or supplied actions. No independent motivation,
gap reporting, preference for a scientific question or live animal is claimed.

The panel takes the first 20 sorted *_s1.d1.replay.json records in
volumes/boards/strip at c1da37ff. Both runs start from rest. Only tick
zero's x0 port changes, including both components for vector pulses.
panel.json retains raw readings, quantization and seed 11 actions.
scores.json includes controls and a field sample for pair (2,1).
Each numbered file holds a genome and checkpoint. The PNG is a local
browser capture. No site build or published illustration is involved.

To try another lesson, change the exam order to (omitted, original) as in
the reversed input control. The colours should exchange positions while
common points stay put. Before adding detail, test whether readers can
spot the altered region with names covered. See the [log](../log/2026-12-17/1953-escher.md).

### DaVinci and Escher

Run `python -m pandora.escher_atelier` to build [facets](atelier/facets.png)
and [pen](atelier/pen.png). See the [experiment](../log/2026-12-17/2132-escher-apprentice.md)
for the local DaVinci dependency, controls and limits.

Run `python -m pandora.escher_hatch` to see [the separate pen passes](hatch/stages.png)
and [the shaded creature](hatch/study.png). [Controls and replay](../log/2026-12-17/2145-escher-hatch.md).

### The living drawing

Open [Escher](../docs/escher/index.html) directly in a browser. Drag the
lamp, show the joints and change the wing mount. Add a second figure and
nudge them together. [School, measurements and replay](../log/2026-12-17/2156-escher-elements.md).

### Drawing DNA v2

Open [fish](../docs/escher/index.html#fish) or [barbell](../docs/escher/index.html#barbell)
directly in a browser. Use **Show the joints** and **Edit the drawing DNA**.
Try reversing the parts list, changing a material from `solid` to `thin`,
or modifying one hinge amplitude. **Apply DNA** validates a complete card.
Edits last until reload. Copy the JSON out to keep them.

[Example cards](rig/dna.json) contain one tree each. Each part carries a
stable ID, descriptive role, visual form, material, unique paint layer,
rest pose in world units [x, y, radians], two positive visual scales and
named local sockets. A joint connects a parent socket to a child socket.
They must meet at rest. A lock keeps the relative pose. A hinge adds
amplitude times sin(speed times time plus phase), plus the bend input.
A drive supplies root displacement and rotation per unit of travel.
Release replays a direct child of the root from zero travel with its
initial tangential velocity. The slider scrubs this path in either direction.
The five form keys oval, rib, dot, feather and filament refer to existing
Escher stroke programs. Choose shapes explicitly. A role is descriptive.

The [Mendel interpreter](../mendel/drawing_rig.js) validates and grows
these drawing cards independently of the neural genomes. The [DaVinci
adapter](davinci_rig.js) translates the fish plan. The browser uses
`studio(...).useRig(DrawingRig.grow(card,drawingForms))`.
Run `python -m pandora.escher_rig` to regenerate the bundled cards,
test both paths and export the studies. See [measurements and dependencies](../log/2026-12-17/2249-escher-general.md).

### Shaped outlines

[Moon moth](../docs/escher/index.html#moth) · [Fish](../docs/escher/index.html#fish) · [Barbell](../docs/escher/index.html#barbell)

Pause and move the shape slider. It adjusts the wing margins and eyespots,
the fork and scale arcs, or the bevels. The slider is a drawing control
outside the joint DNA. Local form names in the editor include fore_l,
fore_r, hind_l, hind_r, thorax, gill, scute, fork, grip and sleeve.
The older form names still work. In docs/escher/contours.js each path
vertex gives x, y, optional signed bend and optional mark kind. A closed
path uses the first vertex's bend on the return edge.

Rebuild the four frozen pen performances with
`python -m pandora.escher_contours`, then run `python -m escher.study_contours`.
See [the measurements](../log/2026-12-17/2302-escher-contours.md).

### Chomsky and Escher • material studies

Open [glass](../docs/escher/index.html#glass), [silver](../docs/escher/index.html#silver)
or [ripples](../docs/escher/index.html#water). Drag on the picture to move
the effect. With bare paper the same gesture moves the sun. For a controlled
comparison pause and turn on **Show bending alone**.

Try “Draw a moon moth under glass with light from the upper left”,
“Show two ripples over the fish”, then “Cancel them”. Try “Draw a
barbell and release the left weight” or “Show a winged creature and
move the wings to segment five”. The box accepts a small English grammar
and uses the live local parser. The lexicon, reference checks and translation
to controls are supplied. Unknown requests leave the current setup intact.

See [the measurements](../log/2026-12-17/2317-escher-material.md). Regenerate with
`python -m pandora.escher_interference` and `python -m pandora.escher_language`.
Run `python -m escher.material_test` to exercise the shipped page offline.

## Ask Pandora

Double-click Open Escher.cmd at the project root on Windows with the
local dish installed, or run `python -m pandora.escher_hive`. Close
the server with Ctrl+C. Use Try a hive description, Ask Pandora, answer
7 and inspect the editable draft. Draw this draft applies it. Direct Draw
never calls the model. The file-only page keeps its original controls.

With Remember checked, applying an unchanged sketch draft saves the
resolved wording locally. To keep an edit or teach a name directly, enter
“Draw a green curved stem. Draw a gold flower at the tip.” Open My language
shelf, name it “lantern reed” and save. Ask Pandora for “Draw a blue lantern
reed with five leaves on the left”. Choose the saved meaning and inspect
the changes. Forget deletes that row. The list shows the latest 100.
Storage is local SQLite beside Pandora Needs, shared across worktrees.
Use a trusted machine. The loopback server has no user authentication.

Agents can submit a candidate with
`python -m pandora.lexicon sketch "lantern reed" --propose "Draw a curved stem." --source agent:example`.
Review it in the shelf. Proposals stay out of matching until approved.
Use `python -m pandora.lexicon sketch "a lantern reed"` to read matches.
Other tools must opt into this API and define their own scopes.
See [tests and limits](../log/2026-12-17/2347-escher-hive-translation.md).
