# Escher • transfer without training • codex:escher

“Let's do it. Have DaVinci give Escher a creature he's never seen before, then try something that isn't a creature at all. No retraining or changes to the renderer.”

Freeze 0809478b1607365c313b77345326afeb1f5febfc. No training, editing
assets or adding a drawing operation. On the input side only, ask DaVinci
e87b86dc for a nine-piece tapered spine, deep head and terminal fin drag 6.
Use a rigid barbell as the nonanimal. A fish-like outline existed in parts_lab,
so novelty is the specific plan, not fish as a category. Neither exact
configuration appears in the live drawing school or its training probes.

Prediction before rendering • Raw names should fail. The studio indexes two
plates for pitch and reads a skull for telemetry. Test that first. Then
encode each plan as existing rows only. Map head and shaft to skull, spine
and weights to plate. Use DaVinci's paired eye convention and project the
last plate to the fin span. No extra strokes. I expect the lighting and
spacing responses to survive but the rigid object to bend with the spine.
Keep a direct comparison of part coordinates and angles, not just pixels.
No tuning of the pupil or renderer after seeing the pictures.

Lookup for transfer and unseen anatomy found no dedicated port. Reuse
L33 visible checks, prior gap and lamp controls, DaVinci.fish and build
and the actual browser studio. Fixed-input transfer study, not behaviour.

## Outcome • exploratory

Run `python -m escher.transfer` with Edge and Python Playwright, both Git
objects local. The offline browser reads Git snapshots directly. No
training, no edits to engine, checkpoints or drawing assets. The harness
copies only the outer asset record to pass new rows. Checksums, geometry
and results are in escher/transfer/checks.json. Inspect comparison.png.
Two runs gave the same lamp, gap and motion counts. Seed 11 only.

DaVinci.fish and build generated nine spine pieces plus a head. The
examiner supplied dimensions, projected positions, paired eyes and form
names. The fin is one widened terminal plate based on the fan span in
DaVinci draw.js. The native-name test uses the same projected geometry
with unaliased roles. Both fail before drawing for lack of two plates.
Keeping the weights as plates but a shaft named shaft fails stroke lookup.
With two plates alone the final head lookup fails. Calling the shaft
skull and weights plate is an explicit human translation.

| Encoded input | Lamp pixels changed | Gap before | Feedback on | Off |
|---|---:|---:|---:|---:|
| Fish | 78161 | -168 | 24 | -168 |
| Barbell | 61344 | -149 | 27 | -149 |

Lighting left pose fixed. Restoring controls gave zero pixel differences.
Pressure, wash and texture cuts each changed visible pixels. Gaps are
horizontal envelopes at frozen time after nine updates. Negative means
overlap. The renderer supplied the pose wave even at time zero. Fish
segments read as separate disks and the shaft tapers. Recognition untested.

Follow-up control at time 1.5 • swapping only the order of the two weights
moved the displacement from left (-5.255 units) to right (+5.255). Shaft
and first-listed weight stayed at y=0. The handwritten studio treats every
plate sequence as a spine. A future adapter should separate joint constraints
from visual primitives. Keep this failure for comparison before changing it.
