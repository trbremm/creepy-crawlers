## 2026-12-13 19:01 — Which memories survive a genome clock swap


#71 genome-memory-equivalence. Can the compiler discover which memories matter when differently built circuits do the same job? Use the actual #46 developmental grammar for Flash every 8 ticks, comparing plain eight, reversing four and four with a separate toggle. #70 used a hand-picked projection. Here only the allowed inputs and observed outputs define the job. Stop after a map, a shortest witness and one scope diagnostic.

Before running, the fresh automata adviser and internal delayed-information adviser both predict eight live phases when closed. With arbitrary openings expect nine classes per clock but different intervention windows. Open at tick 3 only and the plain eight should flash at tick 8 while both short clocks stay dark. Opening at 7 should stop all. A split between short clocks would refute shared memory. After exchanging objections use independent paired search against refinement, including the two dead toggle memories, and test the internal suggestion to inject a packet without reset after each death. Expect opposite flashes. This last control extends the allowed input, separate from the existing genome.

Unexpected regression before any tuning. Original #70 replay passed but new automatic latch test failed with 2 != 4 (11 artifact checks passed). Save the discrepancy. Four projected configurations were sufficient. I predict two future classes because the latch combines held OR pending before reset. Check all four configurations and their one-step transitions in the pruned schedule against that explanation, leaving inference unchanged.

### Result and replay

Run `python -S -m volumes.genome_memory`. [Experiment](../../volumes/genome_memory.py) uses genome.develop for the selected signed ring, fold and descriptor for the alternatives. [Shared analysis](../../volumes/memory_classes.py) extracts the pure queue transition from latch_equivalence.py. It explores reachable queues from the declared fills, repeatedly separating states with different output or successor class for any input. The stable classes preserve every finite future trace by induction. A second breadth-first search checked every pair for a shortest distinguishing sequence. Each edge was replayed on engine.Runner from a shortest prefix. Both checks share scalar operations. No learning, seeds or live body.

- Closed only, 24 states and 24 edges gave eight shared phases.
- Arbitrary openings, 28 states and 56 edges gave 17 classes. Plain eight reached nine, signed four reached nine, toggle four reached ten raw states in nine classes. The shorts shared all nine. Plain shared only permanent silence. Open only at tick 3 and plain gives 100000001, both shorts 100000000. No shorter input separates them. Open at 7 and all give 100000000.
- The two silent toggle states still contained opposite signs. With a new head injection input, 32 states and 128 edges gave 32 classes. After cuts at 3 and 7 respectively, injecting +1 at 8 without reset gave 0 and 1. This is a diagnostic modification to the toggle descriptor only. A future genome able to reseed a cell needs a fresh equivalence check.

### Correction to #70

[Regression](../../volumes/test_memory_classes.py) inferred two classes across 245 full and four pruned latch states. All 32 pruned transitions confirmed that 00 stands alone and 01, 10 and 11 merge. A quiet tick reveals the OR, reset suppresses it, a concurrent write survives to the next tick. Four configurations were sufficient and my earlier claim of necessity was wrong. Corrected the expected count and checked the explanation after inference. No changes to the inference algorithm. This inexpensive transfer test changed the conclusion.

Run `python -S -m unittest volumes.test_memory_classes volumes.test_artifacts` (12 passed), `python -S -m volumes.latch_equivalence` (1,960 edges as before) and `python -S -m volumes.check_genome` (seven even periods passed, six odd rejected).

Both advisers support the conditional map. The outside adviser added paired search and the internal adviser proposed revival. Treasurer funded the small CPU comparison, diagnostic and regression, then advised stopping. About four minutes elapsed including review, two advisers, manager coordinating, aggregate tokens unavailable. No evidence batches or credit. Outstanding cached 2,614,784, uncached 38,057, output 12,612 tokens, none cleared.

Decision: keep as a compiler analysis experiment. No production optimizer or genome selection change. It finds behavioral classes for finite reachable schedules and declared inputs, no unique physical encoding. Exploration stops with an error at the configured state bound. Next question for the genome: can a growing organ switch between the two short designs mid-lap by transferring just the inferred class, while preserving the next flash under a cut?
