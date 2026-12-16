# The whisper dish

On this Windows machine double-click **Open dish.cmd**. It starts the loopback server and opens [the lab](http://127.0.0.1:8765/). Keep one tab open. The ring is shared, so loading a second tab resets it. **Shut down lab** releases the model. Closing a tab leaves the server running.

On a fresh Windows x64 machine with Python 3.13 and PyTorch installed, run `python setup_dish.py` from this folder once. It creates a local environment inheriting PyTorch, downloads the pinned files and checks their hashes. Runtime uses local weights and the shared drawing kit. To force the CPU run `.venv\Scripts\python.exe server.py --cpu --open` with the lab stopped.

## Send one pulse

Press **Send pulse**, then **Step** four times. Compare A when the signal returns with A when it left. Select B, turn its outgoing seam 90°, reset and repeat. Try disconnecting the same seam. **Original scene** restores the prompts, gain and wiring. **Save trace** exports the settings, leading tokens, probabilities and signal strengths. To repeat the fixed controls from the terminal with the server running use `python check.py`. It resets the shared ring.

One [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) runs a batch of four contexts plus one donor prompt. At each step we re-evaluate the prompts. The last token entering transformer block 13 receives the upstream change from the previous tick, multiplied by the gain and rotated in adjacent coordinate pairs. A pulse adds the donor’s resting input minus A's resting input at that position. Each cell emits the change in its last-token residual after block 13 relative to its own quiet output. The other layers produce ordinary next-token predictions for inspection. Only the 576-number differences persist. Propagation speed and direction are wired by hand. A growing signal can run far outside familiar model states, so the lab stops excessive amplification.

## Hand the trace to the text shelf

**Read on text shelf** copies up to ten recent rows of leading tokens. Review the record and ask a small question. [Qwen3-1.7B Q8](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) runs locally via [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13171). It gets text only and has no tools. Calls start a fresh CPU process. Long replies can end at 128 tokens.

- **Direct** skips the shelf. **One prompt** includes the whole compiled board.
- **Separate parts** runs each Markdown instruction on its named inputs. Check the first output where a claim appeared.
- **Separate · keep exact question** copies the question to the goal port, bypassing Aim. This is a handwritten control. Later parts can still invent details.

## An open question

Can a model discover useful routes through its own activations? Start with a shortcut between two layers, using the current residual to decide when to take it. Keep the backbone frozen. Compare a gate that adapts across examples with its initial state, a static shortcut and shuffled decisions at matched compute. Freeze the gate before fresh prompts. Measure next-token loss, executed layers and elapsed time against full inference too. A switch that still computes every path saves no work. The current dish supplies a place to inspect signals. All its joins are chosen by the operator.
