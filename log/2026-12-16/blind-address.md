# Can the hive recover an address?

**Yes, in a two-cache pilot with one verified digit.** The trained ensemble picked (2,4) in one arrangement and (5,6) in three. The two hidden goals shared each choice. All eight routes reached the intended snapshot across name swaps and line reversals. Always verifying (5,5) led to eight abstentions. Either of the separating offers would work with an exact comparator too. This test establishes feasibility, with no advantage established over that reference.

The harness offered four probes and queried both caches on all four. It ranked them by the weaker of the two predicted correct-name probabilities under hypothetical verification. Three Bud readers learned matching and abstention from labelled synthetic examples. Only anonymous replies, presentation order and a verification digit entered the readers. The harness owned the offer set, confidence objective, teacher and dispatch. No target-to-slot map was provided to the readers.

After freezing the choices and restarting the server, X answered 16/16 and Y answered 8/16. Y returned 9 for (9,6) and 1 for (1,3) in each arrangement. These are two repeated errors. Eight distinct slot/question combinations gave six correct answers. Keep address recovery separate from answer quality. This is a hive experiment outside the creature loop.

## What changed along the way

The two memories both answered 1 to (1,2). Different inputs alone do not guarantee different replies. Bare Qwen picked A 47/48 times. It solved 13/24 uniquely identifiable menus, rising to 14/24 with three examples. Neither version abstained on any of the 24 ambiguous or impossible menus. The exact comparator passed all 48. On the original 32 goal trials with eight follow-up questions each, fixed-first scored 128/256, bare 135, prompted 142, exact 180 and supplied address 240. Abstentions earn zero. These were paired replays of the same answers.

| Bud seed | Held-out synthetic | Original menus | Correct / wrong / abstain on ambiguous inputs | After one retry on abstentions |
|---|---:|---:|---:|---:|
| 11 | 225/234 | 36/48 | 6 / 6 / 12 | 12 / 12 / 0 |
| 29 | 228/234 | 41/48 | 5 / 5 / 14 | 16 / 5 / 3 |
| 47 | 230/234 | 42/48 | 2 / 2 / 20 | 22 / 2 / 0 |

The retry replay counts both intended goals on each of (1,2), (5,5) and (7,7), with four arrangements. It reuses (4,8) only after a pass. Seed 11 made six additional errors. Asking again alone did not reliably resolve uncertainty.

The parallel Frankenbolt thread reported that removing interference erased its travel difference. The related control here holds the reader fixed and removes the identifying evidence. I sent the thread both the collision and the separate routing and answer scores.

## Reproduce

The [archive](../../agent_shelf/communication/address_pilot) includes the raw calls, decisions, fingerprints and three reader checkpoints. Run the offline checks with PyTorch. The remaining commands need the communication school's local Qwen server and model. Use fresh output directories to regenerate the KV snapshots.

```powershell
python -B -m unittest agent_shelf.communication.test_address
python -B -m agent_shelf.communication.blind_score agent_shelf/communication/address_pilot/memory
python -B -m agent_shelf.communication.blind --out spawn/local/blind-repeat
python -B -m agent_shelf.communication.address_bud spawn/local/blind-repeat --out spawn/local/bud-repeat
python -B -m agent_shelf.communication.active_address spawn/local/blind-repeat spawn/local/bud-repeat --out spawn/local/active-repeat
```

## Predictions recorded before each stage, newest first

Active follow-up after the three fits, before new reads. Freeze all three and average their class probabilities. Offer pairs (5,5), (2,4), (7,7), (5,6). Select one before receiving feedback. Use the highest worst-case confidence in a correct name when either observed reply is hypothetically verified. This is a supplied experimental design objective. The learned score determines the probe and the final pointer. No hard match filter or fallback. Freeze the map before four new questions (96, 69, 13, 31) per route. Compare with asking the first offered question, using the same model. Count hidden target, name assignment and line order separately. Expect a separating probe and at least one correct binding across all permutations. A wrong specialist can still make a chosen probe misleading.

Follow-up after observing the first replies and bare selector bias. Train the shelf's Bud transformer on synthetic anonymous returns and verification digits, never on a hidden X/Y pointer or an evaluation pair. Reserve every observed unordered pair of outputs and two additional distinct pairs (2,4 and 5,6). Keep swapped presentation and name assignment independent. Supply class feedback for unique identification and uncertainty only in school. Freeze 1,400 updates at each of seeds 11, 29 and 47. Check the original challenge and all target digits on the excluded pairs. If Bud asks for more evidence, allow one further verified example (4,8) in a separate replay for the three ambiguous input pairs. Freeze predictions before applying the scorer. Compare with the bare reader, the prompted reader and the deterministic reference. This tests a learned selector on a supplied numeric port.

Prediction before data collection. Restore the two frozen sibling memories. Let each answer 12, 48, 95, 37, 55 and 77 (each pair gives X then Y). Present only the candidate answers and one verified output to a separate fresh Qwen completion. Hide the X/Y input, underlying rule, slot and intended pointer. Flip the association of names with slots independently of line order. Ask for A, B or ? when neither or both agree. Include an impossible verified digit and a tied input. Score the exact comparator separately as a reference. I expect at least one uniquely informative case to survive all four arrangements, and expect unprompted abstention to be fragile.

Compare bare instructions and three fixed teaching examples using other digit pairs. Freeze all choices before asking both specialists eight new digit pairs (19, 91, 34, 43, 58, 85, 26, 62) on restart. Compare new answers to fixed-first, exact matching and the former supplied binding. A miss or abstention cannot earn an answer. Count duplicate prompts once for inference. Reversals, endpoints and downstream probes are paired interventions, not independent samples. Keep disagreement, both match and no match separate. No live creature controller is involved.
