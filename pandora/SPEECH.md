# Talk to Pandora on Windows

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
