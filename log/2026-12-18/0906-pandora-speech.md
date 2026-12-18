# Can Pandora hear a question and answer aloud offline?

Lab 287. Owner goal: Collaborate with Mozart to research if we could
create a voice and natural language ear for Pandora. The vision: to be
able to run Pandora locally and offline and tall to her with the computer's
microphone.

Before implementation on 86e727b03036b6bd83694944b7c803055da87d7f.
Growth brief found the sparse startup case. Lookup found no local speech
part. Oppenheimer returned hive silence and offline replay. Neither
supplies desktop speech. Reuse the growth branch's existing local text
interaction with previous choices. Mozart independently found Windows
desktop recognition and two voices. His initial synthetic dictation
misheard stop listening. Predict constrained prompts survive synthetic
speech more reliably than dictation. Test a new natural question, silence,
aborted review, a second turn and cold restart. Require a real reply
rendered to memory. Typed input is the comparison. Human transcription
quality requires an intentional live trial. No ambient recording in tests.

## Outcome

[Try it](../../pandora/SPEECH.md) with the [local bridge](../../pandora/desktop_speech.ps1)
and [conversation loop](../../pandora/speech.py). [Exploratory lead](../../debt/pool/2026-12-18-pandora-recognizes-guided-desktop-speech-and.md).
Windows reported one input and one output device, en-US desktop recognition,
David and Zira. I did not open the microphone or play audio.

Mozart independently reported 6/6 synthetic guided phrases, 2/2 unrelated
rejections and 6/8 dictations, including an extra word before stop listening.
Those are separate exploratory observations. The replay here uses its own
three prompts per voice and typed exit. No numerical pooling.

    python -B -S -m pandora speech --check
    python -B -S -m pandora growth check

| In-memory check | David | Zira |
|---|---:|---:|
| Dictated prompts exact | 2/3 | 3/3 |
| Guided prompts exact | 3/3 | 3/3 |
| Silence gave empty transcript | 1/1 | 1/1 |
| Guided follow-up selected first tool | 1/1 | 1/1 |
| Spoken catalog summary, WAV bytes | 353438 | 341530 |

The guided set supplies expected phrases. Free dictation received no list.
David heard find fly as fine flight. An extra Zira probe heard what can
this machine run as Plotkin his machine run. Keep both errors. The follow-up
used a typed tools turn, then synthetic show the first one. Both selected
log/show.py like the typed reference. The reply to how does Pandora work
uses a supplied spoken paraphrase for the catalog heading. A cold rerun
reproduced the counts. Fresh bridge processes cannot listen during reply.
All 12 growth tests passed including simulated turn order, silence, skip,
correction and disabled output. The launcher started and accepted /quit.
A quiet typed replay also selected log/show.py.

This is workstation I/O using installed Windows models and the local
catalog, independent of biological or volumetric hearing. No human audio,
quality in noise, measured loudspeaker response, cloud fallback or
network-isolation experiment. No claims of general dialogue. The human
check in the guide is the next deciding test.
