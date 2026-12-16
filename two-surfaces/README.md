# Two surfaces, one volume

[Prediction](../log/2026-12-16/0000-two-surfaces-prediction.md) · [Material and experiment](../pandora/surfaces.py) · [Evidence](evidence.json) · [Checks](checks.json) · [Mirror follow-up](mirror.json)

## What experience changed

Mendel compiled the existing rolling genome. This isolated mechanical school uses its 107 spring locations and the previous contact Laplacian L. The 11 leftmost and 11 rightmost bond midpoints receive pushes. There is no clock, label, phase or frequency input to the material. The simulator supplies a common numerical step and the experimenter schedules pushes and observations. No motor loop, LLM or hardware is involved.

For 1,600 updates the left surface receives a .45 rad/step cosine and the right a .85 rad/step cosine, with independent random initial phases. Swap the assignments in a separate matched life. Stiffness is K = .08 I + .85 L. Momentum retains .92 each step, then receives the external force minus K times displacement. Displacement advances by momentum divided by local mass. The supplied plasticity law subtracts .008 times local incoming load times local velocity change from the mass, bounded to [0.4,3]. Incoming load includes neighbouring stress and excludes the site's own diagonal restoring force. This builds on the [earlier cube](../spawn/local/neuron-self-tuning/README.md). Momentum is preserved when the mass changes. No reservoir cost was modelled.

Cold restart retains only mass. Compare forced response at each face from a discrete spectral solve and direct integration. Across seeds 1201–1216, swapping histories reversed the ordering of the strongest peaks every time.

| Exposure | Left peak | Right peak |
|---|---:|---:|
| Unchanged | .2725 | .2750 |
| Slow left, fast right | .2375 | .3100 |
| Fast left, slow right | .3125 | .2375 |

Peaks are in radians per step, on a .0025 grid. Mass reached neither bound. The peaks separated, but did not converge to the input tones. For example, on the slow left surface the gain at .45 fell from 3.63 to 2.58. These observations establish history-dependent spectral change and leave frequency matching open.

## Two relationships in one snapshot

Both faces now receive both tones. For each tone separately the phases agree or differ by half a cycle. Both bits must be correct, so chance is 25%. A continuous trajectory uses 256 episodes per life. Independent common phases change each episode. Read once after 80–120 steps. A ridge classifier calibrates on the first 128 snapshots and scores the last 128 with common frequency drift up to 4.5%, increased amplitude variation and noise. The material stays frozen. The reader sees no time, input history or trial number. A supplied nonlinear measurement at each undriven interior site is squared displacement plus squared velocity, a dimensionless proxy for activity. It is not physical energy. Classifier labels exist only at the external reader.

| Observation | Both correct / 2,048 |
|---|---:|
| Plastic interior | 1,672 |
| Original fixed interior | 1,597 |
| Uniform mean of acquired masses | 1,657 |
| Permuted masses | 1,628 |
| Opposite childhood | 1,514 |
| Left alone / right alone | 544 / 470 |
| Independent oscillators, matched spectrum, all sites | 555 |
| Spatial average only | 639 |
| Interior without cross term | 553 |
| Cross term alone, diagnostic | 1,885 |

The two single-source trajectories sum to the joint trajectory within numerical tolerance. Adding their squared activities separately removes the interference term. Subtracting that sum from the joint measurement isolates it. This diagnostic requires access to individual-source runs. The plastic gain over the original fixed material was 3.66 percentage points, paired seed bootstrap 95% interval 1.46–5.66. Against matched mean mass the interval was −1.32 to +2.64 points. Local adaptation has not proved necessary. The pilot (61–62) is separate.

## A physical route to the cross term

[Mirrored simulation](../pandora/surface_mirror.py), fresh seeds 1301–1316. Give one copy both forces and reverse the right input on its partner. Compare corresponding squared activities. For local contributions a and b (each a displacement and velocity pair), the difference is

    ‖a + b‖² − ‖a − b‖² = 4 a·b

Both inputs are present continuously. No isolated-source recording or reference oscillator is needed. The apparatus supplies the seam and the subtraction. Reversing the other input gives the same squared activities. Reversing twice cancels the seam. The two volumes cost twice the tissue.

| Fresh comparison | Both correct / 2,048 |
|---|---:|
| Single adapted volume | 1,688 |
| Mirrored pair | 1,863 |
| Reverse left instead | 1,863 |
| Second copy with ±3% local mass mismatch | 1,835 |
| Two identical paths subtracted | 512 |
| Sum in place of difference | 538 |
| Mirrored pair with fixed masses | 1,888 |

The strongest result concerns interference. The fixed pair performed at least as well here. The test does not show autonomous formation of a seam, phase recovery for arbitrary angles, a biological brain rhythm, or a learned action. A useful next test would ask one tissue to form the opposing paths itself and expose their difference locally without a supervised reader.

## Reproduction

From the repository root with Python and NumPy, choose a fresh directory.

```sh
python -m pandora grow "Do it" --body Frankenbolt --test surfaces --out my-surfaces
python -m pandora verify my-surfaces
python -m pandora.surface_checks my-surfaces
python -m pandora.surface_mirror my-surfaces
```

The main audit was repeated in a fresh process. The spectral checks independently matched both driving tones in both histories on all 16 seeds. The mirror test uses its own seeds and preserves the sign invariants numerically.
