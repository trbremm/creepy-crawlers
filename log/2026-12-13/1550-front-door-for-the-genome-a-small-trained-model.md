## 2026-12-13 15:50 — Front door for the genome: a small trained model turns plain words into the pulse genome (prediction)

Owner 15:09-15:46: train a model "between human and compiler entrance" that writes the compiler's DNA, not parts; the DNA is #46 genome-fold's genome (volumes/genome.py). L140 reused: the model's answers stay behind a real judge (CUE vet, then the grower).

**Setup.** Today's front door is `gene()`: a regex for "Flash every N ticks" (4-16). Its genome has one free field (target); the rest is constant. So the model only chooses that field, or refuses.
- **Held-out set** `autobrain/frontdoor/heldout.json`: 50 requests (35 with a beat, 15 to refuse), written and committed BEFORE any generator or model.
- **Regex baseline:** 4/35 beats right, 14/15 refusals right. It accepts "flash every 9 ticks" (odd), which the grower rejects later; the new `#Genome` CUE schema refuses it first (`target: conflicting values 8 and 9`).
- **Training data** `autobrain/frontdoor/generate.py`: 20,000 requests from a grammar written after the held-out set (same author, so not independent). 8 held-out strings appear verbatim in it; they are removed from training before fitting.
- **Model** `autobrain/frontdoor/train.py`: a character-level GRU classifier (embedding 32, hidden 128) over 9 answers (4, 6, ..., 16, refuse); its answer is written into the genome template, so every output is a well-formed genome by construction. 3 seeds, CPU, about a minute each.
- **Grading:** held-out accuracy; then every accepted genome goes through `cue vet -d '#Genome'` and `genome.develop` + the beat check (the circuit must flash every target ticks).

**Prediction.** Train accuracy >= 99%. Held-out: >= 25/35 beats and >= 12/15 refusals (beats the regex on beats by far, about equal on refusals), with the misses on forms the grammar lacks ("flash on 0, 6, 12", "heartbeat: 12 ticks", "twice as fast as every 16"). Every accepted genome passes vet and grows a ring with the right beat (the grower is exact). What would change my mind: a held-out score near the regex's, meaning the grammar, not the model, carries everything.

### Results (`python autobrain/frontdoor/train.py --cue <cue>` -> autobrain/out/frontdoor_results.json; 19,984 training requests after removing 16 that equal a held-out string; 1,500 steps of 128, CPU, about 2.5 min per seed)

| reader | beats right (of 35) | refusals right (of 15) | wrong genome accepted silently |
|---|---|---|---|
| regex `gene()` | 4 | 14 (accepts odd 9; CUE refuses it) | 0 |
| char GRU, seed 0 / 1 / 2 | 25 / 28 / 24 | 13 / 13 / 12 | **9 / 7 / 9** |

Train accuracy 1.000 on all seeds. Prediction (>= 25 beats, >= 12 refusals): met on 2 of 3 seeds for beats (median 25), all 3 for refusals. Every genome the models accepted (beats 4-16) passed `cue vet` and grew a ring that flashes at that beat.

**The misses are the finding.** Every seed failed the same arithmetic forms, although the grammar contains them: "blink twice every 16 ticks" -> 16 (should be 8), "three times in 24" -> 6 or 12, "half as often as every 4" -> 4, "twice as fast as every 16" -> 16, "two flashes per 12" -> 12. It reads digits, not numbers: "flash every 100 ticks" -> 10 and "every -8 ticks" -> 8 on all seeds. These are well-formed genomes for the wrong beat. CUE passes them and the grower builds them perfectly, so **7-9 of 50 requests per seed would grow the wrong clock with no judge objecting**. The regex refuses instead of guessing.

**What this means.** A model at the front door widens what people can say (4 -> 24-28 of 35) but brings silent wrong meaning, the same gap CUE showed on body cards (LOG 1514). Form is judged by CUE and the grower; meaning needs a round trip: state the genome back in plain words ("a ring that flashes every 10 ticks") for the person to confirm, or a second reader that recomputes it. A small char model cannot do arithmetic on words. The bigger lever is a richer genome with more free fields, where a model earns its place; today's genome has one.

**Next.** (1) Round trip: genome -> sentence (exact, from the template) shown back, and a second reader (regex + arithmetic) that must agree before growing; count how many silent wrongs it stops. (2) The body card as the richer genome (Qwen 0.6B LoRA on Roland). (3) Toy owed: change-the-beat control on the genome page (LOG 1548).
