## 2026-12-12 16:18 — The BOLT ear follows its contacts


[Prediction](1613-prediction-for-a-shape-driven-bolt-ear.md) · [Play](https://trbremm.github.io/creepy-crawlers/bolt/taps.html) · [Geometric part](../../docs/bolt/helix.js)

Base 6212bec6. Plant a thumper near the upper left and switch the steering ear. In Chrome one placement gave 3 cm with the spiral, 77 cm straight, 183 cm with one reflection and 3 cm again with two. The diagram shows rail loads and the moment actually used by the receiver. The worm uses this short ear. The 24 longer channels and the harmonic comparison are diagnostic.

## What supplies the operation

A delay holds the newest signed real sample at age zero and moves each previous value one cell down the axis per tick. The sleeve has a pin at each age. Its pitch sets how far around the cylinder each successive pin lands. The builder uses trigonometry to lay out the cylinder and sleeve. A contact forms within half the neighboring rail spacing. The runtime sees the resulting graph. Each rail sums whatever ages touch it. The common output is twice the first spatial moment of those loads divided by the number of taps. The positive y component corresponds to positive angular advance with age.

The short ear has five rails and rises five cells per turn. The diagnostic sleeves rise 50/k cells per turn over a shared 50-sample delay, k from 1 to 24. Clock rate 50 Hz. The spectrum trades the previous recursive update for a spatial reduction on demand. Delay history is shared, but the shapes, connection indices and scratch space cost memory. No speed or energy advantage claimed. A different pitch changes the graph. The abstract delay chain alone does not select frequency. This is a geometric implementation of the same Fourier projection.

Candidate harmonic rings share an origin and phase zero. A smaller ring connects when all its marks coincide with marks on the larger one. The overlap fraction gives the coupling. These 60 inclusions replace the prime list. The additive amplitude model and the decision to subtract in increasing order are designed. Opposing phases and hidden fundamentals still break the model. The geometric operation replaces wiring, not the interpretation of a residual.

## Evidence

Run from the root with Node. The browser has no import of the previous rotation cell. It lives in sphero/reference-winding.cjs for tests only.

- node sphero/check-helix.cjs compares 10,000 five-sample outputs with worst complex error below 6e-16. Straight wiring cancels a complete 10 Hz cosine. Mirroring conjugates the output while keeping strength. Two reflections restore the wiring. Mirroring the housing swaps the physical rail IDs but restores the world vector within floating point tolerance. A displaced pin cuts one impulse age. Travel 49% along the chord to a neighboring rail retains the contact, 51% changes it. Tested on 5 and 50 rails. Exact midpoint ties are outside the contact contract.
- node sphero/check-harmonics.cjs compares all 24 outputs to the old chains for 10,000 ticks with maximum error below 1.3e-14. All 276 matched templates invert. node sphero/check-winding.cjs checks the analytical reference and verifies that attaching the diagnostic bank preserves stops.
- node sphero/check-thumper.cjs and node sphero/check-taps.cjs repeat the navigation and rhythm controls. node sphero/check-helix.cjs adds 20 fresh directions with varying radii and starting phases, equal loudness, adaptive tuning, 13 rounds and a pitch change at 17 seconds. Endpoint within 15 cm gave 20/20 spiral, 1/20 straight, 0/20 mirrored and 20/20 double reflection. The straight case can turn a small residual into an unstable phase. An arrival alone cannot establish hearing.
- A separate paired run loaded the three browser modules winding, harmonics and thumper from git show 6212bec6:docs/bolt/ in an isolated Node VM. On the same 20 sources with diagnostics on, all 654 stop records matched, with accumulated phase differences under 4.1e-14 cycles.

No training. The wiring builder, pitch, radius, exact sampling, common moment, Doppler phase difference, adaptive tuner, synthetic medium, own pose and exploratory servo remain designed. Exposure to physical motion and noisy hardware remains untested.
