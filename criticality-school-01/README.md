# What time is it inside a volume?

[Criticality prediction](../log/2026-12-16/0000-criticality-prediction.md) · [Wave prediction](../log/2026-12-16/0000-waves-prediction.md) · [Material](../docs/frankenbolt/critical.mjs) · [Six-way experiment](../pandora/wave_bank.py)

## 1. Removing the growth trigger

Mendel compiled the original rolling genome. The experimental material keeps its 107 bonds and original sensor, drive and readout. No split detector, new site, curiosity objective or external decision to grow. Every 100 ms a bond transmits its strain with gain proportional to a replenishing local reserve divided by 1 + 5z². The supplied scalar z represents a bend that changes transmission, without moving the XYZ sites. After the ordinary diffusion and sensory drive, strain saturates smoothly. With normalized strain x and small random imperfection f, the updates are

    E += .08 (1 - E) - .025 E x²
    z += .15 [z (x² - .15 - z²) + .15 f]

Thus compression can destabilize a flat spring by design. The material decides the distribution of bends under exposure. Exact zero imperfections and zero initial bends remain flat. The dimensionless reserve is a model of availability, with no claim of physical energy conservation.

[Live development and cold probes](evidence.json) · [Independent linearization](modes.json)

Sixteen seeds per gain each experienced 32 blocks of illumination and intermittent mechanical restraint. Only the bend map survived into a separate fixed-input assay. An external nearest-centroid reader calibrated on 24 short and long intervals, then scored 24 new intervals per seed using different durations, illumination and noise. The outcome is access to elapsed time at the drop. It is not motor success.

| Gain | RMS bend | Ten-step disturbance at rest, before → after | Driven after | Fixed vs bending, out of 384 |
|---|---:|---:|---:|---:|
| 0.788 | .00059 | .092 → .092 | .076 | 384 / 384 |
| 1.00 | .00077 | 1 → 1 | .382 | 384 / 384 |
| 1.12 | .065 | 3.11 → 2.53 | .076 | 384 / 384 |
| 1.28 | .169 | 11.81 → 3.13 | .085 | 256 / 384 |
| 1.50 | .246 | 57.66 → 4.09 | .187 | 192 / 384 |

The resting test freezes shape and starts from zero strain and full reserve. The driven test perturbs the developed state before a common light sequence. Both measure the strain norm ratio for a uniform perturbation after ten steps. The frozen Jacobian independently reproduced all 80 resting ratios. Its mean largest eigenvalue at 1.28 was 1.121 after exposure, still above one. The driven ratio is specific to one direction, time window and input. No proof of a critical phase or autonomous convergence to criticality.

At 1.28 the mean within-cloud correlation of bend magnitude with accumulated load was .91, versus .09 with loss of single-bond discrimination. Uniform attenuation matching mean transmission and shuffled bends also recovered 384/384. The original unmodified animal's strain assay already scored 384/384. Locality was unnecessary on this task. On [one-tick gaps](challenge.json), bending yielded 578/1152 at gain 1.28 and 576/1152 at 1.50. Chance is 576. That prompted a different material question.

## 2. Where waves enter

[Replay](waves.json) · [Fresh independent sequences](waves-fresh.json) · [Six durations mixed together](bank.json)

The wave test is an isolated mechanical simulation on the same adjacency. It adds momentum explicitly. For the normalized bond Laplacian L, update velocity by v' = .8 v − (.08 I + .85 L) u + sensory force, then displacement by u' = u + v'. No sinusoidal carrier is supplied. The contact geometry generates damped modes spanning about 0.44–1.69 Hz at this simulation step. A point impulse rang with sign changes and decayed to displacement norm 0.000014 by step 100. No self-sustaining rhythm was observed.

The independent Python reconstruction matched every original close-gap local score. The two high-gain maps share the same light draws, so use one set of 16 seeds for comparisons. On fresh interval pairs with independent order, the coupled snapshot scored 1152/1152 and isolated equal-frequency springs 1146/1152. Averaging the coupled cloud gave 862/1152. Concatenating four frames gave 1074/1152. The reader matters.

For the harder follow-up one decoder per seed had to distinguish 0.5, 0.6, 0.9, 1.0, 1.4 and 1.5 s simultaneously. Each continuous stream includes 72 training and 72 test examples in shuffled balanced blocks. Test illumination and noise differ. The reader sees a single instantaneous vector after the drop. Labels and event times are available only to the evaluator. Per-life choice among 14 common stiffnesses uses 36 training and 36 validation examples before refitting all six centroids. All 16 coupled lives beat that selected common-frequency comparison.

| Material | Correct / 1152 |
|---|---:|
| Native diffusion | 1034 |
| Shared frequency at mean stiffness | 886 |
| Shared frequency selected by validation | 1078 |
| Best single shared setting in hindsight | 1098 |
| Coupled volume | 1147 |
| Independent oscillators with the same frequency spectrum | 1150 |

The independent bank uses one fixed shuffled assignment of eigenfrequencies. The three-example gap cannot establish superiority. The useful finding is that several timescales can coexist in one instantaneous response. Coupling was unnecessary for this scalar input. The original late light drop synchronizes the observation. The brain has yet to select its own observation times or exploit these modes in behaviour. A stronger spatial test would present simultaneous inputs on separate surfaces and ask for their relative phase under common timing drift.

## Reproduction

Run in the repository root. Supply a fresh directory for the initial command.

```sh
python -m pandora grow "Run it" --body Frankenbolt --test critical --out my-criticality
python -m pandora verify my-criticality
python -m pandora.critical_modes my-criticality
python -m pandora.critical_challenge my-criticality
python -m pandora.waves my-criticality
python -m pandora.wave_bank my-criticality
node pandora/test_critical.mjs
```

The first attempt exposed an alias in the saved continuation record. A deep copy corrected it. The repeated sweep, fresh-process continuation, native parity, symmetry, recovery and independent mode checks passed. The original organism and its checkpoints are unchanged. No hardware commands or model calls.
