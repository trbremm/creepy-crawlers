# Yin runs adaptive Spark on the live dashboard

Lookup and reuse. The partner_live lookup pointed to L01. Reuse its body check,
reconnect and separate memory path. Expect 32 forecast values per sensor tick
and a continuous tick count across two sessions. A reset would reject resume.

With the Sphero environment and Node installed, run
`python -m unittest pandora.test_spark_live`. The two synthetic sessions
passed, including checkpoint ancestry and rejection of a different body.

For a paired Yin with existing partner-thump memory, set
`PANDORA_YIN_CORE=spark_adaptive` and launch
`python -m pandora ui --no-browser --port 52529 --t1-control`.
Start Yin alone from /pair. The worker streams intents and exports full state
on exit. The old checkpoint remains available. Dreams stay offline.

In a live run with cap 255 the first 453 recorded frames reached motor command
50. Frame 453 carried 32 forecast values and effort gain 1.316. This checks
transport only. It does not measure mapping accuracy or a learning benefit.
Private checkpoints and telemetry stay local.
