# Can a live volume learn to drive a parser?

Do it. Grow Chomsky through Pandora with his own genome, volumetric brain and school, just like Mendel and Cajal. (there's lots of formal language analysis that he can use as tools without needing llms)

Clarification: "I mean in a broader way, like how compilers do". Prediction before running on 07092afa. Use a reusable grammar analysis tool and a bounded typed expression language. Supply the grammar, tokenizer, LR item transitions, stack mechanics and semantic checks. Train only from verdicts on state and token pairs. Keep the SLR action table outside the exam worker. I expect at least 90% exact trees on new nested inputs and at least 90% correct rejections for each of three births. A shuffled state signal or a seam cut should erase the advantage. If not, look for a hidden parser. Check syntax and meaning separately. This tests assembly from familiar local decisions, not discovery of grammar or natural language understanding.

Lookup and reuse. L33 three births, L230 Pandora route registry, L229 compare continuous states with a tolerance. Reuse Mendel validation, the live spring step, Cajal's sensory and motor faces, reward-driven contacts and the isolated worker. Pandora's English router and Chatter's grounded codebooks serve different jobs. Do not route or execute messages from the school.


## Result on the offline parser bench

[Try the tools](../../chomsky/README.md) · [Scores](../../chomsky/school/scores.json). The supplied SLR(1) generator builds nullable, FIRST, FOLLOW, LR(0) states and unranked transitions. Each of 30 states sees 15 possible lookaheads including end of input. Each pupil practices all 450 situations in shuffled order for 26 passes. Only the chosen action receives +1 or -1. The genome contains capacities, gains and learning parameters. It has no production order or action table.

Two site pulses carry the destination state and the next token class through the 175-site lattice. The supplied pushdown store holds continuous state displacements and tree fragments. Overlapping receptive fields excite plastic projections to 19 motor lanes. The largest distal displacement chooses reject, shift, accept or a numbered reduction. The JS runtime carries out that choice, checks mechanical bounds and looks up the next state on a supplied edge. No masking or fallback policy chooses an alternative on an illegal move. The exam process has production heads, lengths and transitions. It cannot read the formal action table. The Python compiler checks the completed tree, resolves local names, checks types and emits pure register instructions. Diagnostics including expected terminals and the equivalence witness come from external tools after the parse.

Three seeds 11, 29 and 47. All reached 450/450 by the last practice pass. Training restarted in a second restricted Node process at decision 5,850 of 11,700 with identical remaining choices and state. No observed network attempts. Every exam uses a separate worker without training labels. Comparison of continuous contacts permits absolute error 1e-12 on replay. Decisions and tree digests must match exactly.

| Arm | Exact valid trees / 384 | Explicit rejection at the right index / 384 | Complete traces / 768 |
| --- | ---: | ---: | ---: |
| Live | 384 | 384 | 768 |
| No learning | 0 | 0 | 0 |
| Erase held state at decision | 0 | 96 | 96 |
| Split the sensory wave | 0 | 0 | 0 |
| Rotate token identifiers | 0 | 0 | 0 |
| Restore | 384 | 384 | 768 |

Each seed had 128 valid expressions and 128 malformed variants, 735 distinct strings across seeds. Invalid cases add a dangling operator, unmatched opening or closing parenthesis, or missing name. Stack depth reached 51 including the initial frame. A syntax pass says nothing about typing. The malformed cases measure specific perturbations, not arbitrary error recovery. All local decisions are familiar. A conventional SLR driver can already perform the job exactly. This is a mechanism test, not a superiority claim.

As a second task each fresh birth learned the [message grammar](../../chomsky/messages.json) and reproduced reference trees for 16 requests and error locations on 16 truncations including nesting to depth 16. The grammar is explicitly provided each time. The [conflicting grammar](../../chomsky/conflict.json) reports shift/reduce on or in state 4 before training. The Boolean checker distinguishes a | b & c from (a | b) & c at a=true, b=false, c=false. It finds no counterexample for implication and its disjunctive rewrite.

One density, no evidence of induction or transfer to missing local cells. Next withhold selected local decisions and ask whether a shared structural representation supports transfer. [Independent verification pending](../../debt/pool/2026-12-17-chomsky-drives-a-pushdown-parser-from-reward.md).
