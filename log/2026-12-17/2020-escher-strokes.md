## 2026-12-17 20:20 — Escher looks before drawing

Owner, codex:escher, #226, from 5fbcc800

> Let's teach Escher to draw the creatures himself from elementary strokes, without the stamps. (it's also a research in computer vision with our method)

Prediction before testing. Intervenability and composability. Lookup for
retina, patch and stroke supplied no ready contour reader. The scene
school at 124fe19a selects intact figures. Retain the Cajal isolation
bench and Mendel voice lattice. Replace the two symbolic receptors with
a full face of light readings. BodyGen is the independent specimen stage.
A fixed sweep supplies the hand position. No pen may draw anything larger
than one tiny segment. School only on artificial straight marks.

I predict higher orientation accuracy than a constant on new angles near
the classroom directions, better creature ink overlap than frozen writes
and a shuffled view, and local changes when one leg moves. Cutting the
middle sheet should erase the view. A dot at a dark pixel may match or
beat the sketch on overlap. Compare it before crediting orientation.
A failure to follow a leg, or no penalty for scrambling pen directions,
would weaken the claim. No recognition or free recall test.

After the six line views. Turning every pen 90 degrees reduced Dice in
18/18. The dot control puts down less ink. Before claiming an advantage
try a dark-centre pen aligned with the darkest neighbouring pair.
Lookup found no shelf silhouette reader. Predict that a solid pillbug
will break a thin-bar pupil at the rim. Use the same frozen pupil then
add half-plane lessons and retest both edges and old bars. Keep this
development comparison separate. Expect better boundary Dice after
mixed practice, with possible losses on the shaded bodies.

Before polarity test. Edge practice used one dark side per direction.
The desired pen is unchanged under a contrast reversal. Predict mixed
seed 11 will lose more than 50 of the 600 correct responses when the
same half-plane turns from dark to light. Keep offsets, noise and mean
levels matched by reflecting the contrast between the two plateaus.

Before split responses. Lookup polarity opposite contacts had no ready
match. 0/343 both ways motivates preserving sign until after competition.
Compare one motor per direction with three (bar, light edge, dark edge)
on identical shuffled presentations. Collapse to the same physical four
pens only after motor selection. Predict more than half of 343 survive
both signs with separate contacts and fewer than half with early sharing.
The distinction is supplied during practice only. Use new angles and an
unseen example seed for confirmation, keeping 802 as the exploratory set.

Before size control. Keep the 13 outputs, shuffled trial order and
per-direction motor counts. Randomly reassign only which of three
same-direction responses the school asks for. Predict fewer paired
successes than with meaningful labels. This checks a noisy subdivision,
not every possible way a larger organ might learn unaided.

### Findings · local lead

[How to run](../../escher/README.md) · [line drawings](../../escher/drawings/panel.svg)
· [contrast drawings](../../escher/drawings/contrast/panel.svg)
· [recorded commands](../../escher/drawings/motors.json). Run from the
worktree root in order.

```
python -m pandora.escher_vision
python -m pandora.escher_polarity
python -m pandora.escher_contrast
python -m unittest pandora.test_escher_vision pandora.test_escher_scenes pandora.test_escher_school
```

Mendel validates a 5 × 5 × 7 voice lattice for each of two organs.
Each view enters the first face as darkness. Six ticks later the 25
displacements at depth four feed contacts plus a tonic term. At an
insufficient winning margin, the school strengthens the demonstrated
motor and weakens its strongest rival along the current field. The
second lattice carries these currents two layers to peak selection.
The teacher provides synthetic examples and correct pens during practice.
No update or teacher during drawing. The calibrated contact projection
and winner readout are supplied. No advantage over a flat classifier
has been established. Both pulses start at rest. The eye retains weights,
no memory of previous marks. The host supplies the two-pixel raster
sweep. One action passes unchanged to the nib, or three motors share one
nib in the contrast test. Only straight strokes about 2.9 px long with
round caps and an empty paper rectangle reach the SVG. No stamps.

Offline Node permissions allow the vision worker, eye and voice modules.
The Cajal harness blocks fetch and socket connection. Practice restarted
halfway matched the uninterrupted choices and state. Frozen checkpoints
reloaded in fresh processes. No scene library, pose or genome of the
pictured creature reaches the eye. BodyGen and Pyro made grayscale
specimens before the exam. Two bodies in three poses each, no card art.
I inspected both sheets in Edge. Expect rough edges, detached strokes
and lost joins. The eye copies by sight. It cannot yet invent anatomy.

### Line practice

[Full scores and field example](../../escher/drawings/report.json).
4,800 synthetic patches per seed, then 600 new patches with angle jitter
outside practice. Counts include 257 pen lifts. Trained scores 600, 600,
599 for 11, 29, 47. A silent motor or middle split gave 257. Blank paper
and a split on the first fish produced no ink. Moving only leg zero from
0.24 to -0.72 radians changed 311 pixels in x 177–212, y 9–44.
57, 54 and 58 of 7,200 commands changed. All intersected the changed
pixels. Locality follows from the scan. Correct placement still depends
on learning. Different poses never drove practice.

Dice compares covered pixel centres to camera values below 180.
Mean over 18 drawings, repeated observations of the same six views,
was .678 trained, .617 after turning each pen 90 degrees, .166 with
writes frozen and .100 shuffled. Turning hurt all 18. Single dark
dots scored .402 but cover less area. A fairer dark-centre rule pointing
along the darkest neighbouring pair scored .745, beating 15/18 learned
drawings. No superiority claim. The SVG path and requested commands
agree in the seed 11 replay. The camera input is held fixed.

### Losing the sign

Threshold the bent fish and first pillbug below 245. Score the rim on
both sides of a four-neighbour transition. Continuing 4,800 trials with
half edge examples gave fish Dice .540–.541 versus .361–.416 for equal
extra line practice. Pillbug .458–.472 versus .415–.463 by paired seed.
Old line scores fell to 521, 558, 555. Even the original seed 47
pillbug before continuation did better than its mixed successor.
[Seed 11 polarity check](../../escher/drawings/polarity.json) fell
448 to 254 when only the step polarity reversed. Across the 343 trials
requiring ink, none worked both ways. Offsets and noise are identical.
Jitter outside practice is sampled with the same distribution as other
exams. Contrast reversal preserves the boundary, not mean brightness.

### Same direction, different evidence

[Fresh draw 2121](../../escher/drawings/contrast.json). New schools from
birth use the same 5,400 practice examples in the same order within seed.
Separate outputs are taught explicitly. Each of four line directions
can win via a bar or either sign of an edge. All produce the same pen.
The other 257 blank or off-centre cases stay out of the paired counts.

| Seed | One response per direction | Three, shuffled within direction | Three, tied to the visual cue |
|---|---:|---:|---:|
| 11 | 0 | 2 | 245 |
| 29 | 0 | 0 | 323 |
| 47 | 34 | 85 | 298 |

Each cell counts both versions correct out of 343. No sign or bank
label enters the exam. A meaningful subdivision helped more than
random labels in this supervised school. The latter introduce conflicting
training targets. The split school also improved both silhouette rims
over the shared school at every seed. The two poses are exploratory.
Human legibility, other densities, feedback from the paper, more bodies,
self-discovered pen roles and drawing without a reference remain open.
The next useful test is whether the pupil can follow a continuous
contour without being carried across every blank pixel.
