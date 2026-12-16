# How much history should Spark carry?

This offline experiment grows the history available to Yin's Spark descendant. It keeps his existing motor field, Atlas, thump ear and voice. The strongest result is a learned delay on clean signals. On recordings of physical motion, short history was more accurate.

## Try it

```
python -m pandora grow "Try to go big, look for how to upscale spark" --body Frankenbolt --test spark_scale --out fresh-spark-scale
python -m pandora verify frankenbolt-spark-scale
python -m pandora.spark_scale
```

The third command benchmarks local timing separately. The audit checks the generated genomes, synthetic panels and simulated lives. Private traces are unnecessary for those checks.

## Where the extra capacity goes

Mendel fixes 16 sensor components, units, a change threshold and two signs per component. Each successive sheet receives the preceding sheet's active traces one tick later. A circular buffer implements this shift. Each crossing of source, target and delay accumulates a local product of their strengths. The forecast for each target takes the strongest supported coincidence across active sources and ages, divided by support plus two. This maximum is a supplied reduction. Connections are possible coincidence sites, not independent neurons. Many remain unused. Missing samples supply no activation. Current code still counts missing targets as silent for support, so intermittent sensors may be underestimated.

Predicted changes add strain at distributed contacts on the existing body. No delay, cue, destination or motor answer is designated by the learner. The evaluator looks at positive vertical acceleration one tick ahead. This can bypass the ear filter that suppressed repeated taps in the [dream experiment](../frankenbolt-yin-dream-study/README.md). It does not repair that filter. Timing is in observations. Seconds below assume 10 Hz.

| Delay planes | Possible sites | Longest tested delay with correct peak | Two numeric arrays |
|---:|---:|---:|---:|
| 4 | 4,096 | None of the four | 33 KiB |
| 16 | 16,384 | 0.6 s | 132 KiB |
| 64 | 65,536 | 4.7 s | 528 KiB |
| 1,024 | 1,048,576 | 76.7 s | 8.25 MiB |

[Panels](panels.json) used eight pairings in three seeded streams for each lag of 6, 23, 47 or 767 ticks. A one-tick dimming precedes a vertical impulse. A variable-delay control deliberately avoids the target tick. Sensory history clears while weights stay fixed before omission. The 1,024-plane organ scored 0.8 at all four learned delays and zero at that tick for variable timing. This is a response magnitude, not calibrated confidence. Infrared substituted for light also worked at 23 ticks. Only the isolated organ was tested at 767 ticks.

## Does the body use it?

[Simulated lives](lives.json) start fresh and train in a moving free-roll twin. Motion changes the next sensor packet. The 12-tick shadow and 6-tick tap delay match the earlier task. After eight trials, frozen forks receive stationary inputs with or without a shadow and no tap. For both larger sizes the vertical forecast peaked at 0.8 one tick before the expected tap on all three paired seeds. With no shadow, scores ranged from 0.11 to 0.22 at 64 planes and 0.20 to 0.33 at 1,024. The delay-memory cut returned zero. Disconnecting only that forecast from the body changed the heading command on the critical tick by 1°, 1°, 1° at 64 planes and 0°, 1°, 0° at 1,024. Variable timing sometimes produced changes too. This is a small causal contribution, not evidence of useful avoidance. Each depth's first paired seed also passed fresh-process restart and a 40-packet parent parity test with all forecast contacts disconnected.

One local timing run under shared load measured resident full-body median / 95th percentile step times of 22.8 / 55.1 ms at 64 and 48.7 / 92.7 ms at 1,024. The latter had 26,550 occupied joint entries and a 1,026,147-character checkpoint after one short life. This excludes per-frame serialization, Bluetooth and a fully populated long history. Do not infer a 10 Hz hardware guarantee.

## How does it handle ordinary movement?

Run python -m pandora.spark_scale_box WINDOW_JSONL with the local box window or previous free run. Only aggregates are shared. Take up to 500 frames and score next-change mean squared error over the second half for observed signed channels. Update only after scoring. The shorter trace cannot exercise the entire 1,024-tick span.

| Isolated prediction | [Box](box.json) | [Free run](free.json) |
|---|---:|---:|
| Expanding mean | 0.08056 | 0.00558 |
| 4 planes | 0.07663 | 0.00472 |
| 16 planes | 0.08518 | 0.00487 |
| 64 planes | 0.09280 | 0.00571 |
| 1,024 planes | 0.11223 | 0.00903 |
| Mean and 4 planes weighted by past errors | 0.07600 | 0.00488 |
| Mean and all sizes weighted by past errors | 0.07738 | 0.00498 |

The mixture is an evaluation control outside the body. It discounts each channel's accumulated squared loss by 0.98 per observation and weights by exp(−4 × loss). The box motivated the comparison. The first 500 free frames provide a second check from the same robot. A useful next test would require long memory to beat the short mixture on new irregular examples before letting it influence movement. No physical deployment.
