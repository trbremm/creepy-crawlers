# Does matching carrier shifts protect alignment?

Refs #817, lab 413. Prediction before replay from e8d821d68.
Lookup L10 suggests checking the head and cone. Reuse the 1920
moire-head handoff and its native, direct, fixed, common, reverse,
single and slip controls. I expect matched phase offsets to preserve
the exam and accessible banks at unchanged contacts. Permuting only
the second offset should reduce alignment and correct reports. Equal
loss under common offsets would reject relative-phase invariance.
Count touches before report separately from missing or crossed links.
The encoder is algebraic. No simulated carrier travel time is supplied.

## Protocol

Run python -B -m pandora.moire_pairing from the repo root. The
first sparse launches stopped before training on missing whole-t1.json
and fly_field.js. Include genome and docs/fly. Use the existing offline
Mendel and Voice pipeline. Rebuild fixed, paired and direct pupils for
11, 29 and 47 with 24000 lessons each. Require exact agreement with
the complete archived 1920 JSON, including the original restarts.
The original 661-position sweep also runs. Capture the paired checkpoint
without a second school. All exam arms assert equality of every stored
motor weight and the entire saved state. Restart one shifted exam
and one scrambled exam per seed in another Node process.

The only new intervention adds static radians to the two carriers
before interference. Use eight offsets from -1.4 to 1.4 in steps of
0.4. In one arm add the same offset to both. In the other, index the
second list by [3,5,0,7,1,6,2,4]. This preserves both marginal lists.
Each offset pair holds for all eight familiar cases and all forks.
Count each geometry once per frozen exam, independently of reports.
Lost links have no receiver. Crossed links go to the wrong receiver.
Reachable banks come from the original sweep of 81 ternary inputs.
Touch count is the number of sense actions before a report. These are
repeated probes on three founders, not 192 independent worlds.

## Result

259.22 seconds wall time for the complete CPU run.
[Assay](../../pandora/moire_pairing.py) and [raw exams](../../results/2026-12-19/1325-moire-pairing.json).
All archived results matched. The paired and direct native readers
again scored 24/24 each, fixed 3/24 and a 0.2 radian relative slip
14/24. Pair, direct and common reached both intended children on all
661 sweep positions. Fixed and single got 395, reverse 201 and slip 456.

| Seed | Matched correct /64 | Scrambled correct /64 | Scrambled banks summed across 8 sweeps | Lost links /1008 |
|---|---:|---:|---:|---:|
| 11 | 64 | 8 | 104 | 504 |
| 29 | 64 | 12 | 44 | 512 |
| 47 | 64 | 4 | 16 | 512 |

Matched shifts kept 64 banks in every sweep, zero lost links and
192/192 reports. Scrambling reduced summed reachable banks from
1536 to 164, lost 1528 of 3024 links and produced 24/192 correct.
Neither arm crossed any links. Every contact array and complete
checkpoint was unchanged. For seed 47 four offsets yielded zero
correct despite three banks remaining accessible on each sweep.

Timing in actions: 24 matched reports took two touches, 120 took
three and 48 took four (600 total, mean 3.125). All 192 scrambled
reports used the full four touches (768 total). No measurement of
oscillator period or physical latency. This permutation makes large
errors and drives the three-pad reader toward its limits. It does
not estimate tolerance to small jitter. The static phase difference
controls access even with intact weights. Direct steering still tied.

Codex supplied the intervention and accounting. The original hinge
encoder and question book remain supplied. No fresh task worlds,
density sweep, living body, compiler test or independent confirmation
of a new part. No verdict. Next match small relative errors around pad
boundaries and separate loss of reach from the extra touches.
