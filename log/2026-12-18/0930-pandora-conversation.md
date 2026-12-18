# Can I talk and type to Pandora in one local page?

Lab 292 at 0da43cda8769a2a4ce7c1171c634747d504df5b1.
"Make a local webpage for interacting with Pandora with text and voice".
Lookup had no browser microphone part. Growth and Oppenheimer returned
[desktop speech](0906-pandora-speech.md). Reuse its speech bridge, catalog
reply and the [optional private ear](0917-local-ear.md). Both made mistakes.
Predict the same approved text selects the same result after typing or
dictation, with no request on recognition alone. Test synthetic audio,
silence, cancellation, denied microphone, reload and foreign origins.

## One draft and one list

Run `python -B -S -m pandora conversation` or open pandora/Conversation.cmd.
This is the local Pandora tool, separate from the public site. The page
records only after a click. A worklet supplies mono samples at 16 kHz.
The server returns text, with no catalog turn until Send. The browser
passes the last list of keys back with the next question. Read aloud
plays a short Windows speech summary. No command execution or practice
writes. New chat and reload clear the conversation.

## Replay on Windows

- `python -B -m pandora.check_conversation` passed twice in headless Edge
  with Playwright, Microsoft Zira Desktop and muted output. A synthetic
  MediaStream saying tools in guided mode stopped and filled an unsent
  draft. Sending matched the typed result. Show the first one opened log.
  Playback advanced and stopped. Discard, silence and denied access kept
  the draft without another question. Reload cleared it. Recent work
  opened at 390 px. Inspected the welcome view at 1152 and 390 px.
- Sending the Zira fixture for how does Pandora work directly to
  conversation.recognize in dictate mode returned How does Pandora work.
- `python -B -S -m pandora growth check` passed 16 tests, six improvements.
  The page tests also cover foreign Origin, malformed input, missing
  example bank, disabled speech and no practice database.
- The first fixed test port served a different local app. Use a fresh
  port by default and request exclusive binding on Windows. After restart
  a second bind to the occupied Pandora port failed as intended.

Only synthetic speech. No real microphone, speaker quality, personal
examples or free conversational understanding tested. Next try a real
question in room noise and check the draft before sending it.
