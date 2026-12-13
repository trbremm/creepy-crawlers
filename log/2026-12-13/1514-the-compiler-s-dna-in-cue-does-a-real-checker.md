## 2026-12-13 15:14 — The compiler's DNA in CUE: does a real checker catch a wrong body card

Owner (15:08-15:10): train a small model for "between human and compiler entrance", writing "dna for the compiler", not parts; "leverage from real interpreters or compilers. Lean? Lua? Make an educated choice". Choice and reasons in LOG 1512: CUE. Lookup: L110 (ports say code, sign, range), L111 (sheet rules are per body plan) reused.

**Design.** DNA = the body card (layer 0, `autobrain/bodies/*.body.json`). Schema `autobrain/dna/schema.cue` (`#Body`): port codes and sizes agree (pair = 2, ring >= 3), ranges increase, every port says its sign, needs are sensed by a sense the body has, a walker gives legs per segment and one leg action per leg, the beat is even (ring period 2(n+1), design P1), an undulating body gives wave amplitude and steer gain (design G5), arousal needs vigour levels with cruise < full <= max (G2). Each constraint names the designer rule that would otherwise fail late or silently. `python autobrain/dna/mutants.py --cue <cue>` breaks one thing at a time in the fish or bug card and runs `cue vet` (CUE v0.12.0, Linux binary from the GitHub release) and the designer.

**Prediction (written before the run):** vet refuses every malformed mutant; the designer silently writes a sheet for most of them; the three well-formed mutants that say the wrong thing (flee instead of approach, beat 32 instead of 16, left and right swapped in a sign's words) pass vet.

**Result** (`autobrain/out/dna_mutants.json`): both real cards pass. **13 of 13 malformed cards refused**, each with a message naming the field (e.g. `senses.eyes.size: conflicting values 2 and 3`, `numbers.beat_ticks: conflicting values 14 and 15`, `needs.0.sensed_by: conflicting values "eye" and "nose"`). The designer on the same 13: **stopped on 3** (KeyError: nose, wave_amp, vigour; the wave_amp one is the crash the bug hit in LOG 1436) and **wrote a sheet anyway on 10** (e.g. a 3-eye "pair", 10 leg actions for 12 legs, an odd beat, a backwards range, no needs -> 3 lines). The 3 wrong-meaning cards pass vet, as predicted. Prediction met.

**Caveat.** I wrote the schema and the mutants together, so 13/13 shows the schema says what I meant, not that it catches mistakes nobody thought of. The real test is the model's own mistakes. And the hardest errors, wrong meaning, need a different judge.

**What this means for the front-door model.**
1. vet is the cheap judge of form: every card the model writes is refused or accepted with a pointer, and the refusal text can go back to the model for one repair (as the hive did).
2. Meaning needs ground truth or a round trip. Training pairs are generated from cards, so their truth is known; for a person's own words, the designer's sheet and plan are shown back as plain lines (L50/L55: agreement is not correctness, a person or a second reader judges).
3. Plan-level mistakes (opposite-sign steer part, missing range adapter) are not DNA: they stay with the designer and the clashes.

**Next.** Card generator (vary bodies, senses, needs, numbers within the schema; bug body plan held out), many phrasings per card (templates + paraphrases), train a small model (start: constrained decoding to the CUE/JSON grammar + LoRA on Qwen3 0.6B on Roland's GPU), grade by vet pass, field-exact match with the source card, and the designer's sheet equal to the source card's.
