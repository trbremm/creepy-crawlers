# Ink modes

A numerical reference for an eventual volume lesson. Start with the
[ordered pen experiment](../time/README.md). Nothing here selects a live action.

## Replay

From the repository root with Python and NumPy run

    python -m escher.ink_modes fresh-modes
    python -m unittest escher.test_ink_modes

For your own data use

    python -m escher.ink_modes fresh-modes --input samples.json

Supply a rectangular JSON array of finite intensities in row, column order.
For motion supply an array of frames in tick, row, column order. To study
when ink arrived, supply newly deposited ink per frame. Differencing
cumulative frames is appropriate for additive ink. Clipped images lose
overlapping deposits. A still image provides spatial modes only.

Load the saved coefficients with

    import json
    from pathlib import Path
    from escher.ink_modes import decode
    film = decode(json.loads(Path("fresh-modes/modes.json").read_bytes()))

## What is a mode?

The weighted Haar transform splits each axis recursively. A split stores
the block's total divided by the square root of its size, and a signed
contrast between the two halves. Unequal halves use their actual lengths.
Slot zero spans the full axis. Every other slot is the index of a split.
The Python function blocks returns (start, split, end), end excluded.
Three such addresses identify a product of spatial and temporal patterns.
The coefficient controls its amplitude. Squaring gives its contribution
to the sum of squares. Signs are essential for reconstruction.

[Sample](sample.json) stores shape, axes and nonzero rows (t, y, x, value).
The source is shape (5,3,2), choices (0,1,0), tightly cropped with y shifted
by one. All eight journeys share the same temporal average. The full
signed differences separate all eight. Multiply temporal slot zero by
sqrt(number of frames) to recover the spatial modes of total exposure.

Try zeroing coefficient (8,1,8) in a copy. Subtract the decoded films.
Only ticks 7-8, rows 0-2 and columns 7-8 can change. Total exposure at
each pixel remains fixed. This is a linear intervention. The altered field
may have negative values and does not have to be a physically legal pen.

## A second decomposition for known interventions

A single drawing cannot tell us which choice caused a mark. With eight
controlled trials, assign each switch a sign (+ for 0 and - for 1).
Multiply the movement array by a product of selected signs and average
over all eight trials. These are Walsh contrasts. Sum them with the same
signs for the inverse. The [scores](scores.json) give squared norms in
mask order 0, C, B, BC, A, AC, AB, ABC. Interaction is the fraction of
nonconstant power in masks with two or more switches.

Use either consecutive (dx,dy) on one clock or six arrays of step vectors
starting at the observed joins. Local arrays have 22 slots. The fixture
has no pauses, so trailing zeroes are unambiguous. Concatenate active
steps and integrate from the origin. This assumes known joins and traversal
order. It does not infer a body plan from an arbitrary image.

Separate prediction test. Use only 000 and the three single flips to
predict each double and triple flip by adding their changes to 000.
Require every position at every tick. Over 27 length combinations the
global clock gave 0/108 and the joint clock 108/108. A controls B through
XOR in the coupled panel. Its joint result was 54/108. The power of B
moved to AB. Its share varies by geometry. The simultaneous switches
enter the descriptive contrasts and scoring only, never the predictor.

## First target for tissue

[Contact trials](contacts.json) give 35 deterministic calibration pairs.
Each contact receives a normalized subtotal u or v, with block sizes m
and n defined by the wiring. Set a = sqrt(m/(m+n)), b = sqrt(n/(m+n)).
Two outputs are a*u + b*v and b*u - a*v. The same operation decodes them.
For example (1,0) and (0,1) under equal widths both yield a pooled signal
of 0.707107. Their differences have opposite signs.

First test a trained local pair in both directions. Exchange contacts
and widths, check the sign and total energy, then cut the difference.
Withhold new signed amplitudes and odd sizes from practice. Require
recovery after restart without the hive before cascading through space
and time. Keep these files outside the future live sensor-to-action loop.
