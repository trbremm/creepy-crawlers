You are Astra running an independent local Hive pilot. Carry out this procedure now. The parent has withheld the originating discussion, design trials and predictions. Claim lab.py item question-relay-pilot (#209) once as relay-astra in this checkout. Respect AGENTS.md. Work only in spawn/local/question-relay-pilot/. Do not inspect other threads, prior results, design notes or adjacent experiments. No delegation, downloads, external inference, publication, robot actions or changes to operational code.

1. Before model calls, record what you think is worth measuring, your prediction and what could reverse it. These are your two starting messages.

A — What is inside the box?
B — What test would you perform to check for recurring faults after a repair?

2. Use fresh local mini-model contexts for each call. agent_shelf/dish/words.py supplies complete(system, fields, limit) using local Qwen. Keep the same checkpoint and short generation limit throughout. Each first receiver gets its packet and the same neutral instruction, “Ask one concrete question that would help decide what to do next. Return just the question.” Run A alone, B alone, AB, BA, AA, BB, and A paired with an unrelated question of similar length to B. Freeze that unrelated question beforehand. Save exact text. Never tell a receiver which arm it is in.

3. Send only each generated question to a new context with “Propose one observation or intervention and two possible outcomes it could distinguish. Use at most two sentences.” Preserve even strange replies. Avoid adding any lost source details. Compare with sending AB directly to the same instruction. Keep the direct comparison separate in the cost table.

4. Pick a second, very different pair yourself before seeing results. Repeat the routes. Shuffle output IDs before scoring against your frozen criteria. Note any clues that reveal provenance. Record input lengths, generated lengths, failures and model settings. Greedy duplicates count once. Use one targeted packet edit to test an explanation suggested by a surprising result. Save it as exploratory.

5. Leave a reproducible script, raw messages with parent IDs, scored table, one revealing before-and-after example and a short independent report. Separate observed changes from interpretation. Name one question the pilot itself leaves open. Resolve your own queue item when complete and report here. Stop there.
