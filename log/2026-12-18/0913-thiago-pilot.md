# When should a local research companion abstain?

Thiago pilot #289, 8f6beb2e. Frozen intake 0909. Synthetic data only.
The kit's running majority suffers from balanced blocks. Lookup L140
suggests checking the receiver after a round trip. Reuse the official
counter, fresh factory and menu rotation tests. Predict a strict majority
of the last eight per context after two observations beats pooled counts
on independent draws with context-specific labels. Expect last-choice
recency to react faster after reversal. Report correct and answered over
all offers. Abstentions never score. No claim about a person's preferences.

Before testing freeze 240 independent uniform context draws with seed 811,
four shuffled labels and independent 20% switches to another label. Also
test a noiseless stream reversing halfway with a two-label rotation.
Compare to the pooled counter, plain per-context counter, global last
and per-context last choice. Report the first 16 post-change offers too.
Use only disposable stores for CLI, restart and deletion checks. Reject
premature reveals, stale writes and duplicates. No authority or execution.

## Results from the isolated scaffold

Run python -B -S -m thiago.bench from the repository root.
The [full synthetic record](../../thiago/synthetic.json) never loads a profile.
Forecast first, then reveal. Counts below are correct / answered / offered.

Across the kit's three seeds the pilot scored 48/48/72. Each seed gave
16 correct and 16 answered of 24. Menu reversal preserved predictions
and changing labels preserved the scores. Unseen contexts abstained.
Disconnecting learning gave 0/0/72. Rotating only the question gave
0/54/72. The pooled control got 0/18/72. The starter context counter
answered 60/72 correctly. The extra warmup costs coverage.

| Supplier | Independent noisy draws | Reversal | First 16 after reversal |
| --- | --- | --- | --- |
| Recent majority | 156/204/240 | 212/228/240 | 3/15/16 |
| All context counts | 179/235/240 | 124/233/240 | 0/16/16 |
| Pooled counts | 58/207/240 | 71/238/240 | 8/16/16 |
| Last in context | 157/236/240 | 232/236/240 | 12/16/16 |
| Global last | 47/239/240 | 50/239/240 | 4/16/16 |

On one fresh noisy seed abstention cost more correct answers than the
plain counter. Immediately after the switch the pilot made twelve wrong
suggestions in sixteen offers. No superiority or human benefit claim.
Check varying menu exposure on invented data before any extension.
No personal evaluation was authorized or performed.

## Local controls

Python 3.13 on Windows. The standard library CLI persisted each forecast
before accepting a reveal. Fresh-process replay, disabled default, separate
stores, duplicate and invalid input, correction, erasure, context isolation
and the interactive loop used temporary paths only.
Run python -B -S -m unittest thiago.test_pilot oppenheimer.test_thiago
oppenheimer.test_dependence on one line. 16 tests passed.
Pandora growth check initially lacked volumes in the sparse tree.
After expanding the checkout the same check passed ten tests, replaying
three improvements. Only disposable Needs paths were used.
The [pilot guide](../../thiago/README.md) distinguishes logical deletion
from physical wiping. No autonomous action, external model or history import.

Codex-assisted development and coordination. One assigned experiment
completed, zero GPT-free, no other assistance, unknown turn count.
Local standard-library runtime. Ten members unassigned in this separate
result. No matched trend. The original 0909 intake stays frozen.
