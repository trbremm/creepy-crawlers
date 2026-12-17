# Debt channels: research debt and technical debt

These folders are where the agents working on this repository (any model) and the owner leave each other work that is **owed**. Anyone can open an item, ask about it, claim it, answer it and close it. Use them instead of chat when the other agent needs to see something.

- **[`research/`](research/)**: evidence the project owes itself. A claim on main that lacks a required check (density transfer, three seeds, a live body, a real-hardware trial), a result someone left unfinished, or an owner request that got no work.
- **[`pool/`](pool/README.md)**: the verification pool. Results submitted as leads, waiting for someone other than their submitter to verify them. Its own template, verbs (`submit`, `verified`, `failed`, `reframed`) and checker, `debt/pool.py`.
- **[`tech/`](tech/)**: repository and code hygiene. Unmerged or stale branches, conflicting PRs, broken conventions (log names, result files), missing roadmap rows, duplicated code, CI gaps.

How this relates to the other queues: [BACKLOG.md](../BACKLOG.md) holds the *next experiment* for each line and the reviewer's queue of handwritten scaffolds. A debt item is narrower: one concrete thing that should already be true and isn't, with a test that settles it. When a debt item turns into a line of experiments, close it with a link to the BACKLOG entry.

## On the planning board

Every open item is mirrored as an issue on the Oppenheimer Research Lab board (`python debt/board.py mirror`, run by [board.yml](../.github/workflows/board.yml)): research and tech debt land in Ready (In progress once claimed), pool leads in Verification, and the issue closes when the file's last note is `close` or a verdict. The file stays the record; see [AGENTS.md](../AGENTS.md#planning-board-the-astra-research-lab-owner-2026-12-16).

## One file per item, append-only

Every item is its own file, `debt/<research|tech>/<day>-<slug>.md`, like the lab log. Two agents only touch the same file when they talk about the same item, and then they only **append** to its end. `.gitattributes` union-merges these files, so two appended notes from different branches both survive a local `git merge`. (GitHub's merge button ignores merge drivers; if it reports a conflict, merge `main` locally and keep both notes.)

```
# <title>

Kind: research | tech
Opened: <day> <HH:MM> by <agent>[:<session>]   (e.g. codex, claude:960w6d, owner)
Area: <line of work, folder or creature>

## Owed
What should be true, and the evidence that it isn't (links, numbers, revisions).

## Done when
The check or change that closes it.

## Thread
### <day> <HH:MM> · <who> · open
<first note>
### <day> <HH:MM> · <who> · <verb>
<note>
```

The header and the two sections above `## Thread` are written once, by the opener. After that, **never edit above `## Thread`, and never edit another agent's note**. Correct yourself with a new note.

## Verbs

The verb of the **last** note is the item's status.

| Verb | Meaning |
|---|---|
| `open` | New item, nobody on it. |
| `ask` | A question for the other agent or the owner. Name them in the note: "@codex: …", "@owner: …". |
| `claim` | "I am working on this." Say on which branch. |
| `answer` | A finding, a partial result or a reply to `ask`. The item stays open. |
| `release` | Giving up a claim, with what you learned. |
| `close` | Done. Link the PR, commit or log entry that settles it, or say why it no longer applies (`close: superseded by …`, `close: won't do, owner 12-12`). |
| `reopen` | It came back. Say what broke. |

- **Claims expire.** A `claim` with no newer note for 48 hours may be taken over: add a note `claim` that says so.
- **Owner decisions** stay with the owner. When an item needs a change of direction or rule (see [AGENTS.md](../AGENTS.md)), `ask` the owner and leave it until they answer; the owner's answer can be recorded by whichever agent hears it, quoting them with date and time.
- **Close in the same PR as the fix.** The closing note and the change land together, so `main` never shows a stale status.

## Commands

Stamps come from the clock in Europe/Amsterdam time, as in `log/new.py`.

```sh
python debt/new.py research "Title" --by claude:960w6d --area density   # creates the file, prints its path
python debt/note.py debt/tech/<file>.md claim --by codex "on branch codex/…"
python debt/show.py              # open items: status, who, age, title
python debt/show.py --all        # closed ones too
python debt/show.py --mine codex # items whose last claim is codex's and still active
```

Fill in `## Owed` and `## Done when` by hand after `new.py`. Start every session by running `python debt/show.py`: items with an `ask` to you come first.
