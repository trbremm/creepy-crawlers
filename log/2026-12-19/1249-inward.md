# Growing into a controller from both edges. Lab 394

Prediction from 5bbada9bb. Lookup and Librarian lead to 1901 Ink Critters.
Oppenheimer and #368 motivate testing which new connections actually
change a decision. Keep Quill as the working primitive. Add branches from
sensation and motor copy. Only a completed pair can grow a deeper return.
Compare equal-budget growth starting centrally, the unchanged primitive
and disconnected new return. Test altered histories, cold restart and
arena meals, deaths and brief decisions. No claim for a purely grown body.

Use 11,23,37 for development. Frozen comparison on 71,83,97,109,127,139
for 1000 steps per start. For Kraken require an effect beyond central
growth and the cut in fresh starts, more meals than both without more
total deaths than either or Quill. An isolated morphological difference
alone is insufficient. Report per-start reversals too.

Development lock. The initial prototype with 36 slots and growth every
four ticks changed 13 of 320 probe choices but filled only 14 slots
versus 36 centrally. Freeze a smaller budget of 12, one every 12 ticks
with deterministic ties even at zero activity, same for all growth
conditions. The synthetic probe now changes 11 choices and exactly
replays 247 after a restart. First arena (11) has 15,9,13 meals for
inward, central and Quill respectively. No further tuning.

Transfer decision. Fresh arenas gave Inward 59 meals and 2 deaths,
center 67 and 3, Quill and its cut 68 and 5. The replacement criterion
failed. Retain the incumbent. The owner asked for transfer on interesting
results. The observed loss of meals alongside fewer deaths motivates
a separate experimental Kraken option without promoting either brain.

Prediction before transfer. Lookup L231 and the Kraken curiosity trial
suggest a free body, jet off, angular offsets and restart. Reuse the
same growth constants on eight lobes. Read mean absolute joint angle
and a copy of peak absolute torque, return the grown difference to
angular receptors. Expect changed arm drive and late displacement.
Compare travel, work, minimum energy and meals against the unmodified
curiosity parent, a return cut and center growth. Six offsets, 800 ticks.
A change of trajectory alone is not evidence of better swimming.

## Development and mechanism

A primitive Quill controller still selects skills through 22 trained
EffortCell fields. Its read plane seeds the middle of each new lane.
A scaled stimulus and a copy of the preceding dispatch with its
outcome trace seed opposite ends. Occupied sites relax toward their
upstream neighbor with a weaker return from downstream. Activity at
tips competes across ports for a single new conducting cell every
12 decisions. On ties the first port and path in genome order win.
Both arms of a lane must join before it can extend another two cells
in depth. The middle and difference of deeper traces change the drive
input back into Quill. Center out reverses the order of growth along
the same two arms. The extension is an explicit local recurrence with
a supplied geometry, global resource competition and contact rule.
It can choose growth sites through activity but cannot invent ports.
No explicit Voronoi labels. No claim of learned anatomy from scratch.

Supply unchanged sensor preprocessing, availability, memory, motor
skills, body reflexes and initial selector. Additional cells vary with
experience. Saved state after tick 73 reproduced 247 decisions and
all fields. Opposite wall histories changed the sequence of sites.
Cutting only the two deeper positions after development altered scores
on 239/240 later ticks, flipping three choices. Silencing all new
returns matched Quill on 320/320. These are isolated probes.

Development totals for 11,23,37 were Inward 38 meals and two deaths,
center 30 and two, Quill 44 and three. The large loss on 23 remained.
The first 36-cell test concerned only the probe, before arena tests.
In the fresh live arena, 8 bodies per start, 1000 ticks, same initial
positions per comparison, the simulated movements determine later
sensation. Random draws may diverge. Rendering and practice are paused.
Existing volume-only species bypass this selector. A meal counts an
increment of eaten or caches according to the original arena harness.

    Start    Inward     Center out     Quill = return cut
              food/deaths
     71       8/0           5/0            6/0
     83      10/1           7/1            9/2
     97       7/0          11/0            8/1
    109      14/0          17/0           15/1
    127       9/0          12/1           17/0
    139      11/1          15/1           13/1

Inward 526 changes, 89 brief (at most five ticks), 67 complete paths
and 107 deep cells across the final bodies. Center 517,47,69,84.
Quill 591 changes and 70 brief. Cutting the new return reproduced all
Quill counts on all nine starts. Six starts cannot establish safety.
No general benefit or arena skill qualification. Both default selectors
remain unchanged. Try Inward, Center out and Reset traces on the page.
The branch display shows up to three lanes, prioritizing the current
choice. Solid links conduct. The two lower sites are the deeper layer.

## Transfer limits

Kraken uses eight simultaneously active lobes. In the first browser
test both directions exhausted 12 slots without a completed path.
Preserve that card with --small. The second card gives both directions
36 cells, every four ticks, keeping the same 144-tick window. This
changes both capacity and spacing. There is no independent estimate
of their effects. Keep the same competition, propagation and join.
The sensory terminal uses mean absolute joint angle capped at .5.
The motor terminal receives peak absolute previous torque intent.
The center sees mean absolute angular-cell activation. The difference
between returned and original sensory activity modulates angular input
before the old lobe network and its trained readout. The test uses
arms only in the actual simulated water. The browser remains on the
existing Curiosity gland until Inward growth or Center out is chosen.

## Kraken observations

Mean over six food rotations, 800 MuJoCo control ticks each. Net is
displacement from start. Late is displacement from tick 400. Work sums
the simulator effort. These measures are not path length or speed.

    Arm              Net       Late       Effort    Minimum reserve
    Parent           .125187   .008185    1981.50   .697295
    Inward 36        .124566   .009056    1984.31   .697098
    Center out 36    .123954   .009667    1979.80   .697414

Zero meals throughout. No 12-cell variant joined a single pair or
changed the results. At 36 cells five arms joined in each live
condition for every layout. Inward improved late displacement over
parent on four layouts, central on all six. Net displacement fell.
The cut reproduced all parent metrics for both budgets. At angle
zero a cold replay from tick 73 to 161 reproduced the full snapshot
including the growing fields. No inference of purposeful swimming.

## Replay

From repository root, use a fresh directory for Pandora output.

    python -B -m pandora grow "Grow Ink Critters inward" --body InkCritters --test ink_inward --out NEW
    python -B -m pandora verify NEW
    python -B -m unittest pandora.test_ink_inward pandora.test_anatomy.Anatomy.test_inventory
    python -B -m argiope.inward_trial
    python -B -m argiope.inward_trial 71 83 97 109 127 139
    python -B -m pandora.inward_swim --small
    python -B -m pandora.inward_swim
    python -B -m argiope.inward_scores

Records in results/2026-12-19/1249-*.jsonl. Development and three
pairs indexed by first seed, swim for 12, swim36 for 36. Requires
Node, Python, local Chrome and Playwright. The browser trials ran
offline. The old Quill Pandora verification passed before and after.
Opening on desktop and phone layouts, changing the selector and
resetting the watched bug worked. In the Kraken browser both budgets
were checked, with rebirth and the return to Curiosity. No change
to the public deployment. The owner can run python -m http.server
48394 --bind 127.0.0.1 --directory docs and visit /critters/?brain=edge
or /kraken/?brain=edge on that local server. The first toy also works
directly from its local file. Full-site dependencies required expanding
the sparse tree. Inventory initially missed the swim bench and passed
after registration. Codex designed the recurrence and integration,
performed the trials and scored them. The hive has no runtime vote.
This is a live hybrid experiment, not an independent qualification.
Next compare growth tempo at fixed capacity and stop feeding a joined
path to isolate which direction changes safety during an approach.
