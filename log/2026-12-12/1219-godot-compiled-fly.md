# Godot runs the compiled fly board

The first engine target is Godot 4. The Python compiler uses the existing arrow64 field compiler to validate and flatten the graph, then emits a standalone GDScript schedule with the frozen coefficients. Only recurrent neurons consume the sparse sums. Emission preserves the export order of each consumed sum.

Fixed-input evidence on Godot 4.6, Windows. Two browser traces of 160 ticks each supplied eight input arrows. The verifier compared five two-component outputs for each trace on two interleaved instances, from startup and again after reset. All 3,200 components matched exactly. Changing the delay from lean to level to zero failed on level at tick 1 with expected −0.000254356261419 and observed −0.000739953236974.

Live evidence. The planar body's sensed target displacement and velocity were recomputed after every move. From starts 150 px away, the enabled body ended at 3.36 px and 3.58 px after three simulated seconds, and the disabled motor controls stayed at the start. Target and velocity sensing, body mechanics and acceleration readout are handwritten scaffolds. The frozen board supplied the arrows in both enabled runs.

The host's headless physics update p99 was 118.6 ms for the initial dictionary runner, 52.4 ms after skipping unused sums, and 16.5 ms after emitting the consumed sums as GDScript arithmetic. These were successive runs on one machine. The measurement includes the planar update and excludes rendering. The compiled result is ready for an original-body comparison. [Build and verification](../../volumes/GODOT.md)
