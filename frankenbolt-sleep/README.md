# Can Frankenbolt sleep through a change in memory size?

[Prediction](../log/2026-12-16/2015-sleep-comparison.md) · [First test](results.json) · [Later test](late.json) · [Verification lead](../debt/pool/2026-12-16-rehearsing-tissue-deformations-after-contact.md)

The quiet interval helped keep forecasts close to the creature's own past forecasts after a cut. It gave little evidence of better choices. This is an exploratory test on the temporal inspection reader.

## What changed?

The simulated body learned for 144 visits, then the booths traded roles under the opposite pressure. At visit 240 we saved the reader. Each branch got 48 more visits or 48 quiet updates. These are matched opportunities to update memory, with different sensory input and computational costs. We imposed the interval. The creature never decided to sleep.

Each of eight seeds tried both assignments. Seeds 903, 906, 913 and 916 reproduced all 1,152 original motor requests and learning records in their original assignments. Seeds 1201–1204 were new. Each history has 32 matched fluctuations. For each fluctuation the reader must request only the useful booth under near-original pressure and only the other booth under recent pressure. The measure covers two hypothetical choices before feedback. The 512 comparisons share 16 histories and eight seeds.

| After visit 240 | Old | Recent | Both | Changed under unfamiliar pressure | Forecast drift |
|---|---:|---:|---:|---:|---:|
| Before interval | 369 | 142 | 67 | 0 | 0 |
| Continue awake | 367 | 278 | 174 | 13 | .020704 |
| Rest | 367 | 144 | 68 | 3 | .004375 |
| Replay | 369 | 142 | 67 | 0 | .000274 |
| Prune and retune | 364 | 144 | 67 | 16 | .005759 |
| Prune, retune and replay | 370 | 142 | 68 | 15 | .002184 |
| Prune alone | 363 | 143 | 67 | 15 | .006155 |
| Random cut with retuning and replay | 361 | 140 | 67 | 58 | .008266 |
| Cut and retune with mismatched replay | 188 | 111 | 26 | 114 | .154045 |

The fresh seeds accounted for only 2 of 68 full-cycle successes and 54 of 174 awake successes. Seed 1202 went from 1 and 0 successes to 27 and 27 awake. Its full sleep branches stayed at 1 and 0. Wake supplied new evidence about the reversal. A quiet phase had only existing experience to work with.

## What if we let them finish learning first?

Follow-up after seeing the first result. Start at visit 288 and use its own noise state, so compare within this table only. Replay preserved all observed decisions including errors. Only seeds 906, 916 and 1202 had any paired successes before the intervention.

| Treatment | Both / 512 | Previously successful pairs lost | Newly successful | Unfamiliar pairs changed |
|---|---:|---:|---:|---:|
| Before | 163 | 0 | 0 | 0 |
| Rest | 159 | 4 | 0 | 4 |
| Replay | 163 | 0 | 0 | 0 |
| Prune and retune | 157 | 7 | 1 | 9 |
| Full cycle | 161 | 3 | 1 | 9 |
| Random cut with retuning and replay | 163 | 2 | 2 | 72 |

Random removal tied the starting score yet changed eight times as many unfamiliar responses as the selective cut. There is no correct label for unfamiliar pressure. Forecast drift fell in all 16 histories with rehearsal versus identical pruning and tuning at both checkpoints. The later mean fell from .005868 to .002170. The small choice difference cannot establish a dependable behavioural advantage.

## What supplied the result?

[Pandora](../pandora/sleep_train.py) ran the original body and temporal learning loop with network and process launches blocked after setup. [Mendel](../mendel/sleep_cycle.py) validates a fixed extension to the oriented genome. The [volume](../volumes/sleep_cycle.py) applies the quiet rule. The experiment selects the arm, timing, cut fraction and probe contexts. No score, booth identity or world label is supplied to the quiet rule.

* Rest multiplies inspection weights by .999 each step. Other processes including pending feedback pause.
* Replay takes each of the 48 sites' normalized deformation vectors as a question. Its answer is the pre-sleep projection across all sites. The reduced reader rehearses each answer once by a half-step normalized error update. This is internal self-rehearsal, with a temporary copy of the patterns and answers. It does not replay a recorded sequence of events.
* Pruning keeps the 768 of 1,024 contact rows with greatest summed squared weight across the 48 sites. Retuning restores each site's previous weight norm once. The ranking reads across sites. The sensory basis, body and neurons remain intact. The inspection weight array shrinks from 786,432 to 589,824 bytes, excluding indexing, temporary replay and other state. No energy saving was measured.
* The random cut uses one fixed permutation. Mismatching rotates answers by one site in the rehearsal sequence. Both are controls for what the replay preserves.
* [Probes](../pandora/sleep_compare.py) restore the same noise for both booths and each treatment. Drift is mean per-history RMS change across the three contexts, both booths, both motor predictions and 48 sites. Smaller drift measures fidelity, including fidelity to mistakes. All quiet arms restart from serialized midpoint arrays and must recover identical memory and row indices. These are inspection checkpoints, insufficient for a full-body restart.

## Reproduce from the worktree root

Use Python with NumPy and PyTorch. The two check commands use saved checkpoints. To recreate them first run `python -m pandora.sleep_train`.

~~~text
python -m pandora.sleep_compare --check
python -m pandora.sleep_compare --late --check
python -m unittest pandora.test_sleep_cycle
~~~

Try changing only the elapsed learning stage by comparing the two files for seed 1202. Each record includes raw signed motor requests. Positive means inspect. The first list is the originally useful booth. Compare signs on the same fluctuation index.
