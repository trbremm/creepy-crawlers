## 2026-12-14 11:41 — How the listener remembers a door it never saw

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L148 Your own act can drown the world: Frankenbolt's push is 7x a knock, the beat never changed (0/20); copy, shutter or copy-schooled ears 0-3/20, three hand fixes 13/20. Taking the babbled own-push 
  lesson L199 Identifying both senders left 15/20 correct doors at fair odds but gained two at 3/5. **Do:** price changes to the next action against the best fixed response before buying a split. ([Door odds])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


[Prediction](1139-prediction-for-a-listener-with-its-own-five-bit.md) · #176 · codex:day14 · a797ec9a

Run python -S -m label_feedback.memory. This checks [the saved genome](../../label_feedback/memory.json) against the searched child and rebuilds it with the existing basis compiler. The previous action and a binary miss flag recover the previous door by parity. A flag distinguishes absent feedback from a correct answer. Five delay cells shift the result in or hold. The genome stores the previous door choice, reads its own history, chooses a purchase and acts. Python wires the registers around the inherited blocks. The judge still decides whether a miss is reported. Exactly two possible doors and a truthful comparison are essential.

The compiled board schedules 181 steps per pass. The external scheduler previews it with zero inputs on the two current message pins, requests a sample only if authorized, then evaluates from the same immutable state with the actual pulse and commits once. This costs 362 scheduled steps per decision. Ten delayed operands read six cell values. The previous Python history update was cheaper. No new compiler feature was needed.

Practice used a constant-one sender and feedback from five decisions. The harness never writes the register directly. All 32 initial histories and 16 two-turn schedules matched the original full-label listener on history, purchase and choice with both missing values. Reporting misses only on paid decisions recovered the original paid-only lock. A new 257-turn schedule from cold start, Python Random(1139), matched at every turn with either missing value. This is feedback on simulated choices. The door sequence is exogenous.

In a first exploratory cut the action was already lost during practice, and 317 of 512 episodes differed. To isolate the wire, reuse exactly the same state after practice and clear only the delayed action before reading feedback. Now 165 episodes differ in purchase or action. Restoring it recovers every episode. L200's inherited case also runs at the actual pins. Do not treat a hit signal as a smaller information allowance than a label at this binary port.
