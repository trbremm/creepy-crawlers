# T1 in a shoebox

[Prediction](../log/2026-12-16/0000-t1-box.md) · [Results](measured.json) · [Live trace](settled/window-01.jsonl) · [Checkpoint](settled/window-01.json)

One 25 s motor window, 20 units maximum, T1 off charge at 4.09 V. An earlier startup ended before rolling. The completed run stopped with five quiet samples. Five collision notifications cannot identify wall contacts. Angles are robot commands in degrees, not measured paths.

Pandora used the validated Mendel card in request.json and forked the previous ring memory in parent.json. The PC ran the live volume offline from the hive and exchanged sensor readings and commands with T1 over Bluetooth. No ordinary memory or firmware update. Each of 107 seams tracks its own absolute filtered load with a supplied 0.65 s time constant and bounded resistance, retaining the older fatigue and stiffening dynamics. No direction or desired flip rate is specified.

Six polarity changes before rolling, 45 by seven seconds and 50 total. All 46 powered requests in the final five seconds fell between 143° and 145°. In two frozen continuations starting five seconds before the end, the same sensor data and state gave circular means of 143.8° with the existing signs and 323.8° with only signs restored to +1. Both freeze learning. This measures a causal effect on commands under replay. The robot only ran the adaptive condition.

With the previous rule the frozen pair also separated (164.2° and 323.9°). Carrying only the final signs into quiet fresh tissue gave 156.9° versus 323.3° for neutral signs. Zeroing velocity, speed and acceleration in the recording still gave 27 flips and a 141.7° transplant. Other signals and inherited state remain. The box alone cannot be credited with creating this preference.

Neither rule split final signs under ±1% motion scaling within any of 11 matched 20-frame segments. Opposite microscopic initial bend perturbations gave identical encoded commands and final signs. The mean number of seams within 5% of switching after updates fell from 0.377 to 0.172. No evidence here of sustained criticality or individuality.

Reproduce offline from repository root with the original session-0011 available for the first check.

    python -m pandora verify frankenbolt-box
    python -m pandora.critical_stream frankenbolt-box frankenbolt-box/settled/window-01.jsonl

The latter asserts all 239 intents and final state. Probe tuples give speed, rounded heading and raw heading. Frozen tail tuples give powered count, circular mean and resultant length. The 231 open-frame differences compare encoded commands on identical inputs, without a second physical trajectory.
