# Pre-run prediction for BOLT's first compiled sensory circuit

The circuit receives time-aligned planar displacement estimates from the encoder and from the gyro plus accelerometer. It sees packet freshness and an explicit reset. The fixture name and simulated ground truth stay outside the circuit.

The exact shelf capacitor counts consecutive fresh samples at or above 100 mm of disagreement. A fresh sample below threshold clears the count. The shelf latch holds the event after three qualifying samples, until an explicit reset. Those two values are reference choices for these fixtures. Neither was calibrated on hardware or trained.

Expected result across the existing five fixtures, clean and noisy, with seeds 11, 23 and 47. All six slick trials should register disagreement and all 24 other trials should stay quiet. A deterministic trace checks the threshold boundary, a stale duplicate, interruption by a fresh agreeing sample, and reset while a high observation arrives. It also checks that the held event survives a fresh agreeing sample.

The current compiler should elaborate the same shelf definitions used by their independent cases. Compare every output at every tick across the full and pruned Python schedules, the JS schedule interpreter and the specialized JS emitted by the compiler.
