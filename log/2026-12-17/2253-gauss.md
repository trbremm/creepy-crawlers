# Should Gauss pay to check again?

Owner request "More". Queue 251, a8a05436. Oppenheimer and lookup L208 suggest changing only the [calibration](2143-gauss.md). Reuse v2 frozen and grow a separate pair of plastic motor contacts with Cajal stopping tissue. Test whether a single known sample reading can support a paid refresh. The first socket sees four of five possible changes. A swap of the other two leaves identical evidence. Prediction before training at 75% unchanged and 0.06 per reading. Expect selective refresh to beat keeping and replacing everything on average, with residual failures on hidden swaps. Splitting the new sheet should remove selectivity. Change the frequency of moves without retraining to challenge the economic claim.

## Results

[Try case 0](../../gauss/README.md) · [Scores](../../gauss/refresh/scores.json). The stored strip is supplied by the instrument, reconstructed from its previous layout. A new Mendel volume sees just the old and current first displacements. The chosen motor either retains the strip or replaces it using that reading and two new ones. The matching frozen v2 reader chooses the unknown probes and report. The reward is exact correctness less 0.06 per reading including the unknown probes. The separate cache reference ignores the initial check and pays nothing for it. No teacher answer enters exam. Three offline pupils learned from 4,800 linear worlds each. A new worker restored halfway and matched all remaining choices and state. Full Pandora replay passed.

Each of 120 fresh quadratic worlds was tested with its original layout, four visible changes and one hidden change. These 720 decisions are paired within worlds. Reweighting gives the expected score at two movement rates assuming equiprobable alternatives. No refit.

| Founder | Correct visible /480 | Correct hidden /120 | Refresh unchanged /120 | Net 25% | Net 90% |
| --- | --- | --- | --- | --- | --- |
| 11 | 480 | 79 | 40 | .74692 | .66090 |
| 29 | 480 | 59 | 0 | .77058 | .64210 |
| 47 | 480 | 59 | 0 | .77058 | .64210 |

All three reported 120/120 unchanged and refreshed every visible swap. Always refreshing got every report right at .70 net. Always reusing the stored strip scored .73 then .34. At 25% moves the split controls scored .70/.67/.67 and newborns .668/.6395/.72883. Comparing saved buys to first socket inequality gives 80/0/0 differences. Two pupils tied that simple reference. Founder 11 paid extra even on some matches. Its higher hidden score does not demonstrate detection. Case 0 with layouts 0 and 1 presents identical (2,2) and founder 11 misses the time step effect in layout 1. Layout 2 presents (2,1) and triggers a successful refresh.

This is cost-sensitive learning at a fixed price. No evidence of online adaptation to a new price or movement rate. At 90% changes always refreshing wins. Next test letting the volume choose a second check when the first two readings agree. Independent review pending.
