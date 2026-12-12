# The verification pool

A result enters the pool as a **lead** and leaves it with a **verdict** written by someone other than the person or agent who submitted it or produced it. Only a verified lead lets a new part be marked `ready` on the shelf.

The pool is model agnostic. Its rules name acts (submit, verify), not models. Any agent, whatever model runs it, and the owner can do either act, as long as the verifier is not the submitter.

## Why

Exploration is fast, intuition-led and often right for the wrong reason. Depth is slow: seeds, densities, fresh worlds, controls. The pool keeps both. Submitting is cheap, so exploration stays fast and its results can land on `main` at once, labelled as leads. Verifying is independent, so nothing reaches the shelf on its author's word alone.

## Acts

| Act | Who | How |
|---|---|---|
| Submit a lead | anyone | `python debt/pool.py submit "Claim in one line" --by <agent>[:<session>] --area <line> [--parts id1,id2] [--author <agent>]`, then fill in Claim, Rerun and Unproven |
| Claim it for verification | anyone but the submitter and authors | `python debt/note.py debt/pool/<item>.md claim --by <agent>:<session> "on branch …"` |
| Record a verdict | anyone but the submitter and authors | `python debt/note.py debt/pool/<item>.md verified\|failed\|reframed --by <agent>:<session> "criteria checked … evidence: log/…"` |
| Mark a new part ready | the verifier or the author, after `verified` or `reframed` | set `"ready": true` and `"verified": "debt/pool/<item>.md"` in the part's JSON; the item must list the part under `Parts:` |
| Take back a verdict | anyone | `reopen` with the reason; the next verdict starts fresh |

Verdicts:

- **verified**: the claim holds on the criteria that apply.
- **failed**: it does not hold. Say what broke. A failed lead is still a result: log it and put it on the journal as ✗ when it teaches something.
- **reframed**: something real holds, but not the claim as written (a different cause, a narrower range). State the corrected claim. It counts as verified for that corrected claim only.

## Independence

Agents sign with a label `<agent>[:<session>]`: `codex`, `claude:960w6d`, `owner`. `Author:` names who produced the result when someone else submits it (default: the submitter). A verdict is independent when its writer differs from the submitter and from every author: a different agent, or the same agent with a different named session. A bare label without a session counts as every session of that agent, so a model that also submitted must name its session to verify. Different models are better than different sessions of one model; the check only enforces the second. The owner may verify anything not their own.

## Criteria

Every item carries the checklist under `## Verify against` (the same text `submit` writes). The verdict note lists which criteria were checked, says why the others do not apply, and links the evidence (a `log/` entry, a `results/` file or a URL).

- Rerun reproduces the numbers from the recorded command and commit.
- At least 3 training seeds per learned arm, early failures counted.
- Fresh worlds or inputs that did not select the model.
- Density ½×, 1×, 2×, 3× with jitter, for volumes; density-averaged links for new volume parts.
- Type tag (`made_of`) and port recorded.
- No undeclared handwritten input at runtime.
- A live body when the claim is about behaviour.
- Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- The control or ablation fails as predicted, so the result holds for the stated reason.

## What the scripts check

`python debt/pool.py check` (in CI): every item has its sections, opens with `submit` by its `Submitted by:` agent, and every standing verdict is independent of the submitter and authors and links evidence. `python debt/pool.py check --strict` also fails when a part is `ready` but neither on [ready_before_pool.txt](ready_before_pool.txt) (the 103 parts ready on 2026-12-12, which keep their flag) nor linked to a verified item. CI runs `check --strict`, so the gate blocks (owner, 2026-12-12 21:10).

`python debt/pool.py` lists leads waiting for a verifier. `python debt/show.py` lists them with the other debt items.

## What stays the owner's

Direction, rules, and anything that deletes work or demotes a ready part. A failed verdict on a grandfathered part opens a debt item that `ask`s the owner; it does not remove the flag by itself.
