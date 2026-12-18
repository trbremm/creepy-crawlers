# DaVinci and Escher at a crossing

[Open the studio](../../docs/argiope/play.escher-wings.html#duet) in a checkout.
Near the bottom, swap A and B. Change texture alone. Compare timing to
the smoothest path and flip just the second crossing. The teal overlay
identifies the selected strand. Ink pressure drives line width. The
joints stay fixed. Display colors and line styling are supplied.

![Two crossing strands](proof.png)

[Swap strands](strands.png) · [Contour, material and texture](layers.png) · [Route comparisons](routes.png)

## Offline replay

From the repository root with Python, NumPy and Node with permissions
support. Use a fresh directory. The final commands exercise the bundled
seed 11 example using the site and browser dependencies.

    python -m pandora.artist_pair fresh-duet
    python -m pandora.duet fresh-duet
    python -m pandora.duet_cuts fresh-duet
    python -m pandora.duet_audit fresh-duet
    python -m unittest pandora.test_duet escher.test_ink_modes
    python -m pandora.duet_plate
    python -m pandora ship build
    python -m pandora.check_duet
    python -m pandora.duet_gallery

The first four commands write independent results to fresh-duet. The
plate generator writes escher/duet/plate.json from the deterministic
graph fixture. The site uses the committed 11-contacts.json. The browser
check compares both addresses and three single edits with 11-route.json.

## Division of work

Mendel validates a Voice mesh with two sensor addresses on z0, response
contacts on z4 and two signed output sites on z6. Independent pulses
reset the elastic state. A normalized local error update trains two
outputs on unit impulses at three width ratios. Only learned matrices
survive between processes. The network-disabled Node exam receives the
board and frozen contacts. No teacher or graph truth enters that module.
Seeds 11, 29 and 47 repeat the same graph histories.

The first interpolation used polynomial weights on learned amplitudes.
It approximately matched the independent transform. The improved version
interpolates squared contact strengths between the 1:1 and 1:2 endpoints,
restores polarity and normalizes rows. The third 3:4 matrix is only needed
for the amplitude control. Width fractions, interpolation, normalization,
the mirror seam and recursive scheduling are supplied. Power interpolation
encodes a strong prior about the Haar basis. The tissue learns the endpoint
responses. It did not discover the transform. See [contacts](contacts.json)
for amplitude (live), power and cuts. A wrong equal-width transform also
round-trips almost perfectly. Grading compares actual coefficients.

DaVinci's [graph reader](../../davinci/ink_graph.py) traces chains of
cycles in a shuffled undirected edge list from two pins. A selected
incoming edge anchors the strand. Degree-two runs determine two lanes
between successive joins. The smoothest transition minimizes the sum
of turn costs for both lanes. The costs separate at each join. The
graph reader receives no times. Its shutter addresses select two samples
on each side. Escher sends back one relative ordering bit using the signs
of two learned differences. A tie yields no route. A direct timing
comparison tied the tissue. We assume each stroke completes before the
other starts. Reversing all clocks preserves the pairing.

DaVinci emits an artist-render-v1 recipe with ordered interior vertex
IDs and three gains. This is a drawing instruction, separate from the
developmental genome. Escher applies a signed transform to two ordered
signals. Contour adjusts short-scale displacement, material adjusts
mean pressure over the entire selected strand and texture adjusts
short-scale pressure. Short means support at most four sites. The numeric
reference is NumPy on independently labeled paths. Untouched sites
must match exactly. Rendered values tolerate 1e-10 absolute error.

## What breaks

[Routes](duet.json) cover every pairing on one through five crossings.
The ordered field counts successful edits after sorting IDs, a deliberately
wrong order. [Cuts](cuts.json) evaluate route recovery and, separately,
the numeric edit on an intact address. Correct routing alone cannot
certify rendering. Test unknown topology, interleaved pens, noise,
density and overlap before making a general transfer claim.

[Audit](audit.json) covers four generated histories at each of 8, 16 and
32 crossings per seed. The assay flips one local bit at a time. Compare
cumulative graph parity with the order at independent midpoints. A
mismatch permits bisection under the single fault assumption. Spare
sensor outputs were batched in advance. Counts measure logical reads.
No timing or compute gain was measured. Two wrong local bits can cancel.
The audit missed all twelve first-and-last double faults per seed.
The graph algorithm and the diagnostic are supplied offline tools.
