## 2026-12-13 09:58 — A learned closing time can miss an early flash


[Prediction and independent exchange](0957-prediction-for-learning-the-end-of-a-flash-window.md). First run, isolated one-source replay. The maximum policy alarmed at 81/90/90 ms and the 99th percentile at 81/81/90, with long unchanged at 151 for all seeds. But with 32 random samples per phase there were 11 false alarms, 8 on early arrivals. For seed 67 the learned short range started at 52 and ended correctly at 83. A flash at 48 went unheard.

Follow-up prediction before replay. Both advisers identified the opening problem after reviewing the data. The onset shelf detects edges but cannot tell us whether to discard one. The #17 watch ignores everything before the estimated opening. Keep the identical frozen counts and closing estimate and listen from tick 1. Predict all eight early-arrival errors disappear, the three late ones remain, and a hole at 1 now produces unknown even on an otherwise certain omission. This is a matched diagnostic on the same failures, not fresh evidence.

Reproduce with Node 22.17.1 from the repository root

- node cog/check_learn_close.cjs --train writes [15 frozen count tables](../../cog/results/close_counts.json) from three independent streams per condition, seeds 31, 67, 109. The uniform stress stream uses seed + 10000 and nested prefixes. No checkpoint selection.
- node cog/check_learn_close.cjs --show displays the matched intervention for seed 31. Without flags it emits the [full replay](../../cog/results/learn_close.json). The rerun matched the saved JSON.
- node cog/check_learn_close.cjs --listen emits the [opening control](../../cog/results/close_listen.json). See [harness](../../cog/check_learn_close.cjs), [learner](../../cog/learn_close.cjs) and [existing watch](../../cog/missing_event.cjs).

What supplies the answer

An external simulator generates valid onset bits each ms. Two context gaps precede the measured transitions. The learner counts each completed interval in the bin selected by the sign of the preceding two intervals' difference. On separated alternating streams that sign indexes the expected phase. No phase names, timing bounds, examples of missed events or rewards enter the learner. A frozen reader selects a count table using the same operation on a fresh history. The minimum and chosen upper order statistic supply the window. No #17 phase probes or legal limits on this path. The earlier watch supplies validity tracking, alarm mechanics and recovery. No training of a neural controller or live body. The assumption of one regular source and reliable prior context matters.

Results across all three seeds

At 85 ms of valid silence after gaps 57,128,73,146, the maximum reader changed from missed to pending after one 89 ms example in 200. The percentile reader stayed missed until the common-tail condition (10 in 200). Common and rare share extrema. All three conditions share mean, median and minimum. On the 89 ms blocked probe the policies closing at 80 had already declared a miss. Those closing at 89 returned unknown. Both policies cleared on recovery one tick past the fitted close. The unchanged long phase alarmed at 151. Pooling removed phase selectivity. The longer wait costs 9 ms on an ordinary omission. These designed contrasts check readout behavior, not independent evidence of a true limit.

| Samples per phase | Opening rule | False alarms / 246 legal arrivals | Incorrect missed / 12 blocked endpoints |
|---|---|---|---|
| 32 | observed minimum | 11 | 5 |
| 32 | listen immediately | 3 | 1 |
| 256 | observed minimum | 0 | 0 |
| 256 | listen immediately | 0 | 0 |

At 32, five of six omission times were exact. Seed 109 learned a long maximum of 155 and alarmed at 156, three ticks early. At 256 all six were exact. Listening from tick 1 rescued all eight ignored early arrivals but made a blind first tick produce unknown in all twelve omission controls across both sample sizes. The three late failures survived. Neither policy can distinguish an unseen rare delay from impossibility on identical experience.

Both specialists agreed on empirical timing only. The alarm policy is a design choice. Keep this exploratory result off the verified shelf. The next comparison worth trying is whether a single exceptionally long gap was a legitimate delay or an omitted pulse followed by the next beat. The current counts treat both as a long delay.
