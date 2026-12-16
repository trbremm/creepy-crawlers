# Resonant Volume

Open **index.html** directly. No server, packages or network needed. Drag the ring centre or Shift-drag the red probe. Reset restores the measured geometry. Turn feedback on from reset, wait for the counter to stop, then select eight sheets. The field looks almost still even as the counter unwinds. Try reversing the sampling order. Pause to compare lenses at fixed phase.

The strip plots the last 200 renders, clipped outside ±1. The counter shows unwrapped phase. Speed is in simulated cycles per second. Slow frames advance at most 0.1 s, with Euler substeps at most 1/120 s. Paper is zero. Colour saturates and fine mode uses reduced contrast. The image is for exploration. Use the scripts for measurements.

## Run locally

Node 22, no dependencies. From this directory run

    node sweep.js
    node probe.js
    node test.js
    node browser-test.js

The last command uses installed Windows Edge, or pass a Chromium executable path. It starts an isolated headless profile under ignored work/ and reads its test title over loopback. Alternatively open index.html#test and look for PANEL PASS in the tab title. The check dispatches synthetic events on real controls, including pointer events. It does not assess appearance or physical input latency.

See NOTEBOOK.md for predictions and results. sweep.json contains uniformly spaced phase samples starting at zero, excluding the endpoint. probe.json includes loop traces [seconds, unwrapped cycles, reading used before gain] every 0.1 s, normalized Fourier magnitudes and aperture means. Everything is deterministic. No random seed. Initial phase zero, centre and probe (0.13, −0.09), square [−1,1]² with y down, midpoint pixels, no wrapping at the aperture boundary. Samples displaced outside are evaluated analytically.

## What is in a sheet?

All phases below are in cycles. C means cosine of 2π times its argument. With radius r from the movable centre, the radial carriers are C(12r) and C(13.8r + t). The grid pairs each axis of 12(x,y) with its counterpart after rotation through the twist. For each pair p and p+q, fine mode uses

    2 C(p) C(p+q) = C(q) + C(2p+q).

Difference mode keeps just C(q). Average the two grid channels to get G. Call the ring channel R. Pairing axes explicitly omits cross-axis terms of a product of two complete square gratings. The ideal beats are selected **before** warping. Nonlinear sampling can mix fast terms back down, so a blurred fine image need not equal the beat model. Uniform mode sets radial mismatch to zero.

    overlay    R(x,y,t) G(x,y)
    RG         R(x,y,t) G(x + a R(x,y,t), y)
    GR         G(x,y) R(x + a G(x,y), y, t)

Default a = 0.18 and twist = 9°. Shifts are horizontal, deliberately breaking rotational symmetry. Depth is a stack of phase offsets z/8 with no neighbour coupling. A single sheet sees one phase. The stack probe averages a fixed location over sheets. Feedback changes the common stimulus via dt_phase/dt_seconds = 0.2 + gain × probe, with gain zero or one. There is no propagating medium or evidence here of distant synchronization.

## Boundary study

Run node boundaries.js and node return.js to reproduce the receiver and spring-chain measurements. Run node boundary-view.js to build outputs/Boundaries.html and node browser-test.js --boundaries for the viewer check. The new viewer replays measured traces. The original instrument still uses independent sheets. See sections 5 and 6 of NOTEBOOK.md.
