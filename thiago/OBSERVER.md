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

## Upgrading from the fixed vocabulary

Run `python -B -S -m thiago.install_observer upgrade` from the checkout
with the same Python as the original installation. Close the private
launcher first. Restart Codex and review the two changed commands yourself.
The upgrade preserves the enable switch and leaves the previous archive
on disk. Old observations are marked legacy and excluded from new training
and scores. Pending forecasts are discarded. No past prompts are imported.

## Teach your own wording

In the enabled private launcher enter `teach demonstrate`. At the hidden
prompt type a short phrase. Repeat once per example. For a synthetic trial,
teach these three phrases the same label.

- let me see the map
- let me see the trail
- could we watch the map

Enter `try` and type “could we watch the trail” without quotes. This tests
a reading without saving a turn. The two beginnings and two endings form
four combinations. Three reviewed combinations support the fourth when
all supporting examples agree. A single example only covers that exact
wording. Conflicts give no suggestion. An exact lesson takes precedence,
including `teach other` for exceptions. A plausible combination can still
mean something different. The four available intentions are `explore`,
`challenge`, `consolidate` and `demonstrate`. There are no built-in phrases.

Use `examples` for lesson numbers, labels and source IDs, `relabel 2 explore`
to change lesson 2 alone and `unlearn 2` to remove it. Up to 256 lessons
persist until removed, even after the corresponding observation expires.
Wording is limited to 512 characters and 24 tokens. Case, spaces and final
periods or exclamation marks are normalized. Question marks count.

### Optional review of future messages

Enter `buffer on` to keep keyed token sequences for eligible messages among
the last 24 submissions across projects. This starts off. Use `recent` for
the last ten observations. Only use `learn 12 challenge` if you recognize
teachable observation 12. It teaches the wording and confirms that action.
No text is shown. If unsure, use `teach` separately. Both `buffer off` and
`disable` clear the buffer. Saved lessons remain. Treat these sequences as
sensitive. They reveal repetition and someone with the key can test guesses.

## What counts

Only message form (question or other) is automatic. A reading on a new
submission is a private suggestion with evidence IDs. It never labels an
observation, trains the predictor, runs a command or grants permission.
Use `correct 12 challenge` to label an observation, `correct 12 other` to
withdraw an action or `forget 12` to delete it. Corrections update linked
lessons and forgetting deletes them. A first label on the newest turn keeps
the prediction already made for it. Later edits invalidate affected scores
and cancel pending forecasts.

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
`python -B -S -m unittest thiago.test_observer thiago.test_wording` on Windows.
