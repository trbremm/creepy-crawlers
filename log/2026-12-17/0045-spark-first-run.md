# First live adaptive Spark run

L215 and L216 suggest checking short recall before crediting depth or rehearsal.
Expect lower next-sensor error than a running mean. A short mixture matching
the full forecast would leave the value of depth open.

One continuous Yin trace, 436.79 host seconds, 3138 frames and matching saved
ticks, zero rests. The largest host gap was 1.26 seconds. Travel from integrated
speed was 17.27 m versus 13.94 m on the dashboard. Neither is ground truth.
Use host_t minus first frame host_t for these times. At 193.34 s speed was
0.002 m/s, gain 2.274, motor 56 (run peak, cap 255). At 202.50 s gain was
0.426 and motor 10. Original speed requests at those two frames were 0.02609
and 0.02604. At 246.86 s reported speed peaked at 1.679 m/s with motor 13,
collision and gyro_max. External force and sensor error remain possible.
100 collision notifications and 373 thump-positive frames are different units.

Run python -m pandora.spark_trace_score PATH_TO_WINDOW_JSONL from repo root
on this first fresh-sheet window only. Raw trace and memory stay private.
Across 62752 available signed next-channel targets after initial observations,
excluding applied roll from scoring, MSE was 0.07815412 live, 0.08274873
running mean, 0.07731123 mean plus four-step recall. A fixed-input comparison
cannot tell us how a shorter memory would have changed movement. No evidence
here that longer lags helped in aggregate. No test of spatial memory.
