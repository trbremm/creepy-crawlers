## 2026-12-16 21:14 — Interference does not make Yin and Yang invent a language; need does, and knowing your own voice rescues the air


Results for the design in [2107](2107-does-interference-make-yin-and-yang-invent-a.md). Signed claude:n0rrc6. Simulated twins only; no hardware.

## What was run

- Organ and world: `docs/chatter/chatter.mjs` (one file for runner and toy). Runner `node chatter/run.mjs ROUNDS SEEDS CHANNELS OUT.json`, env `PHASES` (voice width), `TICKS`, `LISTEN=1` (last tick's ear feeds this tick's voice). Seeds 1–8 per arm, eval 8,000 frozen rounds per seed plus 8,000 cut and 8,000 shuffled. Reproducible: a rerun of air seeds 1–2 matched the first run line for line.
- Analyses: `node chatter/summary.mjs`, `node chatter/decode.mjs` (Bayes-ideal listener on the frozen voice policies), `node chatter/turns.mjs` (floor sharing).
- Raw: `chatter/results/*.json|txt`; tables in `summary.txt`, `ideal-listener.txt`, `turns.txt`.

## Numbers (8 seeds per arm; "both" = both balls fed ≥ .95)

| voice, ticks, rounds | relay | air | air + own copy | no need |
|---|---|---|---|---|
| 8 pitches, 2, 30k | both 8/8 | 0/8 (lopsided 8/8), median fed .83 | 1/8, .92 | 8/8, listener MI 0.00 |
| 8 pitches, 2, 150k | 8/8 | 0/8 (lopsided 6/8), .87, worse ball .75 | 6/8, .99 | 8/8, listener MI 0.00, speaker 0.56 bits |
| 2 pitches, 2, 30k | 7/8 | 0/8, .68, worse ball .55 | 2/8, .86 | — |
| 2 pitches, 4, 60k | 8/8 | 3/8, .96 | 8/8, .99 | — |
| listen-before-speak, 8p/2t, 60k | — | 0/8, .85 | 5/8, .98 | — |
| listen-before-speak, 2p/2t, 60k | — | 0/8, .76 | 1/8, .86 | — |
| listen-before-speak, 2p/4t, 60k | — | 1/8, .94 | 7/8, 1.00 | — |

Cut (air silent) and shuffle (air from another round, same timing): every taught listener at .24–.26 in every arm and seed (chance .25); the no-need balls stay at 1.00 under both, as they should.

Ideal listener reading the partner's cue from frozen policies (mean over 16 listeners): 8 pitches, codes born on the relay read through blind air .978, codes born in the air .942 (their ceiling even with the copy .953, because 3/8 air speakers merged two meanings: speaker MI 1.5). 2 pitches/2 ticks: .708 vs .705. 2 pitches/4 ticks: .904 vs .929 (one relay seed drives the gap). Floor-sharing ratio (1 = indifferent, < 1 = turns): medians 0.94–1.03 everywhere.

## Against the predictions

- P1 relay ✓ (8/8 at 150k; 1 pooled seed only in the 2-pitch arm, 7/8).
- P2 air: ✓ slower and lower; ✗ **no turn-taking** in any arm (ratios ≈ 1, also when the voice could hear the last tick). The rival "keep talking together" won, but not with readable sums: the listener stays half deaf, or the speaker merges meanings.
- P3 copy ✓ mostly (6/8 at 150k, 8/8 with 2 pitches/4 ticks; still learning at 30k). ✗ part: I expected it near relay quickly; the copy sheets cost 9× more points to learn.
- P4 no need ✗ in letter: speaker MI .45–.56 bits, not < .3. The babble keeps an accent (reward noise reinforces random cue–sound pairs) but nobody listens (0.00 bits). Interference alone did not make a language: need did.
- P5 ✓ cut and shuffle → .25.

## What it says

- Interference is not an inventor here. It is a tax on the listener who cannot subtract itself, and the cheapest learned answer is to understand less (one ball becomes the listener) or say less (merge meanings), not to design better words or take turns. Codes are frozen by their listeners: once one ball reads a sound, the speaker cannot move it without losing food first.
- The own-voice copy is the same move as Frankenbolt's ear over its own pushes (L148): a creature that knows what it just did can hear the world through it. L216 written.
- Thin spots: one organ design (place-field ear, softmax ring, REINFORCE-style three-factor rule), fixed noise .15, 4 corners, 2 balls. The steer to a corner is a named hand scaffold. Not tried: a voice that hears the partner within the same tick, a cost for speaking, more than two speakers, the Spark and Yang brains themselves (they have no reward-tied learning at their message ports; supplier missing, see below).

## Next

1. Put the talking organ behind Spark's and Yang's message ports through the partner link's 3-bit byte (8 pitches = 3 bits), with a summing "air" in the host software, and run the same arms in Codex's Prism arena twin (PR 424). Needs a Mendel genome entry for the organ before it can enter a live brain.
2. A cost for speaking (energy per sound): does silence then become the turn-taking that interference alone did not force?
3. On the real floor: LEDs as the air (lights add in the camera's eye), only after 1 and 2.
