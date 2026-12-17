# Spark II first shoebox trace

L218 suggested grading motor response and the learned map separately. A
useful place estimate should predict normalized sensations on delayed
returns better than the prior 16 samples. This descriptive comparison
was chosen after seeing the trace. Run python -m pandora.spark_ii_shoebox
SESSION_DIRECTORY with the local completed checkpoint and window-01.jsonl.
No raw readings or private state published.

872.91 host seconds, 6623 frames, 601 collision messages, 1332 thump-positive
frames. Neither channel counts distinct impacts. Peak command 48 of 255 at
514.53 seconds followed the longest stretch of powered readings under
4 mm/s (five samples spanning 0.524 s starting at 513.78 s). The command
jumped from 223 to 32 degrees around 515.4 s and reversed again soon
after. 1681 successive heading changes exceeded 90 degrees. Physical
turns, external pushes, obstacle identity and travel are unverified.

1045 estimated addresses, 829 retained. Integrated extent 0.76 by 1.91 m
is implausible for the box. Light encoding anchored to 177.96 with scale 6
gave values below -.99 for 6482 frames. On 417 returns to a retained
address after at least ten seconds, normalized MSE for map vs trailing
16 was .04108 vs .03964 for light and .38811 vs .31632 for vertical
acceleration. Both estimates precede the current reading. Addresses may
drift and samples correlate. Test light calibration and independent
position tracking separately before interpreting occupancy as a map.
