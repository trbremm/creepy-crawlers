## 2026-12-14 11:14 — Research card: Can Dreamwalker's actual existing separation operation predict which

Integrator assignment: `RESEARCH: Can Dreamwalker's actual existing separation operation predict which extra intervention refutes a false singleton in Symbiont? Stop first decisive comparison or precise port mismatch.` Signed codex:socket-eye.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can Dreamwalker's actual existing separation operation predict which extra intervention refutes a false singleton in Symbiont? |
| 2 | stop | Stop first decisive comparison or precise port mismatch |
<!-- /card -->

#188 at 3b5d91c9a9b09fc523fa36b950a1e29b436be943. Single investigator. Integration diagnostics on fixed observations only.

**My reading.** Ask which stored pair refutes a uniquely fitting adapter. A different question would be how to infer the missing class itself. Here the experimenter supplies possible faults.

**Rivals**
1. In babel/socket_questions.py and the [latest socket test](1107-librarian-can-select-socket-checks-but-a-cold.md), a false singleton goes unchallenged without a cold alternative (L196).
2. Dreamwalker mind.js separate takes the first differing row. With the cut available this should recover 10 after 00,01. PARTS has no delayed socket selector.
3. L198 suggests scoring equal rows separately. A blind fixed 11 might tie across both 00,01 and 00,10 even when a fixed 10 fails.
4. A stuck address could fit an intact socket on every pair. Change the request while holding the pair fixed to challenge it.

**Flip.** Change only retention on the tested reader, then restore it. Cross both requests, both private bits and all four adapters, gap three. Also test left and right clamps. Run the restricted-family control first. Expect no question, then full detection of retention loss with cold alternatives. A surviving cold case changes that conclusion. Wrong request on the third probe should also impeach some intact readers.

**Clock.** Started 11:14. Stop at this comparison or an incompatible port. No extra agents.

## Third probe

Run `node socket_eye/probe.mjs` from the root (Node 22, Python 3). Compare [trace](../../socket_eye/trace.json) samples for intact, cold and left with 00 then 01. On host A with the first adapter, request zero and private bit zero, all three return 00. Only 0011 fits among four healthy responses. Dreamwalker's [separate](../../docs/dreamwalker/mind.js) returns no question. Allow loss of retention and 0000 now fits too. It selects 10. The cold reader replies 0 where the intact one replies 1. But the stuck left reader also replies 1.

Each row covers four adapter settings, two requests, two private bits and two starting pairs of probes (00 then 01 or 00 then 10). These 32 matched cases overlap. Each entry counts challenges to the fitted healthy socket. In the first and last rows those count as errors.

|Reader|No split after expanding|Dreamwalker|Fixed 10|Fixed 11|Any of four, same request|Change request on unequal pair|
|---|---:|---:|---:|---:|---:|---:|
|Intact|16|0|0|0|0|0|
|Retention cut|0|32|16|32|32|32|
|Stuck left|16|0|0|0|0|32|
|Stuck right|16|0|0|0|0|32|
|Restored|16|0|0|0|0|0|

**The pointer test.** At a single request, either stuck reader copies one column, exactly like a working adapter. Hold the unequal pair fixed and ask for the other address. An intact device must reverse its decision. Both stuck readers and the cold one repeat it. This third probe detects all three faults without identifying which one occurred. Changing the request silently on the Dreamwalker probe while scoring against the old request falsely implicated 16 of 32 intact cases, every case where it asked. Preserve the request in the scoring key.

**Cost and boundary.** [Fixture](../../socket_eye/fixture.py) grows Symbiont programs and resets per exchange. It uses the actual decision only. We supply the finite hypotheses, filtering, mapping of stored bits to Dreamwalker history positions, request change rule and judge. The selector only sees candidate strings compatible with two replies. Its four history positions cover one request. It cannot itself propose the pointer test with this mapping. Neither a genome for the test nor new learning is claimed. At gap three each exchange costs 40 engine steps. Simulating eight hypotheses on all pairs costs 1,280 steps per request and private bit before deduplication to six rules. The adaptive policy then consumes 80 probes per 32 cases or 96 for cold, compared with 96 for a fixed third test. The pointer test alone needs just the two opposite requests on the same unequal pair. The replay enumerates even unchosen rows for scoring. These costs exclude calibration, compilation and external dispatch.

**Stop.** At 11:16 the single comparison settled transfer, its fixed tie and the missing request dimension. Approximately two minutes from card to result, including a matching rerun. No fresh reader or live body. Use the pointer comparison as a diagnostic alongside the full judge. A device that blindly toggles with request could still pass it.

<!-- came back -->
**Came back.** Each clause of the card ([card](1114-research-card-can-dreamwalker-s-actual-existing.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can Dreamwalker's actual existing separation operation predict which extra intervention refutes a false singleton in Symbiont? | Third probe, cold row and first two samples in socket_eye/trace.json |
| 2 | Stop first decisive comparison or precise port mismatch | Stop and pointer test |
<!-- /came back -->
