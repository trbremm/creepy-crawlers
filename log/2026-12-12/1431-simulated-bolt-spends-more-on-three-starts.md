# The modeled BOLT spends more on three starts

The energy bench uses the live toy's rolling body with the same firm floor and raw drive level. Both rolling cases traveled 1.200 m during a common 7.64 s window. The continuous trial used 1.276 J of modeled drive energy and the three-start trial used 2.259 J. Awake idle accounted for 2.903 J in each case. The stops settled before each restart.

The per-motor estimate uses the signed average terminal voltage and a back EMF term from rim speed. The simulation assumes a 3.8 V supply, 4.5 ohms per winding and a 0.38 W awake load. Its drive meter excludes awake idle and assumes no return to the supply during braking. A fixed wheel-speed check finds higher estimated power at zero motion than at cruising speed for the same applied command. The physical side swap exchanges the left and right readings.

Both live pilots use this meter on their applied commands. A comparison of the existing live-calibration test with the release base produced the same trace and pre-existing assertion failure. The energy observer does not enter the pilot's policy. These are modeled electrical values and do not establish the real BOLT's current or motor efficiency.

[Prediction](1426-prediction-for-simulated-bolt-motor-energy.md) · [Hardware handoff](../../sphero/MOTOR_ENERGY.md) · [Saved totals](../../sphero/results/bolt-motor-energy-20261212.json)
