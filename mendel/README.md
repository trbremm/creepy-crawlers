# Project Mendel

**Experimental T1 reader and writer.** [travel.py](travel.py) varies a delayed
connection between two field adders. The reader accepts a shelf seed and
a delay in ticks, then checks the compiled connection. The [T1 experiment](../pandora/PIPELINE.md#offline-t1-run)
uses a separate fitted readout. Admission to the genome language and bank
remains pending. The current bank covers gratings and pulses.

Keep the recipe, each occasion it was found, and what the reader made of it. [The bank](bank.json) holds 22 records for eight simulated genomes. [Prediction and result](../log/2026-12-14/1140-mendel-banks-recipes-and-tests-letter-effects.md)

## A width you cannot see until two letters change

Compare [gratings](../volumes/moire_genome.py) with input stripe widths 8 and 4. Both start at bin zero. Each cell below counts positive decisions over the same 256 phase pairs. A tie rejects.

| Mask repeat | Opening | Width 8 | Width 4 |
|---|---|---|---|
| 4 | 2 | 0 | 0 |
| 8 | 2 | 0 | 0 |
| 4 | 3 | 256 | 256 |
| 8 | 3 | 0 | 64 |

Neither single change reveals which width we have. Together they do. All 13 legal common single replacements preserve agreement, including six that simply overwrite width. Of 90 simultaneous two-field edits, 14 separate the pair. Every split changes repeat and opening. Some openings only become legal with a longer repeat. The table deliberately uses an opening legal in both. These are exhaustive comparisons in this pair's finite grid, with no new training.

## Read and maintain the collection

Run from the lab root with Python and NumPy.

~~~powershell
python mendel/bank.py check
python mendel/bank.py compare grid-8-4-2-0 grid-4-4-2-0
python mendel/bank.py compare pulse-8 pulse-10
python -m unittest mendel.test_bank
~~~

Compare reads the saved snapshot. Check rebuilds it in memory and fails on drift. The tests independently replay the matching pair and its edits using stripe edge intersections, then try damaged data in a temporary directory. Health here means source integrity and repeatable behavior. Keep failures and silent recipes. Score usefulness separately for each task.

- **Grating** IDs list width, repeat, opening and start in order. Repeat sets the mask period, opening counts transmitting bins and start positions the first one. Each source suffix after # is a zero-based JSON pointer. Keep all 18 observations from seeds 11, 29 and 47, including repeated winners and overlapping splits. Check validates masks, cohort, held results and source row hashes. Pair counts give differing binary decisions over all phases. Shared edits replace the same fields in both originals with values different from both. They test sensitivity, without assigning ancestry.
- **Pulse** IDs name the target period in the current [fixed grammar](../volumes/genome.py). Bud sets growth direction, turns and hinges constrain folds, signs specify closure choices and budget bounds length. Version identifies the grammar. Each record retains layout and circuit identity. Check regrows four builds, compares growth, descriptor and circuit, verifies replay and checks the [selection record](../volumes/results/metamorphosis8/child/selection.json). The toggle parent and signed child have identical letters and flash times but cost 10 and 7 steps per tick. The parent link belongs to those builds. A shared target alone cannot supply it.

This first collection covers two languages. Compare within each only. To extend it, add a source reader with an explicit identity rule, field meanings, expected cohort and replay check. Keep hand-written findings here. Archive the prior snapshot under a fresh name before running `collect` in place of `check`. Collection refuses to overwrite an existing bank. Review the differences and rerun checks. For a new pulse grammar, extend the ID before admitting different recipes for one target.

Next try the [chromosome maps](../volumes/chromosomes.cjs). Can two maps keep the same instruction values yet change which instructions travel together?
