## 2026-12-17 12:15 — Five studies at the boundary between signal and choice

Integration pass from a822c0ab559b0565e765734d797ed1b89e681251. Combined tree
6fc99208 needed a correction to Pandora's inventory. The first combined
inventory test caught missing Chomsky and Mendel pupil cards. Restoring the
school cards and command mappings alongside the new study files passed it.
This handoff commit contains that correction. The four PRs share one final
test of the complete tree. #614 brings the common school history through
cb4ea024 once. No behavior depends on another experiment's answer.

**Prediction and reuse.** L33, L214, L231 and L233 suggested changing one
decision, address, pair or draw while holding the receiver's inputs fixed.
I expected the saved comparisons to survive integration. A changed fixture
or missing command would block the combined result. Neither repeated
timepoints nor repeated expressions establish independence. No pool verdict
or ready part follows from this pass.

### What the next worker can reproduce

* #608 / #613 [Chorus](https://github.com/trbremm/creepy-crawlers/commit/caeafba7abadb0767cf07a1397bb491f5ae05e69).
  [Fixed replay](1152-chorus-echo.md) gave lag-16 squared correlation
  .18879 against .13345 for matched draws at one period, across three
  seeds and both port assignments. No reliable two-omission echo.
  Keep omitted beats separate from reconstruction. Run
  `python -m pandora.chorus_echo`.
* #609 / #615 [Kraken](https://github.com/trbremm/creepy-crawlers/commit/82f6832a0a753a55cfd23c48820b0b903f96bd14).
  [Matched replay](1139-kraken-match.md) used 585 overlapping starts
  from four swims on one birth graph. High paired tips gave .4436–.5293
  of solo response. The low +.19 reversal belongs in the next birth test.
  Run `node kraken/free-test.mjs`, then `node kraken/tip-pairing.mjs`,
  `node kraken/tip-match.mjs` and `node kraken/tip-match-summary.mjs`.
* #610 / #614 [Cajal](https://github.com/trbremm/creepy-crawlers/commit/e8179afef13f5aca2c983ea6341fa8d7196b4d1f).
  [Simulated forks](1140-cajal-calibration.md) with two shifted paths
  improved from 366 to 384 exact reports in 480 fresh trials with free
  choice, yet mean reward fell from .457 to .396 after 393 extra taps.
  Compare imposed and chosen sequences before changing the school.
  Compare `python -m pandora.cajal_calibration` with cajal/calibration.json.
* #612 / #614 [Chomsky](https://github.com/trbremm/creepy-crawlers/commit/75e5a211abbd7c513b870a4054c65bf0fb2976fd).
  [Isolated parser and scalar exam](1140-chomsky-circuits.md) returned
  371/371 planned answers per seed with full practice. Withholding two
  decisions gave 191, 191 and 243. Restore one decision at a time.
  Run `python -m pandora.chomsky_circuits` with f79638e9 and cff65685
  available in Git.
* #611 / #616 [Spark II](https://github.com/trbremm/creepy-crawlers/commit/992369c09226d989b4c4c11cef1499e1271d1e85).
  [12 replays and 48 paired simulations](1140-spark-boundary.md) changed
  218 rounded headings on 344 replay crossings. No reverse endpoint.
  One corner pair accounted for 26 of 32 fewer stalls. Keep arrival until
  a single reverse crossing can be forked. Only the public simulation and
  offline isolation test were ported. Dashboard, transport, private seeds
  and physical motor changes stay outside the comparison. Run
  `python -m pandora verify frankenbolt-spark-ii/paired`,
  `python -m pandora.spark_boundary --check` and
  `python -m pandora.spark_boundary_report`.

The individual comparisons reproduced on the integration branches. The
combined site check registered 180 pages. In the browser, change the reader
and direction on Chorus and Arrow, copy a voice in Chatter, advance a
register in Grammar, swap the Kraken arm axis, pick a single beat and feed
the swimmer. The meal counter went from zero to one. The five pool threads
carry the next controls. Retain the five original independent review requests.

### Combined replay correction

On 8cfdc0f1, the 60 Spark boundary rows matched but the full replay
rejected the saved request. Cajal commit 777ed340 added a pulse helper
in volumes/voice.mjs, the only changed file in the Spark source digest.
Running pandora.spark_ii.study with GOAL and a fresh output directory
recreated all 18 trials, 27 transfers, the genome and aggregate results
exactly. Only the request source digest changed from 4f326598 to 2e0a398a.
Use that regenerated request with the original measurements. A short
test now runs the same source and genome checks before the first trial.
It rejected the old request. Preserve this guard when changing shared
sources. The combined unit run also passed 42 school, route, inventory
and isolation tests plus 13 Chorus tests before adding this guard.
