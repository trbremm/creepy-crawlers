# Two crossings

In this directory run `python mirror.py`. Press Enter for a stroll or type `*` for exactly enough sparks to reach the ferry. A lowercase letter walks. The same letter in uppercase rolls. Tap `h` for a hint or `u` to take back a move. Try leaning on a wall when you need Pip to move alone.

In the last creek, try `WdsdsDW` and `WdsdsDww`. The extra move saves a spark. Removing the reflection leaves the last crossing unreachable. The older lantern puzzle runs with `python ferry.py`.

## Where the moves came from

The December 12 local workshop credits a frozen Qwen3 1.7B checkpoint with the walker, reflection and second beetle call. The director supplied the job boundaries, patch locations, outer loop, pricing, level design, search, tests and story. These are the inspected Python games. They run without inference. The coding sessions and rejected drafts remain separate and their generation was not retested here.

Run `python -B -m unittest` in this directory. The checks include an independent graph for Mirror Creek, both console budgets and a subset reference for the ferry.
