# When does one tick matter in fresh pressure worlds?

Prediction before running. The [lesson 43 transplant](0321-kraken-pressure-wave.md) showed timing sensitivity at a selected site. The [Historian swap witness](../2026-12-17/2157-swap-witness.md) and L231 suggest testing at independent addresses. Lookup had no direct timing test. Pandora's Dreamscape case concerns selecting environments, not tracing a single write.

Lock depth four and fresh seeds 201 through 212. After the initial tree with its largest bridge consistently mislabeled, expose the first 16 distinct truthful crossings as before. On a reference pass pick the right-hand write that leaves pressure closest to zero, and the one farthest from zero, breaking ties by earliest lesson. Selection uses only local post-write pressure. No held-out scores. Compare identical sites with a clean teacher. Keep the 193 untouched probes per seed. Move only that incoming sample one tick earlier or later, keeping its signed amplitude. Use sham and timing shifts with amplitude compensation to match the effective write. Compare decisions immediately and after completing the first crossings-first pass plus two more full passes. No changes inside the learner.

Prediction. At least six corrupt worlds will have some immediate unseen difference between early and late at the near-zero write. At least three will retain a difference after practice. Expect fewer lasting differences at the far writes and under clean teaching. Matching the write should erase the timing effect. Selected extrema need not be representative and could differ in clipping, address, wave strength and remaining lessons. This tests a proposed way to find sensitive events, not whether all pulses are sensitive.

Surprise in 204. Both shifts end 12 answers away from sham but agree with each other, even though their initial stored signs oppose each other. In 206 only the late arm diverges. Follow-up prediction on those two selected cases. Replace only the stored right pressure after the native write with plus and minus 0.002, 0.01, 0.03 and 0.06, and zero. I predict at least one matched pair of opposite signs in 204 will both finish on the same changed answer vector. Compare immediate effects and later distances to sham, early and late. If they split everywhere, amplitude alone is inadequate.

## Results

[Chart](../../kraken/results/wave-v1/timing.png) and [raw paired measurements](../../kraken/results/wave-v1/timing.json). Each world contributes 193 unseen pairs. Early versus late means one tick either side of the usual arrival at tick 14. The immediate exam follows the full 61-tick lesson. The later exam follows all 141 practice lessons including the intervened one.

| Condition | Worlds differing now | Decisions differing now | Worlds differing later | Decisions differing later |
|---|---:|---:|---:|---:|
| Corrupt, nearest to zero | 12/12 | 104 | 1/12 | 11 |
| Corrupt, farthest | 0/12 | 0 | 0/12 | 0 |
| Clean, same near sites | 0/12 | 0 | 0/12 | 0 |
| Clean, same far sites | 0/12 | 0 | 0/12 | 0 |

Immediate sensitivity exceeded the prediction. Persistence fell short. Across all four conditions and both timing directions, matching the write by scaling pulse magnitude restored all tested answers at both checkpoints. In 71 of 96 cases the full post-lesson pressure state matched exactly, so the evaluator reused its deterministic baseline continuation. The others were simulated separately. The largest compensated store difference was 2.23e-16 or less. All clean runs were correct. The timing effect is conditional on the selected write and teaching history. This panel did not test a random distribution of pulse addresses or an animal choosing which contact to change.

### The unshifted control caught a second case

In 206, only late timing differed from native after practice, on 11 probes. In 204, both early and late agreed with each other while differing from native on exactly 12 probes. The native write left -0.001948. Setting that store directly to zero or either sign of 0.01, 0.03 or 0.06 produced the same later vector as both timing shifts, despite eight immediate disagreements between opposite signs at each nonzero magnitude above 0.002. At -0.002 the native vector returned. At +0.002 it did not. The 206 sweep separated opposite signs at all tested nonzero sizes. At -0.002 it even yielded a third vector, differing from native on 12 and late on 23. This is selected follow-up evidence. It does not establish a general threshold or a stable attractor.

Run from repository root with the archived genomes.

    python -m cajal.grove_timing
    python cajal/grove_timing_plot.py

The plot uses Pillow and Windows Segoe UI. In the JSON, shifts and fromSham use early, compensated early, late and compensated late. Errors use early, native and late. Sweep distances compare negative then positive pressure to native, early and late. The initial panel reproduced unchanged after the follow-up. The prior 105 wave experiment reproduced byte for byte.

Next check whether identical later binary decisions hide recoverable timing history. Continue with new matched challenges, compare retained values and quantify complete erasure versus agreement only at the tested readout. For the body, the outstanding causal comparison is to interrupt visual modulation only after contact.
