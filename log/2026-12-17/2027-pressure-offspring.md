## 2026-12-17 20:27 - Can parental pressure change offspring growth?

#229. Prediction before offspring tests. On #227 (faf066b2), the first bud connection changed parental writes. L140 from lookup strand inheritance and the Oppenheimer phenotype-pressure handoff suggest checking both the final card and event history. Intervenability suggests using the actual bud_life.birth receiver. Predict at least one difference in offspring bud tick or attachment under strand swap with dock seed fixed in 0A or 0B. Equal delivered strands in 1A and 1B must agree at fixed seed. Differences only under seed swaps would challenge genome mediation.

Five Council replies independently proposed crossing strand and dock seed. Mendel predicts a strand effect, Cajal wants the first changed connection, Einstein expects timing can differ despite convergence, Chomsky asks whether the receiver reads the distinction or needs a particular combination, Mozart predicts a change in accessible responses. Track pre-bud displacement and local strand modulation separately. Hold the field and input schedule common within every comparison. No parental connectivity, motion or charge passes to the offspring.

### The third bud went somewhere else

All four parent replays matched [the saved histories](../../pandora/results/growth/pressure.json) exactly. Export the same fields as bud_life.inherit, Unary strand and 0.2 times the two dock bends. [Cards](../../pandora/results/growth/pressure-cards.json) are in 0A, 0B, 1A, 1B order. Each pair lists connected L then isolated C. Only 0A (15,14 versus 15,15) and 0B (14,16 versus 15,16) differed in strand. The other two pairs carried identical counts despite different write histories.

In 0A, offspring material seed 4051 under repetition, hold L dock bends fixed. LL first budded at 36 and CL at 35 on edge 30. Both next budded on 33 at 39. At 45 LL attached to 0 and CL to 47. Both finished with 14 buds and strands [23,23]. Counting only mature buds or reading back only the terminal strand would miss the divergence.

|Intervention|Changed event histories|Changed first tick or site|Changed final bud count|
|---|---:|---:|---:|
|Different strands, either dock seed fixed|24/24|2/24|18/24|
|Different strands, zero dock bends|12/12|3/12|11/12|
|Identical strands, either dock seed fixed|0/24|0/24|0/24|
|Dock seed alone across all pairs|9/48|0/48|6/48|
|Both fields together across all pairs|14/24|1/24|11/24|

All 24 changed-strand comparisons changed the ordered list of attachment edges. Changes went both ways. Under repetition in 0B the L versus C strand produced 15 versus 13 buds at 4051 and 18 versus 20 at 4052. Dock effects can also depend on strand. For 0A at 4052 under repetition, changing L to C dock bends left L strand at 14 but took C strand from 13 to 15.

Before any birth the driven displacements matched exactly. The live strand modulation (rna) first differed from LL at tick 2 for CL in 0A and tick 3 in 0B across the six schedules. This local multiplier changes how strain writes bend and hence overflow. Mozart's independent mode prediction remains open. Initial wave motion alone cannot explain the difference. Einstein's onset test alone missed 22/24 contrasts.

Two follow-up interventions used only 4051 repetition. Zeroing rna after breathe prevented every birth, an uninformative floor. Copying each group's live LL modulation to its siblings each tick preserved the LL event history and erased every within-group event difference while retaining 14,15,14,13 buds respectively. This is a causal control with a supplied signal, excluded from native results.

### Replay

Run python -m pandora.pressure_offspring --parents to regenerate the cards on stdout. Compare parsed JSON with pressure-cards.json. Run python -m pandora.pressure_offspring to read the saved cards and reproduce [events](../../pandora/results/growth/pressure-offspring.json). Run python -m pandora.pressure_report for totals. Four tests passed with python -m unittest pandora.test_somatic_buds.

Use bud_life.birth with both, swapped, strand and neither. First letter selects strand, second dock bends. Zero means absent dock seed or founder [4,4] strand. Duplicate resets matched. New Growing volumes use #225 threshold 1, dose .1, native genome and tissue writes throughout 1024 ticks. Three material seeds 4051 to 4053 cross repeat and distributed inputs. No body feedback or hive. Events are [tick,parent edge], end is the final strand counts. pre_rna_vs_LL is the first different modulation before the panel's first birth or -1. Report columns compare LL/CC, LL/CL, LC/CC, L0/C0, LL/LC, CL/CC. Digits flag event, first event, count and ordered edge differences.

Exploratory paired interventions share one ancestral founder and two informative strand pairs. These are repeated conditions, not independent lineages. This demonstrates next-generation structural transfer under an existing programmed write and inheritance rule. No function, fitness, natural inheritance or persistence into grandchildren tested. Next repeat with independent founders and score a downstream distinction before calling the change useful.
