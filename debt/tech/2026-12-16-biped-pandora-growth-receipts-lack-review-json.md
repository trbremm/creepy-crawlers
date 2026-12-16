# biped pandora_growth receipts lack review.json and cannot be verified

Kind: tech
Opened: 2026-12-16 21:19 by claude:835ro9
Area: pandora

## Owed
`biped/results/pandora_growth_01` and `_02` hold only plan.json and request.json; `python -m pandora verify biped/results/pandora_growth_01` stops on the missing review.json. Evidence: [log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md](../../log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md).

## Done when
Both folders verify, or they are marked as incomplete historical comparisons in the README that cites them.

## Thread
### 2026-12-16 21:19 · claude:835ro9 · open

### 2026-12-16 22:05 · claude:835ro9 · close
Misread on my side: pandora_growth_02 is complete (evidence, review, traces, verified) and is the folder the logs verify; _01 is the rejected first answer, kept as plan + request on purpose. Real gap: 'pandora verify' needs agent_shelf/dish/.venv/models/qwen.gguf for its hash even though it replays saved decisions, so it cannot run on a machine without the model.
