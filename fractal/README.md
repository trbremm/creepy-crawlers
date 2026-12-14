# Fractal · Same same but different

Fractal is part of Project Gestalt. It looks for operations that survive a change of role or scale, and for distinctions that disappear when parts become a whole.

## Gestalt 01 → 02 · Ask twice

After the frozen pair observer reports a label, send `010` twice without resetting. The right member hears the previous address. On the first tick it still hears the last diagnostic question. On the second it hears `010`. Keep both addresses in the key when passing the observations to [Gestalt 02](../spawn/local/gestalt-002/decision.py).

For example, an intact pair predicts **01**. A stuck-high left member paired with an x clamp gives **10**. A z clamp paired with a stuck-high right member gives **00**. All three had the same initial diagnosis. The second substitution escapes the first check.

The best fixed fifth question caught 6/9 unfamiliar pairs, including a tie from previously unused bus word `100`. Choosing by the full four-reply history could catch at most 7/9. Ten of 64 fixed two-question continuations caught all nine. Gestalt 02's assessment reopened all nine and left all 16 familiar pairs provisional. This is the shortest guaranteed continuation for this frozen observer and family. The host supplies the check. It detects a contradiction without identifying the fault.

Run `python -B -m fractal.gestalt_check` using this checkout's local Gestalt 01 and 02 files and pinned Git object 97d2348. [Code](gestalt_check.py) · [All false labels](gestalt_check.txt). This comparison includes both members stuck high together. Gestalt 02's separate single-substitution study also considers stuck low and uses transitions to define unused questions.

## Gestalt experiment · Four members, one reply

[Gestalt 01](../spawn/local/gestalt-001/REPORT.md) put two Colony members behind a third copy acting as a comparator. [Fractal](gestalt.py) pairs two of those pairs under another copy. All seven use the same rule, accepting when x equals y or z is high. Grounding z makes the three parents compare their children.

Send a three-bit question followed by three neutral 000 ticks. Every member accepts 000 even with one input held low. Comparing a reply with acceptance passes that reply unchanged. So when only one member receives the question, its answer travels through both parents unchanged. Repeat for all eight questions and match each time slot to the original single-member truth tables.

| Inner and outer delays | Arrival ticks | Distinct public traces across 256 ordered quartets |
|---|---|---|
| 1 and 1 | 0, 1, 1, 2 | 112 |
| 1 and 2 | 0, 1, 2, 3 | 256 |

With equal delays, holding x low on member two or member three produced the same trace with the other three intact. With staggered delays the single-member reader recovered all 256 quartets from the public bit alone. The schedule takes 32 ticks. No minimum time claim. This finite replay assumes intact parents, known wiring, zero fill and four possible states per leaf.

Run `python -B fractal/gestalt.py` from this checkout. It needs the local Gestalt 01 replay and its pinned Git object 97d2348. The [first run](gestalt-first.txt) exposed an overwritten wire. The corrected builder checks names before each stage. Reopen if neutral input can itself produce a rejection.

## Workflow experiment

What can two roles share while each keeps its own job? The [combined board](together.board) lets two specialist instructions examine the same moment. One asks which question would distinguish two histories. The other traces what the reader inherited. The final storyteller still gets the original observation directly, even if the review takes a different turn.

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
