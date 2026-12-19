# Kraken on unfamiliar phases and rotated offers

## Prediction for #830

Reuse the frozen fringe and the physical forks of moire_reach, following
the #828 deadline audit. I expect better pressure directions than both
controls at each phase shift. A centered hold advantage may vanish when
the same two offers rotate together. Require more correct sustained
contacts than both controls at each offset before calling transfer.
Keep the 80-step deadline and 25 consecutive contacts. Show late
completions separately. Use phase displacements of +/-0.4 sixteenths
and offer rotations of 0 and +/-0.08 radians. Reassign entire purchases
across phase pairs, keeping both signs together. No tuning or training.

## Frozen forks

Lookup L231 and the Librarian pointed to kraken-moire. No general
Pandora growth case supplied the trial. Keep the existing Voice
fringe, Mendel board, rhythm weights and MuJoCo body. The baseline
is 73cba0a0c. Reuse the same 124 dark steps and restore each pupil
from one saved physical and neural state. Check identical positions
and velocities within every pose and unchanged fringe weights at exit.
Network access is disabled by moire_tank. No hive in the loop.

For k from 0 to 7, pressure phase in turns is ((5k mod 16) + shift)/16,
with carrier 0.79k radians. Neither shift lands on the training grid
of 64 or the former half-step test grid. Use both hidden signs with
the same other bands. Rotate both targets together at radius 1.53.
The environment sets one pressure channel. Only the scalar return
through the purchased apertures reaches the fringe. The supplied
bilateral eye coupling still translates voltage to sensory gain.
The direction readout is diagnostic. The live mantle drives movement.

The cut zeros the high-order terms. Replay moves each mask to the
preceding pair cyclically within pupil and shift. Same overall spend,
possibly different per trial. A correct hold requires 25 uninterrupted
ticks on the first correct object. Observe contacts beginning at
indices 0 through 79, follow until release or completion, and count a
completion after index 79 separately. A miss means no contact by 80.

```powershell
foreach ($i in 0..2) { node kraken/k19_offsets.mjs kraken/results/moire-v1 $i kraken/results/k19 }
python -B -S kraken/k19_score.py
python -B -S -m unittest kraken.k19_score_test
```

## Results

Seeds 101, 211 and 307. Each row has 96 trials. The three poses reuse
the same 96 pressure encounters. First and full are correct counts.
No simultaneous first hits, misses or broken correct holds in any row.

|Rotation|Condition|Openings|Direction|First|Wrong|By 80|Late|Full|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|-0.08|live|130|80|81|15|81|0|81|
|-0.08|cut|0|48|48|48|48|0|48|
|-0.08|replay|130|50|50|46|50|0|50|
|0|live|130|80|81|15|33|48|81|
|0|cut|0|48|48|48|48|0|48|
|0|replay|130|50|50|46|20|30|50|
|+0.08|live|130|80|83|13|29|54|83|
|+0.08|cut|0|48|48|48|32|16|48|
|+0.08|replay|130|50|52|44|20|32|52|

Both phase shifts beat both controls on direction. At -0.4 the live
pupils made 45/48 correct reads on 52 openings versus 26 replay and
24 cut. At +0.4 they bought 78 and reached only 35/48 versus 24 and
24. Each pose costs 9.75 in the earlier training units for live and
replay, zero for cut. No payments or changes to the brain in testing.
864 physical trials. Seed 211 had zero on-time successes at +0.08
despite 28 full holds. Seed 307 completed all 26 correct holds in time
there. The full advantage survived all rotations, the strict one only
survived the negative rotation.

## Surprise and next gate

Exploratory paired check. With nonzero voltage the first object never
changed across the two rotations (73/79 correct in both). In the
remaining 17 trials apertures opened but their returns cancelled.
Twelve first objects switched. Accuracy rose from 8 to 10 on these
alone. The fringe reports minus on zero, so a correct physical reach
can mask an ambiguous pressure read. Preserve those events in #832.
Compare same-count alternatives within phase before attributing the
effect to learning when a second look pays. No conclusion yet about
spontaneous inquiry, growth on a new body, or cue-free swimming.

## Overnight handoff

The #828 deadline reversal recurs at two poses. The #829 receiver
failure still blocks growth transfer. Advance #831 to reconcile what
survives. Keep #832 independent. Three of nine research checks passed,
six pending. All nine Codex-assisted including coordination, zero
GPT-free passes. Three local runtimes, six unknown. Other assistance
and turns unknown. Two score tests include a wrong-mask challenge.
Growth check passed 43 tests. A console encoding retry used UTF-8.
The independent verification pool remains open.
