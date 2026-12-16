## 2026-12-12 14:07 — The last lantern ferry built with three local coding contexts

[Prediction](1403-prediction-for-local-coding-agents-building-a.md) · [Play](../../agent_shelf/lanterns/ferry.py) · [Raw drafts and feedback](../../agent_shelf/lanterns/drafts/20261212-140428/)

Ran python -B agent_shelf/lanterns/workshop.py on the local Qwen3 1.7B Q8 checkpoint. The workshop uses the dish's llama.cpp completion function with a separate instruction and a fresh process for each job. Three initial calls and one revision each, greedy decoding. No model executes code. The supervisor inspected each reply. The workshop reproduces first drafts only.

The mechanic indexed beyond the right edge, then fixed it with a single modulo rule after feedback. I used that revision unchanged. The cartographer misaligned the numbers twice. I kept its lantern renderer and repaired the labels. The guide hardcoded four lanterns twice, dropping the in-loop goal test in revision. I kept its first breadth-first search with a general size and goal check. I supplied the game design, story, terminal loop, puzzles, random crossings, integration and tests. The original prediction overestimated first-pass reliability. Next time give each agent a boundary example before the first draft.

From agent_shelf/lanterns run python -B test_ferry.py. Both tests passed. Checked every strike, map alignment, solution and shortest distance on all 416 states for sizes 5, 7 and 8 against independent bitmask subset enumeration. Played all three piers and entered the mystery round with scripted input. Checked help, undo, hint, invalid input, reset and exit. The game itself needs Python only.
