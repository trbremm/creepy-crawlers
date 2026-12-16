## 2026-12-11 23:18 — Ring turn memory holds but misses the overwrite deadline

[Prediction](2314-prediction-for-shelf-ring-turn-commitment.md). Moved on from fly vision after pushing the rejoin and range evidence in [PR 117](https://github.com/trbremm/creepy-crawlers/pull/117). Ran `python library/commit_ring_probe.py library/results/antscan/commit_ring_20261211.json`. The reference antenna board uses frozen hold and override cells and the handwritten signed turn latch. The replacement uses one frozen memory checkpoint, `bit_ring_b4_s2`. It keeps the contact threshold, side comparator, release gate and strength map. The two-tick writer buffers only the onset sign for the next field update.

On fixed inputs, three placement seeds per density received 24 two-contact sequences and their mirrors, with different onset times, hold lengths and release gaps. The standard 1× layout is unjittered, so its placement seeds repeat the same geometry. Each layout had 96 committed bouts. At 1×–3× and both write widths, 48/96 bouts per layout read the correct sign continuously from tick six. The ring failed the predeclared 95% bar. No turn output persisted in the release windows. The adapter fixture also reversed its command exactly under reflection and stayed silent on release. The board's feeler join passed the physical side swap and two-reflection checks.

A timing breakdown of the same two-tick histories explains the missed bar. At 1×–3×, the last read below the correct-sign threshold was within the first three elapsed ticks for first writes, and every opposite rewrite stayed correct from elapsed tick seven (zero indexed). That is 40 ms past the specified first read at elapsed tick five. At ½×, 96/144 first writes and 96/144 rewrites eventually stayed correct within their bouts, with the remaining 48 cases for each write type coming from the same failed placement. The live adapter fixture read the first turn at elapsed tick five and the replacement at seven. It never emitted the old sign on this fixture after the five-tick blanking window.

| Live 1× arm | Food per 60 s day | Stuck time |
|---|---:|---:|
| Handwritten memory | 9.89 | 2.0% |
| Exact memory, turn blanked for five ticks | 9.00 | 1.0% |
| Shelf ring, turn blanked for five ticks | 8.11 | 1.0% |
| Direction read afresh during contact | 5.67 | 36.4% |

Nine matched live days per arm (three independently trained hold/override board sets × three fresh wood worlds). These are tests of one frozen memory checkpoint, not three memory training runs. The ring improved over rereading current direction and retained low stuck time. It lost 18% of the hand reference's food and missed the specified within-10% bar. The exact five-tick delay alone lost 9%, so the onset pause consumes much of the available margin. The ring also lost food relative to the delayed exact latch. Keep the handwritten memory in the deployed antenna board. Before trying another school, compare first reads at an adjacent ring slice with the four-slice mean, and check clearing during the release gap for any loss of rapid recontact.

[Raw port checks and live traces](../../library/results/antscan/commit_ring_20261211.json) · [Probe](../../library/commit_ring_probe.py) · [Antenna results](../../docs/antennae/index.html#ring-commit)
