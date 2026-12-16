# What must stay separate?

Prediction before running. Four addresses in the seed 11 uniform tree have two byte-identical pairs of prompts. Freeze each local Qwen prefix and compare private versus shared snapshots on the original four queries and four new ones per address. Expect identical replies with half the serialized slot bytes. Check that the restored tokens were used. Preserve addresses, then separately remove each non-root destination by sending only its reads to its immediate parent. Expect some formerly correct reads to fail. Score the 256 later phases by replay, separate from actual completions.

Regulation. A supplied feedback controller can change a synthetic router's admission threshold between blocks. Use six blocks of structured labels, six of independent labels, six structured again, plus the reversed schedule. Each block contains a new stream. Compare thresholds 0 through .30 in steps of .02 on earlier calibration evidence. Carry the selected threshold into the next block. Pick highest calibration accuracy and break ties toward fewer branches, then toward the current threshold. Compare against a threshold fixed on separate development streams, the old .02 setting, zero and shuffled versions of the feedback schedule. Measure on unseen later phases. Flip one recent training label to test fragility. I expect fewer spurious branches under noise. Only call feedback useful if it also improves accuracy over the fixed and shuffled controls. A threshold chosen by supplied code cannot establish spontaneous criticality.

## Results · four addresses, two frozen prefixes

[Model calls](../../agent_shelf/communication/regulation_pilot/calls.jsonl) · [Slot measurements and address cuts](../../agent_shelf/communication/regulation_pilot/sharing.json)

Qwen3 1.7B Q8 served four private addresses and then the same addresses using two shared snapshots, with a fresh process per condition. A separate process created the four reference snapshots. The pairs 0/2 and 1/3 had identical binary hashes. Every first read reused 70 tokens. All 32 paired digits matched, including mistakes. Their serialized storage requirement fell from 32,120,016 to 16,060,008 bytes. All originals stayed on disk for this test. No inference speed or live RAM claim follows.

Replay each address's eight model replies at 256 later phases. The same 64 reads supply both replay conditions. The routing cut replaces just the named destination with its parent and leaves deeper destinations accessible.

| Routing | Correct / 2048 | Phase addresses changed |
|---|---:|---:|
| Private or shared | 1938 | 0 |
| Remove destination 1 | 1656 | 47 |
| Remove destination 2 | 1842 | 16 |
| Remove destination 3 | 1890 | 8 |

Share immutable prefixes while the histories are identical. Keep distinct routing addresses. A useful next test is to teach just one sibling a changed mapping and check whether it can detach and learn without changing the others.

## Results · threshold feedback

[Uniform](../../agent_shelf/communication/regulation_pilot/uniform.json) · [Cycle-weighted](../../agent_shelf/communication/regulation_pilot/cycles.json)

This is a deterministic router school. Twelve paired runs each use two 18-block schedules with opposite starting regimes, 432 blocks per weighting. Every block starts a fresh tree with 192 training, 96 validation, 224 calibration and 256 evaluation events. The threshold alone carries forward. Noise is an independent fair binary label. The fixed control won at threshold zero in 24 separate development blocks for both weightings. Validation still gates growth at zero. Shuffle reorders the same thresholds within each schedule.

| Weight | Feedback | Fixed | Shuffled | Original 0.02 |
|---|---:|---:|---:|---:|
| Uniform | 73.79% | 73.88% | 73.88% | 73.67% |
| Cycle zeta | 72.98% | 73.17% | 73.06% | 72.74% |

Compared with fixed, uniform feedback removed eight branch admissions across noisy blocks and seven across structured blocks. It lost 96 correct predictions overall. Cycle weighting removed four and twelve respectively, losing 212 correct predictions. Neither beat fixed in any of the twelve paired runs. The shuffled schedule suppressed even more noise branches. The gain against 0.02 alone is insufficient. This feedback rule did not demonstrate regulation near criticality.

## Reproduce

Use fresh output directories. The sharing experiment uses the local model server. The regulation sweep runs without inference.

~~~powershell
python -B -m agent_shelf.communication.sharing --out spawn/local/sharing-repeat
python -B -m agent_shelf.communication.regulate --out spawn/local/regulation-repeat
python -B -m unittest agent_shelf.communication.test_regulate
~~~
