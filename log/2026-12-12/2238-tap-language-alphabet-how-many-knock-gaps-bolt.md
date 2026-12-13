## 2026-12-12 22:38 — Tap language alphabet: how many knock gaps BOLT ears tell apart


Thread "Harden BOLT with the toddler principle". Owner 12-12 22:33: "Probably best to develop a language that humans and both spheros can use." Design rule I proposed: readable by the worst listener, producible by the clumsiest speaker. First step: measure the alphabet (how many distinct knock gaps survive) before any grammar. No predictions were written before this run (a measurement, not a test); read it as a lead.

**Run.** `python sphero/tapear_gaps.py sphero/results/tapear/gaps.json`. Two knocks at true gaps 0.15–1.50 s (step 0.05), human timing jitter sd 50 ms on the second knock, 24 recordings per gap, twin levels d = 0 (clean), 0.25, 1 (toddler); fresh worlds (seed 4000+). Frozen ears from the tap-ear school (log 21:35, 5000 steps, 16 points): toddler-, range- and clean-schooled, seeds 11, 29, 47. A letter must be heard as exactly two knocks in ≥ 90 % of recordings and its measured gaps must be told from the previous letter's in ≥ 95 % (midpoint cut); letters are picked greedily from the shortest gap. `tapear.record` gained an optional `gap` for the quick pair (same random stream otherwise, exams unchanged).

**Letters per ear (seeds 11 / 29 / 47).**
- Clean sensor: clean-schooled 7 / 7 / 7 (e.g. 0.20, 0.35, 0.50, 0.70, 0.95, 1.15, 1.40 s); range-schooled 8 / 7 / 6; toddler-schooled 5 / 3 / 5.
- In between (d = 0.25): range 4 / 6 / 6; clean 5 / 5 / 6; toddler 0 / 0 / 0.
- Toddler sensor: 0 for every ear except one toddler seed (1). The limit there is hearing both knocks: the best ears hear both in 56–67 % of pairs (median over gaps; toddler- and range-schooled), at most 79–92 % for any gap; the clean-schooled ear 8–29 %.

**What it means.** With ±50 ms human timing, a clean listener separates about seven gap letters, spaced about 0.15–0.25 s apart; that is already more than follow / stop. A toddler-grade sensor does not fail on timing but on missing knocks, so a shared language should either repeat each symbol, make the knocks louder (a thump rather than a tap), or use few letters spread wide. Designing for the worst listener means the language's reliability is set by knock detection, not gap reading.

**Next.** The ball's own thump: twin of a short motor jerk heard by the other ball (both speak). Then words as gap sequences read by a learned rhythm reader at the pulse port (Codex's seam reader is being verified in thread "Verify the rhythm reader and seam").
