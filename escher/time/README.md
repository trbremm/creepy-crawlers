# A drawing has a clock

[Open the wing studio](../../docs/argiope/play.escher-wings.html) from a checkout.
Scroll to **One drawing, eight journeys**. At tick 18 change the first
stroke. Below the paper, time runs diagonally down the page. Every step
leaves a point in (x, y, t). Teal runs outward and rust returns.
Select Low and Equal first two. Switch from Distant joints to All joints
to resolve the tie. Play or scrub the path.

![One journey in two views](journey.png)

[Still at tick 18](proof.png). The browser check packages all 75 canvas frames as an animated PNG.

## Offline replay

From the repository root with Python and Node supporting permissions,
run these in order. The last two use the committed evidence and the
project's site and browser dependencies.

    python -m pandora.escher_time fresh-time
    python -m pandora.escher_recover fresh-time
    python -m pandora.escher_strobe fresh-time
    python -m pandora ship build
    python -m pandora.check_escher_time

## Which part did what?

DaVinci's role here is the earlier wing axis pupil. Its frozen contacts
choose an edge from the surviving support at each fork. Escher reuses
the mark pupil to read binary ink and gate pen contact. A fresh Mendel
retina learns a smaller job, comparing two group sizes from 1 to 8. Its
two motor choices retain the current shutter or favor the challenger.
The school contains 64 integer pairs, no drawings. Seeds 11, 29 and 47
repeat the same problems. Only comparisons are memoized within a shape.

The bench supplies three loops, both edge lengths, a fixed-speed pen,
a choice of two directions at each loop, and a queryable film. The pen
returns along the other edge. Eight paths have the same final pixel set.
The model generates and runs these alternatives. A question asks if a
joint already had ink at a given tick. Questions can go backward in time
because the film is recorded. The next question depends on that one bit.
The evaluation process creates the film and expected coordinates with
independent code. No target order enters the search routine.

Candidate enumeration, propagation of hypothetical answers, group
sizes, choice of objective, step geometry and display are supplied
algorithms. The comparator runs through Voice and the Escher readout.
The recursion lives outside that tissue. Arithmetic comparison tied it.
These trials test the active vision interface. They do not demonstrate
that the volume learned to invent paths, search, infer unknown geometry,
or recover arbitrary movements from a still picture.

## Read the records

Each case lists three heights and eight outward orders in binary order,
000 to 111. Zero is low. Cases use the Cartesian product of 2, 3 and 5.
The separate strobe panel uses 4, 6 and 7. A probe records joint j,
tick t, reply got, projected loss and the number of paths left. A null
direction means unresolved. Credit requires exactly reproducing the
entire sequence of coordinates. A fixed schedule earns credit only
for a unique signature. Every distinct triple of available question
columns was tested per shape. Multiple times giving identical responses
are redundant.

* [Primary](scores.json) compares three adaptive questions with fixed
  schedules, first joint alone, tip alone, the motor cut and an arithmetic
  rule. Future minimizes the largest group remaining at the leaves.
  One minimizes that size for the next question. Nearest breaks those
  one-step ties from the root. Blind removes the first joint.
* [Recovery](recover.json) changes loss to total unresolved journeys at
  the leaves. An equal time to the second joint can erase the order of
  the first two strokes. The ceiling counts singleton signatures from
  all available distant frames. Three selected glimpses can leave four
  plausible paths even when all distant frames would leave two.
* [Slow shutter](strobe.json) opens every five ticks on unseen heights.
  The adaptive methods tied. Flat in the primary panel supplies the final
  frame at every tick. Fast advances the answers two ticks without changing
  the internal clock. Both controls can produce confident false paths.
  The studio shows synchronized trials only.

The scripts save learned contacts and traces by seed. The exam starts
in a separate restricted process with network entry points disabled.
The first jobs are repeated in a fresh process. This is a lead.
