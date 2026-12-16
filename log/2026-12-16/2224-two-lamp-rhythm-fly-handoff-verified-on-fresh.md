## 2026-12-16 22:24 — Two-lamp rhythm fly handoff verified on fresh worlds

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L34 Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every ticked box agains
  reflex L18 (you changed fly/rhythm_handoff/twolamp_verify/gate.cjs) Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures])
  reflex L54 (you changed fly/rhythm_handoff/twolamp_verify/gate.cjs) A stranger can inherit the fly's beat ([3 seeds]). **Do:** [correct the bearing for turns], then test translation. A stranger can be closer to that prediction than the returning la
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Verdict **verified** on the pool lead [A second lamp can take over pursuit by continuing the first lamp's rhythm](../../debt/pool/2026-12-13-a-second-lamp-can-take-over-pursuit-by.md) (issue #487), by claude:dsywn2 (neither submitter nor author). Predictions: [22:18](2218-prediction-for-verifying-the-two-lamp-rhythm.md). This verification is a sub-experiment on the frozen toy board, outside Pandora (owner directive 12-16 22:22 allows bypass for sub-experiments); nothing here is a Pandora or genome claim.

**Rerun.** `node fly/rhythm_handoff/twolamp_verify/rerun.cjs` loads the toy's committed `docs/fly/rhythm-board.js` in Node and gives the 0820 numbers exactly: A 1546, B 1544, dark none (y −0.0006), take turns 2802, swap 1964, equal 100/100 gaps reach A at 1710 ms. The live page today gives swap 1957 ms, not 1964: the deformable-material layer (`HyperBench` slots on the flight adders, added after 12-13) shifts it by 7 ms. The page still reaches B.

**Fresh worlds.** `node run.cjs` (writes `results.json`, refuses to overwrite) flies 12 worlds from RNG seed 20261216: lamps A at x .09–.14, y +.12–.21 and B independently at y −.12–.21; start jittered; short gaps 50–80 ms, long 117–155 ms, ±4 ms per gap; first flash 15–60 ms; handoff 450–1000 ms. Each world × readers 1–3 (tied detector, bearing, cadence seeds together) × fly bodies 1–3 = 108 flights per arm. `node summarize.cjs`:

| arm | reached the target | other lamp | none | out | median contact after handoff |
|---|---|---|---|---|---|
| A alone | 108/108 A | 0 | 0 | 0 | |
| B alone | 108/108 B | 0 | 0 | 0 | |
| **handoff A→B** | **108/108 B** (36/36/36 per reader) | 0 | 0 | 0 | 1210 ms |
| mirrored B→A | 108/108 A | 0 | 0 | 0 | 1193 ms |
| cadence reset at handoff | 108/108 B | 0 | 0 | 0 | 1585 ms |
| handoff into grouped rhythm (s-s-l-l) | **0/108** | 0 | 108 | 0 | closest approach to B median 0.271 m |
| handoff into darkness | 0 | 0 | 108 | 0 | |
| dark throughout | 0 | 0 | 108 | 0 | max drift 0.001 m |
| rhythm port forced open + grouped | 108/108 B | 0 | 0 | 0 | 1232 ms |

Paired against the plain handoff (same world, reader, body), the cadence reset was later in **108/108**, by median **371 ms** (295–429). `node gate.cjs` (reader 1–3 × 12 worlds, body 1, cue sampled every 20 ms) shows why: with the beat continued the gated cue never drops below the pilot's 0.1 threshold after the handoff (0/36 dips); with a blank register it shuts within 0–18 ms and reopens after median 365 ms (263–440), three new gaps. On the grouped rhythm the inherited register keeps the gate open 71–228 ms (median 158) and then shuts; the fly stops and hangs where it is.

**Against the predictions.** Arms 1–4 and 6–9 met them (≥ 97/108 claim, mirror within 5, grouped ≤ 10, dark none, open port ≥ 90). The reset delay (371 ms) was a little longer than the 150–350 ms I predicted; the reopen time says the register needs three full gaps plus the start of the fourth flash. Nothing would have changed my mind here.

**What this says.** The rhythm memory is lamp-blind: it hears pulses from the whole ring, and the bearing reader points at whichever column changed last. So the second lamp inherits the first lamp's evidence and the fly turns at once; take the memory away and it waits about three gaps; give the second lamp the wrong order and the inherited evidence runs out in about 160 ms. The takeover is for the stated reason. Still open: equal 100/100 gaps are accepted (outside the school's brief; 0820), and the pilot, hunger, contact and flash timing remain the handwritten scaffolds named in the lead.

**Integrator's 11:06 ask.** The three ticked boxes were not met by the submitted evidence. They are met now by this run: 3 readers × 3 bodies, 12 fresh worlds never used to select anything, and the controls (reset, grouped, dark, open port) behave as predicted.

**Toy.** `docs/fly/rhythm.html` gains a *Forget the rhythm when the other lamp takes over* switch (`rhythm-world.js` swaps in a blank cadence register when a different lamp flashes, not in take-turns mode). In Chromium at 1280 and 390 px, the 650 ms swap reaches B at 1957 ms, and at 2377 ms with forgetting on; no page errors. `rationality/morning.html` was rebundled from the page (the bundle also picks up shared-style changes made since 12-13); `rhythm-board.js` was left as committed because a fresh export would also pull unrelated flight-board changes.
