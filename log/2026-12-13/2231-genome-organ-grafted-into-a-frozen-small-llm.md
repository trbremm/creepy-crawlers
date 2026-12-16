## 2026-12-13 22:31 — Genome organ grafted into a frozen small LLM (prediction)


Owner 22:25 CET: `RESEARCH: genomic injection in llms`, then "Use the lessons on cognition from this project and all the information theory findings". Context from the owner: "researching injection of transformer parts into small llms, after researching genome injection for cognitive skills in volumes".

**Reading.** Take a skill the genome writes (first the beat: two rings of p and q cells and their re-entry points, [vernier](../../vernier/README.md), L142), build it as an organ with no trained weights, and graft it onto a small pretrained language model whose weights stay frozen. Ask whether the model then *uses* the skill, compare with a trained adapter and with no graft, and read off where the model itself carries the information.

**Lookup (`python lookup.py genome injection llm graft`, `genome`):** nothing on LLM grafts. Reused: L142 (rings against a counter and a scrambled map), L36 (leaks), L140 (round trip for meaning), L98 (an additive port cannot make a product), L124 (a mean cannot change its mind), L09/key finding 9 (a part must follow its current input), L20 (oracle first), L03 (match the range at the port), the 19:50 genome-graft entry (a writer with a foreign reader fails silently).

**Model.** GPT-2 small (124M weights, 12 layers, width 768), CPU, in this cloud container. Qwen3 is not reachable from the container (huggingface.co blocked); GPT-2's files come from the old Hugging Face S3 bucket (`graft/README.md`). One model only: a limit.

**Task.** A token stream with a periodic accent, e.g. ` tick tick tick TOCK tick tick tick TOCK`, period d, many (base, accent) word pairs. Scored after the second accent: surprise in bits of the true next token at accent positions and at base positions, and whole cycles exactly right (top choice is the accent at the accent position and the base everywhere else).

**Organ (no trained weights), one tick per token.** Two rings of p and q cells with one spark each. An accent token latches where each spark stands (the entries) and sends both sparks back to the head. The organ says "now" when both sparks stand one step before their entries, so one token before the next accent, for any period up to p·q. Its only sense is "this token equals the accent" (the first odd token seen). Its only act is one number, 0 or 1, times a fixed direction added to the model's residual stream at one layer at that position.

**Write ports (neither trained by gradient).**
- (a) Last layer: unembedding of the accent minus the base. This hands over the token's identity, so it is a ceiling, not a test of use (project adviser).
- (b) One shared direction per layer: mean activation where the accent is next minus where it is not, measured on short-period streams of *other* word pairs. Here the organ says only *when*; the model must supply *which word*. A number times a fixed direction is additive, and "now" × "which word" is a product (L98), so only the model's own attention can make it.

**Arms.** No organ · oracle "now" bit (L20, separates a bad port from bad timing) · rings · a plain resetting counter (L142: expected to tie tick for tick; the rings can only win on cells, p+q against d) · scrambled entries · random direction of equal norm · organ firing at shuffled times · a LoRA trained by gradient on the task (3 seeds, last). Word pairs split into calibration, development (choose layer and scale) and test. Then: periods beyond what was calibrated, a period that switches mid-stream, the accent pushed out of the model's window, and free generation where the organ hears the model's own output (round trip, L140).

**Two advisers, before any run.** Blind domain adviser (no repository): a shared "now" should work at layers 5-9 by gating the model's copying heads, nothing at the last layer; rival explanation: the direction only pushes the base word down (works as well late, spreads probability over many words). Separating test: replace the earlier accents by a third word while injecting; under gating the model follows the substitute. Project adviser: (a) near exact; (b) removes 30-60% of accent surprise on unseen pairs, less at long d; random nothing; rings = counter; LoRA wins inside the window, loses after a switch and beyond the window. Both ran in this session as separate agents; the Treasurer's reading came from the same agent as the project adviser.

**Treasurer.** About 5 h, gated: 15 min baseline map, 45 min oracle bit by layer and scale on development pairs. Stop the organ arms if the oracle removes under 25% of accent surprise on held-out pairs. LoRA last (the only costly arm). Second skill (addition as a rotation on the model's own number code) at most 30 min of reserve, else a debt item.

**My predictions.**
1. Bare GPT-2 keeps short beats (d ≤ 4) after a few cycles and loses long ones: accent surprise above 3 bits for d ≥ 8.
2. Oracle bit through (b): best at layers 5-9, removes about half the accent surprise on unseen pairs at 2-4× the measured difference, with under 0.1 bit added at base positions. At the last layer the shared direction does little.
3. Rings and counter tie exactly; scrambled entries and shuffled timing put accents at wrong places; random direction does nothing.
4. LoRA fits the periods it trained on and fails beyond them and after a switch; the organ does not care about d up to p·q.
5. Information: the organ hands the model at most 1 bit per token and saves the model up to log2(d) bits per cycle of "where am I"; the model supplies the word (log2 of its candidates).

**Would change my mind.** The shared direction working as well at the last layer as in the middle, or a random direction matching it (then it is base suppression, not use); the oracle removing under 25% (then a frozen model cannot be handed a "when" on one channel, and the port must be schooled).
