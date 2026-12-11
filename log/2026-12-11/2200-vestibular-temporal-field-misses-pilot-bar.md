## 2026-12-11 22:00 — Vestibular temporal field misses pilot bar

The initial run used an invalid reset-each-tick control: resetting immediately before the read prevented the current field input from crossing the port. Its raw output is preserved at `biped/results/vestibular_school_20261211.json`, but the comparison must not be used. The six recurrent outcomes were reproduced with the corrected run; see [corrected protocol](2200-prediction-for-corrected-vestibular-reset.md) and [results](2202-corrected-vestibular-pilot-results.md).
