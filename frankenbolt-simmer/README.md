# What survives a growth reset?

[Prediction](../log/2026-12-16/0000-simmer-prediction.md) · [Summary](summary.json) · [Live twins](live.json) · [Fresh offspring](child.json)

## Random starts

Pandora ran the fixed Frankenbolt founder with Mendel's unary extension. Each of 2,048 families got 2–24 independent fair left/right pulls, 26,748 dots in all. Only the counts on the two arms persist, so there were 202 distinct starting texts. Random bends in undriven tissue ranged from −0.18 to +0.18, below the smallest contact gap. Equal text does not mean equal shape.

The GPU screen used one recorded twin's strain and mobility discrepancy for 96 exposures (4,032 ticks). Four replicas per family made 8,192 material runs. In order they had the original bend, another bend, the original bend without seam coupling, or the original bend with no initial marks. A fifth matched run cleared resting deformation, tip charges, transcript and oscillator motion whenever either end extended. Both ends writing together count as one reset. The screen held sensory and feedback traces fixed. These were not independent rolling animals.

| Exposure | Mean absolute bend difference, alternate starts | Different texts out of 2,048 |
|---|---:|---:|
| 0 | .0953 | 0 |
| 8 | .1101 | 5 |
| 24 | .0409 | 1,051 |
| 48 | .0180 | 1,512 |
| 96 | .0124 | 1,498 |

Severing the folded contacts changed 1,020 final texts. Resetting changed 1,803. There were 6,867 resets across 2,017 subjects. At least one tip exhausted the greedy folding path temporarily in 672 reset runs versus six matched continuous runs. A blocked tail oscillates, without touching or sensing tissue, until the next successful refold. No failures at the reset instant or final step in the reset screen. This measures a limitation of the supplied greedy fold, not a physical law. A second reset run reproduced all saved arrays at all four checkpoints. The obstruction log records age in feedback updates, −1 before the first reset.

## Does movement change?

First eight families in birth order. Two opposite restraint histories per family and treatment, giving 80 rolling simulations. Each received its own movement feedback on a common wave schedule. The full reset also cleared wave displacement, velocity, fast and slow traces, pressure, motor field activity, exploration phase and speed expectations. The body retained its position and velocity. The matched no-write control cleared at the same instants while retaining the original text. The grow-and-reset group experienced 69 resets across 16 animals.

Scores are mean extra displacement in mm in four fresh paired 3.2-second tests under the previously restrained wave relationship. Larger values mean a stronger anticipatory response. New offspring began unbent, inherited the final text only and learned over eight exposures without new writing or resets. The cut group retained its experimental seam cut.

| Treatment | Parent | Offspring |
|---|---:|---:|
| Keep state | 11.322 | 4.688 |
| Reset on growth | 3.851 | 4.669 |
| Matched resets, no writing | 3.784 | 4.610 |
| Start empty, allow growth | 11.312 | 4.405 |
| Cut seams | 11.319 | 4.649 |

Growing through resets beat matched no-writing resets in 7/8 parent pairs by a small mean 0.067 mm. The small offspring difference cannot separate inherited specialisation from the effect of extra length. Offspring were tested after relearning, so this is not evidence that a learned skill survived erasure. One common schedule and eight families are exploratory. No live hardware, LLM or automatic promotion. The supplied oscillator, loading threshold, greedy refolding and motor scaffold constrain the result.

## Repeat

Use a fresh destination, CUDA PyTorch and Node with permission support. The main command includes the reset and rolling cohorts. Verification compares a 100-step batch check with the earlier chain, rebuilds all 8,192 starts, checks the parent scores and reproduces all 80 offspring from their saved strands. The separate reset replay here lives in recheck.

```powershell
python -m pandora grow "Let's try lots of randomness in the beginning. Let's do many gene pulls and let them simmer. Go big" --body Frankenbolt --test simmer --out simmer-repeat
python -m pandora.simmer_report simmer-repeat
python -m pandora verify simmer-repeat
```

