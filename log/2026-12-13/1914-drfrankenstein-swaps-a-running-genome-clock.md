## 2026-12-13 19:14 — DrFrankenstein swaps a running genome clock


#73 compiler-metamorphosis. Owner asks to push the compiler toward completion following #71. Scope this pass to a public grow, compare, compile, verify and run path for live replacement. No publication or changes to the concurrent colony work. Treasurer recommends 6 to 10 minutes CPU work with two advisers and a second period.

Prediction before testing. The blind automata adviser expects copying position to lose polarity. The internal delayed-information adviser expects the class map to work if the target ring's local cursor and initial fills are restored. After exchanging objections check every reachable source and each input for output AND successor agreement with an uninterrupted runner. Expect 38 swap edges at period eight, including opposite dead toggles. A reset at tick 4 should wrongly flash. Test unequal delays across warmup and wrap, repeated swaps, reset, another period, tampering and incompatible plain eight (cut 3, difference 8). Stop with a replayable artifact and bounded guarantee or preserve the first failing trace.

First build and verify returned 9+10 states and 38 swap transitions. PowerShell interpolated the dollar-prefixed swap key inside an inline command to the empty string, correctly rejected as missing open. Use the standalone JSON string "swap" so a control can never collide with a port or require shell variable escaping.

First corrected smoke replay gave 100000001. Plain eight rejected at tick 8 after opening only at 3. Treasurer supports extending within allocation to automatic choice. Prediction before ranking: period 8 and 12 toggle ancestors should switch to signed if the compiler respects arbitrary tip cuts. The plain candidates are cheaper than toggle at 8 and should be rejected. Re-evolving a signed ancestor should preserve it. Check the actual operation counts before claiming a saving.

### Result

[Try the saved pair and controls](../../volumes/QUICKSTART.md#replace-a-running-clock) · [Selection and rejected witness](../../volumes/results/metamorphosis8/child/selection.json) · [Compiled artifact](../../volumes/results/metamorphosis8/child/morph.json)

From the repository root, reproduce in new directories with `python -S -m volumes grow "Flash every 8 ticks" --variant toggle --out parent8`, `python -S -m volumes evolve parent8 --out child8` and `python -S -m volumes verify child8/morph.json`. The delivered directories are volumes/results/metamorphosis8/parent and child. No randomness, training or external services.

| Period | Toggle steps | Signed steps | Shared classes | Bidirectional transitions |
|---|---:|---:|---:|---:|
| 8 | 10 | 7 | 9 | 38 |
| 12 | 12 | 9 | 13 | 54 |
| 16 | 14 | 11 | 17 | 70 |

All 162 source-state/input combinations matched both output and next class on the uninterrupted and replacement runners. Growth rejected plain in each comparison. For eight, the plain candidate used eight steps but flashed at tick 8 after the short rings died at tick 3. Re-evolution kept all three winners. Period ten retained the plain ancestor. Scheduled counts only, no timing claim.

Streaming the saved pair through the public runner with a switch before tick 4 gave 100000001. Restart instead gave 100010000. Opening at tick 3 then switching gave 100000000. Both directions worked across wrap and consecutive swaps. The unequal-fill test read the same input after one and three ticks. A patched Runner.step that raises during transfer ruled out replay at swap time. The compiler does replay during verification. The inactive schedule never advances during streaming. Checksum failure and a modified plan with a recomputed checksum were both rejected.

[Transfer](../../volumes/morph.py) reads live delayed operands and maps them to a behavior class. Only that class selects a reachable target image. Restore the bounded local age and populated ring entries so younger reads still use their own fills. [Growth](../../volumes/genome.py) tries eligible folds and ranks compatible candidates. [Commands](../../volumes/__main__.py) expose grow variants, evolve, compare and morph. [Artifacts](../../volumes/artifacts.py) recompile plans at verification and stream either schedule. [Tests](../../volumes/test_morph.py) added to the existing compiler CI workflow. Updated the quickstart, backlog and roadmap.

Local checks with Python -S. The standard shell skipped one native test. Reran in Visual Studio 2022 x64 Developer PowerShell with `python -S -m unittest volumes.test_artifacts volumes.test_tensor_ir volumes.test_mixed volumes.test_memory_classes volumes.test_morph` and all 27 passed, including C++ builds. `python -S volumes/check_engine.py` passed 12 tests. `python -S -m volumes.check_genome` passed seven even periods and rejected six odd. Hosted CI untested.

Decision after review. Both advisers support future-output continuity within the declared alphabet. The blind adviser supplied the opposite-lap and unequal-delay controls. The internal adviser required successor comparison and local age. Treasurer supported adding automatic selection after the initial transfer worked and recommends consolidating. About seven minutes elapsed including review, two advisers and manager coordinating on CPU, aggregate token meter unavailable. No evidence batches or credit. Outstanding cached 2,614,784, uncached 38,057, output 12,612 tokens, none cleared.

Stop with exact finite scalar schedule pairs, at most 64 allowed input rows and 1,024 combined states. Evolution searches three clock layouts. The user triggers a precompiled swap. No claim about learned fields, actual growth during streaming, native swaps or recovery of private history. Next check a submodule inside a feedback loop while its host continues running.
