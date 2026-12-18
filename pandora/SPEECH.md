# Talk to Pandora on Windows

## One page for typing and talking

Double-click [Conversation.cmd](Conversation.cmd) or run
`python -B -S -m pandora conversation` at the repository root.
Keep the terminal open. Ctrl+C stops the local server. Use Edge on this PC.
The browser page loads its assets from the loopback server and makes no
requests to a hosted speech service.

1. Try **Browse tools**, then type **show the first one**. Use Shift+Enter
   for a new line. A listed choice opens its catalog entry.
2. Select **Voice settings** to switch between US English Windows dictation,
   guided phrases and your own examples from TeachEar.cmd.
3. Press the microphone, allow access, wait for Listening, say **tools**,
   and press **Finish**. The limit is 12 seconds. Discard or Escape cancels.
   A transcript fills the draft. Correct it before pressing the up arrow.
4. **Read aloud** speaks a summary of each new reply. **Listen to summary**
   plays an individual summary. Stop or Escape ends playback.

The page keeps the conversation in the tab and clears it on reload or
**New chat**. It skips practice history. The taught mode reads existing
local examples without adding any. This interface searches the project
catalog and prepares briefs. It cannot run commands or answer general
questions. Voice requires local Windows speech components for dictation,
guided input and spoken output. Typing works independently.

## Terminal

Double-click Talk.cmd in this folder, or run `python -B -S -m pandora speech`
from the repository root. This prototype uses the local catalog. It can
answer questions about the project, find tools and follow up on listed
choices. It does not launch suggested commands or run a language model.

1. Press Enter at the prompt. Wait for **Listening now**.
2. Say **How does Pandora work?** Pause. Inspect the transcript.
3. Press Enter to ask, type a correction, or type `/skip` to discard.
4. Ask **Tools**, then **Show the first one**. Compare the reply to the
   first result. Type `/quit` to exit. You can type questions at any turn.

Use Windows PowerShell 5.1 with the US English desktop speech recognizer,
an installed desktop voice, and a working default input and output.
Check Windows microphone access for desktop apps if listening fails.
Recognition starts only on a blank prompt. Each listening process releases
the microphone before review and playback. The initial silence limit is
seven seconds. A speech process times out after 45 seconds. This is
turn-taking, without a wake word or continuous listening.

- `python -m pandora speech --guided` limits recognition to seven printed
  phrases. Off-list speech can be mistaken for an allowed phrase.
- `python -m pandora speech --voice "Microsoft David Desktop"` selects David.
  Zira is preferred when installed. Use `--quiet` for text replies only.
- `python -m pandora speech --check` uses synthesized questions and silence
  in memory without the microphone or speakers. The report separates free
  dictation from guided recognition. A pass requires the guided examples,
  silence, follow-up and a rendered reply. Dictation errors are diagnostic.

The bridge uses local System.Speech with no cloud API or audio file.
Transcripts and full answers appear in the terminal. The voice reads a
short summary, sometimes including the first choice. Confirmed turns use
Pandora's existing local practice counts and hashed keys. Skipped input
never reaches that path. Set `$env:PANDORA_GROWTH='0'` before starting
to disable practice. This describes Pandora's behavior only. OS settings,
terminal history and anyone within earshot are separate considerations.

## Human check

Disconnect networking, use a quiet room and repeat the three questions
above twice, once in each mode. Record counts of exact first transcripts,
corrections, correct replies and audible answers separately. Stay silent
for one turn and check that no answer follows. Try one unfamiliar question.
Report counts only. Avoid saving recordings or personal transcripts.

## Teach a small ear without desktop recognition

Double-click **TeachEar.cmd** or run `python -B -S -m pandora ear` in the
checkout. This separate Windows prototype starts empty. It uses the default
microphone and Python's standard library to compare sound patterns. The
optional spoken reply still uses the default Windows desktop voice.
Use `python -B -S -m pandora ear --quiet` to skip Windows speech entirely.
Use Talk.cmd for the earlier free dictation comparison.

1. Type `/teach`, type **tools**, then type **yes**. When listening starts,
   say “tools” once. The capture lasts four seconds. Use a quiet room.
2. Repeat for **show the first one**. You can also associate any spoken
   phrase with a different typed catalog question.
3. Press Enter at the main prompt, say “tools”, and wait for the possible
   question. Type **yes** to ask, type a replacement to ask that instead,
   or press Enter to discard. Try the follow-up. Corrections at this
   prompt last one turn. No proposed question runs commands.
4. Type `/reject` and confirm recording to teach a sound to ignore. Try
   “do not show the first one”. Test both phrases again. Repeating an
   enrollment adds a second example. Close with `/quit` and restart.

Use `/list` to inspect labels and IDs, `/fix ID` to relabel an example or
mark it as a rejection, `/forget ID` to remove one, or `/erase` then
`ERASE` to remove the bank. Run one instance at a time. Use ordinary
chat or Talk.cmd to leave this bank disabled. It is never consulted there.

Only explicit enrollments store labels and sequences of derived spectral
features, in plain JSON under `%LOCALAPPDATA%\Pandora\ear-v1.json`.
Treat this file as sensitive voice data. Keep it private and outside
Git. The app does not save raw audio. Confirmed ear requests bypass
practice and Needs history. The launcher also disables command counters.
Typed text and predictions appear in your terminal. Neither these features
nor voice matches identify a speaker securely. Never use them for access.

For a synthetic comparison without opening the microphone or speakers,
run `python -B -S -m pandora.ear_trial`. It uses Windows David and Zira
to generate fixtures only. No personal examples are read or written.

## Phone on the same Wi-Fi

Run `python -B -S -m pandora conversation --lan 192.168.1.20/24 --port 9443`
with your own private IPv4 address and prefix. The PC opens a loopback
page with the phone URL, certificate fingerprint and eight-digit code.
Use the phone browser on the same subnet. The certificate is self-signed
and valid for one day. Verify its SHA-256 fingerprint on the PC before
pairing. If you cannot verify it, stay on the PC. Some phone browsers
require a trusted certificate for microphone access. No trust store or
firewall changes are made. No port forwarding is needed.

The PC handles speech and catalog lookup. Private taught phrases stay
disabled on LAN. Anyone with the code on the subnet can pair until you
stop the server. Keep the PC page private. Reloading requires the code
again. Restart to replace the certificate, pairing code and access token.
Ctrl+C stops both listeners in the terminal.
