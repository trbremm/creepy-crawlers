# Project Mendel

## Try a change on a spare

Give Mendel a fork with all three branches connected. Ask him to disconnect A. If the mount is secretly reversed, the same switch disconnects C instead. He can now spend 0.20 points to change one switch on a simulated spare, let Cajal probe it, undo the test and revise his proposal.

~~~powershell
python -m pandora mendel-spare --stage slow
python -m pandora mendel-spare --stage slow --control skip
python -m pandora mendel-spare --stage slow --control opposite
~~~

Watch the mirror row. Pupil 11 proposes switch 3. Cajal sees C disconnect on the spare, so Mendel uses switch 2 on the original. Skip the test and he misses. Give him an oppositely mounted spare and he trusts the wrong evidence.

| Approach | Correct edits out of 576 | Spare tests | Mean points after fees |
| --- | ---: | ---: | ---: |
| No spare | 528 | 0 | 2.793 |
| Learned choice | 572 | 88 | 2.916 |
| Extra practice | 564 | 72 | 2.893 |
| Extra practice with slower updates to the test decision | 574 | 92 | 2.921 |
| Always test | 576 | 576 | 2.760 |

Each case can earn three points for starting anatomy, the requested edit and the forecast. Consulting Cajal on the original costs 0.16. The spare fee includes its own consultation. With the slower update, both errors are repeats of one case. Try `python -m pandora mendel-spare --stage slow --seed 29 --switches 100 --target C`. Add `--control must` to see what the skipped experiment would have revealed.

Omit `--stage` for the first checkpoint or use `--stage practice` for ordinary extra practice. The first pupil's contacts remain frozen in all three. New contacts decide whether and how to experiment, choose a revised switch and predict which branch changes.

~~~powershell
python -m pandora grow "Keep developing this further" --body Lab --test mendel_spare --out spawn/local/my-spare
python -m pandora verify mendel/spare
python -m pandora.mendel_spare mendel/practice --verify
python -m pandora.mendel_spare mendel/slow --slow --verify
python -m unittest pandora.test_mendel_spare
~~~

[Prediction, experiments and failures](../log/2026-12-17/1023-mendel-spare.md) · [First checkpoints](spare/) · [Ordinary continuation](practice/) · [Slower continuation](slow/). The continuation commands start from the recorded spare checkpoints. Omit `--verify` and supply a fresh directory to write another run. This remains a three-switch simulation with a supplied copying mechanism.

## A pupil for artificial forks

Give Mendel a three-switch recipe and ask him to change the connection on branch A while leaving B and C alone. The fixture can secretly reverse the outer branches. A measurement from [Cajal](../cajal/README.md) costs 0.16 points. Mendel chooses whether to ask, proposes one flip and predicts the result before the changed specimen grows.

~~~powershell
python -m pandora mendel-bench --switches 010 --target A
python -m pandora mendel-bench --switches 010 --target A --alone
python -m pandora mendel-bench --switches 000 --target A
~~~

Letters in the table name disconnected branches. With 010, the standard mounting leaves C disconnected. The mirror leaves A disconnected. On uncertain mounts, pupil 11 asks Cajal and chooses switch 3 or 2 depending on the reply. Try 000. Both mounts start with all three branches connected. The same edit now disconnects A in one and C in the other. The pupil has only the original specimen to inspect.

### What the pupil learned

Three pupils trained offline on 19,200 lessons each. For the test we changed the fork widths and where the two parent recipes join. The interpreter supplies the inherited switches. All eight switch patterns appeared during training. This tests the same small grammar on new specimens.

| Test across 576 cases | With paid advice | Advice blocked | Advice reversed |
| --- | ---: | ---: | ---: |
| Starting anatomy correct | 576 | 504 | 432 |
| Requested change alone | 528 | 480 | 432 |
| Predicted final anatomy correct | 528 | 502 | 480 |

All 144 requests for help occurred where the fixture was uncertain and the outer branches were different. In the 96 cases with identical outer branches, uncertain mounting and an outer target, only 48 edits succeeded. The first school allowed just one committed change. The spare school above adds the reversible test.

[The developmental card](school/genome.json) grows three sets of plastic contacts using the same 175-site spring geometry. The [pupil](../volumes/mendel.mjs) can only propose one of three switch numbers. A bounded interpreter validates each proposal before development, and [Python](scholar.py) independently checks the inherited recipe and both outcomes. The deterministic genome tools and bank remain in place. The school has no write access to them.

~~~powershell
python -m pandora grow "Do it" --body Lab --test mendel_school --out spawn/local/my-mendel
python -m pandora verify mendel/school
python -m unittest pandora.test_mendel_school
~~~

[Prediction and limits](../log/2026-12-17/0911-mendel-scholar.md) · [Results](school/scores.json). The recorded request is the continuation of the proposal to grow Mendel through Pandora. See the [request](school/request.json) for the context and route.

## Original recipe collection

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
