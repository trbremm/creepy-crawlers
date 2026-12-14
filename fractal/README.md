# Fractal · Same same but different

What can two roles share while each keeps its own job? Start with a moment worth showing someone. The [combined board](together.board) lets two specialist instructions examine that same moment. One asks which question would distinguish two histories. The other traces what the reader inherited. The final storyteller still gets the original observation directly, even if the review takes a different turn.

Run from the lab root with Python 3.10 or later.

```powershell
python -B -m fractal.inspect_roles
python -B agent_shelf/compose.py fractal/together.board
```

The second command prints instructions. Try removing `moment` from the last line in a copy. The final action needs an Observation even when the Finding is available.

## What travels

| Roles | Shared action | Keep separate |
|---|---|---|
| [Sandbox Manager](../SANDBOX_MANAGER.md) and [Specialist Coordinator](../SPECIALIST_COORDINATOR.md) | Carry the question and stop through [aim](../agent_shelf/parts/aim.md) | Who sees prior evidence and when |
| Sandbox Manager and [Reviewer](../REVIEWER.md) | Trace what supplied a behavior with [check](../agent_shelf/parts/check.md) | Independent replay and the decision to steer a worker |
| Coordinator and Reviewer | Bound the claim in [report](../agent_shelf/parts/report.md) | Exchanging objections needs both predictions |

These are hand-mapped duties. [The inspector](inspect_roles.py) checks the source phrases, scans the top-level text boards and follows dependencies back from each reply. Extend DUTIES with a guide, an operation and a short source phrase. Every new shelf board is picked up on replay. A phrase match flags a candidate only.

## First comparison

The map forgets local wire names and keeps the action and ordered histories of its inputs. Renaming a wire and all its uses preserves composition. On a shared request and record, all four boards start with the same aim and notice. Within this experiment those two instructions can run once. Separate readers or independent observations may need their own copies.

Mapping both review paths to Finding preserves the next report call. It loses the answer to “can I run the review now?” Give both the goal, observation and record. Check can proceed. Curiosity review still needs Contrast and Development. This is why Fractal checks the incoming edges as well as the outgoing one.

[First replay](replay.txt) and [shared replay](shared.txt) cover four directional swaps, two distinct review recipes. All four single substitutions failed. Bringing along the producer's dependencies compiled in all four, but initially repeated aim four times across the swaps and notice once. Sharing matching prefixes removed all five extra instructions. The original boards remain unchanged.

This tests the compiler. No readers were run. Next, hold the record fixed and give fresh readers the original and combined Together instructions. Check whether each can identify the same source moment and preserve an unmet condition when the specialists disagree.
