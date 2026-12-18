# When would another answer change my mind?

Try the same hidden question twice. Each digit names a record. The
target 34 asks whether Pandora can still suggest the intended tool when
records 3 and 4 disappear. Each probe withdraws a different pair from
a fresh copy. The scored withdrawal happens only after a commitment.

```sh
python -B -S -m pandora curiosity --target 34 --reserve
python -B -S -m pandora curiosity --target 34 --reserve --example
```

Look at `asked`. In the first run Pandora tests 12 and 56. Both routes
survive. She infers that 34 fails, because the six records in her past
experience always belonged to just two complete triples. Here a third
route survives any withdrawal. The second run gives her one measured
example of this possibility on other words. Now she asks about 13 and
14. Their shared record lets her answer correctly in both kinds of world.

Remove --reserve to change the world while keeping her experience fixed.
Try --price 20 to change the economics, or --budget 1 to shorten planning.
Prices, --wrong and --abstain are artificial integer losses. Lower is better.

## Reuse

Give `curiosity.Planner(rows, target, prices)` comparable past observations.
Each row maps every question and the target to a Boolean. Repetitions
supply frequency. For each candidate, partition consistent rows by reply
and add its price to the weighted best loss in both branches. Recurse up
to the budget. Stop if no improvement over answering or abstaining is
possible. Unknown combinations yield abstention. Ties among probes use
input order. The limits are 64 rows, 16 probes and three steps.

`investigate(planner, paid, budget=3)` calls a supplied local measurement
function only for selected probes. Its trace shows support, estimated loss
from stopping now and estimated loss including any future probes.
The caller owns measurement permissions and scoring. This offline lab uses
synthetic reviewed records and Pandora's analogy reader. It never contacts
a person, changes live routes or acts for a creature. A targeted probe
can still leave an unrepresented possibility invisible.

## Repeat the comparisons

```sh
python -B -S -m pandora curiosity --verify pandora/curiosity-study.json
python -B -S -m pandora.curiosity_stream
python -B -S -m pandora.curiosity_transfer
python -B -S -m unittest pandora.test_curiosity
```

The fixed sweep also accepts --study with a fresh output filename.
The tests repeat both follow-ups on third-vocabulary records. The
short-window Payoff experiment stays separate because it lost to
random skipping within the shifted blocks. See the [experiment
log](../log/2026-12-18/1023-curiosity.md) for scores and controls.
