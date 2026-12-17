# Flight school

The rhythm fly's learned pursuit port still produces a continuous urge.
A second live copy of its seed 11, 32-site colony now receives that urge,
two cue components, two local velocity components, measured height, a
constant and two stored values. All analog inputs after urge share a
1/256 conversion into small signals. Each call recomputes 12 ticks. Five
linear heads read only ticks 2–12. They supply forward, left, climb and
two rates of change of the stored compensation. The pilot has no access to
the world beyond its original API.

The labels in train.py come from the old controller's unclipped requests.
The source of the target altitude, damping, steering gains and compensation
remains human demonstration. The pilot no longer evaluates those equations.
Its two bounded memory integrators start at zero and the three command clamps
remain supplied. A read precedes this tick's write, so compensation lags the
old pilot by one tick. Pursuit, cadence, vision, motor board and physics stay
as before. This is offline distillation on one topology. No online training
or independent shelf qualification is claimed.

## Replay from the repository root

With Python, NumPy and Node, run

```
python fly/rhythm_handoff/flight_school/run.py
python fly/rhythm_handoff/flight_school/verify.py
```

The runner checks generated flight data against stored JSON, one fresh Node
process per arm. Pass an arm name to narrow the replay. The API packet uses
seed 263777. The prior arm uses the earlier pursuit pilot. The steer arm
zeros both horizontal command ports. Restart repeats the first visual triplet.
The separate vertical fixture changes the initial position by ±4 cm and
records the final height after 2.8 s of quiet sated flight. It leaves the
target, board, horizontal kick and physics unchanged. Its cut zeros only climb.
Fixed probes compare signed inputs at three heights and observe stored response
after 20 velocity samples. Their cut severs inter-group edges in the motor
colony, keeping pursuit connected. The edges arm tests this same cut
in the first triplet of visual flights.

To refit, run `python fly/rhythm_handoff/flight_school/train.py`. This rewrites
pilot.cjs from the frozen pursuit source, template and 2,048 synthetic
examples. Least squares can vary across numeric libraries. Use the checked-in
weights for exact replay. To try the circuit cut directly, call
`require('./pilot.cjs')(undefined,true)` in this directory.
