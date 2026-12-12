# BOLT electrical capability probe and energy ledger

The pinned SpheroV2 wheel binds calibrated voltage and per-amplifier current for RVR and leaves those methods out of the BOLT wrapper. The BOLT wrapper does expose supported Power commands, so the first implementation requests readouts only when their command IDs are advertised. This separates firmware capability from the client wrapper.

An isolated fake transport advertised voltage and current, withheld battery percentage, and failed one amplifier response. The probe requested only advertised channels and surfaced the failure. A synthetic supply trace yielded 0.38 J on valid intervals and 0.26 J above a known idle load. The reader marked 0.60 s unmeasured. Passive Bluetooth discovery found zero BOLTs, so this is software evidence only. The first physical comparison remains awake idle, repeated starts and a continuous roll.

[Prediction](1421-prediction-for-the-bolt-energy-port.md) · [Hardware handoff](../../sphero/MOTOR_ENERGY.md)
