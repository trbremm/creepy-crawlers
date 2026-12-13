## 2026-12-13 14:54 — A small language model translates part ports for the brain designer

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L110 Lessons run as design rules: from the fish's senses, actions and needs, a rule-only designer rebuilt the hand sheet (8/8 lines) and two-cords plan (5 clashes pass). The door alone picked a turn p
  lesson L03 Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datasheet, match it at 
  lesson L111 A designer's rules for what a body needs did not carry to a new body plan: the fish rules found 0 of the library bug's 6 lines, 5 of 6 after three general rules; its rules for picking parts carri
  reflex L50 (you changed added line matches ~select|chooser|policy) A chooser only pays if cases need incompatible actions: per-start best choices gave the third palm lift no more than the best fixed clock (8/12); BOLT's brake forecast matched alwa
  reflex L98 (you changed added line matches ~product|mult_|correlat) A cell that hears and speaks only through arrow ports cannot make a·b or a²: with a round base its map is odd (miss 1.00, 3 seeds). A read-out of harmonics 0-2 on 4 ring slices mak
  reflex L15 (you changed added line matches ~chooser?|CHOOSE) No ring school has learned to pick one of several equal peaks (GAP, CHOOSE 0/8; chooser ring picks only while running hot). **Do:** do not re-run a choosing school without a new in
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


The owner asked (12-13 13:38 UTC): "I want to plug a small llm to do that translation". I read "that translation" as **free-text part port descriptions → the codes the designer needs**: what a part reads and writes, and its steer sign. The plain description of a body → body card is the other reading, left for later.

**Setup.**
- `autobrain/translate/key.json`: a hand key for all 40 distinct port descriptions on the shelf (they cover 351 parts). Written and pushed (commit 2340e809) before any model ran. Each field lists every defensible answer.
- `translate.py` asks the hive's Qwen3 1.7B Q8 (llama.cpp, agent_shelf/dish) once per description, with temperature 0 and the answer held to a JSON schema. Two system prompts, A and B, say the same thing in different words.
- `score.py` scores the answers against the key. The rival is the designer's own text parser (first code word).
- The run was on Roland (owner's machine, CPU): 80 questions in 488 s, one run. Answers are in `autobrain/out/ports.qwen3-1.7b-q8.json` (rebuilt from the run's printout; the scores reproduce exactly).

**Results, zero-shot (40 descriptions).**

| Reader | input kind | output kind | steer sign | all three |
| --- | --- | --- | --- | --- |
| text parser | 19 | 11 | 0 (it has no sign) | 0 |
| Qwen A | 10 | 17 | 33 | 3 |
| Qwen B | 12 | 23 | 33 | 5 |

- On the 10 descriptions that do steer, the sign is right **4/10** with either prompt. Example: angle_avg3x gets left from A and right from B. The 33 above are mostly "none" on parts that don't steer.
- A and B agree on all three answers for only 10/40 descriptions, and agreement does not mean right: input kinds agreed on 22, of which 8 were right (L55 again).
- For the fish, the two answers that mattered come out right: seek reads a pair, steer reads an arrow (both prompts). That is by luck of two items, not a property of the reader.

**Verdict.** Zero-shot, the small model is not good enough to plug in. It is worse than a regex on input kinds and a coin-flip on steer signs.

**Next, predicted before running.** Few-shot: show 8 labelled examples from the key (`SHOTS` in translate.py, chosen to cover every kind and both signs), then score only the other 32. On those 32, the parser gets input 14, output 7, all three 0. Zero-shot Qwen gets input 7/9, output 12/18, all three 2/4.

Prediction: few-shot reaches input ≥ 16/32 (beating the parser) and all three ≥ 12/32. Would change my mind: input below 14. Then a 1.7B model is the wrong tool here, and the right fix is declaring codes in the part JSON (L110), with a model at most proposing them for a person to check.
