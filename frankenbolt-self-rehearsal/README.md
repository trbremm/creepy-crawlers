# What gets learned after D?

[Prediction](../log/2026-12-16/0000-t1-self-rehearsal.md) | [Reader](../mendel/self_rehearsal.py) | [Volume](../volumes/recall_chain.py) | [Test](../pandora/self_rehearsal.py) | [Results](results.json) | [Matched follow-up](matched.json)

The joint chain learned from the normalized contact pattern it generated at each step. The same local residual update used in external rehearsal altered its links after projection. This reinforces weak projections. Each write can change the next imagined event. Nothing selected a memory label. No new physical sensations or motor commands entered the experiment.

All 96 original chains were rebuilt. Each frozen copy exactly matched its earlier 64 continuation vectors. The following comparisons use the same 66 that originally completed the taught sequence. A fresh copy inherited only resting sheets and learned links and received A once. Continuations were scored from the fourth output, even when D was lost. Labels refer to the nearest of four original vectors.

| Internal writes | Original three retained | All eight own continuation labels | Both | Fixed by step 64 |
|---|---:|---:|---:|---:|
| Frozen | 66 | 66 | 66 | 9 |
| One | 54 | 53 | 46 | 26 |
| Eight | 46 | 43 | 34 | 33 |
| Eight with targets shifted one step | 25 | 22 | 16 | 52 |

Ordered replay of the eight generated associations reproduced the learned matrix exactly. The shifted control used those same inputs and targets in mismatched pairs. A fixed state requires all successive contact key differences over the final 16 steps below 1e-7.

## Recovering an imagined continuation

The [paired probe](../pandora/self_rehearsal_probe.py) tested the identical eight internally generated contact patterns before and after the eight writes. Starting from the original D-state trace plus 10% of the A trace, mean key error improved in 64/66. The median fell from 0.4825 to 0.0263. The first step alone improved in 61/66. This tests recovery under one specific perturbation. Against the older frozen continuation, median disturbed error instead rose from 0.2906 to 0.3865. Online learning changed what the chain was reinforcing.

For seed 11, window 1, order 0, the old path was A B C D followed by C A B C D C B A. While writing, the chain generated C A A A A A A A. On restart it gave A B C A followed by C and then 63 A labels. The continuous state was still changing. The second order went from A C B D to A C B B. No spontaneous choice to rehearse, source awareness or behavioural benefit established. Overlapping simulated windows, offline only.

    python -m pandora verify frankenbolt-self-rehearsal
    python -m pandora.self_rehearsal_probe
