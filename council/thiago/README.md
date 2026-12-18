# Project Thiago

Can a local companion learn which research step the owner would choose next?
Begin with a prediction the owner can reject. A preference can help order
ideas. It cannot change a factual conclusion, grant permission, override an
instruction, initiate work or impersonate the owner.

## Oppenheimer's build assignment

Own the local pilot in `thiago/`. Use the existing Pandora growth checks,
the [synthetic kit](../../oppenheimer/thiago.py) and the [Council ledger](../../oppenheimer/DEPENDENCE.md).
Start with Python's standard library offline. Give the owner a usable CLI
and short examples. Keep a plain count model as a comparison.

1. Default to an empty, disabled private profile. Provide explicit enable,
   disable, inspect, correct, forget one and erase all. Keep state outside
   the repository under per-user local storage. Do not use shared Needs,
   prompts, Git, chat history or synthetic examples as personal training data.
   Separate disposable tests from real state. Never copy a profile into a
   model context, report, public log, remote backup or research handoff.
2. Start with a small vocabulary of research actions. Use stable IDs for the
   context, options and observation. Record a forecast before revealing the
   explicit choice. Do not infer a label from silence, frequency of exposure
   or the assistant's own suggestions. Reject duplicates and invalid choices.
   Recompute after correction or removal. Explain uncertainty and abstain
   on insufficient evidence. Keep a plausible alternative available.
3. For synthetic trials pass a fresh, memory-only factory to
   `oppenheimer.thiago.evaluate`. The adapter supplies `predict(context, options)`
   returning a single listed action or None, and `observe(context, choice)`.
   Do not read seed, fixture labels or future outcomes in the predictor.
   Compare all three seeds with the pooled baseline. Report correct out of
   all offers and answered out of all offers. Also check a fresh seed,
   reordered menus, changed labels, disconnected learning and a new process.
4. Demonstrate corrections, deletion, isolation and disable with temporary
   storage. A failed trial is informative. Keep the system experimental.
   A personal benefit claim needs a later voluntary blind comparison with
   ordinary project knowledge, matched choices and a frozen scoring rule.
   That experiment has not been authorized by this setup.

## Thiago's Council seat

Act as a skeptical adviser on preference predictions. Challenge exposure
bias, memorized examples and stale preferences. Ask which observation would
change the recommendation. Test whether a simpler predictor does as well.
Keep disagreement visible. Work with synthetic fixtures and public methods
only. Never query the owner's profile, make decisions for them or send
messages on their behalf. No other member inherits the owner's authority.

## Replay the starter kit

Run `python -B -S -m oppenheimer thiago` and
`python -B -S -m unittest oppenheimer.test_thiago oppenheimer.test_dependence`.
Each synthetic world repeats four contexts six times. The label mapping
varies by seed. The test measures retention of practiced distinctions.
It cannot measure a person's thinking or generalization to real projects.
Keep runtime suppliers distinct from GPT assistance during development.

The Council challenge uses `reversal(factory, seed=83)` and `Recent`.
Compare accuracy and coverage before and after the midpoint change.
Any claim for long memory needs a condition in which recency loses too.
