# Which pursuit came back?

Try the [saved circuit](pursuits/circuit.json) from the repository root with Python and NumPy.

~~~powershell
python -m language_shelf.episode_play resume
python -m language_shelf.episode_play fresh
python -m language_shelf.episode_play fresh --cue it --swap --delay 101
python -m language_shelf.episode_play forget
~~~

Both beetles follow the light, get hungry, stop, chase the moth and come back to the light. Try **stop the earlier one**. The resumed beetle stops. The fresh one keeps following. Change the last words to **stop it** and both stop. Under this convention “it” selects the target of the focused pursuit. In ordinary conversation it could refer to the light without identifying a particular pursuit. The two intentions can have exactly the same words.

The [old stop](chain.json) found no support after one hungry tick. The new lookup finds one experienced light pursuit even after stopping, two after a new start and zero after forgetting. A duplicate is a reason to ask which one. The first experiment supplied the return address. The final [173-step schedule](episodes.py) derives it from ordered roles and actual prior activity for unique matches. The caller still says **resume** or **new**. An identical sensory history without a boundary cue cannot tell us which the speaker intended.

## How little survives?

[Future refinement](episode_classes.py) starts with two occupied beetle→light lanes. The first has run and the second was written hungry. Allow fed or hungry ticks, optionally stopping, resuming or marking either lane. No further allocations. Explore the compiled feedback queues and split states until no future answer or successor class distinguishes members. The original 43→5 was a different program and alphabet.

* With weather alone only two states were reachable and their future activity was identical. Start instead from all 64 states reached with edits. On this fixed set, future weather alone needs **two** activity classes. Allow addressed edits and it needs **three**. A shortest witness is stop lane 0 while fed.
* The three classes are a disconnected route or a route to either lane. Resume connects, stopping the connected lane disconnects, hunger gates the output. This rule agrees on successor route and activity for all 64 × 14 transitions. That is a minimal three-state machine for this output, representable in two fixed bits. It needs no separate episode payload. The addresses still exist in the intervention vocabulary.
* Asking for both ever bits gives three classes, both marks four, the joint output (activity, ever, marks, focus and open flags) 64. Here “mark” is an externally set milestone, independent of how long the beetle moved. The test does not measure continuous progress or prove a universal minimum.

### Where a shortcut broke

[Replay and counts](episode_results.json). Each cell counts distinct messages that require conflicting answers, not errors or independent trials. Compare 576 histories varying two ordered pairs, first activation, first mark, final focus and placement. Read after two hungry blanks. Ask whether beetle→light ever ran, whether the first lane was marked, and whether following survives a fed stop of the first lane. The three historical summaries also get the currently focused ordered pair. The connection and episode views use relative first/second order.

| Message | Distinct | Ever? | First marked? | Survives? |
|---|---:|---:|---:|---:|
| Current activity by lane | 1 | 1 | 1 | 1 |
| Plus previous activity | 1 | 1 | 1 | 1 |
| Global ever | 6 | 6 | 6 | 6 |
| Sets of actors and targets | 66 | 0 | 66 | 36 |
| Set of experienced ordered pairs | 66 | 0 | 66 | 36 |
| Focused lane alone | 2 | 2 | 2 | 0 |
| Two ordered records with ever, mark and focus | 288 | 0 | 0 | 0 |

I expected the participant sets to fail. The focused pair gave away enough in this panel. Add a third pursuit. Among all 216 triples, six of 72 participant messages now conflict. Here is one such collision.

| First | Second | Focus | Did beetle follow light? |
|---|---|---|---|
| beetle → moth | moth → light | moth → beetle | No |
| beetle → light | beetle → moth | moth → beetle | Yes |

Both have the same actors and targets. Even a perfect reader of those sets cannot reconstruct the missing pairing. Keeping the pairing still loses which of two identical pursuits to edit. These comparisons project the same histories onto candidate messages. They do not train seven networks.

## What supplies the answer?

[Growth](pursuits/growth.json) repeats a handwritten bud from the volumes genome language. The compiler checks flags and scalar wires. Hive.tick checks event, address and occupancy at the adapter. One tick per event. Supply at most one operation, address 0..size−1, plain active/passive clause on new, hunger bits in beetle/light/moth order, and two distinct query IDs 0..2. The inherited frozen seed 11 tags drive voice orientation. The old one-tick support wire is bypassed.

| Event or port | Meaning |
|---|---|
| new | Bind roles in an empty lane and shift focus. Replacing the foreground leaves the old history addressable. |
| hunger | Suspend the focused pursuit. Clearing hunger automatically releases it if open. This guard applies to every pursuit in this toy. |
| stop / resume | Close until explicitly reopened / reopen and focus. A stop ends activity here, with history retained for a later explicit return. |
| forget | Clear validity, openness, mark and ever. Mask old roles. Raw role registers can retain stale numbers until reuse. No secure deletion or stale-handle protection. |
| ever / support | Ever latches actual activity including this tick. Support reports prior experience on the addressed lane, including on a stop. |
| matches / answer | Count experienced role matches. Emit the unique lane or −1 on zero or multiple. Feed the answer back on the next tick to resume. |
| shared | Both first physical buds experienced following with the same actor. Child roles, marks and activity remain readable. This is a joint history predicate, with no causal or transitive implication. |

A lane carries continuity across delay, changes in focus and passive paraphrase. Physical swaps preserve answers when addresses move with them. Identity here is stable within a lifetime. No test establishes persistence across reuse, arbitrary changes of participants or an unbounded timeline.

### Address versus content

[Swap rows](episode_results.json) list index, left value, right value, selected value and clamped geometry. On all eight binary triples, change focus with marks fixed, flip the selected mark, then flip its neighbour. The learned “it” reader and three frozen radial branch seeds through the transformer shelf agree with selection. A separate [developmental cell](../volumes/genome_orient.py) turns north or south and samples the same two bits at NW and SW. Clamp the sampling tips east and every read goes dark. Restore the pose and the unchanged field is readable again. Erase a lane instead and its mark and ever bit disappear even when addressed directly. These are isolated implementations of selection. The bug uses the compiled store and learned cue reader. It does not run the transformer or grow a genome from prose.

The [graft comparison](https://github.com/trbremm/creepy-crawlers/blob/221a606240a43d947ec0421eef4fb8bf6b2f81d6/log/2026-12-14/0134-semantic-addresses-for-insulated-grafts.md) motivated separating transport from choice. Sandbox #130 motivated keeping the old reader and testing a new distinction. The inherited tags returned 000 for all three referring cues. The radial switch needs an index already. A clock could label order but our lane read survived 1, 17 and 101 blanks with no running clock. We did not test phase drift or train a new volume.

[Reference school](reference.py) learns weights on word presence crossed with differences in supplied focus and earlier flags for two candidates. Six isolated ordered contrasts, 500 full-batch logistic updates, rate 0.5. [Frozen starts](reference.json) 11, 29 and 47 each passed 864/864 combined reads over six identical-pair choices, swapped placement, delays, both focus choices, matched marks, both candidate orders and three phrases. No candidate in focus gave abstention on “it” for each seed. The absolute margin threshold 0.5, vocabulary, candidate list, earlier flag and focus convention are supplied. Names and most surrounding words are invisible. This teaches a tiny addressing convention. It cannot infer intended focus from unrestricted language. To retire the scaffold, derive candidates and focus from discourse and test identical words with independently changed context.

## The moment to watch

[Eight live runs](episode_live.json), frozen bug 2222, reset 11, two mirrored target layouts, 180 physics steps per run. At tick 40 hunger gates vision, 50 closes the old pursuit, 60 brings the moth, 100 returns to light. The name lookup from tick 99 drives resume. Fresh allocates lane 2. At 120 the frozen reader selects a lane to stop. A handwritten gate exposes only pursued targets to the eyes. The body supplies all movement and changes the next sensory input.

At the same head position the resumed eyes went dark. The fresh eyes read (0.763, 0.049) or (0, 0.775) in the mirrored layout. Head positions separated by 1.33 and 1.75 m at tick 180. With “it” both returned to the same final head position within each layout. This measures a causal sensory difference on one reset, with no claim about tracking quality.

~~~powershell
python -m language_shelf.reference
python -m language_shelf.episode_classes
python -m language_shelf.episode_check
python -m language_shelf.episode_live
~~~

Last two require CPU PyTorch. The check verifies the archived descriptor and schedule and replays the panels. The live script writes selected ticks. Next try keeping the two light pursuits equally recent in the dialogue and changing only which unfinished goal the creature can sense. Does that cue let it choose a return without an explicit resume instruction?
