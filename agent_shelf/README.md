# A text shelf for a research body

The [communication school](communication/README.md) asks what a colleague can recover after a handoff. Try [The late question](../docs/volume/hive.html) or print the [research board](communication.board).

Try the [local whisper dish](dish/README.md) to watch tensors circulate, then pass the trace to a text board without an external API.

The goal is to help the owner see something for themselves and trust what we say about it. One agent can operate the whole board. Splitting it across people or chats should preserve the question and the evidence.

Try “Let's just watch the crawler together. Leave the steering to me.” Or “Show me the wobble and tell me whether all three did it.” Ordinary language is enough.

## What moves through a join

The text in [notice](parts/notice.md) stays fixed. The observation it produces changes with the animal and the question. A model reading the instruction performs the operation. The same observation can feed several consumers.

~~~text
request → aim → goal ───────────────────────────┐
                 ↓                              ↓
record ──────→ notice → moment ───────────────→ share → reply
                 goal + moment + record → check ↗
~~~

Each board line gives an output name, a part name, then input names in order. The first line of each Markdown part specifies its port types. Read the parts directly or print a ready-to-use prompt from the repository root.

~~~powershell
python agent_shelf/compose.py agent_shelf/play.board
python agent_shelf/compose.py agent_shelf/investigate.board
python agent_shelf/compose.py agent_shelf/together.board
python -m unittest agent_shelf.test_compose
~~~

Use [play](play.board) for a look, [investigate](investigate.board) for an evidence question and [together](together.board) for both. These boards read evidence. For a new experiment the supervisor and builder still run the work. For qualification use the [full school rules](../SCHOOLS.md). A printed prompt cannot certify a part.

## A living loop

When deciding whether a helper earns its cost, [borrow a check](../spawn/README.md#borrow-a-check) from earlier experiments. Keep the unaided answer so the next reader can see which decisions the helper changed.

Use the [batch reader and Treasurer](TREASURY.md) for independent notebook lookups. Keep a receipt only while you can still see the source text.

For a narrow lookup, try the [workflow cost pilot](../log/2026-12-13/1144-workflow-cost.md). The local reader fetches matching lines together and reports missing terms. The meter separates cached input, uncached input and output. Neither command calls a model.

Develop this workflow and the local LLM hive together. When a handoff changes what someone does next, save the smallest example and try it through the other system. Bring a useful hive result back into a real handoff and watch the next decision. Keep differences visible when a shortcut works on only one side. [First paired experiment](../log/2026-12-13/1127-workflow-and-hive.md)

1. The supervisor carries the goal and stop condition into the existing brief. The builder acts within it. Keep a strange run before changing it. Preserve its seed or replay in the notebook.
2. The builder hands back the moment with its source. A reviewer can take the same moment and original record to check a claim. A solo agent can do both jobs. Keep the public reply small.
3. Compare the reply with the owner's question. If a score displaced a request to watch, bring back the replay. If an attractive story outran the evidence, narrow the claim. If a stop was reached, leave the idea in the notebook. An interesting detour can wait there too.
4. On the next turn read the owner's latest words. Update the aim if they steer. Keep compatible evidence, revisit conclusions that depended on the old aim and carry explicit limits until changed. An unresolved assignment continues within scope. The owner's response is feedback. Silence says nothing about enjoyment.

## Schooling a text part

When a handoff loses something, save a small example in the existing log. Find the first output where it vanished. Hold the other parts fixed and change one instruction or join. Try two requests that the old wording treated alike but that need different actions. Check a fresh example before keeping the change. Remove wording that adds work without changing a decision. No routine scorecard.

For example, “let me try the other side” and “try the other side for me” can produce identical observations. A board that passes only the observation to the final part loses who should act. That is why the goal reaches the last join too.

These are handwritten prototypes. The compiler checks names, order and port types and prints content fingerprints. A model can still misread a port or use context outside it. To test actual reuse, give fresh readers just the declared inputs and part text, save their outputs, then swap one part on the same inputs. Count independent readers separately from replays. Only the owner can tell us whether the collaboration felt right.
