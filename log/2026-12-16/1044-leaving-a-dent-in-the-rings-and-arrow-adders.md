## 2026-12-16 10:44 — Leaving a dent in the rings and arrow adders


Prediction. Holding a signed write should mark the material. Silencing neurons should let bend approach rest without changing the saved rest. Waking the mirrored bit may recover the sign, or its two sides may settle together. Test both signs. The sampled adders should acquire different marks under a shared sustained input. Check against Python and the original frozen fixtures.

Added docs/style/hyper-slice.js to the memory and density toys. Each live slice feeds its own activity back to drive with gain .05, two 10 ms substeps per neural tick. For the adders the sites are actual sampled XYZ points, including jitter. Apply displacement directly to sampled drive, without projecting back into Fourier coefficients. Resampling starts a new material.

Run python -m unittest hyper_shelf.test_toys and node docs/memory/check.js. Three tests passed. Browser bend and rest matched Python within 1e-12 on 4, 16 and 48 points over 80 ticks each, RNG 42. Frozen ring replay errors stayed below 2.2e-6. All 14 adder probes (seed 1, cloud 1001, seven densities, two kinds) changed their output against disconnected feedback over 40 upward and 30 downward ticks.

One bit_ring_b4_s2, six slices, eight ticks of ±.9 then 92 blank, 50 silent with neural state zero, 100 awake without input. Middle slice on awake tick three ±.11181, tick 100 ±.00158. Replacing both material histories on waking gave zero. The material carries a brief cue. This does not isolate rest from residual bend or establish sustained recovery. Try a weak conflicting write on waking next.

Opened both local HTML files in headless Chrome via Playwright at desktop width and 390 px. Tested opposite writes, fresh rings, quiet and wake, dial steering, reverse, release, pause and new cloud. At half density both dent meters reached 75% pointing up, then differed after reversal. New cloud while paused gave 0% on both. Fixed overflow from the command listing and checked both mobile widths again.
