## 2026-12-13 15:12 — Translated part ports in the brain designer; owner turns the small model toward the compiler's front door

Follows LOG 2026-12-13 (port translation, zero-shot + prediction for few-shot). Lookup: L110 (ports need machine-read code/sign/range) reused; L55 (agreement is not correctness) applied: translations are judged by the build and its clashes.

### Few-shot run (Roland, Qwen3 1.7B Q8, llama.cpp CPU, temperature 0, JSON schema, 8 hand-key examples)
`python autobrain/translate/translate.py --shots` -> `autobrain/out/ports.qwen3-1.7b-q8.shots.json` (copied from Roland, SHA-256 E51BEFA3...A29E632; raw text dropped, same as parsed). Scored on the 32 descriptions not used as examples (`python autobrain/translate/score.py autobrain/out/ports.qwen3-1.7b-q8.json autobrain/out/ports.qwen3-1.7b-q8.shots.json`):

| reader (on the 32) | in | out | steer sign | all three |
|---|---|---|---|---|
| text parser (stand-in) | 14 | 7 | 0 | 0 |
| 1.7B zero-shot, prompt A / B | 7 / 9 | 12 / 18 | 27 / 27 | 2 / 4 |
| 1.7B 8-shot, prompt A / B | **26 / 24** | 20 / 24 | 28 / 28 | **17 / 16** |

Prompts A and B agree on 26/40 (zero-shot 10/40). **Prediction (written before): input >= 16/32 and all three >= 12/32. Met.** Still wrong on the full answer about half the time; the misses sit on the multi / pair / ring boundary (antenna, habit_links, mult, fin_es).

### In the designer
`autobrain/design.py --ports text|key|<answers.json>[:A|B] --tag <suffix>`: port codes from the text parser (default, unchanged), the hand key or a model's answers. With translated ports, a line that reads a body sense must take a part reading that sense's code, and a turn line drops parts whose steer turns the wrong way (sign read off the sheet port: "+ = turn left", or "same sign as bearing" -> "+ = right"). "multi" or unknown codes are never a mismatch.

| ports from | fish plan vs two-cords hand | fish clashes (generated plan) | bug lines (of 6) |
|---|---|---|---|
| text parser | 5/8 | 4 pass, 1 fail, 3 not runnable | 5 |
| hand key | 5/8 (same plan) | same | 5 (same plan) |
| 8-shot A, 8-shot B | 5/8 (same plan) | same | 5 (same plan) |
| zero-shot B | 4/8: **no body-wave part** (gap) | **no board** (lowering needs the wave) | 5 lines, wave = gap |

Zero-shot B read every wave part as "reads an arrow, writes a number", so no wave part could follow the clock. One wrong port answer removed a body part; the lowering refused, so nothing wrong was built. The 8-shot answers and the key build exactly what the text parser builds on these two bodies: on the fish and the bug the parser was already right where it mattered, so this does not show the translations helping, only that the few-shot ones do not hurt and the zero-shot ones do. (The one carry_steer fail is the generated sheet's tight band, known since LOG 1427.)

### Owner, 15:08-15:10 (this thread)
"What if we train one?" / "It wouldn't care about parts, only about dna for the compiler (check the dna research)" / "This model is for between human and compiler entrance" / "We could even leverage from real interpreters or compilers. Lean? Lua? Make an educated choice".
Reading taken: a trained small model at the front door, plain language -> the compiler's DNA (body card + wants), never parts. "DNA research" not found in the repo, PRs or Codex branches (asked the owner); closest: library/GROWING.md (field = genome). Language choice: **CUE** (types and value limits are one thing, `cue vet` checks against a schema, exports the JSON the compiler reads, small grammar for constrained decoding); Lean kept for proving compiler passes later; Lua checks nothing.

### Next
1. Fish and bug DNA in CUE with a schema; does `cue vet` catch the known mistakes (bug's `pair`/`step` ladder errors, opposite-sign steer, missing range adapter)?
2. If yes: generate body cards + phrasings, train a small model, grade by vet + the designer's clashes; library bug's body plan held out.
