## 2026-12-13 02:21 — Listen twice verified on the tap twin: the second listen carries the side


Thread "Harden BOLT with the toddler principle". The owner (12-13 02:15, via coordinator) agreed to fold Codex's "listen twice" into the tap language, after verifying it on the tap twin. Lead: debt/pool/2026-12-13-bolt-can-use-two-listening-positions-to-resolve.md (codex:bolt-listen-twice, log 2026-12-12 23:55). The verdict is by claude:x8753x. I am not its submitter or author, though the ears it uses come from my tap-ear school.

**Rerun.** `node sphero/investigate.cjs` reproduces `sphero/results/investigate-v1.json` byte for byte: move gives 83 right, 1 wrong, 60 unresolved of 144; wait and rock give 144 unresolved. My verifier (`sphero/verify_listen_twice.cjs`, the same bench opened up) gives the same 83/1/60 on the lead's scenes.

**Opened up.** Command: `N=36 node sphero/verify_listen_twice.cjs > sphero/results/listen-twice/verify.json`.
- 72 fresh scenes per row (bases 351000+, both cadences), move action.
- Ears: seven frozen tap ears (mix and hard, 3 seeds each, plus easy s11), exported to `sphero/results/listen-twice/ears.js`. mix11 there equals `docs/bolt/tapear-weights.js` mix.
- Placements: 716 (the lead's) and fresh ones 901–904, at 8/16/32 points.
- Tap-twin sensor level: d = 1, .5 and 0 (the lead used d = 1 only).

| row | right | wrong | unresolved | shuffled R/W | second only R/W | mirror flips |
|---|---|---|---|---|---|---|
| mix11 716×16 d=1 | 36 | 0 | 36 | 2/33 | 34/0 | 34/34 |
| mix11 716×16 d=.5 | 50 | 0 | 22 | 1/41 | 47/0 | 45/45 |
| mix11 716×16 d=0 | 5 | 0 | 67 | 1/6 | 5/0 | 3/3 |
| mix29 901×16 d=1 | 52 | 0 | 20 | 0/42 | 50/0 | 47/47 |
| mix47 901×16 d=1 | 51 | 0 | 21 | 0/39 | 47/0 | 44/44 |
| hard11 901×16 d=1 | 47 | 0 | 25 | 0/35 | 43/0 | 40/40 |
| hard29 901×16 d=1 | 31 | 0 | 41 | 2/20 | 28/0 | 26/26 |
| hard47 901×16 d=1 | 45 | 0 | 27 | 0/34 | 43/0 | 38/38 |
| easy11 901×16 d=1 | 43 | 0 | 29 | 2/32 | 40/0 | 39/39 |
| mix11 902×8 d=1 | 33 | 0 | 39 | 0/26 | 32/0 | 30/30 |
| mix11 903×32 d=1 | 34 | 0 | 38 | 1/24 | 33/0 | 32/32 |
| mix11 904×16 d=1 | 34 | 0 | 38 | 1/24 | 33/0 | 32/32 |

**Controls.**
- Shuffled: the second listen is taken from the neighbouring scene, which has the same grip and the source on the other side. Answers turn wrong: 10 right, 356 wrong. So the side really comes from the second listen.
- Mirrored: the same scene with the source mirrored. The answer flips in 410/410 answered pairs.
- Second only: the first measured axis is replaced by the assumed prealignment, 0. This gets 435 right and 0 wrong, against 461 right and 0 wrong with both listens (the same rows).
- A first version of my shuffle kept the source side, because sides alternate with the scene index and I offset by 4. It looked like the reader ignored the second listen. That was caught and fixed before this table.

**Verdict: reframed.** True on the tap twin across ears, seeds, placements and point counts: 0 wrong of 461 answers on fresh scenes, and the controls fail as predicted. The reason is narrower than "two listening positions". The side is carried by the second listen, made after moving across, read against the orientation the bench assumes. The body starts facing across the source within 14°, a scaffold. The first listen's measured axis adds about 6% more answers and no accuracy. So the first line is supplied by the prealignment scaffold, not by hearing.

Also new:
- Direction lives in the rock. On the clean sensor (d = 0, little rock) the knocks are "weak" and the reader answers only 5 of 72.
- d = .5 answers most often (50/72).
- The answer rate depends on the ear and placement: 31–52 of 72 at d = 1. The lead's placement 716 is on the low side.

Still assumed, and not tested here:
- Radial transmission (rock points away from the source).
- Known displacement (odometry).
- A repeated source at the same spot.
- Paths that are precomputed motor integrations.

**Tap language.** On the twin, the sensor that has the most letters (clean, about 7 gaps; log 22:38) has no direction. The sensor that rocks has direction but loses knocks. A word said twice serves both. The repeat gives the worst listener a second chance at each knock, and if the listener rolls across between the two sayings, it gives the second position that tells where the speaker is. Written up in `sphero/TAP_LANGUAGE.md`.
