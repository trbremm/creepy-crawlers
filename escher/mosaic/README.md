# Small contours

Run `python -m pandora.escher_mosaic fresh-mosaic` from the repository root.
Run `python -m unittest pandora.test_escher_mosaic` and
`python -m pandora.check_escher_mosaic` for the saved evidence and browser.
[Try the studio](../../docs/argiope/play.escher-mosaic.html) offline.
The preview shows the straight lesson above and corner lesson below.

The 5 by 5 sheets in cases.json are row-major. The worker receives only
pixels. The other keys are for evaluation. Label 0 means closed. Labels
1 through 4 give the missing side clockwise from the top. Never split the
trials at random. All seeds share the same inputs and each shape has
many damaged variants. The three bend_overlap records are archived but
excluded from scores for every arm.

Read scores.json as [exact whole sheet, correct family name]. Raw keeps
the damage, live uses the straight pupil, rule uses a horizontal or
vertical bridge, cut mutes pen motors, birth disables learning, bend
uses the larger pupil. Other combines corner and end. Results files
retain decisions in case order. Memory and bend files hold the frozen
weights and Mendel genes. A single tissue is reused across sites with
reset pulses. No site sees its neighbours' new marks until the next round.

The clean frame in case 0 needs no change. Case 2 loses a straight pixel,
case 1 loses a corner and case 261 defeats the corner pupil on a stepped
turn. Change a cell or feed the result back in. Extra steps and arbitrary
doodles lie outside the measured tests. Neither pupil can erase ink.
