# Spark can dream about an earlier hour

This is a simulation lead. The archive is a hand-designed part of the adaptive
volume, grown by Mendel. It records forecast alternatives, signed outcomes,
tick and up to three prior transitions within each block. The archive has
128 time bins with a representative and a high-disagreement episode each,
plus one strongest underprediction per signed channel. Adjacent periods
merge on overflow. The last 64 transitions stay in short memory. These
are sparse snapshots, with no reconstruction of intervening events.

A lifetime rest spends one slot on a large miss weighted inversely by past
channel activity. Seven slots sample the remaining chronological groups.
Dreams update the existing forecast losses. Used archive entries cannot
be replayed twice. There is no autonomous sleep or new motor rule.

## Reproduce from the repository root

```sh
python -m pandora grow "Give him long-term episodic memory. Try it in simulation first" --body Frankenbolt --test spark_episodic --out fresh-episodic
python -m pandora verify frankenbolt-spark-episodic
```

With Node 22 and Python, the isolated sheet sees 36,000 observations at
10 Hz. Three phase offsets use the same synthetic tilt, periodic light cue
and change of tap timing. Check trials.json for retained ticks and replay
choices. The full body separately closes the velocity loop for 384 steps
per offset, restarts in a new process and compares 32 fixed probe commands.
Network attempts fail. The simulation supplies inputs and schedules rest.

A one-off tilt survived and entered all three lifetime dreams. Mean squared
error on the recent tap schedule fell from 0.000004112 to 0.000004089.
Recent priority did better at 0.000002858. On the old and unfamiliar
timings no rest won narrowly. Three of 96 command pairs changed versus
no rest. No gain in navigation or general learning has been demonstrated.

For a private first adaptive checkpoint with its matching complete trace,
`python -m pandora.spark_episodic_fork RUN_DIRECTORY` reconstructs the
archive offline only after checking exact sheet parity. It writes a separate
episodic-fork.json before rest and probes a disposable copy. The dashboard
still loads the previous brain.
