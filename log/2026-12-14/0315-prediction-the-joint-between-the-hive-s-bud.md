## 2026-12-14 03:15 — Prediction: the joint between the hive's bud genome and the body card

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L140 A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the body card's words
  reflex L163 (you changed autobrain/out/fishgluetest.generated_lowerable.plan.json) A port's sign is its meaning; its size is forgiven: on 25 grown fish a steer gain typed for one body lost 6%, a shape rule lost more, a mirrored build starved (0.3 vs 36) until a b
  reflex L104 (you changed autobrain/out/fishgluetest.generated_lowerable.plan.json) One extra zero on 001 opened a full eight-cue path to 010 in six parity clouds. Advancing both opened none. **Do:** test relative timing with a task-preserving cue and charge its t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner: `RESEARCH: the glue` (claude:0x3xk3, thread "Join the hive genome to the compiler"). Manager, coordinator and treasurer are one agent here, working alone (no subagents were asked for); the judgments below come from the same agent.

**Question.** Two halves reach from a sentence to a creature and do not meet. Codex's hive reads a sentence inside a frozen SmolLM2 and writes a six-bit bud genome, which grows nerve tissue in a forager scored by living (`agent_shelf/information/glue.py`, `reread140/`, `docs/volume/reread.html`). Claude's compiler reads a body card and writes wants, a plan and a board (`autobrain/design.py`, `volumes/lower.py`, `volumes/held/fish_twowant2.json`), with a body grown from the same card (`bodygen/`). What does a translator between the two formats keep, what does each format say that the other cannot, and does one sentence come out as a living creature on the compiled side?

**What the two formats are** (read before running anything).
- Bud genome: one organ per sense (food, hunter). Per organ a half turn of its sensor heads (toward or away), and for the food organ four tissue fields: budding stride, copy distance, docking reach, firing gain. Founders 11 and 29, the sensor coordinates and the motor normalisation are supplied by code.
- Body card: senses and actions as ports (code, size, range, sign), needs (what, sensed by, approach), body facts and the numbers no rule derives. Parts and tissue are the compiler's choice, not the card's.

**Lookup.** `python lookup.py bud genome body card translator hive` gives L140 (a checker judges form, not meaning: confirm meaning by a round trip), which is the method here. L163 (a port's sign is its meaning, its size is forgiven) predicts what happens to the firing-gain bit. L06 and the mirror-seam guide in SCHOOLS.md (a reversal should come from an oriented join, not a second part) say how "away" should be built. Nothing on the shelf does avoidance by itself; `autobrain/design.py` has no rule for `approach: false` and writes one steer port however many needs there are.

**Design.**
1. `joint/translate.py`: genome to card and card to genome, each returning what it could not carry (the residue). Round trips over all 64 genomes and the 9 body cards.
2. What the lost bits are worth where the bud animal lives: from Codex's saved bank of all 64 grown foragers (`reread140/worlds.json`, 32 chases each), the share of the variance in survivors and in meals carried by the 2 policy bits against the 4 tissue bits. No new runs.
3. The compiled side: each organ becomes one copy of the compiled fish head (`fish/head` of the lowered board, parts bearing_s2 and steer_s2); "away" is the same head through a sign seam (gain -1 on its steer); the two steers add. Clash rows for the avoid line: the turn clash mirrored. Controls: straight wiring (no seam), and the hunter head muted.
4. Living: the 12-joint fish of `water/water.py` (equal to the grown body, bodygen check) with the compiled board as its brain, in the fish pond plus one pursuer. 4 policies x 8 worlds, meals and survival. Nothing is trained.
5. One sentence end to end: the hive's saved reading of "It pursues food but flees predators" + "Widely spaced nerves with faint signals" (ridge writer, reads.json) to genome, card, board, fish.

**Predictions.**
- P1. Exactly 2 of the 6 genome bits have a field on the card (the two `approach` flags). The 4 tissue bits have none. Card to genome keeps only needs whose `what` is food or a hunter; of the 9 cards at most the fish maps whole.
- P2. In the bud world the 2 policy bits carry more than 80% of the variance in survivors and more than half of the variance in meals over the 64 genomes. Rival: tissue matters as much as intent. I change my mind if tissue alone or tissue x policy carries more than a third of either: then the card needs a tissue block before the joint is honest.
- P3. The four intents order the same way in both worlds: fleeing the hunter survives more than approaching it, seeking food eats more than fleeing it (4 of 4 pair signs agree between bud forager and compiled fish).
- P4. Avoidance needs no new part: the seam board passes the mirrored turn clash and the straight board fails it; alive, the seam fish outlives the straight one and the muted one in at least 6 of 8 worlds.
- P5. The sum of two steers has no arbiter: most deaths of the seek-food, flee-hunter fish happen with food and hunter within 60 degrees of each other.
- P6. Firing gain mapped to a gain on the eye port (x0.84, x1.16, the genome's 3.88 and 5.32 around their mean) changes the compiled fish's meals by less than 10%; in the bud world the same bit changes meals by more.
- P7. Of the hive's 32 fresh-wording readings (10 of 32 whole genomes right), at least 20 give the right card, because the card keeps only the two intent bits. The translator hides tissue misreadings.

**Stopping point.** One pass of each step. No tuning of the fish. If the two-head board does not run, record why and stop at steps 1, 2 and 5 on paper.

**Scaffolds named in advance.** The pursuer and its eye ring are a world I add. The fish's body facts and numbers come from the fish card (a stock, as founders 11 and 29 are Codex's). Summing two steers and clipping is a hand op.
