# Dreamscape · what can Resonance forget? · codex:dreamscape

Owner "Investigate" following the overnight comparison. Intervenability:
hold the final growing brain, its pending traces and its sensory stream
fixed. Lookup resonance memory replay gave no shelf hit. Reuse the Dreamscape
twin, ring worker, Mendel growth card and Resonance's return-age estimator.

Prediction before replay: if old returns help immediately, full history
should lower average RMS error versus the last 512 on six fresh 18-second
forks (seeds 191217 through 191222 in arena order). A tie or reversal
counts against that prediction. Also empty only completed history, rotate
credit relative to age and remove age weighting. Keep new writes enabled.
Check changed motor commands as well as forecasts. Since the kernel uses
only age, count and summed credit should reproduce lookup weights to 1e-10
when grouped by exact age. Original checkpoints stay untouched.

## Outcome · lead

[Measurements](../../pandora/dreamscape_replay.json) · [probe](../../pandora/dreamscape_replay.mjs)
· [overnight comparison](0847-dreamscape-morning.md)

Six fresh simulated worlds, each starting from the same round 470 checkpoint.
The intact replay reproduced each live forecast, quantized command and final
brain digest. Alternative commands in replay never reached the body. The
body supplied its original sensory packets and applied rolls. Each alternative
could continue to learn. Mean of six per-room RMS errors follows.

| Completed history at fork | Same inputs | Changed speed or heading commands / 1080 | Separate live forks |
|---|---:|---:|---:|
| All 84586 | .12883232 | 0 | .12883232 |
| Last 512 | .12883209 | 122 | .12986507 |
| None | .12881147 | 205 | .12611753 |
| Credit rotated by half the list | .12896037 | 560 | — |
| Age weighting disabled | .12896035 | 559 | — |

The predicted advantage failed on identical inputs. The 512 cut lowered
live error in five rooms but raised it 4.46% in gusts, enough to flip the
mean. Error on different paths cannot by itself diagnose better memory.
These counts compare the actual rounded heading degrees and speed units.
No pending write, learned timing parameter or other tissue was reset.
This tests what is needed immediately after learning, not whether the same
animal could have developed without its past. A single checkpoint and
short forks cannot establish safe deletion or explain the overnight gap.

### What the reader needs

The reader estimates influence from delay and absolute credit. At any
one delay all completed records get the same kernel weight. Their count
contributes to the denominator and their summed credit to the numerator.
The same summaries give the global mean. The independent probe updates
them after each batch of simultaneous returns. Across 1056 actual queries,
805 exact floating-point delays gave maximum absolute weight error
5.34e-13 or less. Grouping by the twin's 100 ms ticks started with only
159 delays and stayed within 5.36e-13. This is a lookup comparison only.
A live summary replacement might diverge as rounding differences accumulate.
Keep the pending traces, which still carry individual directions and tags.
No deployed memory or checkpoint was compacted.

Reproduce with Node 22.17 and the project Python from this branch. Use the
original local checkpoint or rebuild with the growing replay command in the
morning log. The output includes a digest of the starting individual.

~~~powershell
python -m pandora.dreamscape_replay spawn/local/Dreamscape-Growth/latest.json
~~~

Compare each arm's forecast mean and sum its changed counts across rows.
The counts for exact and ticks use the same queries. The offline probe uses
the existing Pandora worker and Mendel card. No hive calls or hardware.
