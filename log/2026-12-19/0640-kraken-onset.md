# Which clock changes the newborn outcome?

Supplemental check #848 on 6f4d17a33. L231 links the [newborn
study](0540-kraken-bank.md). Keep all four candidate slots per
receptor preallocated in every new trial. Compare the original
staged activation schedule (0, 32, 64, 96 earlier paid returns),
immediate accumulation with eligibility at 800, and immediate
accumulation with eligibility at 896. At 896 local purchases,
the staged fourth slot has 800 observations. Preserve the 256-step
evaluation cadence and all existing feedback rules.

Train all three seeds in worlds two and three for 12,288 trials.
Require the staged and immediate controls to reproduce #846 exactly
apart from allocation size and CPU. Test both 512-trial exam grids
after restart. Predict delayed eligibility closes more than half
the staged advantage in order two on each grid. Report order three
separately, all per-seed reversals, first selections and update
counts. No tuned thresholds or motor claims.
