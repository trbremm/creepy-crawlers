## 2026-12-17 23:40 — Erasure second pass live controls audit

Owner request: Have Project Erasure tackle the remaining fatigue thresholds and feedback gain in parallel with the fly's steering and altitude control.

Prediction before the second pass at bbbec236. Reuse the 2258 meadow and flight consumer audit, L01 and L204. Expect the learned defaults to hold between switches across seed choices, catch both lamps separately, and correct a two centimetre height error in darkness. Cutting the comparator, steering or climb should break its own response. A pass at nominal height alone cannot distinguish feedback from trim. Check the saved flight too. Following L34, keep imitation distinct from finding an independent preference.

## Independent browser checks

At bbbec236 the original pilot caught A and B at 1546 and 1544 ms, even
with the climb command zeroed. After a displacement of -2 or +2 cm in
darkness the original ended at 199.668 or 199.690 mm after two seconds.
Without climb it ended at 177.740 or 217.740 mm. The target is 200 mm.

Rebuild with python erasure/export_rest.py and python rationality/build_flight.py
after rendering the instruments. Run python erasure/consumers.py with
Playwright. The [receipt](../../erasure/second.json) records the delivered
site and saved copy. Compared with 7fed8de4 and 42cac66d plus e89448bc.

* Six meadow probes on two boards and three eye seeds held at equality
  and switched beyond each boundary even with legacy levels made invalid.
  Cutting the comparator prevented activation. These browser probes are
  fixed inputs. The separate rest school checks bodies and precision.
* The new pilot caught A and B at 1537 and 1535 ms. Cutting steering lost
  both. Cutting climb still caught both a millisecond later. Final heights
  after the dark displacement were 199.668 and 199.688 mm, versus 177.709
  and 217.709 mm without climb. The two buttons move the body alone.
* Hungry restarts repeated exactly. The old exact early cue comparison
  between hungry and sated flights failed by at most 1.36e-20, two units
  of the last place at peak sample magnitude. Retain the difference and
  check within eight units. With an identical cue taken at 600 ms, zero
  flow and nominal height, steering magnitude was 0.000317 when sated
  and 0.835818 when hungry. The saved copy matched the page throughout.
* The fresh flight packet and the toy have different initial conditions.
  The packet's maximum 2 ms capture change does not bound the toy's 9 ms.

The two schools reproduce human choices offline. The live parts run
without the teachers or hive. No independent preference learning or
qualification across topologies is established. Keep the 44 unresolved
training probes, bounded integrators and one-tick flight delay visible.
Next, disturb height mid-turn and test another comparator and colony.
