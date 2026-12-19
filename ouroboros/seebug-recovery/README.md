# When Seebug lets go

Run from the repository root with Node and the project Python environment.

```
python -B -S -m pandora retrofit
python -B -m pandora grow "Recover a Seebug cue" --body Seebug --test seebug_recovery --out FRESH_RUN
python -B -m pandora verify FRESH_RUN
python -B -m pandora.recovery_followup FRESH_RUN
python -B -m unittest pandora.test_seebug_recovery
```

Use a new folder for grow. To replay the saved comparison, substitute
ouroboros/seebug-recovery for FRESH_RUN in the last two Pandora commands.
The follow-up creates missing continuation files and checks existing ones.

```
python -B -m pandora.bug_play --lesson weak --cue M
python -B -m pandora.bug_play --lesson later --cue M
python -B -m pandora.bug_play --lesson continued --cue M
```

Change M to K or supply --edits W0 E1 W1. Watch the recalled bits,
arrival and the first changed eye. A successful walk can hide errors.
Compare individual probes in [followup.json](followup.json).

The [Council](../../council/README.md) asked whether the live reader
could release a stubborn interpretation without a practice clock.
[Comparison](comparison.json) records the first practice question at
index zero. Weak M crossed the threshold at 7 and released at 18.
Seven caps restored all seven misses. Moving the seven caps left every
miss unresolved in aggregate. The fixed two-question intervention tied
on this pupil but scored only 17/96 on the late reversal against 80/96
automatic. Ordinary continuation restored the last 16.

Mendel validates a reversible limit on the length of one row of eleven
weights. In the volume, pressure decays by 3% per exposure, adds sampled
path probability minus success and subtracts .04, floored at zero.
Only paths at least as probable as the calibration mean can add positive
pressure. Enter at healthy peak plus one, cap the norm at one, release
at healthy mean pressure. Healthy calibration, rule and rewards are
supplied. Weights and actual timing depend on experience. No anatomy
is removed. [Controls and limitations](../../log/2026-12-18/1610-seebug-recovery.md).
