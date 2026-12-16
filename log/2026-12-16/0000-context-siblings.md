# Can siblings change independently?

[Shared volume experiment](../../two-surfaces/shared.json) · [Qwen calls](../../agent_shelf/communication/sibling_pilot/calls.jsonl) · [Replayed scores](../../agent_shelf/communication/sibling_pilot/result.json)

Before running, the shared-surface thread suggested a fixed mirror control. Start two logical siblings at the same address, append four verified examples with the opposite binding to just one sibling, and compare with four examples preserving the original binding. Mirror X and Y. Read both routes after restarting. Freeze the original prefix, storing only a text suffix for the new route. Predict a selective change on the eight original questions and eight fresh questions, with the frozen sibling unchanged. Expect switching directly to the other known prefix to be at least as accurate. Exchange the two pointers at fixed content to isolate the role of correct assignment. A switch is supplied routing and cannot establish learning. These are repeated greedy measurements on one local checkpoint.

## What changed

Qwen3 1.7B Q8 made 128 single-digit reads and two prefix preparation calls. All eight groups reused the 70-token parent prefix. Both parent snapshots retained their hashes. The untouched siblings reproduced 32/32 prior replies after a model server restart. Reproduction includes three prior mistakes.

| How the changed sibling received the new assignment | X to Y /16 | Y to X /16 |
|---|---:|---:|
| Keep prior binding | 0 | 3 |
| Reinforce old binding with four examples | 0 | 1 |
| Append four opposite examples | 8 | 12 |
| Select existing opposite prefix | 13 | 16 |

The append arm scored 10/16 on old pairs and 10/16 on fresh pairs. Direct lookup scored 14/16 and 15/16. Both solutions were on the shelf before this test. The experimenter supplied the switch. No learned routing or novel task transfer is established.

## Exchange with the shared-surface investigation

That investigation tested our observation that addresses can share storage. One symmetric volume matched two volumes on 1,879/2,048 joint decisions. Changing addresses after training dropped the result to 388. Restoring them brought it back to 1,879. This suggested adding a consistent rename and restoration to our planned swap. On our frozen replies, the two siblings together scored 58/64 with fixed routing, 58 after consistent renaming, 6 after swapping only the pointers and 58 after restoration. The append arm scored 49, 49, 15 and 49 respectively. These are interventions on recorded replies. The similarities do not establish a common physical mechanism.

Next withhold the correct pointer. Can the reader infer it from one verified example, and can it abstain if both stored rules predict that example equally well?

~~~powershell
python -B -m agent_shelf.communication.siblings --out spawn/local/siblings-repeat
python -B -m unittest agent_shelf.communication.test_siblings agent_shelf.communication.test_regulate
~~~
