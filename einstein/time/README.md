# Einstein studies when a correction matters

From the checkout root, try these two histories with Python and Node 22.17.

~~~text
python -m pandora einstein 0 read 1 route
python -m pandora einstein 0 read 1 read route
~~~

Both start at 0 and accept a correction to 1. In the first history the
current selector stays 0 and the next is 1. In the second, reading
again before routing lets the current decision use 1 as well. Move the
second read past route to see what happens. Try --seed 29 or --seed 47.

Each 0 or 1 writes a bit, read samples it, route locks this choice and
wait adds an idle event. Begin with a bit. Read before the single route.
The next selector assumes a new read immediately after the supplied
events. The motor trace uses bit 0 for storage, bit 1 for the sample
and bit 2 for the lock. A new invocation starts another history.

## What learned

Pandora reuses Mendel's validated Chomsky lattice with fresh weights.
The [school](../../pandora/einstein_school.py) presents all 40 pairs
of state and event in shuffled order for 32 passes. A scalar verdict
reinforces or penalizes the winning motor. During exams the
[loop](../../pandora/einstein_time.mjs) returns the winner to the state
receptor. Each transition runs through the volume. The state numbering,
event vocabulary, feedback wire and interpretation of motors are supplied.
The pupil learns the transitions. It gets no teacher during a history.

This is a finite timing exercise. The caller must know whether a write
was accepted. A dropped message becomes an idle event. Einstein cannot
infer hidden delivery, measure elapsed time or diagnose arbitrary traces.
The separate catalog search tool remains in pandora/einstein.py.

## Reproduce

Run python -m pandora.einstein_school to rebuild the three checkpoints
and [scores](scores.json). This overwrites the local training outputs.
The school compares uninterrupted training with a restart halfway through
and repeats the frozen exam in another offline process. Run
python -m unittest pandora.test_einstein_time for a smaller check.
See the [lab entry](../../log/2026-12-17/1501-local-einstein.md).
