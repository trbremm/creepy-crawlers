# Thiago's silent local observer

The observer is separate from the manual pilot. It starts off. It learns
from future turns in supported local Codex sessions under the current
Windows account, across projects. Use a private account. Leave it disabled
for shared sessions, blind trials or conversations you want excluded.
Never offer its private data to a coding agent.

## Start and stop

1. From this checkout use Python 3.12+ on Windows and run
   `python -B -S -m thiago.install_observer install` once. Installation
   copies an isolated, versioned Python archive to the user's local app
   directory and registers two command hooks in Codex's user hooks file.
   The launcher uses the current Python installation. Keep it installed.
2. Restart Codex and review the UserPromptSubmit and Stop entries in
   Settings > Hooks or the CLI's `/hooks`. Trust only the reviewed local
   commands. [Codex hook documentation](https://learn.chatgpt.com/docs/hooks).
3. Open `%USERPROFILE%\AppData\Local\ThiagoObserver\Thiago.cmd` yourself
   outside Codex. Enter `enable`, then `quit`. No daemon is needed.
4. After a few turns, open the launcher and enter `status` and `inspect`.
   Confirm completed turns increase. A stationary count can mean missing
   events, untrusted hooks, policy restrictions or a storage fault.
5. Enter `disable` to pause and cancel pending guesses. Enter `erase ALL`
   to remove the observer profile and disable it. For uninstall, also run
   `python -B -S -m thiago.install_observer remove` from the same revision
   using the same interpreter. Uninstall alone preserves the profile.

## What counts

Every accepted submission gets a local number and a coarse category.
Only these exact requests (case and spacing normalized, final periods and
exclamation points optional) supply action labels automatically.

| Label | Direct requests |
|---|---|
| explore | Explore, Explore this, Explore it |
| challenge | Challenge, Challenge this, Challenge it, Challenge the assumptions |
| consolidate | Consolidate, Consolidate this, Consolidate the findings |
| demonstrate | Demonstrate, Show me, Show me this, Show me how it works |

Everything else is a question ending in ? or other. These categories
inform a separate prediction of message form. They never imply approval.
Use `correct 12 challenge` to label or change observation 12, `correct 12 other`
to withdraw an action label, or `forget 12` to delete it. Edits cancel pending
forecasts, invalidate affected scores and rebuild future forecasts from
remaining labels. You cannot retroactively earn correct guesses.

On Stop, the model forecasts the next request in that session. It shares
category transitions across local sessions and projects. It never uses the
assistant's reply as evidence. The next submission scores the saved prediction
before the following forecast. The observer never sends a suggestion to Codex.

- **model** uses the manual pilot's strict majority over the last eight
  labeled transitions following this category, with at least two observations.
- **recent** uses the last label in this context. **last** ignores context.
- **kind** predicts the next category, including questions and other messages.
  Its denominator includes unclassified turns. Keep it separate from actions.

Compare correct and answered to eligible. A refusal to guess still counts
in eligible. Inspect shows IDs and labels rather than message text. No
prediction grants authority or changes another tool's behavior.

## Limits

The hooks receive JSON in memory, ignore transcript paths and reply text,
and return no content to Codex. The observer retains at most 1,500 turns,
coded outcomes, keyed identifiers and forecasts in a Windows user-scoped
DPAPI encrypted file, separate from the manual pilot and Pandora. No raw
messages, file paths or embeddings are stored in that file. No network
or remote model is required. This does not change how Codex itself handles
data. DPAPI does not protect against code running as the same user. Keep
the directory out of backups and sync. Erasure cannot guarantee removal
of disk remnants, interrupted temporary writes or backups.

Only events delivered to these local hooks are covered. Missing IDs,
subagent markers, repeats within the window, payloads over 4 MiB, lock
timeouts and invalid input can drop observations. A missing Stop means
no forecast. Consecutive submissions are separate only with distinct turn
IDs. The hooks fail silently. Test the isolated package with
`python -B -S -m unittest thiago.test_observer` on Windows.
