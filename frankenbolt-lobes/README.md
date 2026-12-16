# Two lobes in a noisy shoebox

[Prediction](../log/2026-12-16/0000-two-lobes.md) · [Genome](genome.json) · [Compiled board](board.json) · [Runs](results.json) · [Five more seeds](followup/results.json)

![Three paths per wiring](paths.png)

Each line follows the simulated center of Frankenbolt for 30 seconds from rest. Dots mark endpoints. The three seeds share the same starting point and the noise sequences are paired across arrangements. One additional noise-free trial per arrangement gives 36 initial trials. All replayed exactly in a fresh process. Five new noisy seeds for each of the two corner cases bring the total to 46.

## What to look for

* One lobe with velocity and one with no input, or one axis per lobe, ended within 0.5 mm of the reachable lower-left corner in all 16 noisy trials including follow-ups. They remained within 2 mm continuously for the final 10.0–17.66 seconds. Walls can trap a persistent directional bias. No corner coordinates entered the brain.
* Reflecting the vertical velocity for one lobe produced long, shallow crossings. All three reached both side walls and avoided the top and bottom. With both components reversed, mean individual output magnitudes over the last 20 seconds were equivalent to 10.1–10.4 mm/s, yet the combined request averaged just 0.39 mm/s. Strong activity can produce a quiet ball.
* Two lobes with identical input stayed identical. This is equivalent to one 16-volume chain with the same input. It cannot demonstrate a benefit from cooperation. With shared acceleration the ball moved only 4–6 mm from its start despite travelling 36–43 mm.
* Mixed velocity and acceleration went in opposite directions on different seeds. At seed 29 the ball reached the upper right then came partway back. The original 32-volume chain travelled 26 mm in quiet conditions and 301–448 mm with noise.

## Mechanism and limits

[Mendel](../mendel/lobes.py) checks the earlier 256-piece recipe and compiles 32 identical clouds. Each holds its own recurrent field, transmitter and moving 3D geometry. [The runtime](../volumes/lobes.mjs) instantiates the 20 ms material update. Its 128-tick serial probe matched the Python field to within 8.0e-16 at the final output. One-tick joins carry each cloud's output to the next. The original has one 32-cloud path. The pairs have two independent 16-cloud paths sharing the moving body. The mean of their final vectors times 0.045 m/s requests rolling velocity. No steering, reward, goal, external teaching dose, hive or hardware. Checkpoint restoration of the brain midway through each live run matched 12 more ticks and full tissue state. The body continued during this test. No learning or transfer to a physical robot established.

[The twin adapter](../pandora/lobes.mjs) uses a 300 × 180 mm box with a 36 mm radius ball, four 5 ms physics steps per observation. Velocity and acceleration are divided by 0.045 m/s and 0.45 m/s². Gaussian sensor noise standard deviations are 0.001 m/s and 0.01 m/s². Shared inputs share noise. Axes preserve coordinates. One reflection negates y, two restore it. Swapping the two lobes in the mirror and split conditions preserved commands and positions in 100-tick tests. These are wiring experiments on the same initial conditions, with no attempt to model every real BOLT sensor. Contact counts in the JSON include repeated solver contacts along a wall.

Trace names give wiring, seed and noise flag. Each gzip file holds rows in [column order](request.json) with position after the step, sensory readings before it, lobe outputs, requested velocity, allowed and delivered speed, heading and cumulative contact count. The serial condition has a zero placeholder for the second output. Alignment is the cosine between flattened lobe outputs during the last 20 seconds. The serial placeholder has no meaningful alignment.

## Replay from the repository root

    python -m pandora verify frankenbolt-lobes
    python -m pandora.lobe_corner
    python -m pandora.lobe_paths

The last command redraws [the vector plot](paths.svg). A useful next test would move the start close to the opposite corner and rotate the sensor frame independently of the box.
