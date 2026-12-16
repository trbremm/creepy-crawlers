# Spark remembers, rehearses and adjusts effort

This simulation keeps the 32 × 32 × 64 coincidence stack, the Spark motor field, Atlas, thump ear and voice. All runs start fresh. The controller receives no surface label, scheduled tap time, evaluator score or action recommendation. The three seeds are 2701–2703. Treat the results as leads.

![Motor command and speed across the sticky patch](effort.svg)

## Try it offline

```
python -m pandora grow "Let's do that. Give the 65k Spark selective recall, dreams and adaptive effort. Try it in simulation first" --body Frankenbolt --test spark_adaptive --out fresh-adaptive
python -m pandora verify frankenbolt-spark-adaptive
python -m pandora.spark_rest fresh-rest.json
python -m pandora.spark_effort_plot
```

The first two commands run and verify the main audit. The third reproduces the separate early-rest probe. The fourth redraws the plot from the archived lives. The compiled genome is validated by Mendel. The offline worker exposes maximum, shortOnly, delayMemory, noWrite, unplugDelay and fixedEffort cuts. The separate rest request accepts priority, uniform or none. It advances neither the body nor its sensor clock. Only the simulator schedules a rest. No autonomous sleep detector was added.

## What changed

**Selective recall.** Each signed receptor compares four forecasts, the running mean and the maximum over the last 4, 16 and 64 observations. All three horizons share one set of 65,536 coincidence sites. Local weights depend on discounted past squared errors. The current outcome is scored only after the previous forecast. Missing channels skip scoring. The inherited coincidence denominator still counts missing targets as silent.

**Dreams.** The tissue retains up to 64 episodes of competing forecasts and their measured outcomes. The sum of the differences between best and worst squared errors across channels sets priority. Eight high-disagreement episodes revisit the local errors at half strength. This changes future recall weights without adding sensory observations or moving the body. Episodes are then consumed. This is replay of experience, without generated scenes. Uniform replay uses eight evenly spaced episodes. The schedule, priority law and budget are supplied design choices.

**Adaptive effort.** Each of the 107 bonds projects applied roll and measured motion along its axis. When measured return falls short of its projected share of the inherited exploration speed, local strain rises. Strain relaxes and spreads to bonds sharing an endpoint. Its projection along the volume's chosen heading changes motor gain. The old brake remains effective. The genome supplies the response law. No training label identifies drag. A speed deficit can also come from a turn or an obstacle. Stalls, blocked wheels, power use and safe transfer to hardware are untested.

## Results

[Fixed-input school](school.json) uses 10 training episodes and six further episodes per stream, with continued learning and scoring before each update. Timing is stable, irregular or shifts from 6 to 15 observations immediately after training. Each error vector reports selective recall, running mean, four planes, parent maximum, then the short mixture. Across nine streams without rest, selective recall reduced average squared error from 0.013757 to 0.012274 versus the maximum, and beat the short mixture at 0.013688.

| Average error | No rest | Uniform | Priority |
|---|---:|---:|---:|
| All channels, all streams | 0.012274 | 0.012269 | 0.012271 |
| Positive vertical change, stable delay | 0.002045 | 0.002038 | 0.001901 |
| Positive vertical change, shifted delay | 0.025439 | 0.025427 | 0.026560 |

Priority replay aided the regular pattern and slightly hurt recovery from the timing switch. No general advantage over uniform replay. In the [separate early-rest probe](rest.json) the predicted positive vertical change just before an omitted tap rose from 0.574 to 0.598 after three pairings. After eight it rose from 0.799 to 0.800. The three small noise variations produced the same rounded effect. This score measures predicted amplitude, not probability.

[Moving twin](lives.json) uses 208 observations per life at 10 Hz. Extra drag runs from tick 64 to 135. Motor commands drive the next velocity. Seed 2701 includes full command traces. Windows for the reported averages are 32–63, 88–135 and 168–207. The fixed control keeps selective recall and severs adaptive gain. Parent mode uses maximum recall and fixed gain.

| Mean across three lives | Before | Drag | Recovery |
|---|---:|---:|---:|
| Adaptive command | 24.00 | 38.73 | 25.73 |
| Fixed command | 23.38 | 24.16 | 24.07 |
| Adaptive speed, cm/s | 2.23 | 1.77 | 2.35 |
| Fixed speed, cm/s | 2.17 | 1.09 | 2.11 |

Under drag the mean absolute deviation from 2.4 cm/s fell from 1.31 to 0.63 cm/s. Before drag that error was higher with adaptive gain. The peak request was 39. More motion cost more motor output.

After each adaptive life, matched stationary forks receive a shadow or flat light with no tap. The measured target is raw upward acceleration change, independent of the filtered ear. Priority replay preserved a peak of about 0.80 just before the expected tap, versus 0.26–0.33 without shade. It changed zero of 33 quantized commands compared with no rest. Replacing selective recall with the maximum changed 17 of 33. These are fixed-input probes and cannot establish purposeful avoidance.

Fresh-process restart reproduced the first seed's omission probes. The separate rest probe also reproduced post-rest behavior after restart. With maximum recall and fixed gain the first 48 packets reproduced the earlier Spark's outputs and inherited state. The write cut left the new forecast and gain neutral. No device or model service was used.
