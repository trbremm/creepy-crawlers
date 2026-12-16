# Two crossings

Double-click **Play Mirror Creek.cmd** or run `python mirror.py`. Press Enter for a stroll or type `*` for exactly enough sparks to reach the ferry. A lowercase letter walks. The same letter in uppercase rolls. Tap `h` for a firefly hint or `u` to take back a move. Try leaning on a wall when you need Pip to move alone.

The earlier lantern puzzle is **Play Ferry.cmd** or `python ferry.py`. Both games use Python alone.

## What the little agents built

The [walker](drafts/20261212-141523/walker.txt) came back usable on its first attempt. Two other jobs failed twice. One reversed the wrong axis. The other rewrote its neighbor and bypassed the mirror. With the working code fixed, Qwen supplied the [reflection](drafts/meter1/mirror.txt) and the [second beetle's move](drafts/meter1/duet.txt). Those lines run in the game. The director supplied the job boundaries, patch locations, outer loop, pricing, level design, search, tests and story.

The coding workshop borrows the frozen drive integrator from the meadow. Each job has 16 units. One unit reserves up to 50 generated tokens per call, rounded up. We replay the first two requests. At 55% remaining or below, a handwritten selector asks for an expression. The counter supplies the level. An exact limit can reject an over-budget call. These are allowances, not a measure of electrical energy. The game's fireflies have a separate, exact cost rule.

## Replay from this directory

- `python -B -m unittest` checks both games. `python -B verify.py` scores the **inspected** archived Python drafts, including the edge patch and menu choices. Keep unreviewed output separate.
- `python -B reserve.py drafts/new_meter` reproduces the calibrated routing. Add `--stock` to use the original readout, or `--patch` to make five local calls with the saved narrow prompts. Use a fresh directory each time. The replay uses the repository's PyTorch, NumPy and three frozen relay checkpoints.
- `python -B calibrate.py drafts/my_sweep.json --fresh` compares initial states across densities. The file must be new.
- `python -B direct.py transfer review retry repair` and `python -B select_parts.py` use the [local Qwen installation](../dish/README.md). These commands write text drafts only. The two example-guided transfer retries have their exact prompts beside the original [transfer drafts](drafts/20261212-141523/).

The workshop is supervised. The agent gets the port and its inputs. A human or director still identifies the failing region and inspects proposed code before integration. No inference runs while you play.

## Directing the local hive

Replay the [crossed roles experiment](crossed.py) with `python -B crossed.py 20261212-164749`. Omit the folder for 48 new local completions. Run `python -B -m unittest test_crossed test_ferry test_mirror` for the offline checks.

The question is whether the model follows each count's job when the order changes. Read the raw pair before interpreting the row. For example, a reverse reader should return 3 1 for the ferry. One swap restores 1 3. If both values come back as 3, no swap can recover the missing 1.

| Earlier experiment | What to carry into this handoff |
| --- | --- |
| [Whisper dish](../../log/2026-12-12/1353-local-whisper-dish-and-the-first-question-bypass.md) | Give each reader the original brief. Keep a direct route for comparison. |
| [Tensor transfer](../../log/2026-12-12/1326-sixteen-numbers-between-two-tiny-attention.md) and [Mirror Creek](../../log/2026-12-12/1425-mirror-creek-and-integrator-guided-coding.md) | Declare wire order. Try no swap, one swap, two swaps and a cut on identical replies. |
| [Tree perturbation](../../log/2026-12-12/1443-early-disturbances-can-swell-and-fade-in-the.md) and [relative phase](../../log/2026-12-12/1450-two-rhythms-steer-a-frozen-tree-router.md) | Change each ordering separately and then together. Check the reply, the join and the final digit columns. |
| [Pillbug board](../../log/2026-12-12/1250-local-pillbug-board-passes-its-live-handoffs.md) | Keep the answer key with the observer. Render any well-formed pair, including wrong ones. |
| [Pillbug costs](../../log/2026-12-12/1404-the-pillbug-pays-to-curl-and-saves-on-a-long-roll.md) and [BOLT ledger](../../log/2026-12-12/1422-bolt-electrical-capability-probe-and-energy-ledger.md) | Count every call, including failures. Timings include model startup. Overlapping calls make summed time unsuitable for wall-clock or energy claims. |

Each saved reply is a separate greedy context on the same checkpoint. The Python join knows the requested output order. It never consults the expected counts to fix an answer. Six widths exercise one reply six ways. The fresh set changes wording and introduces four together, so a transfer failure there needs a narrower follow-up.
