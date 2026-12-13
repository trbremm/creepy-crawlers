## 2026-12-13 18:51 — Beat vote as a circuit (prediction)

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L141 Rewire a live ring only while its spark sits at the moved contact (one interval taught every beat, 123/123). Noisy taps: a vote per ring (p+q counters) equals a p·q table on peaked noise (0.98-1.
  lesson L70 Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler], [ear])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**Ask.** Coordinator 18:50 (owner's autonomy rule): build the per-ring vote of log 1701 as a circuit, then put it behind BOLT's tap ear.

**Lookup.** L141 (rewire only when the spark sits at the contact: kept, the vote only decides WHICH cell the latch holds, written at the tap as before). L72 (a chooser needs a ring-wide summary): the winner is chosen by all-pairs comparison on the ring, which is a ring-wide summary. L70 (double taps fool a change alarm): relevant to the BOLT step.

**Design** (`autobrain/dna/vote_beat.py`, engine ops only). learn_beat's board plus, per clock cell i: a counter v_i (unit-delay add). At a tap after the first, the counter whose cell mirrors the timer's spark gets +1 (the same mirror copy as PR 338, now added instead of latched). The entry latch takes the winner of the next counts: cell i wins if its count is strictly above every earlier cell and at least every later cell (threshold of count differences, multiplied), so exactly one cell wins, ties to the lowest cell, like the toy's JS. First tap: plain copy as before. Cost: p(p-1)+q(q-1) comparisons.

**Predictions.**
1. The circuit's learned beat equals the plain-Python per-ring vote (same tie rule) on every trial: 3 seeds x 60 trials, rings 5x7 and 7x8, peaked noise w=1..3, 10% wild, 15 taps. 100% agreement, one spark per ring throughout.
2. Accuracy matches log 1701's vote row (about 1.00 peaked after 15+ taps).
3. Single-gap behaviour unchanged: two taps alone still teach every beat (123/123 as PR 338).
4. Exact artifact replay of a noisy-tap case.
Would change my mind: any disagreement with the Python vote (timing of the write vs the flash, L141).

**BOLT step, design** (`autobrain/dna/bolt_beat.py`, written before running it). A person knocks 9 times at gap g in {0.25, 0.35, 0.6, 0.95, 1.2 s}, each knock off by normal 50 ms (tapear_gaps' human jitter); the frozen tap ear (mix arm, seeds 11/29/47) hears pulses on the clean, in-between and toddler sensors (d = 0, .25, 1), 20 rhythms per beat per level. Pulse gaps in 50 ms ticks drive the compiled clocks (rings 5x7, 35 ticks = 1.75 s): last-gap copy (PR 338) vs vote. Right = exact tick; also within one tick.
Predictions: (a) per-knock jitter of 50 ms is 1 tick, so gap noise is a difference of two jitters, peaked: vote exact well above last (vote > .8, last about .4-.5) on clean and in-between sensors. (b) Toddler sensor: whole knocks go missing (tapear_gaps: 0 letters), so gaps double; if fewer than half the gaps are right, the vote picks the double gap (mod 35) and both fail; vote only wins while a plurality of gaps is right. (c) Within one tick both do better, vote still ahead.

## Results: the circuit

`python autobrain/dna/vote_beat.py` (raw `autobrain/out/vote_beat.json`, printout `vote_beat.txt`).
1. **Held.** The compiled vote equals the plain per-ring vote on 1080/1080 noisy runs (5x7: 540/540, 7x8: 540/540; peaked noise w=1-3, 10% wild, 15 gaps, 3 seeds x 60); 0 runs with a lost or doubled spark or a latch not one-hot.
2. **Held.** Right beat 514/540 (5x7) and 522/540 (7x8), last-gap copy 304 and 321 on the same streams.
3. **Held.** Two taps alone still teach every beat: 12/12, 20/20, 35/35, 56/56 (123/123).
4. **Held.** Artifact `vote12` (5x7, gaps 12,13,12,30,12,11,12): 151 ticks, 49 checks, exact replay.
Cost: 15 counters and 98 pair comparisons for 7x8 (677 nodes); a full 56-cell table would need 56 counters and its own chooser.

## Results: behind BOLT's tap ear

`TICK=<s> python autobrain/dna/bolt_beat.py autobrain/out/bolt_beat_tick<ms>.json` for 50, 100 and 150 ms (3 mix ears x 5 beats x 20 rhythms = 300 per sensor level). Exact beat after 9 knocks (within one tick in brackets):

| tick | sensor | knocks heard of 9 | one gap right | last gap | vote |
|---|---|---|---|---|---|
| 50 ms | clean | 8.5 | .24 | .27 (.71) | .24 (.68) |
| 50 ms | in-between | 7.7 | .23 | .21 (.58) | .24 (.55) |
| 100 ms | clean | 8.5 | .43 | .39 (.82) | .45 (.91) |
| 100 ms | in-between | 7.7 | .44 | .41 (.79) | .55 (.84) |
| 150 ms | clean | 8.5 | .62 | .58 (.88) | **.84** (.97) |
| 150 ms | in-between | 7.7 | .58 | .51 (.85) | **.78** (.89) |
| any | toddler | 5.1 | .13-.31 | .10-.28 | .10-.32 |

(a) **Failed at 50 ms, held at 150 ms.** I took 50 ms of knock jitter for "one tick" and forgot that a gap is the difference of two knocks (sd ≈ 71 ms ≈ 1.4 ticks) plus the ear's own timing. At 50 ms the gap noise is spread nearly flat over 3-5 ticks, the flat-noise case of log 1701, and the vote finds nothing (.24 vs .27). At 150 ms the noise fits in about one tick, there is a peak, and the vote wins by 26-27 points. The hand, not the ear, sets the useful resolution: about 2x its gap jitter, near the 7-letter clean alphabet of sphero/TAP_LANGUAGE.md.
(b) **Held.** Toddler sensor: 5.1 of 9 knocks heard; both learners .10-.32. A lost knock doubles the gap, and 2g lands on a different cell on each ring (2g mod p ≠ g mod p unless p divides g), so the vote does not keep the right remainder; it wins only while the right gap is a plurality. The Frankenbolt thread hoped a doubled gap keeps its remainder on the ring (coordinator note 19:14); it doesn't, measured above.
(c) Held: within one tick both do better; vote ahead except at 50 ms.

**Toy.** learnbeat.html: vote no longer labelled a study; self-check now 7/7 traces (3 from the compiled vote); BOLT table in "How it works". Playwright: 7/7, no console errors.

**Next.** Missing knocks: vote also on half the gap (2g's half is g) or count a gap toward both g and g/2; or a slower clock for the toddler sensor. Port for the animal: HearingBrain.sense in docs/frankenbolt/whole.js (Frankenbolt thread, branch claude/project-thread-2ku3iz).
