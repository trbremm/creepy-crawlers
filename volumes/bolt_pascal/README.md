# Simulated BOLT, braking on a late repeat

Use Node 22, Python and the local Git object 99e4e9e9d11b1e4472e054f47658c811a1f83b2e. From the repository root run

~~~powershell
python -B -S volumes/bolt_pascal/prepare.py
node volumes/bolt_pascal/verify.cjs
~~~

The first command verifies or materializes the isolated snapshot. The second recounts the saved exam and repeats the first rescue. For the full comparisons use fresh output names. Each command refuses to overwrite its result.

~~~powershell
node volumes/bolt_pascal/pilot.cjs volumes/bolt_pascal/results/development_repeat.json
node volumes/bolt_pascal/drive.cjs volumes/bolt_pascal/results/drive_repeat.json
node volumes/bolt_pascal/brake.cjs volumes/bolt_pascal/results/brake_repeat.json
node volumes/bolt_pascal/exam.cjs volumes/bolt_pascal/results/exam_repeat.json
~~~

## Watch the change

Open [the exam](results/exam.json) at first.baseline[150] and first.brake[150]. Both histories are identical through tick 149. At the detected repeat the simulated wheels brake instead of coasting. At tick 230 the original trajectory is 10.81 mm on the approach side. The altered one is 12.38 mm on the retreat side. This is the moving Knock Twice arena with pose feedback. The source files stay unchanged. The harness temporarily wraps the in-process prototypes and restores them between arms. Run one comparison at a time per Node process.

## What supplied the behavior

The old delay-line classifier reads the older 64-slot logit in four blocks of 16. Each block's contribution is rescaled by the inverse of its cubic Bernstein weight at halfway, adding the common bias. Degree elevation gives five controls with the same vote. The original occupancy threshold consumes that vote. No extra observations or trainable parameters arise from this identity.

At onset a diagnostic parallel vote adds 16/6 to its middle control only when the older bit is high and some pulse sits at age 40-49. The difference from the neutral vote is then one. A single latch holds that bit. A direct implementation reads the same condition and stores it without polynomial arithmetic. Both trigger the same handwritten brake during the five-tick settling delay while a goal is absent. Only measured pose velocity and heading enter the brake. The arena receives the changed wheels and feeds back the resulting motion. The direct implementation is simpler.

The [exam log](../../log/2026-12-13/0131-bolt-late-repeat-braking-rescues-sixteen.md) records the limits. This wrapper is for simulated traces only. No physical control or light-memory policy changes.
