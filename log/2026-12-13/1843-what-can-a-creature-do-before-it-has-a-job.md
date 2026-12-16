## 2026-12-13 18:43 — What can a creature do before it has a job


#68 genome-capacity. Owner asks what if instead of training for what they have to do we train for what they can do. Interpret ability as a repertoire a single frozen individual can reliably call up. Compare with #66's job of collecting meals. An outside experimenter supplies four equally long pulses differing only in timing, one per episode, to nonseed signals. No direct motor labels. No destinations during selection. This tests controlled variation, not whether the animal invents its own desires.

Prediction before testing. With the same founders and budgets, selecting for distinct repeatable endpoints should improve the use of timing for previously unspecified goals in at least two of three lineages. I expect fewer meals. Rival from the blind adviser is simple range gain. Project adviser knew #66's late deaths and #67's replay, warned about passive coasting and different worlds. After exchange require better mean miss than both best fixed and permuted choices, plus a higher rate of reaching opposite sides under opposing requests than permuting the timing map. Also repeat late from identical untreated histories to see if control remains. Report failures.

Protocol. Node CPU. 11, 29, 47, same 48 random bud genomes per paired seed, 40 generations, 4 common worlds crossed with 4 pulses at offsets 5, 10, 15, 20, each 4 ticks long, each rollout 40 ticks. Keep four elites and mutate from top eight as #66. Re-rank eight finalists on 32 different worlds. Select by total food or minimum pairwise separation of four mean endpoints minus mean within-choice RMS deviation. Food replenishes energy in both. Only after freezing, use 32 separate calibration worlds to assign timings minimizing mean miss to 16 targets of radius 8 evenly around the body. Test on 128 new mirrored world pairs. Compare with all 24 permutations and best constant timing. For each of eight axes require both endpoints to project at least 1 unit toward opposite requests on the same world. Repeat at age 40 relative to the then-current body pose with a separate calibration. Check pulse-off and motor availability. Stop after paired transfer unless a confound intervenes. Treasurer supports one matched run plus review.

First result saved before mechanism check. Capacity miss 5.81/6.87/5.05, food miss 8.94/10.24/10.49. Opposing success 37/3/99.6 percent for capacity, but 47 loses all late response. With Treasurer approval inspect whether the early motion circles until the pulse and whether seed death explains late loss. Reuse 47, frozen, identical worlds and exact tick data. Stop if the port has disappeared.

### A loop with four exits

![Seed 47 trajectories and transfer](../../volumes/results/capacity_47.png)

In the first world, watch the short dark loop at the origin. A pulse beginning at tick 5 yielded a displacement of about (-10.9,4.3). Waiting until 10 gave (-4.8,-10.0), 15 gave (10.5,-2.7), 20 gave (6.2,7.8). Those are measured body-relative positions after 40 ticks. The four exits appear across fresh worlds as separate arcs. The motor seed never gets the pulse directly. Without a pulse, mean accumulated heading at those four instants was 112, 260, 376 and 444 degrees. The loop gives timing a spatial consequence.

[Selection](../../volumes/genome_capacity.cjs) · [Frozen individuals](../../volumes/results/genome_capacity.json) · [Evaluator](../../volumes/check_genome_capacity.cjs) · [All endpoints](../../volumes/results/capacity_transfer.json) · [Survival check](../../volumes/capacity_clock.cjs) · [Survival data](../../volumes/results/capacity_clock.json)

Use Node 22.17.1 from the repo root. Provide fresh filenames. Evaluation reads the stored freeze, and the survival check reads that freeze and the original transfer file. Draw a different lineage with [the plot script](../../volumes/plot_capacity.ps1) on Windows.

~~~powershell
node volumes/genome_capacity.cjs repeat-freeze.json
node volumes/check_genome_capacity.cjs repeat-evaluation.json
node volumes/capacity_clock.cjs repeat-clock.json
./volumes/plot_capacity.ps1 -Seed 11 -OutFile choices-11.png
~~~

[The live body](../../volumes/genome_buds.cjs) now accepts an optional trial window. Each living descendant gets +1 inside its signal nonlinearity for four ticks. Cell counts vary, so aggregate stimulation varies. Cells and links develop as before. Both arms have identical training worlds, offspring draws and pulse access, including the food arm. This is a new matched comparison, not #66's 80-tick meal totals. Selection supplies the time choices, observation window and distance measure. The ability score specifies no destination or preferred direction. The outside chooser learns a table from the frozen creature's calibration endpoints. It never uses the test path to pick the pulse. No claim of self-chosen goals or within-life training.

| Seed and selection | Mean miss | Best fixed | Permuted | Opposing pairs | Permuted pairs | Meals |
|---|---:|---:|---:|---:|---:|---:|
| 11 meals | 8.94 | 9.38 | 9.54 | 31/2048 | 0.4% | 181 |
| 11 repertoire | 5.81 | 8.10 | 8.62 | 752/2048 | 8.9% | 58 |
| 29 meals | 10.24 | 10.56 | 10.81 | 125/2048 | 1.8% | 172 |
| 29 repertoire | 6.87 | 8.04 | 8.33 | 60/2048 | 1.7% | 12 |
| 47 meals | 10.49 | 10.48 | 10.49 | 2/2048 | <0.1% | 83 |
| 47 repertoire | 5.05 | 11.44 | 12.16 | 2039/2048 | 28.9% | 46 |

Miss is Euclidean distance after 40 ticks, averaged over 16 goals and 256 worlds. Best fixed uses the most favourable constant choice even in hindsight. Permuting reuses the same endpoints and preserves their ranges. Meals count all 1024 timing-world trials per row. The 2048 pairs are eight axes on each of 256 worlds, not independent animals. Opposing success tests the sign and minimum projection of both movements. It allows substantial sideways error. It is not a target hit rate. The fresh adviser raised range matching. The project adviser pointed out that 29 is worse than food selection at opposing moves. Its low absolute error alone would be misleading. The most consistent result is the tradeoff between lower miss and fewer meals. Only 47 shows reliable early control in every direction tested, with its weakest axis passing 248/256.

Late trials begin with 40 untreated ticks, then use a new age-specific calibration for another 40 ticks. Repertoire misses were 5.83, 8.19 and 17.75, opposing rates 36.7%, 20.0% and zero. These were separate trials, not two commands in sequence. Muting all connections made every timing yield exactly the same endpoint in the eight-world control per age and individual. For early 47 each timing first affected steering one tick after onset in all 256 worlds. Some early paths finished by coasting. Only 21, 61, 55 and 53 of the 256 motor seeds for the four timings were alive at tick 40. In untreated histories, three still had incoming connections at tick 45. By tick 46, when the earliest late signal could arrive, all 256 motor seeds had died. That resolves the late failure without another search. The short objective provided no incentive to keep the control port alive afterward.

Decision. Preserve 47 as a temporary movement repertoire, 11 as evidence of some later availability, and 29 as a warning about range. The next question is whether a creature can discover when to call one of these movements using its own sensations. A clean test would freeze the organ and train only the timing choice. The manager coordinated two advisers and a Treasurer, about five minutes wall time, about eight seconds for paired evolution and two for transfer, plus review. Selection, evaluation and the original #66 replay reproduced byte for byte. Aggregate token use unavailable. One unmatched notebook job, zero credit. Outstanding 2,614,784 cached input, 38,057 uncached input and 12,612 output tokens. None cleared.
